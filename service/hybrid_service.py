from schemas.child_chunk import ChildChunk
from langsmith import traceable
class HybridService:
    @traceable(name="merging")
    def merge(
        self,
        vector_results: list[ChildChunk],
        bm25_results: list[ChildChunk],
        top_k: int = 20
    ) -> list[ChildChunk]:

        # chunk_id → ChildChunk (dedupe container)
        merged_map: dict[str, ChildChunk] = {}

        # 1. Add vector results first (usually higher quality)
        for chunk in vector_results:
            if chunk.chunk_id not in merged_map:
                merged_map[chunk.chunk_id] = chunk

        # 2. Add BM25 results (fill gaps)
        for chunk in bm25_results:
            if chunk.chunk_id not in merged_map:
                merged_map[chunk.chunk_id] = chunk

        # 3. Convert back to list
        merged_list = list(merged_map.values())

        # 4. Optional: cap results
        print(merged_list[0])
        return merged_list[:top_k]