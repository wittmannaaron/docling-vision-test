"""
macOS/Apple Silicon Optimierungen für SmolDocling
Behandelt macOS-spezifische Warnungen und Optimierungen.
"""

import platform
import warnings
import logging

logger = logging.getLogger(__name__)

def configure_macos_optimizations():
    """Konfiguriert macOS/Apple Silicon spezifische Optimierungen."""
    if platform.system() != "Darwin":
        return
    
    logger.info("🍎 Konfiguriere macOS/Apple Silicon Optimierungen...")
    
    # 1. Unterdrücke MPS pin_memory Warnung
    warnings.filterwarnings("ignore", message=".*pin_memory.*not supported on MPS.*")
    
    # 2. Unterdrücke weitere PyTorch MPS Warnungen
    warnings.filterwarnings("ignore", message=".*MPS.*fallback.*")
    warnings.filterwarnings("ignore", message=".*Metal.*not supported.*")
    
    # 3. Unterdrücke HuggingFace Transformers Warnungen
    warnings.filterwarnings("ignore", message=".*Some weights.*not initialized.*")
    warnings.filterwarnings("ignore", message=".*torch.load.*weights_only.*")
    
    # 4. Setze PyTorch DataLoader Defaults für Apple Silicon
    try:
        import torch
        from torch.utils.data import DataLoader
        
        if torch.backends.mps.is_available():
            original_init = DataLoader.__init__
            
            def mps_optimized_init(self, *args, **kwargs):
                # Setze pin_memory auf False für MPS
                if kwargs.get('pin_memory', True):
                    kwargs['pin_memory'] = False
                return original_init(self, *args, **kwargs)
            
            DataLoader.__init__ = mps_optimized_init
            logger.info("✅ DataLoader für Apple Silicon optimiert (pin_memory=False)")
            
    except ImportError:
        logger.warning("⚠️  PyTorch nicht verfügbar - DataLoader Optimierung übersprungen")
    
    # 5. Setze optimale Thread-Anzahl für Apple Silicon
    try:
        import torch
        if hasattr(torch, 'set_num_threads'):
            # Nutze die Hälfte der verfügbaren Kerne für optimale Performance
            import os
            num_cores = os.cpu_count() or 4
            optimal_threads = max(1, num_cores // 2)
            torch.set_num_threads(optimal_threads)
            logger.info(f"🚀 PyTorch Threads auf {optimal_threads} optimiert")
    except Exception as e:
        logger.warning(f"⚠️  Thread-Optimierung fehlgeschlagen: {e}")
    
    logger.info("✅ macOS Optimierungen konfiguriert")

def suppress_specific_warnings():
    """Unterdrückt spezifische, bekannte Warnungen."""
    warning_patterns = [
        ".*pin_memory.*not supported on MPS.*",
        ".*MPS.*fallback.*",
        ".*Metal.*not supported.*",
        ".*Some weights.*not initialized.*",
        ".*torch.load.*weights_only.*",
        ".*UserWarning.*DataLoader.*",
        ".*FutureWarning.*torch.load.*"
    ]
    
    for pattern in warning_patterns:
        warnings.filterwarnings("ignore", message=pattern)

# Automatische Konfiguration beim Import
if __name__ != "__main__":
    configure_macos_optimizations()