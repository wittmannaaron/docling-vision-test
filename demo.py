#!/usr/bin/env python3
"""
Demo Script - Zeigt die Nutzung der SmolDocling PDF Analyzer Bibliothek
"""

import sys
import logging
from pathlib import Path

# Lokale Module importieren
from model_manager import get_model_manager
from pdf_processor import PDFProcessor

# Logging konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_sample_pdf():
    """Erstellt eine einfache Test-PDF für Demo-Zwecke."""
    try:
        # Versuche eine einfache PDF zu erstellen (macOS)
        import subprocess
        content = """
SmolDocling Test Dokument
========================

Dies ist ein Testdokument für SmolDocling PDF Analyzer.

Funktionen:
- PDF zu Markdown Konvertierung
- OCR für gescannte Dokumente  
- Tabellenerkennung
- Code-Block Erkennung
- Formel-Erkennung

Tabelle:
-------
| Feature | Status |
|---------|--------|
| OCR | ✅ Aktiv |
| Layout | ✅ Aktiv |
| Tabellen | ✅ Aktiv |

Code Beispiel:
```python
def hello_world():
    print("Hello SmolDocling!")
```

Mathematische Formel:
E = mc²

Das war's für das Test-Dokument!
        """
        
        # Schreibe Inhalt in temporäre Textdatei
        temp_txt = Path("demo_content.txt")
        temp_txt.write_text(content)
        
        # Konvertiere zu PDF (macOS spezifisch)
        result = subprocess.run([
            "cupsfilter", str(temp_txt)
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            demo_pdf = Path("demo_document.pdf") 
            demo_pdf.write_bytes(result.stdout.encode('latin1'))
            temp_txt.unlink()  # Temporäre Datei löschen
            return demo_pdf
        else:
            logger.warning("PDF Erstellung fehlgeschlagen - nutze andere Methode")
            temp_txt.unlink()
            return None
            
    except Exception as e:
        logger.warning(f"Automatische PDF Erstellung nicht möglich: {e}")
        return None

def demo_system_info():
    """Zeigt System-Informationen und Model-Status."""
    print("🔍 === SYSTEM-INFORMATIONEN ===")
    
    try:
        manager = get_model_manager()
        info = manager.get_info()
        
        print(f"✅ SmolDocling Model erfolgreich geladen!")
        print(f"   Backend: {info['backend']}")
        print(f"   Device: {info['device']}")
        print(f"   Apple Silicon: {info['apple_silicon']}")
        print(f"   System: {info['system']}")
        
    except Exception as e:
        print(f"❌ Model Loading Fehler: {e}")
        print("💡 Führe 'pip install -r requirements.txt' aus")

def demo_pdf_processing():
    """Demonstriert PDF Verarbeitung."""
    print("\n📄 === PDF VERARBEITUNG DEMO ===")
    
    # Suche nach verfügbaren PDFs
    pdf_files = list(Path(".").glob("*.pdf"))
    
    if not pdf_files:
        print("📝 Keine PDF gefunden - erstelle Demo-PDF...")
        demo_pdf = create_sample_pdf()
        if demo_pdf:
            pdf_files = [demo_pdf]
        else:
            print("❌ Konnte keine Demo-PDF erstellen")
            print("💡 Lege eine PDF-Datei in das Verzeichnis und führe den Demo erneut aus")
            return
    
    # Nutze erste gefundene PDF
    pdf_path = pdf_files[0]
    print(f"📄 Verarbeite: {pdf_path.name}")
    
    try:
        # PDF Processor initialisieren
        processor = PDFProcessor(use_smoldocling=True)
        
        # PDF verarbeiten
        result = processor.process_pdf(pdf_path, "demo_output.md")
        
        if result["success"]:
            print(f"✅ Verarbeitung erfolgreich!")
            print(f"⏱️  Zeit: {result['processing_time']:.2f}s")
            
            # Ergebnis anzeigen
            markdown_content = result["markdown_content"]
            print(f"\n📝 Markdown Ausgabe ({len(markdown_content)} Zeichen):")
            print("=" * 50)
            # Zeige ersten Teil des Markdowns
            preview = markdown_content[:500]
            print(preview)
            if len(markdown_content) > 500:
                print(f"\n... [+{len(markdown_content)-500} weitere Zeichen]")
            print("=" * 50)
            
            print(f"\n💾 Vollständige Ausgabe gespeichert in: demo_output.md")
            
        else:
            print(f"❌ Verarbeitung fehlgeschlagen: {result['error']}")
            
    except Exception as e:
        logger.exception(f"Demo Fehler: {e}")

def demo_features():
    """Zeigt erweiterte Features."""
    print("\n🎯 === ERWEITERTE FEATURES ===")
    
    features = [
        "🔍 OCR für gescannte PDFs",
        "📊 Automatische Tabellenerkennung", 
        "💻 Code-Block Erkennung",
        "🧮 Mathematische Formel-Erkennung",
        "📐 Layout-Analyse mit Bounding Boxes",
        "🚀 Apple Silicon Optimierung (MLX/MPS)",
        "📝 Strukturierte Markdown Ausgabe",
        "🔄 Batch-Processing Vorbereitung"
    ]
    
    for feature in features:
        print(f"   {feature}")
    
    print("\n💡 Für detaillierte Nutzung siehe:")
    print("   python app.py --help")
    print("   python app.py --info")

def main():
    """Haupt-Demo Funktion."""
    print("🚀 SmolDocling PDF Analyzer - Demo")
    print("=" * 50)
    
    # 1. System-Informationen
    demo_system_info()
    
    # 2. PDF Verarbeitung
    demo_pdf_processing()
    
    # 3. Features Overview
    demo_features()
    
    print("\n🎉 Demo abgeschlossen!")
    print("\n📋 Nächste Schritte:")
    print("   1. Eigene PDF testen: python app.py your_document.pdf")
    print("   2. System prüfen: python app.py --info") 
    print("   3. README lesen für erweiterte Nutzung")

if __name__ == "__main__":
    main()
