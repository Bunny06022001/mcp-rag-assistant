from config.settings import EMBEDDING_MODEL
from schemas.child_chunk import ChildChunk

class EmbeddingService:
    def __init__(self):
        self.model = EMBEDDING_MODEL
    def embed_chunks(self,child_chunks:list[ChildChunk]):
        texts = [chunk.text for chunk in child_chunks]
        embeddings = self.model.encode(
        texts,
         normalize_embeddings=True
        ).tolist()
        return embeddings
    