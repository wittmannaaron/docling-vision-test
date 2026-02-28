"""
SmolDocling Model Manager
Verwaltet das Laden und die Initialisierung von SmolDocling-256M mit verschiedenen Backends.
Priorität: MLX (Apple Silicon) > Transformers (Fallback)
"""

import os
import sys
import platform
import logging
from typing import Optional, Dict, Any, Tuple
from pathlib import Path
from PIL import Image
import torch

# macOS/Apple Silicon Optimierungen
try:
    from macos_optimization import configure_macos_optimizations
    configure_macos_optimizations()
except ImportError:
    # Fallback für macOS Optimierungen
    if platform.system() == "Darwin":
        import warnings
        warnings.filterwarnings("ignore", message=".*pin_memory.*not supported on MPS.*")

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SmolDoclingManager:
    """
    Manager für SmolDocling-256M Model mit automatischer Backend-Auswahl.
    
    Backends:
    1. MLX (Apple Silicon) - Beste Performance auf Mac
    2. Transformers (Fallback) - Universelle Kompatibilität
    """
    
    def __init__(self, model_id: str = "ds4sd/SmolDocling-256M-preview"):
        self.model_id = model_id
        self.backend = None
        self.model = None
        self.processor = None
        self.device = self._detect_optimal_device()
        self.torch_device = None
        
        logger.info(f"Initialisiere SmolDocling Manager für {self.model_id}")
        logger.info(f"Erkanntes System: {platform.system()} {platform.machine()}")
        logger.info(f"Optimales Device: {self.device}")
    
    def _detect_optimal_device(self) -> str:
        """Erkennt das optimale Computing Device für das System."""
        system = platform.system()
        machine = platform.machine()
        
        if system == "Darwin" and machine == "arm64":  # Apple Silicon Mac
            return "mps"  # Metal Performance Shaders
        elif system == "Darwin":  # Intel Mac
            return "cpu"
        else:
            try:
                if torch.cuda.is_available():
                    return "cuda"
            except ImportError:
                pass
            return "cpu"
    
    def _is_apple_silicon(self) -> bool:
        """Prüft ob das System Apple Silicon ist."""
        return platform.system() == "Darwin" and platform.machine() == "arm64"
    
    def _try_load_mlx(self) -> bool:
        """Versuch, das MLX Backend zu laden (derzeit als Fallback auf Transformers implementiert)."""
        if not self._is_apple_silicon():
            return False
        logger.info("🚀 Lade SmolDocling mit MLX (Apple Silicon optimiert)...")
        logger.warning("⚠️  MLX Model Loading für SmolDocling noch experimental")
        logger.info("📱 Fallback auf Transformers mit MPS (Metal) backend...")
        return False
    
    def _try_load_transformers(self) -> bool:
        """Lädt SmolDocling mit Transformers Backend."""
        try:
            from transformers import AutoProcessor, AutoModelForVision2Seq
            
            if self.device == "mps" and torch.backends.mps.is_available():
                self.torch_device = torch.device("mps")
                dtype = torch.float16
                attention_impl = "eager"
                logger.info("🔥 Nutze Apple Metal Performance Shaders (MPS)")
            elif self.device == "cuda" and torch.cuda.is_available():
                self.torch_device = torch.device("cuda")
                dtype = torch.bfloat16
                attention_impl = "flash_attention_2"
                logger.info("⚡ Nutze CUDA GPU")
            else:
                self.torch_device = torch.device("cpu")
                dtype = torch.float32
                attention_impl = "eager"
                logger.info("🖥️  Nutze CPU")
            
            logger.info(f"📱 Lade SmolDocling mit Transformers...")
            
            # Unterdrücke weitere Transformers-spezifische Warnungen
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                self.processor = AutoProcessor.from_pretrained(self.model_id)
                self.model = AutoModelForVision2Seq.from_pretrained(
                    self.model_id,
                    torch_dtype=dtype,
                    _attn_implementation=attention_impl,
                    trust_remote_code=True
                ).to(self.torch_device)
                
            self.model.eval()
            self.backend = "transformers"
            self.torch_dtype = dtype
            logger.info(f"✅ SmolDocling geladen mit Transformers backend")
            logger.info(f"🎯 Device: {self.torch_device}, Dtype: {dtype}")
            return True
        except Exception as e:
            logger.error(f"Transformers Loading Error: {e}")
            return False
    
    def load_model(self) -> bool:
        """Lädt das SmolDocling Model mit dem besten verfügbaren Backend."""
        if self._try_load_mlx() or self._try_load_transformers():
            logger.info(f"🎯 Model geladen mit {self.backend} backend")
            return True
        logger.error("❌ Konnte SmolDocling nicht laden!")
        return False

    def analyze_page(self, image: Image.Image, prompt: str) -> str:
        """
        Analysiert ein einzelnes Seitenbild mit dem geladenen SmolDocling Modell.

        Args:
            image (Image.Image): Das Bild der PDF-Seite.
            prompt (str): Der Text-Prompt, der die Aufgabe für das LLM beschreibt.

        Returns:
            str: Der vom LLM generierte Text (Analyseergebnis).
        """
        if not self.is_ready():
            raise RuntimeError("Model Manager ist nicht bereit. Führen Sie load_model() aus.")

        try:
            # Eingabe für das Modell vorbereiten
            inputs = self.processor(images=image, text=prompt, return_tensors="pt").to(self.torch_device, self.torch_dtype)

            # Generierung starten mit optimierten Parametern für deutsche Texte
            output_ids = self.model.generate(
                **inputs,
                max_new_tokens=2048,  # Maximale Länge der Antwort
                early_stopping=True,
                pad_token_id=self.processor.tokenizer.pad_token_id,
                eos_token_id=self.processor.tokenizer.eos_token_id,
                temperature=0.7,  # Leicht reduzierte Temperatur für bessere Konsistenz
                do_sample=True,
                repetition_penalty=1.1  # Verhindert Wiederholungen
            )

            # Antwort dekodieren und bereinigen
            response = self.processor.batch_decode(output_ids, skip_special_tokens=True)[0]
            
            # Den Prompt-Teil aus der Antwort entfernen
            clean_response = response.replace(prompt, "").strip()
            
            # Deutsche Zeichen korrekt handhaben
            try:
                from german_optimization import validate_and_fix_german_output
                result_data = validate_and_fix_german_output(clean_response)
                clean_response = result_data["corrected_text"]
                if result_data["corrections_applied"]:
                    logger.info("🔧 Deutsche Encoding-Korrekturen in VLM-Ausgabe angewendet")
            except ImportError:
                # Fallback auf interne Methode
                clean_response = self._fix_german_encoding(clean_response)
            
            return clean_response
        except Exception as e:
            logger.error(f"Fehler bei der Seiten-Analyse: {e}")
            return f"Fehler bei der Analyse: {e}"
    
    def _fix_german_encoding(self, text: str) -> str:
        """Korrigiert häufige deutsche Encoding-Probleme."""
        try:
            # Häufige Encoding-Probleme für deutsche Umlaute
            replacements = {
                'Ã¤': 'ä', 'Ã¶': 'ö', 'Ã¼': 'ü', 'Ã„': 'Ä', 'Ã–': 'Ö', 'Ãœ': 'Ü', 'ÃŸ': 'ß',
                'â€œ': '"', 'â€': '"', 'â€™': "'", 'â€˜': "'", 'â€"': '–', 'â€"': '—'
            }
            
            for wrong, correct in replacements.items():
                text = text.replace(wrong, correct)
            
            # Stelle sicher, dass Text UTF-8 kodiert ist
            if isinstance(text, str):
                text = text.encode('utf-8', errors='ignore').decode('utf-8')
            
            return text
        except Exception as e:
            logger.warning(f"Encoding-Korrektur fehlgeschlagen: {e}")
            return text

    def is_ready(self) -> bool:
        """Prüft ob Model einsatzbereit ist."""
        return self.model is not None and self.processor is not None
    
    def get_info(self) -> Dict[str, Any]:
        """Gibt Informationen über das geladene Model zurück."""
        return {
            "model_id": self.model_id,
            "backend": self.backend,
            "device": str(self.torch_device) if self.torch_device else self.device,
            "is_ready": self.is_ready(),
            "system": f"{platform.system()} {platform.machine()}",
            "apple_silicon": self._is_apple_silicon()
        }

# Singleton Pattern
_model_manager: Optional[SmolDoclingManager] = None

def get_model_manager() -> SmolDoclingManager:
    """Singleton Factory für den SmolDocling Manager."""
    global _model_manager
    if _model_manager is None:
        _model_manager = SmolDoclingManager()
        if not _model_manager.load_model():
            raise RuntimeError("Konnte SmolDocling Model nicht laden!")
    return _model_manager