#!/bin/bash
# Setup Script für SmolDocling PDF Analyzer
# Installiert alle Dependencies und bereitet das System vor

set -e  # Exit bei Fehlern

echo "🚀 SmolDocling PDF Analyzer Setup"
echo "=================================="

# Python Version prüfen
echo "🐍 Prüfe Python Version..."
python3 --version || {
    echo "❌ Python 3 nicht gefunden. Bitte installiere Python 3.8+"
    exit 1
}

# Virtual Environment erstellen (empfohlen)
echo "📦 Erstelle Virtual Environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual Environment erstellt"
else
    echo "ℹ️  Virtual Environment bereits vorhanden"
fi

# Virtual Environment aktivieren
echo "🔄 Aktiviere Virtual Environment..."
source venv/bin/activate

# Pip upgraden
echo "⬆️  Upgrade pip..."
pip install --upgrade pip

# System erkennen
SYSTEM=$(uname -s)
ARCH=$(uname -m)
echo "🖥️  System: $SYSTEM $ARCH"

# Apple Silicon spezifische Optimierungen
if [[ "$SYSTEM" == "Darwin" && "$ARCH" == "arm64" ]]; then
    echo "🍎 Apple Silicon erkannt - installiere optimierte Packages..."
    
    # MLX für Apple Silicon (wenn verfügbar)
    echo "🚀 Installiere MLX (Apple's ML Framework)..."
    pip install mlx mlx-lm || echo "⚠️  MLX Installation fehlgeschlagen - nutze Fallback"
fi

# Core Dependencies installieren
echo "📚 Installiere Dependencies..."
pip install -r requirements.txt

# Zusätzliche System-spezifische Packages
if [[ "$SYSTEM" == "Darwin" ]]; then
    echo "🍎 macOS spezifische Optimierungen..."
    # Für bessere Performance auf macOS
    export PYTORCH_ENABLE_MPS_FALLBACK=1
fi

# Test Installation
echo "🧪 Teste Installation..."
python -c "
import sys
print(f'Python: {sys.version}')

def get_version(module_name, module):
    \"\"\"Helper function to safely get module version\"\"\"
    try:
        return module.__version__
    except AttributeError:
        try:
            from importlib.metadata import version
            return version(module_name)
        except:
            return 'installiert (Version unbekannt)'

# Test docling
try:
    import docling
    version = get_version('docling', docling)
    print(f'✅ docling: {version}')
except ImportError as e:
    print(f'❌ docling: {e}')
    sys.exit(1)

# Test transformers
try:
    import transformers
    version = get_version('transformers', transformers)
    print(f'✅ transformers: {version}')
except ImportError as e:
    print(f'❌ transformers: {e}')
    sys.exit(1)

# Test torch
try:
    import torch
    version = get_version('torch', torch)
    print(f'✅ torch: {version}')
    if hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
        print('🚀 Metal Performance Shaders: Verfügbar')
except ImportError as e:
    print(f'❌ torch: {e}')
    sys.exit(1)

# Test MLX (optional)
try:
    import mlx
    version = get_version('mlx', mlx)
    print(f'🍎 MLX: {version} (Apple Silicon optimiert)')
except ImportError:
    print('🍎 MLX: Nicht verfügbar (nur Apple Silicon)')

print('\\n✅ Alle Core Dependencies erfolgreich installiert!')
"

echo ""
echo "🎉 Setup abgeschlossen!"
echo ""
echo "📋 Nächste Schritte:"
echo "   1. Virtual Environment aktivieren: source venv/bin/activate"
echo "   2. System testen: python app.py --info"
echo "   3. PDF analysieren: python app.py your_document.pdf"
echo ""
echo "💡 Beispiel-Kommandos:"
echo "   python app.py --info                    # System-Info"
echo "   python app.py document.pdf             # PDF analysieren"
echo "   python app.py document.pdf output.md   # Als Markdown speichern"
echo ""
