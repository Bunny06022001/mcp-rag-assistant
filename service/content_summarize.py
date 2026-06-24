from langsmith import traceable
class ContextSummarizationService:

    def __init__(self, llm):
        self.llm = llm
    @traceable(name="compressing")
    def compress(self, question: str, parent_context: str) -> str:

        prompt = f"""
You are a context compression engine for a RAG system.

Your task:
- Keep only information relevant to answering the question
- Remove repetition, noise, and irrelevant details
- Preserve factual content
- Do NOT answer the question
- Only rewrite and compress context

---

QUESTION:
{question}

---

CONTEXT:
{parent_context}

---

OUTPUT FORMAT:
Return a clean, compact context for downstream LLM use.
"""

        compressed = self.llm.invoke(prompt)
        return compressed