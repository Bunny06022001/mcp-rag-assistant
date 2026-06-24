from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain_groq import ChatGroq
from config.settings import GROQ_KEY

memory = InMemorySaver()
def build_agent(tools):

    llm = ChatGroq(
        api_key=GROQ_KEY,
        model="qwen/qwen3-32b",
        temperature=0.1)
    return create_agent(
        model=llm,
        tools=tools,
        checkpointer=memory,
        system_prompt="""
You are an AI Career Assistant.

Use tools whenever needed.

Never invent information.

Always summarize results clearly.
When user asks to save jobs:

1. Search jobs.
2. Save the selected jobs using save_job_tool.
3. Confirm saved jobs.
4. Use list_jobs_tool if user asks to view them.
"""
    )