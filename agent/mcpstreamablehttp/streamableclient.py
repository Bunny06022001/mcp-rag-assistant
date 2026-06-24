import traceback
from typing import List
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from contextlib import AsyncExitStack


class MCPHTTPClient:
    def __init__(self):
        self.session=None
        self.stack=AsyncExitStack()
        self.url = "http://localhost:8000/mcp"
    async def connect(self):
        read,write,_ = (
        await self.stack.enter_async_context(
        streamablehttp_client(self.url)
         )
        )

        self.session = await self.stack.enter_async_context(
        ClientSession(
        read,
        write
        )
        )
        
        try:
            await self.session.initialize()
            
        except Exception as e:
            print("ERROR:", e)
            traceback.print_exc()
    async def list_tools(self):
        return await self.session.list_tools()
    async def call_tool(self,toolname:str,args:dict):
        return await self.session.call_tool(
            toolname,args
        )
    async def close(self):
        await self.stack.aclose()
    
        
        
        
    