import chromadb
from langsmith import traceable
from config.settings import (
    EMBEDDING_MODEL,
    CHROMA_PATH,
    COLLECTION_NAME
)
from schemas.child_chunk import ChildChunk

class RetrievalService:

    def __init__(self):

        self.model = EMBEDDING_MODEL

        self.client = chromadb.PersistentClient(
            path=CHROMA_PATH
        )

        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME
        )
    @traceable(name="vector_retrival")
    def retrive(self,question:str,top_k:int=20):
        query_emb = self.model.encode(
            question,
            normalize_embeddings=True
            
        ).tolist()
        results = self.collection.query(
            query_embeddings=[query_emb],
            n_results=top_k
        )
        formatted_chunks = []
        for metadata, document in zip(
    results["metadatas"][0],
    results["documents"][0]
    ):

            formatted_chunks.append(
            ChildChunk(
            chunk_id=metadata["chunk_id"],
            parent_id=metadata["parent_id"],
            doc_id=metadata["doc_id"],
            source=metadata["source"],
            text=document
        )
    )
        return formatted_chunks