from pathlib import Path
from service.loaders.pdf_loader import PDFLoader
from service.loaders.docx_loader import DOCLoader
from service.loaders.text_loader import TEXTLoader

class LoaderFactory:
    
    @staticmethod
    def get_loader(file_path:str):
        
        ext = Path(
            file_path
        ).suffix.lower()

        if ext == ".pdf":
            return PDFLoader()

        if ext == ".docx":
            return DOCLoader()

        if ext == ".txt":
            return  TEXTLoader()

        raise ValueError(
            f"Unsupported file: {ext}"
        )