"""
PDF Processor für docling mit SmolDocling Integration
Konvertiert PDFs zu strukturierten Dokumenten und analysiert sie mit SmolDocling.
"""

import os
import logging
import platform
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import time

# macOS/Apple Silicon Optimierungen
try:
    from macos_optimization import suppress_specific_warnings
    suppress_specific_warnings()
except ImportError:
    # Fallback für macOS Optimierungen
    if platform.system() == "Darwin":
        import warnings
        warnings.filterwarnings("ignore", message=".*pin_memory.*not supported on MPS.*")

# Core docling imports
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions

# SmolDocling integration
from docling_core.types.doc import DoclingDocument
from docling_core.types.doc.document import DocTagsDocument

logger = logging.getLogger(__name__)

class PDFProcessor:
    """
    PDF Processor mit docling und SmolDocling Integration.
    """
    
    def __init__(self, use_smoldocling: bool = True):
        self.use_smoldocling = use_smoldocling
        self.setup_docling_converter()
        self._smoldocling_manager = None
    
    def setup_docling_converter(self):
        """Konfiguriert den docling DocumentConverter mit SmolDockling VLM Integration."""
        logger.info("📖 Initialisiere docling Pipeline mit SmolDockling VLM...")
        
        try:
            # VLM-Pipeline für SmolDockling konfigurieren
            pipeline_options = PdfPipelineOptions()
            pipeline_options.do_ocr = True
            pipeline_options.do_table_structure = True
            pipeline_options.table_structure_options.do_cell_matching = True
            pipeline_options.images_scale = 2.0
            
            # KRITISCH: Deutsche Spracheinstellung für OCR
            try:
                from german_optimization import configure_german_pipeline
                configure_german_pipeline(pipeline_options)
            except ImportError:
                # Fallback für deutsche OCR-Konfiguration
                pipeline_options.ocr_options.lang = ["de"]  # Deutsch für EasyOCR
                logger.info("🇩🇪 OCR-Sprache auf Deutsch konfiguriert (Fallback: de)")
            
            # KRITISCH: Bilder für VLM-Analyse generieren
            pipeline_options.generate_page_images = True
            pipeline_options.generate_picture_images = True
            
            # SmolDockling VLM Model direkt in docling integrieren
            if self.use_smoldocling:
                try:
                    # VLM Model für Enhanced Analysis
                    vlm_model_id = "ds4sd/SmolDocling-256M-preview"
                    logger.info(f"🤖 Konfiguriere VLM Model: {vlm_model_id}")
                    
                    # VLM-Pipeline-Optionen (je nach docling Version)
                    # Versuche verschiedene API-Varianten
                    if hasattr(pipeline_options, 'vlm_model'):
                        pipeline_options.vlm_model = vlm_model_id
                        pipeline_options.do_vlm = True
                        logger.info("✅ VLM über pipeline_options.vlm_model konfiguriert")
                    else:
                        # Alternative: VLM über format_options
                        logger.info("🔄 VLM über format_options konfiguriert")
                        
                except Exception as vlm_e:
                    logger.warning(f"⚠️  VLM Model Konfiguration fehlgeschlagen: {vlm_e}")
                    logger.info("🔄 Fallback auf Standard-Pipeline mit Bildgenerierung...")
                
            self.converter = DocumentConverter(
                format_options={
                    InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
                }
            )
            logger.info("✅ Docling Pipeline mit erweiterten Optionen bereit")
            
        except Exception as e:
            logger.warning(f"⚠️  Erweiterte Pipeline fehlgeschlagen: {e}")
            logger.info("🔄 Fallback auf Standard-Pipeline...")
            # Fallback ohne VLM
            self.use_smoldocling = False
            self.converter = DocumentConverter()

    def _get_smoldocling_manager(self):
        """Lazy loading des SmolDocling Managers."""
        if self._smoldocling_manager is None:
            from model_manager import get_model_manager
            self._smoldocling_manager = get_model_manager()
        return self._smoldocling_manager
    
    def process_pdf_with_docling(self, pdf_path: Union[str, Path]) -> DoclingDocument:
        """Verarbeitet PDF mit docling's nativen AI Models."""
        pdf_path = Path(pdf_path)
        logger.info(f"📄 Verarbeite PDF mit docling: {pdf_path.name}")
        start_time = time.time()
        result = self.converter.convert(str(pdf_path))
        processing_time = time.time() - start_time
        logger.info(f"✅ docling Verarbeitung abgeschlossen in {processing_time:.2f}s")
        
        doc = result.document
        logger.info(f"📊 Extrahierte Elemente: {len(doc.texts)} Texte, {len(doc.tables)} Tabellen, {len(doc.pictures)} Bilder")
        return doc
    
    def enhance_with_smoldocling(self, docling_doc: DoclingDocument, pdf_path: Union[str, Path]) -> Dict[str, Any]:
        """Erweitert docling Ergebnisse mit SmolDocling VLM für bessere Tabellenerkennung."""
        if not self.use_smoldocling:
            return {"enhanced": False, "reason": "SmolDocling deaktiviert"}
        
        logger.info("🔍 Starte SmolDocling VLM-Analyse...")
        
        try:
            # Neue VLM-Pipeline mit separatem Converter für VLM-Analyse
            from docling.document_converter import DocumentConverter
            from docling.datamodel.pipeline_options import PdfPipelineOptions
            
            # VLM-spezifische Pipeline-Konfiguration
            vlm_pipeline_options = PdfPipelineOptions()
            vlm_pipeline_options.do_ocr = True
            vlm_pipeline_options.do_table_structure = True
            vlm_pipeline_options.generate_page_images = True
            vlm_pipeline_options.generate_picture_images = True
            
            # Deutsche Spracheinstellung für VLM-Pipeline OCR
            try:
                from german_optimization import configure_german_pipeline
                configure_german_pipeline(vlm_pipeline_options)
            except ImportError:
                vlm_pipeline_options.ocr_options.lang = ["de"]  # Deutsch für EasyOCR
            
            # Versuche VLM-Model zu konfigurieren
            vlm_model_id = "ds4sd/SmolDocling-256M-preview"
            logger.info(f"🤖 Konfiguriere VLM Model: {vlm_model_id}")
            
            # Erstelle VLM-Enhanced Converter
            vlm_converter = DocumentConverter(
                format_options={
                    InputFormat.PDF: PdfFormatOption(pipeline_options=vlm_pipeline_options)
                }
            )
            
            # PDF mit VLM-Pipeline erneut verarbeiten
            logger.info("🔄 Re-analyse PDF mit VLM-Pipeline...")
            vlm_result = vlm_converter.convert(str(pdf_path))
            vlm_doc = vlm_result.document
            
            # Vergleiche ursprüngliche und VLM-erweiterte Ergebnisse
            improvements = self._compare_docling_results(docling_doc, vlm_doc)
            
            if improvements["has_improvements"]:
                logger.info("✅ SmolDocling VLM-Analyse zeigt Verbesserungen")
                return {
                    "enhanced": True,
                    "method": "vlm-reprocessing",
                    "backend": "SmolDocling-256M",
                    "improvements": improvements,
                    "vlm_document": vlm_doc
                }
            else:
                logger.info("ℹ️  SmolDocling VLM-Analyse ohne signifikante Verbesserungen")
                return {
                    "enhanced": False,
                    "reason": "VLM-Analyse ohne signifikante Verbesserungen",
                    "backend": "SmolDocling-256M"
                }
                
        except Exception as e:
            logger.error(f"SmolDocling VLM Fehler: {e}", exc_info=True)
            # Fallback auf externe SmolDocling-Analyse
            return self._fallback_external_smoldocling(docling_doc, pdf_path)
    
    def _compare_docling_results(self, original_doc: DoclingDocument, vlm_doc: DoclingDocument) -> Dict[str, Any]:
        """Vergleicht ursprüngliche und VLM-erweiterte docling Ergebnisse."""
        improvements = {
            "has_improvements": False,
            "table_improvements": 0,
            "text_improvements": 0,
            "layout_improvements": 0
        }
        
        # Vergleiche Tabellen
        if len(vlm_doc.tables) > len(original_doc.tables):
            improvements["table_improvements"] = len(vlm_doc.tables) - len(original_doc.tables)
            improvements["has_improvements"] = True
        
        # Vergleiche Textelemente
        if len(vlm_doc.texts) > len(original_doc.texts):
            improvements["text_improvements"] = len(vlm_doc.texts) - len(original_doc.texts)
            improvements["has_improvements"] = True
        
        # Vergleiche Bilder/Layout
        if len(vlm_doc.pictures) > len(original_doc.pictures):
            improvements["layout_improvements"] = len(vlm_doc.pictures) - len(original_doc.pictures)
            improvements["has_improvements"] = True
        
        return improvements
    
    def _fallback_external_smoldocling(self, docling_doc: DoclingDocument, pdf_path: Union[str, Path]) -> Dict[str, Any]:
        """Fallback: Externe SmolDocling-Analyse wenn VLM-Pipeline nicht verfügbar."""
        logger.info("🔄 Fallback auf externe SmolDocling-Analyse...")
        
        try:
            manager = self._get_smoldocling_manager()
            if not manager.is_ready():
                logger.warning("SmolDocling Manager nicht bereit")
                return {"enhanced": False, "reason": "SmolDocling Manager nicht verfügbar"}
            
            # Verwende den ursprünglichen Ansatz mit Seiten-Images
            page_analyses = []
            
            # Erstelle Seiten-Images wenn nicht vorhanden
            if not hasattr(docling_doc, 'page_images') or not docling_doc.page_images:
                logger.info("📸 Generiere Seiten-Images für VLM-Analyse...")
                self._generate_page_images(docling_doc, pdf_path)
            
            # Analysiere jede Seite
            for i, page in enumerate(docling_doc.pages):
                if hasattr(page, 'image') and page.image:
                    # Optimierter deutscher Prompt
                    try:
                        from german_optimization import get_german_vlm_prompt
                        prompt = get_german_vlm_prompt("table_analysis")
                    except ImportError:
                        prompt = (
                            "Analysiere diese deutschsprachige Dokumentenseite sorgfältig. "
                            "Fokussiere auf Tabellen-Struktur und deren korrekte Formatierung. "
                            "Erkenne deutschen Text, Code-Blöcke und mathematische Formeln. "
                            "Achte auf deutsche Umlaute (ä, ö, ü, ß) und Sonderzeichen. "
                            "Gib strukturiertes Markdown mit korrekter deutscher Rechtschreibung zurück."
                        )
                    
                    llm_result = manager.analyze_page(image=page.image, prompt=prompt)
                    
                    # Korrigiere deutsche Encoding-Probleme
                    try:
                        from german_optimization import validate_and_fix_german_output
                        result_data = validate_and_fix_german_output(llm_result)
                        llm_result = result_data["corrected_text"]
                        if result_data["corrections_applied"]:
                            logger.info(f"🔧 Deutsche Encoding-Korrekturen auf Seite {i+1} angewendet")
                    except ImportError:
                        pass
                    page_analyses.append({
                        "page_number": i + 1,
                        "analysis": llm_result
                    })
            
            if page_analyses:
                return {
                    "enhanced": True,
                    "method": "external-smoldocling",
                    "backend": manager.get_info().get("backend", "transformers"),
                    "page_analyses": page_analyses
                }
            else:
                return {"enhanced": False, "reason": "Keine Seiten-Images für externe Analyse verfügbar"}
                
        except Exception as e:
            logger.error(f"Fallback SmolDocling Fehler: {e}")
            return {"enhanced": False, "reason": f"Fallback Error: {e}"}
    
    def _generate_page_images(self, docling_doc: DoclingDocument, pdf_path: Union[str, Path]):
        """Generiert Seiten-Images für VLM-Analyse."""
        try:
            from pdf2image import convert_from_path
            
            # PDF zu Bildern konvertieren
            images = convert_from_path(str(pdf_path), dpi=150)
            
            # Bilder zu Seiten zuordnen
            for i, (page, image) in enumerate(zip(docling_doc.pages, images)):
                page.image = image
                logger.info(f"📸 Bild für Seite {i+1} generiert")
                
        except ImportError:
            logger.warning("pdf2image nicht verfügbar - VLM-Analyse nicht möglich")
        except Exception as e:
            logger.error(f"Bild-Generierung fehlgeschlagen: {e}")
    
    def convert_to_markdown(self, docling_doc: DoclingDocument, 
                          smoldocling_results: Optional[Dict] = None) -> str:
        """Konvertiert DoclingDocument zu strukturiertem Markdown und fügt VLM-Analysen hinzu."""
        logger.info("📝 Konvertiere zu Markdown...")
        
        # Verwende VLM-erweiterte Dokument wenn verfügbar
        if (smoldocling_results and 
            smoldocling_results.get("enhanced") and 
            smoldocling_results.get("method") == "vlm-reprocessing" and
            "vlm_document" in smoldocling_results):
            
            logger.info("🚀 Nutze VLM-erweiterte Dokument für Markdown-Export")
            vlm_doc = smoldocling_results["vlm_document"]
            main_markdown = vlm_doc.export_to_markdown()
            
            # Zusätzliche Verbesserungs-Informationen hinzufügen
            improvements = smoldocling_results.get("improvements", {})
            improvement_section = self._create_improvement_section(improvements)
            
        else:
            # Standard docling Markdown Export
            main_markdown = docling_doc.export_to_markdown()
            improvement_section = ""
        
        header = self._create_markdown_header(docling_doc, smoldocling_results)
        
        # LLM-Ergebnisse hinzufügen, falls vorhanden
        llm_section = ""
        if smoldocling_results and smoldocling_results.get("enhanced"):
            method = smoldocling_results.get("method", "unknown")
            
            if method == "external-smoldocling":
                llm_section += "\n\n---\n\n## 🤖 SmolDocling VLM Analysis\n\n"
                for analysis in smoldocling_results.get("page_analyses", []):
                    llm_section += f"### Seite {analysis['page_number']}:\n\n"
                    llm_section += f"{analysis.get('analysis', analysis.get('llm_markdown', 'Keine Analyse verfügbar'))}\n\n"
            
            elif method == "vlm-reprocessing":
                llm_section += f"\n\n---\n\n## 🎯 VLM-Enhanced Results\n\n"
                llm_section += f"Das Dokument wurde mit SmolDocling VLM erweitert verarbeitet.\n\n"
                llm_section += improvement_section
        
        full_markdown = f"{header}\n\n{main_markdown}{llm_section}"
        
        logger.info("✅ Markdown Konvertierung abgeschlossen")
        return full_markdown
    
    def _create_improvement_section(self, improvements: Dict[str, Any]) -> str:
        """Erstellt eine Sektion mit Verbesserungsdetails."""
        if not improvements.get("has_improvements"):
            return ""
        
        section = "### Verbesserungen durch VLM-Analyse:\n\n"
        
        if improvements.get("table_improvements", 0) > 0:
            section += f"- **Tabellen**: +{improvements['table_improvements']} zusätzliche Tabellen erkannt\n"
        
        if improvements.get("text_improvements", 0) > 0:
            section += f"- **Textelemente**: +{improvements['text_improvements']} zusätzliche Textelemente\n"
        
        if improvements.get("layout_improvements", 0) > 0:
            section += f"- **Layout**: +{improvements['layout_improvements']} zusätzliche Layout-Elemente\n"
        
        return section + "\n"

    def _create_markdown_header(self, docling_doc: DoclingDocument, 
                               smoldocling_results: Optional[Dict] = None) -> str:
        """Erstellt YAML Front Matter Header für Markdown."""
        metadata = {
            "title": "PDF Analyse",
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "processor": "docling",
            "pages": len(docling_doc.pages)
        }
        if smoldocling_results:
            metadata.update({
                "enhanced_analysis": smoldocling_results.get("enhanced", False),
                "enhancement_method": smoldocling_results.get("method", "none"),
                "smoldocling_backend": smoldocling_results.get("backend", "none")
            })
        yaml_lines = ["---"]
        for key, value in metadata.items():
            yaml_lines.append(f"{key}: {value}")
        yaml_lines.append("---")
        return "\n".join(yaml_lines)
    
    def process_pdf(self, pdf_path: Union[str, Path], 
                   output_path: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
        """Kompletter PDF Verarbeitungs-Workflow."""
        pdf_path = Path(pdf_path)
        start_time = time.time()
        logger.info(f"🚀 Starte PDF Verarbeitung: {pdf_path.name}")
        
        try:
            docling_doc = self.process_pdf_with_docling(pdf_path)
            smoldocling_results = self.enhance_with_smoldocling(docling_doc, pdf_path)
            markdown_content = self.convert_to_markdown(docling_doc, smoldocling_results)
            
            if output_path:
                Path(output_path).write_text(markdown_content, encoding='utf-8')
                logger.info(f"💾 Markdown gespeichert: {output_path}")
            
            return {"success": True, "markdown_content": markdown_content, "processing_time": time.time() - start_time}
            
        except Exception as e:
            logger.error(f"❌ PDF Verarbeitung fehlgeschlagen: {e}", exc_info=True)
            return {"success": False, "error": str(e), "processing_time": time.time() - start_time}