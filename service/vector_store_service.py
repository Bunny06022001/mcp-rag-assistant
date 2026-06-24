import chromadb
from config.settings import CHROMA_PATH,COLLECTION_NAME
from schemas.child_chunk import ChildChunk

import chromadb

from config.settings import (
    CHROMA_PATH,
    COLLECTION_NAME
)

from schemas.child_chunk import ChildChunk


class VectorStoreService:

    def __init__(self):

        self.client = chromadb.PersistentClient(
            path=CHROMA_PATH
        )

        self.collection = (
            self.client.get_or_create_collection(
                name=COLLECTION_NAME
            )
        )

    def store_chunks(
        self,
        child_chunks: list[ChildChunk],
        embeddings: list[list[float]]
    ):

        ids = [
            chunk.chunk_id
            for chunk in child_chunks
        ]

        documents = [
            chunk.text
            for chunk in child_chunks
        ]

        metadatas = [
            {
                "chunk_id": chunk.chunk_id,
                "parent_id": chunk.parent_id,
                "doc_id": chunk.doc_id,
                "source": chunk.source
            }
            for chunk in child_chunks
        ]

        self.collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )