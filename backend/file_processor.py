"""
File processing module for Educational Content Translator.
This module handles extracting text from various file types and supports putting
translated content back into the original format.
"""

import os
import tempfile
import uuid
from typing import Dict, Tuple, Any, List, Optional
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Supported file types
SUPPORTED_EXTENSIONS = {
    ".txt": "text/plain",
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".doc": "application/msword",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".ppt": "application/vnd.ms-powerpoint",
}


class FileProcessor:
    """Handles processing of various file types for translation"""

    def __init__(self, upload_folder: str = None):
        """Initialize with an optional upload folder"""
        if upload_folder is None:
            self.upload_folder = os.path.join(
                tempfile.gettempdir(), "edu_translator_uploads"
            )
        else:
            self.upload_folder = upload_folder

        # Create upload folder if it doesn't exist
        if not os.path.exists(self.upload_folder):
            os.makedirs(self.upload_folder)

        # Create output folder for translated files
        self.output_folder = os.path.join(
            tempfile.gettempdir(), "edu_translator_outputs"
        )
        if not os.path.exists(self.output_folder):
            os.makedirs(self.output_folder)

    def save_uploaded_file(self, file) -> Tuple[str, str, str]:
        """
        Save an uploaded file and return the path, original filename, and extension
        """
        original_filename = file.filename
        file_ext = os.path.splitext(original_filename)[1].lower()

        if file_ext not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {file_ext}")

        # Generate a unique filename to prevent conflicts
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(self.upload_folder, unique_filename)

        file.save(file_path)
        logger.info(f"File saved at {file_path}")

        return file_path, original_filename, file_ext

    def extract_text(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text from a file based on its extension
        Returns a dictionary containing the text content and structure information
        """
        file_ext = os.path.splitext(file_path)[1].lower()

        if file_ext == ".txt":
            return self._extract_from_txt(file_path)
        elif file_ext == ".pdf":
            return self._extract_from_pdf(file_path)
        elif file_ext == ".docx":
            return self._extract_from_docx(file_path)
        elif file_ext == ".doc":
            return self._extract_from_doc(file_path)
        elif file_ext in [".pptx", ".ppt"]:
            return self._extract_from_ppt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")

    def _extract_from_txt(self, file_path: str) -> Dict[str, Any]:
        """Extract text from a plain text file"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()

            # Simple structure for plain text
            return {
                "content": text,
                "type": "plain_text",
                "structure": {"paragraphs": text.split("\n\n")},
                "metadata": {"original_file": os.path.basename(file_path)},
            }
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {str(e)}")
            raise

    def _extract_from_pdf(self, file_path: str) -> Dict[str, Any]:
        """Extract text from a PDF file"""
        try:
            from pypdf import PdfReader

            reader = PdfReader(file_path)
            pages = []

            # Extract text from each page
            for page_num, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    pages.append({"page_number": page_num + 1, "content": text})

            return {
                "content": "\n\n".join([page["content"] for page in pages]),
                "type": "pdf",
                "structure": {"pages": pages},
                "metadata": {
                    "original_file": os.path.basename(file_path),
                    "page_count": len(reader.pages),
                },
            }
        except Exception as e:
            logger.error(f"Error extracting text from PDF {file_path}: {str(e)}")
            raise

    def _extract_from_docx(self, file_path: str) -> Dict[str, Any]:
        """Extract text from a DOCX file"""
        try:
            import docx

            doc = docx.Document(file_path)
            paragraphs = []

            for i, para in enumerate(doc.paragraphs):
                if para.text.strip():
                    paragraphs.append(
                        {
                            "index": i,
                            "content": para.text,
                            "style": para.style.name
                            if hasattr(para, "style")
                            else "Normal",
                        }
                    )

            # Get tables if present
            tables = []
            for i, table in enumerate(doc.tables):
                table_data = []
                for row in table.rows:
                    row_data = []
                    for cell in row.cells:
                        row_data.append(cell.text)
                    table_data.append(row_data)
                tables.append({"index": i, "data": table_data})

            return {
                "content": "\n\n".join([para["content"] for para in paragraphs]),
                "type": "docx",
                "structure": {"paragraphs": paragraphs, "tables": tables},
                "metadata": {"original_file": os.path.basename(file_path)},
            }
        except Exception as e:
            logger.error(f"Error extracting text from DOCX {file_path}: {str(e)}")
            raise

    def _extract_from_doc(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text from a DOC file
        Note: This method uses a basic approach since direct DOC parsing is more complex
        """
        try:
            # For DOC files, we'll use a simpler approach
            import docx
            from subprocess import run, PIPE

            # Try to convert DOC to DOCX using external tools if available
            # This is a placeholder - in production you might want to use a more reliable method
            try:
                # Convert using LibreOffice (if available)
                temp_docx = os.path.join(self.upload_folder, f"{uuid.uuid4()}.docx")
                run(
                    [
                        "soffice",
                        "--headless",
                        "--convert-to",
                        "docx",
                        "--outdir",
                        self.upload_folder,
                        file_path,
                    ],
                    stdout=PIPE,
                    stderr=PIPE,
                )

                # If conversion worked, use the DOCX extractor
                if os.path.exists(temp_docx):
                    result = self._extract_from_docx(temp_docx)
                    # Clean up temp file
                    os.remove(temp_docx)
                    return result
            except Exception:
                # Conversion failed, fall back to basic extraction
                pass

            # Basic fallback - extract text using an external tool
            try:
                result = run(["catdoc", file_path], stdout=PIPE, stderr=PIPE, text=True)
                text = result.stdout

                return {
                    "content": text,
                    "type": "doc",
                    "structure": {"paragraphs": text.split("\n\n")},
                    "metadata": {"original_file": os.path.basename(file_path)},
                }
            except Exception:
                # If catdoc is not installed, return a basic message
                return {
                    "content": "DOC file content could not be extracted. Only the filename will be translated.",
                    "type": "doc",
                    "structure": {
                        "paragraphs": ["File content extraction not available"]
                    },
                    "metadata": {"original_file": os.path.basename(file_path)},
                }
        except Exception as e:
            logger.error(f"Error extracting text from DOC {file_path}: {str(e)}")
            raise

    def _extract_from_ppt(self, file_path: str) -> Dict[str, Any]:
        """Extract text from PowerPoint files (PPT/PPTX)"""
        try:
            from pptx import Presentation

            # Check if file is PPTX
            if file_path.lower().endswith(".pptx"):
                prs = Presentation(file_path)
                slides = []

                for slide_num, slide in enumerate(prs.slides):
                    slide_content = []
                    for shape in slide.shapes:
                        if hasattr(shape, "text") and shape.text.strip():
                            slide_content.append(shape.text)

                    slides.append(
                        {
                            "slide_number": slide_num + 1,
                            "content": "\n".join(slide_content),
                        }
                    )

                return {
                    "content": "\n\n".join([slide["content"] for slide in slides]),
                    "type": "pptx",
                    "structure": {"slides": slides},
                    "metadata": {
                        "original_file": os.path.basename(file_path),
                        "slide_count": len(prs.slides),
                    },
                }
            else:
                # For PPT files, we use a simpler approach
                # This is a placeholder - in production you might want to use a more reliable method
                return {
                    "content": "PPT file content could not be extracted. Only the filename will be translated.",
                    "type": "ppt",
                    "structure": {"slides": ["File content extraction not available"]},
                    "metadata": {"original_file": os.path.basename(file_path)},
                }
        except Exception as e:
            logger.error(
                f"Error extracting text from presentation {file_path}: {str(e)}"
            )
            raise

    def create_translated_file(
        self,
        extracted_data: Dict[str, Any],
        translated_content: Dict[str, Any],
        target_language: str,
    ) -> Tuple[str, str]:
        """
        Create a new file with the translated content, matching the original structure
        Returns the path to the new file and its mime type
        """
        file_type = extracted_data["type"]
        original_file = extracted_data["metadata"]["original_file"]
        file_ext = os.path.splitext(original_file)[1]

        # Generate output filename
        output_filename = (
            f"{os.path.splitext(original_file)[0]}_{target_language}{file_ext}"
        )
        output_path = os.path.join(self.output_folder, output_filename)

        if file_type == "plain_text":
            return self._create_translated_txt(
                output_path, translated_content["content"]
            )
        elif file_type == "pdf":
            # For PDF, we'll create a new text file with the translated content
            # Creating actual PDF would require additional libraries like ReportLab
            return self._create_translated_txt(
                os.path.join(
                    self.output_folder,
                    f"{os.path.splitext(original_file)[0]}_{target_language}.txt",
                ),
                translated_content["content"],
            )
        elif file_type == "docx":
            return self._create_translated_docx(
                output_path, extracted_data, translated_content
            )
        elif file_type in ["doc", "ppt", "pptx"]:
            # For now, these formats will output text files
            # In a production app, you'd implement proper document recreation
            return self._create_translated_txt(
                os.path.join(
                    self.output_folder,
                    f"{os.path.splitext(original_file)[0]}_{target_language}.txt",
                ),
                translated_content["content"],
            )
        else:
            raise ValueError(f"Unsupported file type for translation: {file_type}")

    def _create_translated_txt(self, output_path: str, content: str) -> Tuple[str, str]:
        """Create a plain text file with translated content"""
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            return output_path, "text/plain"
        except Exception as e:
            logger.error(f"Error creating translated text file {output_path}: {str(e)}")
            raise

    def _create_translated_docx(
        self,
        output_path: str,
        extracted_data: Dict[str, Any],
        translated_content: Dict[str, Any],
    ) -> Tuple[str, str]:
        """Create a DOCX file with translated content"""
        try:
            import docx

            # Create a new document
            doc = docx.Document()

            # If we have paragraph-by-paragraph translations
            if (
                "structure" in translated_content
                and "paragraphs" in translated_content["structure"]
            ):
                for para_data in translated_content["structure"]["paragraphs"]:
                    p = doc.add_paragraph(para_data["content"])
                    # Try to apply the original style
                    if "style" in para_data:
                        try:
                            p.style = para_data["style"]
                        except:
                            pass
            else:
                # Fall back to adding the entire content
                paragraphs = translated_content["content"].split("\n\n")
                for para in paragraphs:
                    doc.add_paragraph(para)

            # For tables, we would add them here
            # (more complex implementation omitted for brevity)

            doc.save(output_path)
            return output_path, SUPPORTED_EXTENSIONS[".docx"]
        except Exception as e:
            logger.error(f"Error creating translated DOCX {output_path}: {str(e)}")
            # Fall back to text file
            return self._create_translated_txt(
                output_path.replace(".docx", ".txt"), translated_content["content"]
            )

    def create_translated_document(
        self, translated_content: Dict[str, Any], target_language: str, original_filename: str
    ) -> Tuple[str, str]:
        """
        Create a translated document in the original format
        
        Args:
            translated_content: Dictionary containing translated content and structure
            target_language: Target language code
            original_filename: Original filename to base the output name on
            
        Returns:
            Tuple of (output_file_path, mime_type)
        """
        # Determine the file type from original filename
        file_ext = os.path.splitext(original_filename)[1].lower()
        
        # Generate output filename
        base_name = os.path.splitext(original_filename)[0]
        output_filename = f"translated_{target_language}_{base_name}{file_ext}"
        output_path = os.path.join(self.output_folder, output_filename)
        
        # Create translated document based on file type
        if file_ext == ".txt":
            return self._create_translated_txt(output_path, translated_content["content"])
        elif file_ext == ".pdf":
            return self._create_translated_pdf(output_path, translated_content)
        elif file_ext == ".docx":
            return self._create_translated_docx(output_path, translated_content, translated_content)
        elif file_ext == ".doc":
            # Convert DOC to DOCX for translated output
            docx_path = output_path.replace(".doc", ".docx")
            return self._create_translated_docx(docx_path, translated_content, translated_content)
        elif file_ext in [".pptx", ".ppt"]:
            return self._create_translated_ppt(output_path, translated_content)
        else:
            # Fallback to text file
            txt_path = output_path.replace(file_ext, ".txt")
            return self._create_translated_txt(txt_path, translated_content["content"])

    def _create_translated_txt(self, output_path: str, content: str) -> Tuple[str, str]:
        """Create a translated text file"""
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            logger.info(f"Created translated text file: {output_path}")
            return output_path, SUPPORTED_EXTENSIONS[".txt"]
        except Exception as e:
            logger.error(f"Error creating translated text file {output_path}: {str(e)}")
            raise

    def _create_translated_pdf(self, output_path: str, translated_content: Dict[str, Any]) -> Tuple[str, str]:
        """Create a translated PDF file"""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            
            # Create a new PDF document
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Add title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                alignment=1  # Center alignment
            )
            story.append(Paragraph("Translated Document", title_style))
            story.append(Spacer(1, 0.5*inch))
            
            # Add content
            if "structure" in translated_content and "pages" in translated_content["structure"]:
                # If we have page-by-page structure
                for page in translated_content["structure"]["pages"]:
                    page_title = f"Page {page.get('page_number', 'Unknown')}"
                    story.append(Paragraph(page_title, styles['Heading2']))
                    story.append(Paragraph(page["content"], styles['Normal']))
                    story.append(Spacer(1, 0.3*inch))
            else:
                # Add entire content as paragraphs
                paragraphs = translated_content["content"].split('\n\n')
                for para in paragraphs:
                    if para.strip():
                        story.append(Paragraph(para, styles['Normal']))
                        story.append(Spacer(1, 0.2*inch))
            
            # Build the PDF
            doc.build(story)
            logger.info(f"Created translated PDF file: {output_path}")
            return output_path, SUPPORTED_EXTENSIONS[".pdf"]
            
        except ImportError:
            logger.warning("ReportLab not available, falling back to text file")
            # Fall back to text file
            txt_path = output_path.replace(".pdf", ".txt")
            return self._create_translated_txt(txt_path, translated_content["content"])
        except Exception as e:
            logger.error(f"Error creating translated PDF {output_path}: {str(e)}")
            # Fall back to text file
            txt_path = output_path.replace(".pdf", ".txt")
            return self._create_translated_txt(txt_path, translated_content["content"])

    def _create_translated_ppt(self, output_path: str, translated_content: Dict[str, Any]) -> Tuple[str, str]:
        """Create a translated PowerPoint file"""
        try:
            from pptx import Presentation
            from pptx.util import Inches
            
            # Create a new presentation
            prs = Presentation()
            
            # Add slides based on content structure
            if "structure" in translated_content and "slides" in translated_content["structure"]:
                # If we have slide-by-slide structure
                for slide_data in translated_content["structure"]["slides"]:
                    slide_layout = prs.slide_layouts[1]  # Title and Content layout
                    slide = prs.slides.add_slide(slide_layout)
                    
                    # Add title
                    title = slide.shapes.title
                    title.text = slide_data.get("title", f"Slide {slide_data.get('index', 'Unknown')}")
                    
                    # Add content
                    content = slide.placeholders[1]
                    content.text = slide_data["content"]
            else:
                # Create slides from paragraphs
                paragraphs = translated_content["content"].split('\n\n')
                for i, para in enumerate(paragraphs):
                    if para.strip():
                        slide_layout = prs.slide_layouts[1]  # Title and Content layout
                        slide = prs.slides.add_slide(slide_layout)
                        
                        # Add title
                        title = slide.shapes.title
                        title.text = f"Slide {i + 1}"
                        
                        # Add content
                        content = slide.placeholders[1]
                        content.text = para
            
            # Save the presentation
            prs.save(output_path)
            logger.info(f"Created translated PowerPoint file: {output_path}")
            
            # Determine the correct extension and mime type
            if output_path.endswith('.pptx'):
                return output_path, SUPPORTED_EXTENSIONS[".pptx"]
            else:
                return output_path, SUPPORTED_EXTENSIONS[".ppt"]
            
        except ImportError:
            logger.warning("python-pptx not available, falling back to text file")
            # Fall back to text file
            txt_path = output_path.replace(".pptx", ".txt").replace(".ppt", ".txt")
            return self._create_translated_txt(txt_path, translated_content["content"])
        except Exception as e:
            logger.error(f"Error creating translated PowerPoint {output_path}: {str(e)}")
            # Fall back to text file
            txt_path = output_path.replace(".pptx", ".txt").replace(".ppt", ".txt")
            return self._create_translated_txt(txt_path, translated_content["content"])

    def cleanup(self, file_path: str = None):
        """Clean up temporary files"""
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.info(f"Temporary file removed: {file_path}")
            except Exception as e:
                logger.warning(f"Could not remove temporary file {file_path}: {str(e)}")
