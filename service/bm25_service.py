from rank_bm25 import BM25Okapi
import chromadb
from langsmith import traceable

from config.settings import (
    CHROMA_PATH,
    COLLECTION_NAME
)
from schemas.child_chunk import ChildChunk

class BM25Service:

    def __init__(self):

        self.client = chromadb.PersistentClient(
            path=CHROMA_PATH
        )

        self.collection = (
            self.client.get_collection(
                COLLECTION_NAME
            )
        )

        self.bm25 = None

        self.documents = []

        self.chunk_map = {}

    def build_index(self):

        data = self.collection.get(
            include=[
                "documents",
                "metadatas"
            ]
        )

        documents = data["documents"]

        metadatas = data["metadatas"]

        self.documents = documents

        tokenized_docs = [
            document.lower().split()
            for document in documents
        ]

        self.bm25 = BM25Okapi(
            tokenized_docs
        )

        for idx, metadata in enumerate(
            metadatas
        ):

            self.chunk_map[idx] = metadata
    @traceable(name="bm25 retrival")
    def search(
        self,
        question: str,
        top_k: int = 10
    ):

        if self.bm25 is None:
            self.build_index()

        query_tokens = (
            question
            .lower()
            .split()
        )

        scores = self.bm25.get_scores(
            query_tokens
        )

        top_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )[:top_k]

        

        formatted_chunks = []

        for idx in top_indices:

            metadata = self.chunk_map[idx]

            formatted_chunks.append(
            ChildChunk(
            chunk_id=metadata["chunk_id"],
            parent_id=metadata["parent_id"],
            doc_id=metadata["doc_id"],
            source=metadata["source"],
            text=self.documents[idx]
        )
    )

        return formatted_chunks