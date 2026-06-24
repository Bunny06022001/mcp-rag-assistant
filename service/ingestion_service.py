from service.loaders.loader_factory import LoaderFactory
from service.chunking.parent_child_chunking import ParentChildChunker
from service.embedding.embedding_service import EmbeddingService
from service.vector_store_service import VectorStoreService
from database.db_tools import save_parent_chunks

class IngestionService:
    def __init__(self):
        self.chunker = ParentChildChunker()
        self.embedder = EmbeddingService()
        self.vector_store = VectorStoreService()
    def ingestfile(self,filepath:list[str]):
        documents = []
        for path in filepath:
            loader = LoaderFactory.get_loader(path)
            document = loader.load(path)
            documents.append(document)
            #chunking
        parents,children = self.chunker.create_chunks(documents)
        
        # save parent chunks to db
        save_parent_chunks(parents)
        # embedings for child
        embeddings=self.embedder.embed_chunks(children)
        # 4. STORE IN VECTOR DB
        self.vector_store.store_chunks(children, embeddings)

        return {
            "num_documents": len(documents),
            "num_parents": len(parents),
            "num_children": len(children)
        }
            