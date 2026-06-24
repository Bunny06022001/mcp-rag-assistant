from langchain_mcp_adapters.tools import load_mcp_tools
from agent.mcp_client import MCPClient
import asyncio
from langchain_groq import ChatGroq
from config.settings import GROQ_KEY
from langchain.agents import create_agent

async def tools():
    filesystem = MCPClient(
        commands="npx",
        args=[
            "-y",
            "@modelcontextprotocol/server-filesystem",
            "D:/AI MODELS/major projects/mcp"
        ]
    )
    await filesystem.connect()
    print("filesystem connected")
    tools = await load_mcp_tools(filesystem.session)
    llm = ChatGroq(
    api_key=GROQ_KEY,
    model="qwen/qwen3-32b",
    temperature=0.1
   )
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="""
        You are an AI Career Assistant.

                    Rules:

- Always use tools when information exists in a tool.
- Never invent job information.
- Summarize tool outputs clearly.
- Use bullet points and numbered lists.
- Keep responses concise and professional.
   After using a tool, explain results in human-readable format.
   Strictly give output answer pretty good to view like points not as a paragraph ...
   Be precise in answering the exact question..
            """
        
    ) 
    response = await agent.ainvoke(
{
    "messages":[
        {
            "role":"user",
            "content":"List files in D:/AI MODELS/major projects/mcp"
        }
    ]
}
)

    print(response["messages"][-1].content)
    await filesystem.close()

    
if __name__ == "__main__":
    asyncio.run(tools())