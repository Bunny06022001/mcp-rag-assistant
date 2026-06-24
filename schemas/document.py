from dataclasses import dataclass

@dataclass
class Document:
    doc_id: str
    source: str
    document_type: str
    text: str