
from typing import Any
from logger import GLOBAL_LOGGER as logger

class FileContentReader:

    @staticmethod
    def get_content(file_path: str, file_key: Any, file_extension: str) -> str:
            if file_extension == ".txt" or file_extension == ".md":
                return FileContentReader._read_text_file(file_path)
            elif file_extension == ".pdf":
                return FileContentReader._read_pdf_file(file_path)
            elif file_extension == ".docx":
                return FileContentReader._read_docx_file(file_path)
            elif file_extension == ".pptx":
                return FileContentReader._read_pptx_file(file_path)
            else:
                logger.error("Unsupported file type for content extraction", file=file_key)
                return ""
    @staticmethod
    def _read_text_file(file_path: str) -> str:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    
    @staticmethod
    def _read_pdf_file(file_path) -> str:
        import fitz  # PyMuPDF
        text_chunks = []
        with fitz.open(file_path) as doc:
            for page_num in range(doc.page_count):
                page = doc.load_page(page_num)
                text_chunks.append(f"\n--- Page {page_num + 1} ---\n{page.get_text()}")
        
        return "\n".join(text_chunks)
    
    @staticmethod
    def _read_docx_file(file_path) -> str:
        import docx2txt as docx
        text = docx.process(file_path)
        return text

    @staticmethod
    def _read_pptx_file(file_path) -> str:
        from pptx import Presentation
        prs = Presentation(file_path)
        full_text = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    full_text.append(shape.text)
        return "\n".join(full_text)