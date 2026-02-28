"""
Deutsche Sprach-Optimierungen für SmolDocling
Konfiguriert OCR und VLM für bessere deutsche Texterkennung.
"""

import logging
from typing import Dict, List

logger = logging.getLogger(__name__)

class GermanTextOptimizer:
    """Optimiert die Pipeline für deutsche Texte."""
    
    @staticmethod
    def get_german_ocr_config() -> Dict:
        """Gibt OCR-Konfiguration für deutsche Texte zurück."""
        return {
            "lang": ["de"],  # Deutsch für EasyOCR (de statt deu)
            "tesseract_lang": ["deu"],  # Deutsch für Tesseract OCR
            "config": "--psm 6 --oem 3",  # Optimierte Tesseract-Parameter
            "whitelist": None,  # Keine Zeichen-Whitelist (für Umlaute)
            "blacklist": None   # Keine Zeichen-Blacklist
        }
    
    @staticmethod
    def get_german_vlm_prompts() -> Dict[str, str]:
        """Gibt optimierte VLM-Prompts für deutsche Texte zurück."""
        return {
            "table_analysis": (
                "Analysiere diese deutschsprachige Dokumentenseite sorgfältig. "
                "Fokussiere auf Tabellen-Struktur und deren korrekte Formatierung. "
                "Erkenne deutschen Text, Code-Blöcke und mathematische Formeln. "
                "Achte besonders auf deutsche Umlaute (ä, ö, ü, ß) und Sonderzeichen. "
                "Gib strukturiertes Markdown mit korrekter deutscher Rechtschreibung zurück."
            ),
            "general_analysis": (
                "Analysiere dieses deutschsprachige Dokument und extrahiere alle wichtigen Informationen. "
                "Beachte die deutsche Rechtschreibung und Grammatik. "
                "Strukturiere die Ausgabe als klares Markdown mit korrekten Umlauten."
            ),
            "code_analysis": (
                "Analysiere diese Seite und erkenne Code-Blöcke, Kommentare auf Deutsch, "
                "und technische Dokumentation. Achte auf deutsche Begriffe in Code-Kommentaren."
            ),
            "formula_analysis": (
                "Erkenne mathematische Formeln und deutsche Beschreibungen. "
                "Beachte deutsche mathematische Notation und Terminologie."
            )
        }
    
    @staticmethod
    def get_german_text_corrections() -> Dict[str, str]:
        """Gibt häufige deutsche Encoding-Korrekturen zurück."""
        return {
            # Umlaute
            'Ã¤': 'ä', 'Ã¶': 'ö', 'Ã¼': 'ü', 
            'Ã„': 'Ä', 'Ã–': 'Ö', 'Ãœ': 'Ü', 
            'ÃŸ': 'ß',
            
            # Anführungszeichen
            'â€œ': '"', 'â€': '"', 'â€™': "'", 'â€˜': "'",
            
            # Bindestriche
            'â€"': '–', 'â€"': '—',
            
            # Häufige OCR-Fehler
            'GroÃŸ': 'Groß', 'weiÃŸ': 'weiß', 'heiÃŸ': 'heiß',
            'MÃ¤rz': 'März', 'MÃ¼nchen': 'München', 'KÃ¶ln': 'Köln',
            'DÃ¼sseldorf': 'Düsseldorf', 'NÃ¼rnberg': 'Nürnberg',
            
            # Weitere häufige Probleme
            'Ã¼ber': 'über', 'fÃ¼r': 'für', 'mÃ¶glich': 'möglich',
            'kÃ¶nnen': 'können', 'mÃ¼ssen': 'müssen', 'hÃ¶ren': 'hören'
        }
    
    @staticmethod
    def validate_german_text(text: str) -> Dict[str, any]:
        """Validiert und bewertet die Qualität deutscher Texte."""
        stats = {
            "total_chars": len(text),
            "german_chars": 0,
            "umlauts": 0,
            "eszett": 0,
            "quality_score": 0.0,
            "encoding_issues": []
        }
        
        # Zähle deutsche Zeichen
        german_chars = set('äöüÄÖÜß')
        for char in text:
            if char in german_chars:
                stats["german_chars"] += 1
                if char == 'ß':
                    stats["eszett"] += 1
                else:
                    stats["umlauts"] += 1
        
        # Suche nach Encoding-Problemen
        encoding_indicators = ['Ã', 'â€', 'Ã¤', 'Ã¶', 'Ã¼']
        for indicator in encoding_indicators:
            if indicator in text:
                stats["encoding_issues"].append(indicator)
        
        # Berechne Qualitätsscore
        if stats["total_chars"] > 0:
            german_ratio = stats["german_chars"] / stats["total_chars"]
            encoding_penalty = len(stats["encoding_issues"]) * 0.1
            stats["quality_score"] = max(0.0, german_ratio - encoding_penalty)
        
        return stats
    
    @staticmethod
    def fix_german_text(text: str) -> str:
        """Korrigiert häufige deutsche Encoding-Probleme."""
        corrections = GermanTextOptimizer.get_german_text_corrections()
        
        # Wende Korrekturen an
        for wrong, correct in corrections.items():
            text = text.replace(wrong, correct)
        
        # Stelle sicher, dass Text UTF-8 kodiert ist
        try:
            if isinstance(text, str):
                text = text.encode('utf-8', errors='ignore').decode('utf-8')
        except Exception as e:
            logger.warning(f"UTF-8 Encoding-Korrektur fehlgeschlagen: {e}")
        
        return text
    
    @staticmethod
    def get_german_stopwords() -> List[str]:
        """Gibt deutsche Stopwörter für Textanalyse zurück."""
        return [
            "der", "die", "und", "in", "den", "von", "zu", "das", "mit", "sich",
            "des", "auf", "für", "ist", "im", "dem", "nicht", "ein", "eine",
            "als", "auch", "es", "an", "werden", "aus", "er", "hat", "dass",
            "sie", "nach", "wird", "bei", "einer", "um", "am", "sind", "noch",
            "wie", "einem", "über", "einen", "so", "zum", "war", "haben",
            "nur", "oder", "aber", "vor", "zur", "bis", "mehr", "durch",
            "man", "sein", "wurde", "sei", "ich", "gegen", "vom", "können",
            "schon", "wenn", "hier", "da", "seine", "müssen", "her", "diese",
            "dort", "meine", "sollte", "zwischen", "wir", "ohne", "heute"
        ]

