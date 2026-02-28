#!/usr/bin/env python3
"""
SmolDocling PDF Analyzer - Hauptanwendung
Verarbeitet PDFs mit docling und SmolDocling für intelligente Dokumentanalyse.

Verwendung:
    python app.py input.pdf [output.md]
    
Beispiele:
    python app.py document.pdf                    # Ausgabe in Konsole
    python app.py document.pdf analysis.md       # Speichern als Markdown
    python app.py --info                         # System-Informationen anzeigen
"""

import sys
import argparse
import logging
from pathlib import Path
from typing import Optional

# Module imports
from model_manager import get_model_manager, SmolDoclingManager
from pdf_processor import PDFProcessor

# Logging Setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def print_banner():
    """Zeigt das Programm-Banner."""
    print("""
╔══════════════════════════════════════════════════════════════╗
║               SmolDocling PDF Analyzer v1.0                 ║
║                                                              ║
║  🤖 Intelligente PDF-Analyse mit docling + SmolDocling      ║
║  📄 Konvertiert PDFs zu strukturiertem Markdown             ║
║  🚀 Optimiert für Apple Silicon (MLX) + Universal Support   ║
╚══════════════════════════════════════════════════════════════╝
""")

def print_system_info():
    """Zeigt detaillierte System- und Model-Informationen."""
    print_banner()
    print("🔍 System-Informationen:\n")
    
    try:
        # Model Manager Info
        manager = get_model_manager()
        info = manager.get_info()
        
        print("📱 SmolDocling Model Status:")
        for key, value in info.items():
            status = "✅" if value else "❌" if isinstance(value, bool) else "ℹ️"
            print(f"  {status} {key}: {value}")
        
        # Hardware Info
        print("\n🖥️  Hardware-Informationen:")
        import platform
        try:
            import torch
        except ImportError:
            torch = None
        
        print(f"  🔧 System: {platform.system()} {platform.machine()}")
        print(f"  🐍 Python: {sys.version.split()[0]}")
        
        if torch:
            print(f"  🔥 PyTorch: {torch.__version__}")
            if hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                print("  🚀 Metal Performance Shaders: Verfügbar")
            if torch.cuda.is_available():
                print("  ⚡ CUDA: Verfügbar")
        
        # MLX Info (wenn verfügbar)
        try:
            import mlx
            try:
                version = mlx.__version__
            except AttributeError:
                version = 'installiert (Version über importlib nicht verfügbar)'
            print(f"  🍎 MLX: {version} (Apple Silicon optimiert)")
        except ImportError:
            print("  🍎 MLX: Nicht installiert")
        
        # docling Info
        try:
            import docling
            print(f"  📖 docling: {docling.__version__}")
        except ImportError:
            print("  📖 docling: Nicht installiert")
            
    except Exception as e:
        print(f"❌ Fehler beim Laden der System-Informationen: {e}")
        print("💡 Stelle sicher, dass alle Dependencies installiert sind:")
        print("   pip install -r requirements.txt")

