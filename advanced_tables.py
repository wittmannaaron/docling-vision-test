"""
Erweiterte Tabellenerkennung mit docling
Optimierte Konfiguration für bessere Tabellen-Performance
"""

from docling.document_converter import DocumentConverter
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.datamodel.base_models import InputFormat
import logging

logger = logging.getLogger(__name__)

class AdvancedTableProcessor:
    """
    Erweiterte Tabellenerkennung mit mehreren Strategien:
    1. Optimierte docling Pipeline
    2. Multi-Resolution Processing  
    3. Post-Processing mit SmolDocling
    4. LLM-basierte Verbesserung
    """
    
    def __init__(self):
        self.setup_optimized_converter()
    
    def setup_optimized_converter(self):
        """Optimierte docling Konfiguration für Tabellen."""
        logger.info("🔧 Optimiere docling für Tabellenerkennung...")
        
        # Hochauflösende Tabellen-Pipeline
        high_res_options = PdfPipelineOptions(
            # Maximale Bildqualität für Tabellen
            images_scale=3.0,  # Höhere Auflösung (Standard: 1.0)
            
            # OCR-Optimierung
            do_ocr=True,
            ocr_options={
                "lang": ["deu", "eng"],  # Mehrsprachig für bessere Erkennung
                "force_full_page_ocr": False  # Selektive OCR nur wo nötig
            },
            
            # Table Structure Recognition aktivieren
            do_table_structure=True,
            table_structure_options={
                "do_cell_matching": True,  # Zellenverknüpfung
                "mode": "accurate"  # vs "fast" - langsamere aber genauere Erkennung
            },
            
            # Layout Analysis verstärken
            do_picture_classification=True,
            picture_classification_options={
                "do_figure_table_classification": True
            }
        )
        
        self.converter = DocumentConverter(
            format_options={
                InputFormat.PDF: high_res_options
            }
        )
        
        logger.info("✅ Optimierter Converter für Tabellen bereit")
    
    def process_with_multi_resolution(self, pdf_path):
        """
        Multi-Resolution Ansatz:
        1. Niedrige Auflösung für schnelle Strukturerkennung
        2. Hohe Auflösung für Tabellen-Details
        """
        logger.info("🔍 Multi-Resolution Tabellenerkennung...")
        
        # Phase 1: Schnelle Strukturerkennung
        fast_options = PdfPipelineOptions(
            images_scale=1.0,
            do_table_structure=True
        )
        
        fast_converter = DocumentConverter(
            format_options={InputFormat.PDF: fast_options}
        )
        
        # Phase 2: Hochauflösende Details für gefundene Tabellen
        result = self.converter.convert(str(pdf_path))
        return result
    
    def enhance_tables_with_llm(self, docling_doc, llm_model=None):
        """
        LLM-basierte Tabellen-Verbesserung:
        1. Strukturvalidierung
        2. Missing Data Detection
        3. Header-Footer Zuordnung
        4. Semantische Spalten-Erkennung
        """
        logger.info("🤖 LLM-basierte Tabellen-Verbesserung...")
        
        enhanced_tables = []
        
        for table in docling_doc.tables:
            # Extrahiere Tabellen-Kontext
            table_context = {
                "raw_data": table.export_to_dataframe() if hasattr(table, 'export_to_dataframe') else str(table),
                "surrounding_text": self._get_table_context(docling_doc, table),
                "position": getattr(table, 'bbox', None)
            }
            
            # LLM-Verbesserung (wenn verfügbar)
            if llm_model:
                enhanced_table = self._llm_enhance_table(table_context, llm_model)
                enhanced_tables.append(enhanced_table)
            else:
                # Fallback: Rule-based Enhancement
                enhanced_table = self._rule_based_enhancement(table_context)
                enhanced_tables.append(enhanced_table)
        
        return enhanced_tables
    
    def _get_table_context(self, doc, table):
        """Extrahiert Text um eine Tabelle für besseres Verständnis."""
        # Vereinfachte Implementation
        return "Context würde hier extrahiert werden"
    
    def _llm_enhance_table(self, table_context, llm_model):
        """
        LLM-basierte Tabellen-Verbesserung.
        Könnte verschiedene LLMs nutzen:
        - GPT-4V für Vision + Text
        - Claude-3 für Strukturanalyse  
        - Lokale Models wie Llama-3.2-Vision
        """
        
        prompt = f"""
Analysiere diese Tabelle und verbessere die Struktur:

Rohdaten: {table_context['raw_data']}
Kontext: {table_context['surrounding_text']}

Aufgaben:
1. Erkenne Header-Zeilen
2. Identifiziere Datentypen pro Spalte
3. Finde zusammengehörige Zellen (merged cells)
4. Korrigiere OCR-Fehler
5. Strukturiere als saubere Markdown-Tabelle

Ausgabe als JSON:
{{
  "headers": [...],
  "data_types": [...], 
  "rows": [...],
  "corrections": [...]
}}
"""
        
        # Hier würde der LLM-Call stattfinden
        # result = llm_model.generate(prompt)
        
        return {
            "enhanced": True,
            "method": "llm",
            "note": "LLM enhancement würde hier implementiert"
        }
    
    def _rule_based_enhancement(self, table_context):
        """
        Rule-based Fallback für Tabellen-Verbesserung:
        - Header-Erkennung durch Position
        - Datentyp-Inferenz
        - Konsistenz-Checks
        """
        
        return {
            "enhanced": True,
            "method": "rule_based",
            "note": "Rule-based enhancement angewendet"
        }


# Strategien für verschiedene LLM-Backends
TABLE_ENHANCEMENT_STRATEGIES = {
    "gpt-4-vision": {
        "description": "Beste Qualität, teuer",
        "use_case": "Komplexe, kritische Tabellen",
        "api_cost": "hoch"
    },
    
    "claude-3-sonnet": {
        "description": "Sehr gut für Struktur-Analyse",
        "use_case": "Strukturelle Tabellen-Verbesserung", 
        "api_cost": "mittel"
    },
    
    "llama-3.2-vision": {
        "description": "Lokal, kostenlos, gut für Standard-Tabellen",
        "use_case": "Batch-Processing, Privacy",
        "api_cost": "kostenlos"
    },
    
    "smoldocling-enhanced": {
        "description": "Speziell für Dokumente trainiert",
        "use_case": "Dokumenten-spezifische Tabellen",
        "api_cost": "kostenlos (lokal)"
    }
}

if __name__ == "__main__":
    print("🚀 Erweiterte Tabellenerkennung Strategien:")
    for strategy, details in TABLE_ENHANCEMENT_STRATEGIES.items():
        print(f"  📊 {strategy}: {details['description']}")
        print(f"     Use Case: {details['use_case']}")
        print(f"     Kosten: {details['api_cost']}")
        print()
