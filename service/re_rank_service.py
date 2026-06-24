from config.settings import RERANK_MODEL
from schemas.child_chunk import ChildChunk
from database.db_tools import get_parent_chunks
from langsmith import traceable


class RerankService:

    def __init__(self):
        self.model = RERANK_MODEL
    @traceable(name="rerank")
    def rerank(
        self,
        question: str,
        chunks: list[ChildChunk],
        top_k: int = 10
    ):

        pairs = [
            (question, chunk.text) for chunk in chunks
        ]

        scores = self.model.predict(pairs)

        results = [
            {
                "chunk": chunk,
                "score": float(score)
            }
            for chunk, score in zip(chunks, scores)
        ]

        # sort ONCE
        results.sort(key=lambda x: x["score"], reverse=True)

        # take top_k AFTER rerank
        print(results[0]["chunk"].text)
        return results[:top_k]
    @traceable(name="parent context build")
    def build_parent_context(
    self,
    reranked_results: list[dict]
    ):
        parent_ids = list(
    {
        result["chunk"].parent_id
        for result in reranked_results
    }
    )
        parents = get_parent_chunks(
        parent_ids
    )
        context_blocks = []

        for parent in parents:
            context_blocks.append(
            f"""
            SOURCE: {parent.source}
            PARENT_ID: {parent.parent_id}
            TEXT: {parent.text}
"""
             )

        return "\n\n".join(context_blocks)