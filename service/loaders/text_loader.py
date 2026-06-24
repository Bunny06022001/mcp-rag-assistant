from schemas.document import Document
from uuid import uuid4
class TEXTLoader:
    def load(
        self,file_path:str
    )->Document:
        with open(file_path,"r",encoding="utf-8") as f:
            text=f.read()
        return Document(
             doc_id=str(uuid4()),
            document_type="txt",
            source=file_path,
            text=text
        )