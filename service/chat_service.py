class ChatService:

    def __init__(self, agent):
        self.agent = agent

    async def ask(self, query: str,session_id:str):

        response = await self.agent.ainvoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": query
                    }
                ]
            },
            config={
                "configurable": {
                    "thread_id": session_id
                }
            }
        )

        return response["messages"][-1].content