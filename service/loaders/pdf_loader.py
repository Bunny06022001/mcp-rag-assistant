from schemas.document import Document
from pypdf import PdfReader
from uuid import uuid4

class PDFLoader:
    def load(self,file_path:str)-> Document:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return Document(
            doc_id=str(uuid4()),
            source=file_path,
            text=text,
            document_type="pdf"
        )