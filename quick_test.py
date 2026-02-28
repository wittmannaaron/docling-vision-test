#!/usr/bin/env python3
"""
Quick Test - Docling ohne komplexe Konfiguration
"""

import logging
from pathlib import Path
from docling.document_converter import DocumentConverter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def quick_test():
    """Schneller Test von docling ohne komplexe Konfiguration."""
    print("🧪 Quick Docling Test")
    
    # Finde PDF
    pdf_files = list(Path(".").glob("*.pdf"))
    if not pdf_files:
        print("❌ Keine PDF gefunden")
        return False
    
    pdf_path = pdf_files[0]
    print(f"📄 Teste: {pdf_path.name}")
    
    try:
        # Einfachster docling Converter
        converter = DocumentConverter()
        result = converter.convert(str(pdf_path))
        
        # Export test
        markdown = result.document.export_to_markdown()
        
        print(f"✅ Erfolg! Markdown Länge: {len(markdown)} Zeichen")
        print("Preview (erste 200 Zeichen):")
        print("="*50)
        print(markdown[:200])
        print("="*50)
        
        return True
        
    except Exception as e:
        print(f"❌ Fehler: {e}")
        return False

if __name__ == "__main__":
    quick_test()
