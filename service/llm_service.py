from langsmith import traceable
from langchain_core.messages import SystemMessage, HumanMessage
import re
class LLMService:

    def __init__(self, llm):
        self.llm = llm
    @traceable(name="genration")
    def generate(self, question: str, context: str):

        prompt = f"""
            Context:
            {context}

            Question:
            {question}
            """

        messages = [
            SystemMessage(
            content="""
        You are a professional resume and document assistant.

        Rules:
        - Answer only from the provided context.
        - Never reveal reasoning.
        - Never output chain of thought.
        - Never output <think> tags.
        - Never explain how you arrived at an answer.
        - Return only the final answer.
        - Be concise, clear, and professional.
        """
        ),
        HumanMessage(content=prompt)
        ]

        response = self.llm.invoke(messages)

        

        return response.content
        