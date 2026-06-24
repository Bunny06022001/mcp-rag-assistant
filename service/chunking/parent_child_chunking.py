from uuid import uuid4
from langchain_text_splitters import RecursiveCharacterTextSplitter
from schemas.document import Document
from schemas.child_chunk import ChildChunk
from schemas.parent_chunk import ParentChunk

class ParentChildChunker:
    def __init__(self):

        self.parent_splitter = (
            RecursiveCharacterTextSplitter(
                chunk_size=1500,
                chunk_overlap=200
            )
        )

        self.child_splitter = (
            RecursiveCharacterTextSplitter(
                chunk_size=300,
                chunk_overlap=50
            )
        )
    def create_chunks(
        self,
        documents:list[Document]
    ):

        parents = []

        children = []

        for document in documents:

            parent_texts = (
                self.parent_splitter.split_text(
                    document.text
                )
            )

            for parent_text in parent_texts:

                parent_id = str(
                    uuid4()
                )

                parent = ParentChunk(
                    parent_id=parent_id,
                    doc_id=document.doc_id,
                    source=document.source,
                    text=parent_text
                )

                parents.append(parent)

                child_texts = (
                    self.child_splitter.split_text(
                        parent_text
                    )
                )

                for child_text in child_texts:

                    child = ChildChunk(
                        chunk_id=str(uuid4()),
                        parent_id=parent_id,
                        doc_id=document.doc_id,
                        source=document.source,
                        text=child_text
                    )

                    children.append(child)

        return parents, children