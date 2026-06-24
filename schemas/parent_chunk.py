from dataclasses import dataclass


@dataclass
class ParentChunk:

    parent_id: str

    doc_id: str

    source: str

    text: str