def analyze_pdf(pdf_path: str, output_path: Optional[str] = None, 
               use_smoldocling: bool = True) -> bool:
    """
    Analysiert eine PDF Datei und gibt das Ergebnis aus.
    
    Args:
        pdf_path: Pfad zur PDF Datei
        output_path: Optional Ausgabepfad für Markdown
        use_smoldocling: Ob SmolDocling für erweiterte Analyse genutzt werden soll
        
    Returns:
        bool: True wenn erfolgreich
    """
    pdf_path = Path(pdf_path)
    
    # PDF Existenz prüfen
    if not pdf_path.exists():
        logger.error(f"❌ PDF Datei nicht gefunden: {pdf_path}")
        return False
    
    if not pdf_path.suffix.lower() == '.pdf':
        logger.error(f"❌ Datei ist keine PDF: {pdf_path}")
        return False
    
    # Dateigröße prüfen
    file_size_mb = pdf_path.stat().st_size / (1024 * 1024)
    if file_size_mb > 100:  # Warnung bei großen Dateien
        logger.warning(f"⚠️  Große PDF Datei ({file_size_mb:.1f} MB) - Verarbeitung kann dauern")
    
    print(f"\n📄 Analysiere PDF: {pdf_path.name} ({file_size_mb:.1f} MB)")
    
    try:
        # PDF Processor initialisieren
        processor = PDFProcessor(use_smoldocling=use_smoldocling)
        
        # PDF verarbeiten
        result = processor.process_pdf(pdf_path, output_path)
        
        if result["success"]:
            # Erfolg - Ergebnisse anzeigen
            print(f"\n✅ Analyse erfolgreich abgeschlossen!")
            print(f"⏱️  Verarbeitungszeit: {result['processing_time']:.2f} Sekunden")
            
            # Statistiken
            stats = result.get('stats', {})
            if stats:
                print(f"📊 Statistiken:")
                print(f"   📄 Seiten: {stats.get('pages', 'unbekannt')}")
                print(f"   💾 Dateigröße: {stats.get('file_size', 0) / 1024:.1f} KB")
            
            # SmolDocling Ergebnisse
            smol_results = result.get('smoldocling_results')
            if smol_results:
                enhanced = smol_results.get('enhanced', False)
                backend = smol_results.get('backend', 'unknown')
                print(f"🤖 SmolDocling: {'✅ Aktiv' if enhanced else '❌ Deaktiviert'} ({backend})")
            
            # Ausgabe
            if output_path:
                print(f"💾 Markdown gespeichert: {result['output_path']}")
            else:
                print(f"\n📝 Markdown Ausgabe ({len(result['markdown_content'])} Zeichen):")
                print("="*60)
                print(result['markdown_content'])
                print("="*60)
            
            return True
            
        else:
            # Fehler
            print(f"❌ Analyse fehlgeschlagen: {result['error']}")
            print(f"⏱️  Dauer bis Fehler: {result['processing_time']:.2f} Sekunden")
            
            # Debugging-Tipps
            print("\n🔧 Debugging-Tipps:")
            print("   • Stelle sicher, dass die PDF nicht beschädigt ist")
            print("   • Prüfe ob genügend Arbeitsspeicher verfügbar ist")
            print("   • Versuche mit --no-smoldocling für reine docling Verarbeitung")
            
            return False
            
    except KeyboardInterrupt:
        print("\n⏹️  Verarbeitung vom Benutzer abgebrochen")
        return False
    except Exception as e:
        logger.exception(f"❌ Unerwarteter Fehler: {e}")
        return False

def main():
    """Hauptfunktion - Command Line Interface."""
    parser = argparse.ArgumentParser(
        description="SmolDocling PDF Analyzer - Intelligente PDF-Analyse mit AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Beispiele:
    python app.py document.pdf                    # Ausgabe in Konsole
    python app.py document.pdf analysis.md       # Als Markdown speichern
    python app.py --info                         # System-Informationen
    python app.py document.pdf --no-smoldocling  # Nur docling nutzen

Unterstützte Formate:
    • PDF (mit Text und Bildern)
    • Gescannte PDFs (mit OCR)
    • Mehrseitige Dokumente
        """
    )
    
    # Argumente definieren
    parser.add_argument(
        'pdf_path', 
        nargs='?',
        help='Pfad zur PDF Datei'
    )
    
    parser.add_argument(
        'output_path',
        nargs='?', 
        help='Ausgabepfad für Markdown (optional)'
    )
    
    parser.add_argument(
        '--info', 
        action='store_true',
        help='System- und Model-Informationen anzeigen'
    )
    
    parser.add_argument(
        '--no-smoldocling',
        action='store_true', 
        help='SmolDocling deaktivieren (nur docling nutzen)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Ausführliche Ausgaben (Debug-Modus)'
    )
    
    # Argumente parsen
    args = parser.parse_args()
    
    # Logging Level setzen
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Debug-Modus aktiviert")
    
    # Info-Modus
    if args.info:
        print_system_info()
        return
    
    # PDF Pfad erforderlich
    if not args.pdf_path:
        print_banner()
        print("❌ Fehler: PDF Pfad erforderlich\n")
        parser.print_help()
        sys.exit(1)
    
    # Banner anzeigen
    print_banner()
    
    # PDF analysieren
    use_smoldocling = not args.no_smoldocling
    success = analyze_pdf(
        args.pdf_path, 
        args.output_path, 
        use_smoldocling=use_smoldocling
    )
    
    # Exit Code setzen
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
