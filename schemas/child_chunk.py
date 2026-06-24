from dataclasses import dataclass


@dataclass
class ChildChunk:

    chunk_id: str

    parent_id: str

    doc_id: str

    source: str

    text: str