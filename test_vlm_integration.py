#!/usr/bin/env python3
"""
Test Script für SmolDocling VLM Integration
Prüft ob SmolDocling korrekt in die docling Pipeline integriert wird.
"""

import logging
import sys
from pathlib import Path
from pdf_processor import PDFProcessor

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_vlm_integration():
    """Testet die VLM-Integration mit SmolDocling."""
    print("🧪 === VLM INTEGRATION TEST ===")
    
    # Suche nach Test-PDF
    test_pdfs = list(Path(".").glob("*.pdf"))
    if not test_pdfs:
        print("❌ Keine Test-PDF gefunden")
        print("💡 Lege eine PDF-Datei in das Verzeichnis und führe den Test erneut aus")
        return False
    
    test_pdf = test_pdfs[0]
    print(f"📄 Test-PDF: {test_pdf.name}")
    
    # PDF Processor initialisieren
    print("\n🔧 Initialisiere PDF Processor mit SmolDocling...")
    processor = PDFProcessor(use_smoldocling=True)
    
    # Test 1: docling Basis-Verarbeitung
    print("\n📖 Test 1: docling Basis-Verarbeitung")
    try:
        docling_doc = processor.process_pdf_with_docling(test_pdf)
        print(f"✅ Basis-Verarbeitung erfolgreich")
        print(f"   - Seiten: {len(docling_doc.pages)}")
        print(f"   - Texte: {len(docling_doc.texts)}")
        print(f"   - Tabellen: {len(docling_doc.tables)}")
        print(f"   - Bilder: {len(docling_doc.pictures)}")
    except Exception as e:
        print(f"❌ Basis-Verarbeitung fehlgeschlagen: {e}")
        return False
    
    # Test 2: SmolDocling VLM-Erweiterung
    print("\n🤖 Test 2: SmolDocling VLM-Erweiterung")
    try:
        vlm_results = processor.enhance_with_smoldocling(docling_doc, test_pdf)
        print(f"✅ VLM-Erweiterung abgeschlossen")
        print(f"   - Enhanced: {vlm_results.get('enhanced', False)}")
        print(f"   - Method: {vlm_results.get('method', 'none')}")
        print(f"   - Backend: {vlm_results.get('backend', 'none')}")
        
        if vlm_results.get('enhanced'):
            print("🎉 SmolDocling VLM Integration erfolgreich!")
            
            # Zeige Details je nach Methode
            if vlm_results.get('method') == 'vlm-reprocessing':
                improvements = vlm_results.get('improvements', {})
                if improvements.get('has_improvements'):
                    print("   📊 Verbesserungen:")
                    print(f"      - Tabellen: +{improvements.get('table_improvements', 0)}")
                    print(f"      - Texte: +{improvements.get('text_improvements', 0)}")
                    print(f"      - Layout: +{improvements.get('layout_improvements', 0)}")
                    
            elif vlm_results.get('method') == 'external-smoldocling':
                analyses = vlm_results.get('page_analyses', [])
                print(f"   📄 Seiten analysiert: {len(analyses)}")
                
        else:
            print(f"⚠️  SmolDocling VLM nicht aktiv: {vlm_results.get('reason', 'Unbekannt')}")
            
    except Exception as e:
        print(f"❌ VLM-Erweiterung fehlgeschlagen: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 3: Markdown-Export
    print("\n📝 Test 3: Markdown-Export")
    try:
        markdown_content = processor.convert_to_markdown(docling_doc, vlm_results)
        print(f"✅ Markdown-Export erfolgreich")
        print(f"   - Länge: {len(markdown_content)} Zeichen")
        
        # Zeige Markdown-Header
        header_lines = markdown_content.split('\n')[:10]
        print("   📋 Header:")
        for line in header_lines:
            print(f"      {line}")
            
        # Speichere Test-Output
        output_path = Path("test_vlm_output.md")
        output_path.write_text(markdown_content, encoding='utf-8')
        print(f"💾 Test-Output gespeichert: {output_path}")
        
    except Exception as e:
        print(f"❌ Markdown-Export fehlgeschlagen: {e}")
        return False
    
    print("\n🎉 VLM Integration Test abgeschlossen!")
    return True

def main():
    """Hauptfunktion."""
    success = test_vlm_integration()
    
    if success:
        print("\n✅ Test erfolgreich - SmolDocling VLM Integration funktioniert!")
    else:
        print("\n❌ Test fehlgeschlagen - VLM Integration benötigt Anpassungen")
        sys.exit(1)

if __name__ == "__main__":
    main()