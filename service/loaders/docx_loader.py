from schemas.document import Document
from docx import Document as DocxDocument
from uuid import uuid4

class DOCLoader:
    def load(self,file_path:str)->Document:
        doc = DocxDocument(file_path)
        text = "\n".join(
            p.text
            for p in doc.paragraphs
        )
        return Document(
            doc_id=str(uuid4()),
            source=file_path,
            text=text,
            document_type="docx"
        )
            