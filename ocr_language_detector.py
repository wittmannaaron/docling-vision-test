#!/usr/bin/env python3
"""
OCR-Sprach-Detektor für docling
Prüft verfügbare OCR-Engines und deren unterstützte Sprachen.
"""

import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

def detect_available_ocr_engines() -> List[str]:
    """Erkennt verfügbare OCR-Engines."""
    available_engines = []
    
    # EasyOCR
    try:
        import easyocr
        available_engines.append("easyocr")
    except ImportError:
        pass
    
    # Tesseract
    try:
        import pytesseract
        available_engines.append("tesseract")
    except ImportError:
        pass
    
    # TesserOCR
    try:
        import tesserocr
        available_engines.append("tesserocr")
    except ImportError:
        pass
    
    # RapidOCR
    try:
        import rapidocr
        available_engines.append("rapidocr")
    except ImportError:
        pass
    
    # OCR Mac (nur auf macOS)
    try:
        import platform
        if platform.system() == "Darwin":
            available_engines.append("ocrmac")
    except ImportError:
        pass
    
    return available_engines

def get_easyocr_languages() -> List[str]:
    """Gibt verfügbare EasyOCR-Sprachen zurück."""
    try:
        import easyocr
        reader = easyocr.Reader(['en'], gpu=False, verbose=False)  # Temporär für Sprachliste
        languages = reader.get_langs()
        return languages
    except Exception as e:
        logger.warning(f"EasyOCR-Sprachen konnten nicht geladen werden: {e}")
        return []

def get_tesseract_languages() -> List[str]:
    """Gibt verfügbare Tesseract-Sprachen zurück."""
    try:
        import pytesseract
        languages = pytesseract.get_languages()
        return languages
    except Exception as e:
        logger.warning(f"Tesseract-Sprachen konnten nicht geladen werden: {e}")
        return []

def check_german_support() -> Dict[str, bool]:
    """Prüft deutsche Sprachunterstützung für alle OCR-Engines."""
    support_status = {}
    
    # EasyOCR
    try:
        easyocr_langs = get_easyocr_languages()
        support_status["easyocr"] = "de" in easyocr_langs
    except Exception:
        support_status["easyocr"] = False
    
    # Tesseract
    try:
        tesseract_langs = get_tesseract_languages()
        support_status["tesseract"] = "deu" in tesseract_langs
    except Exception:
        support_status["tesseract"] = False
    
    return support_status

def get_best_german_ocr_config() -> Dict[str, any]:
    """Gibt die beste OCR-Konfiguration für deutsche Texte zurück."""
    engines = detect_available_ocr_engines()
    german_support = check_german_support()
    
    logger.info(f"Verfügbare OCR-Engines: {engines}")
    logger.info(f"Deutsche Sprachunterstützung: {german_support}")
    
    # Prioritäten-Reihenfolge für deutsche Texte
    priority_order = ["easyocr", "tesseract", "tesserocr", "rapidocr", "ocrmac"]
    
    best_config = {
        "engine": None,
        "lang_code": None,
        "supported": False
    }
    
    # Finde beste verfügbare Engine mit deutscher Unterstützung
    for engine in priority_order:
        if engine in engines and german_support.get(engine, False):
            best_config["engine"] = engine
            best_config["supported"] = True
            
            # Setze entsprechenden Sprachcode
            if engine == "easyocr":
                best_config["lang_code"] = ["de"]
            elif engine in ["tesseract", "tesserocr"]:
                best_config["lang_code"] = ["deu"]
            else:
                best_config["lang_code"] = ["de"]
            
            break
    
    # Fallback wenn keine Engine Deutsch unterstützt
    if not best_config["supported"] and engines:
        best_config["engine"] = engines[0]
        best_config["lang_code"] = ["de"]  # Hoffe das Beste
        best_config["supported"] = False
        logger.warning("Keine OCR-Engine mit bestätigter deutscher Unterstützung gefunden")
    
    return best_config

def configure_optimal_german_ocr(pipeline_options):
    """Konfiguriert die beste OCR-Engine für deutsche Texte."""
    try:
        config = get_best_german_ocr_config()
        
        if config["engine"]:
            pipeline_options.ocr_options.lang = config["lang_code"]
            
            logger.info("🇩🇪 Optimale deutsche OCR-Konfiguration:")
            logger.info(f"   - Engine: {config['engine']}")
            logger.info(f"   - Sprachcode: {config['lang_code']}")
            logger.info(f"   - Unterstützt: {config['supported']}")
            
            return True
        else:
            logger.error("Keine OCR-Engine verfügbar")
            return False
            
    except Exception as e:
        logger.error(f"OCR-Konfiguration fehlgeschlagen: {e}")
        return False

def main():
    """Test der OCR-Sprach-Erkennung."""
    print("🔍 OCR-Sprach-Detektor Test")
    print("=" * 40)
    
    # Verfügbare Engines
    engines = detect_available_ocr_engines()
    print(f"📱 Verfügbare OCR-Engines: {engines}")
    
    # Deutsche Unterstützung
    german_support = check_german_support()
    print(f"🇩🇪 Deutsche Sprachunterstützung:")
    for engine, supported in german_support.items():
        status = "✅" if supported else "❌"
        print(f"   {status} {engine}")
    
    # Beste Konfiguration
    best_config = get_best_german_ocr_config()
    print(f"\n🎯 Beste Konfiguration für deutsche Texte:")
    print(f"   - Engine: {best_config['engine']}")
    print(f"   - Sprachcode: {best_config['lang_code']}")
    print(f"   - Unterstützt: {best_config['supported']}")
    
    # Sprachdetails
    if "easyocr" in engines:
        try:
            easyocr_langs = get_easyocr_languages()
            print(f"\n📝 EasyOCR Sprachen ({len(easyocr_langs)}): {easyocr_langs[:10]}...")
        except Exception as e:
            print(f"⚠️  EasyOCR Sprachen konnten nicht geladen werden: {e}")
    
    if "tesseract" in engines:
        try:
            tesseract_langs = get_tesseract_languages()
            print(f"📝 Tesseract Sprachen ({len(tesseract_langs)}): {tesseract_langs[:10]}...")
        except Exception as e:
            print(f"⚠️  Tesseract Sprachen konnten nicht geladen werden: {e}")

if __name__ == "__main__":
    main()