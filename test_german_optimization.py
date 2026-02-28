#!/usr/bin/env python3
"""
Test Script für deutsche Sprach-Optimierungen
Prüft OCR-Konfiguration und VLM-Prompts für deutsche Texte.
"""

import logging
from pathlib import Path
from german_optimization import (
    GermanTextOptimizer, 
    configure_german_pipeline,
    get_german_vlm_prompt,
    validate_and_fix_german_output
)
from pdf_processor import PDFProcessor

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_german_text_fixes():
    """Testet deutsche Textkorrektur-Funktionen."""
    print("🔧 === TEST: Deutsche Textkorrektur ===")
    
    # Test-Texte mit häufigen Encoding-Problemen
    test_texts = [
        "Das ist ein Test mit Umlauten: Ã¤, Ã¶, Ã¼, ÃŸ",
        "MÃ¼nchen, KÃ¶ln, DÃ¼sseldorf sind deutsche StÃ¤dte",
        "â€œHallo Weltâ€ sagte er",
        "Ganz normaler Text ohne Probleme"
    ]
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n📝 Test {i}: {text}")
        
        # Validiere und korrigiere
        result = validate_and_fix_german_output(text)
        stats = result["stats"]
        
        print(f"   Original: {result['original_text']}")
        print(f"   Korrigiert: {result['corrected_text']}")
        print(f"   Korrekturen: {result['corrections_applied']}")
        print(f"   Qualität: {stats['quality_score']:.2f}")
        print(f"   Encoding-Probleme: {len(stats['encoding_issues'])}")

def test_german_vlm_prompts():
    """Testet deutsche VLM-Prompts."""
    print("\n🤖 === TEST: Deutsche VLM-Prompts ===")
    
    prompt_types = ["table_analysis", "general_analysis", "code_analysis", "formula_analysis"]
    
    for prompt_type in prompt_types:
        prompt = get_german_vlm_prompt(prompt_type)
        print(f"\n📋 {prompt_type}:")
        print(f"   {prompt[:80]}...")

def test_german_ocr_config():
    """Testet deutsche OCR-Konfiguration."""
    print("\n🇩🇪 === TEST: Deutsche OCR-Konfiguration ===")
    
    optimizer = GermanTextOptimizer()
    ocr_config = optimizer.get_german_ocr_config()
    
    print(f"   Sprache: {ocr_config['lang']}")
    print(f"   Tesseract-Config: {ocr_config['config']}")
    print(f"   Whitelist: {ocr_config['whitelist']}")
    print(f"   Blacklist: {ocr_config['blacklist']}")
    
    # Teste Textkorrektur-Mappings
    corrections = optimizer.get_german_text_corrections()
    print(f"   Korrekturen verfügbar: {len(corrections)}")
    print(f"   Beispiele: {list(corrections.items())[:5]}")

def test_pipeline_integration():
    """Testet Integration in PDF-Pipeline."""
    print("\n🔄 === TEST: Pipeline-Integration ===")
    
    # Suche nach Test-PDF
    test_pdfs = list(Path(".").glob("*.pdf"))
    if not test_pdfs:
        print("⚠️  Keine Test-PDF gefunden - überspringe Pipeline-Test")
        return
    
    test_pdf = test_pdfs[0]
    print(f"📄 Test-PDF: {test_pdf.name}")
    
    try:
        # PDF Processor mit deutscher Optimierung
        processor = PDFProcessor(use_smoldocling=True)
        print("✅ PDF Processor mit deutscher Optimierung initialisiert")
        
        # Teste docling Verarbeitung
        docling_doc = processor.process_pdf_with_docling(test_pdf)
        print(f"✅ docling Verarbeitung erfolgreich")
        print(f"   - Seiten: {len(docling_doc.pages)}")
        print(f"   - Texte: {len(docling_doc.texts)}")
        print(f"   - Tabellen: {len(docling_doc.tables)}")
        
        # Teste VLM-Erweiterung
        vlm_results = processor.enhance_with_smoldocling(docling_doc, test_pdf)
        print(f"✅ VLM-Erweiterung: {vlm_results.get('enhanced', False)}")
        
        if vlm_results.get('enhanced'):
            method = vlm_results.get('method', 'unknown')
            print(f"   - Methode: {method}")
            
            if method == 'external-smoldocling':
                analyses = vlm_results.get('page_analyses', [])
                print(f"   - Analysierte Seiten: {len(analyses)}")
                
                # Prüfe erste Analyse auf deutsche Texte
                if analyses:
                    first_analysis = analyses[0]['analysis']
                    stats = GermanTextOptimizer.validate_german_text(first_analysis)
                    print(f"   - Deutsche Zeichen: {stats['german_chars']}")
                    print(f"   - Umlaute: {stats['umlauts']}")
                    print(f"   - Eszett: {stats['eszett']}")
                    print(f"   - Qualität: {stats['quality_score']:.2f}")
        
    except Exception as e:
        print(f"❌ Pipeline-Test fehlgeschlagen: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Haupttest-Funktion."""
    print("🇩🇪 SmolDocling - Deutsche Optimierungen Test")
    print("=" * 60)
    
    # Teste einzelne Komponenten
    test_german_text_fixes()
    test_german_vlm_prompts()
    test_german_ocr_config()
    test_pipeline_integration()
    
    print("\n🎉 Deutsche Optimierungen Test abgeschlossen!")

if __name__ == "__main__":
    main()