def detect_ocr_engine(pipeline_options):
    """Erkennt die verwendete OCR-Engine."""
    try:
        # Prüfe auf OCR-Engine Typ
        if hasattr(pipeline_options, 'ocr_options') and hasattr(pipeline_options.ocr_options, 'kind'):
            return pipeline_options.ocr_options.kind
        return "unknown"
    except Exception:
        return "unknown"

def get_german_lang_code(ocr_engine: str) -> List[str]:
    """Gibt den korrekten deutschen Sprachcode für die OCR-Engine zurück."""
    lang_codes = {
        "easyocr": ["de"],
        "tesseract": ["deu"],
        "tesserocr": ["deu"],
        "rapidocr": ["de"],
        "ocrmac": ["de"],
        "unknown": ["de"]  # Fallback für EasyOCR
    }
    return lang_codes.get(ocr_engine, ["de"])

def configure_german_pipeline(pipeline_options):
    """Konfiguriert Pipeline-Optionen für deutsche Texte."""
    try:
        # Verwende erweiterte OCR-Erkennung wenn verfügbar
        try:
            from ocr_language_detector import configure_optimal_german_ocr
            success = configure_optimal_german_ocr(pipeline_options)
            if success:
                return True
        except ImportError:
            logger.info("🔄 Verwende Standard-OCR-Konfiguration")
        
        # Fallback auf einfache Erkennung
        ocr_engine = detect_ocr_engine(pipeline_options)
        logger.info(f"🔍 Erkannte OCR-Engine: {ocr_engine}")
        
        # Wähle korrekten Sprachcode
        german_lang = get_german_lang_code(ocr_engine)
        
        # Konfiguriere OCR für deutsche Texte
        if hasattr(pipeline_options.ocr_options, 'lang'):
            pipeline_options.ocr_options.lang = german_lang
            
        logger.info("🇩🇪 Pipeline für deutsche Texte konfiguriert")
        logger.info(f"   - OCR-Engine: {ocr_engine}")
        logger.info(f"   - Sprachcode: {german_lang}")
        
        return True
    except Exception as e:
        logger.error(f"Deutsche Pipeline-Konfiguration fehlgeschlagen: {e}")
        logger.error(f"   - Fehler: {e}")
        return False

def get_german_vlm_prompt(prompt_type: str = "table_analysis") -> str:
    """Gibt optimierten VLM-Prompt für deutsche Texte zurück."""
    prompts = GermanTextOptimizer.get_german_vlm_prompts()
    return prompts.get(prompt_type, prompts["general_analysis"])

def validate_and_fix_german_output(text: str) -> Dict[str, any]:
    """Validiert und korrigiert deutsche Textausgabe."""
    # Validiere Text
    stats = GermanTextOptimizer.validate_german_text(text)
    
    # Korrigiere Text wenn nötig
    if stats["encoding_issues"]:
        logger.info(f"🔧 Korrigiere {len(stats['encoding_issues'])} Encoding-Probleme")
        corrected_text = GermanTextOptimizer.fix_german_text(text)
        return {
            "original_text": text,
            "corrected_text": corrected_text,
            "stats": stats,
            "corrections_applied": len(stats["encoding_issues"]) > 0
        }
    else:
        return {
            "original_text": text,
            "corrected_text": text,
            "stats": stats,
            "corrections_applied": False
        }