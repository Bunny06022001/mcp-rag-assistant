import traceback
from typing import List
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from contextlib import AsyncExitStack


class MCPClient:
    def __init__(self,commands:str,args:List[str],env: dict | None = None):
        self.commands=commands
        self.args=args
        self.session=None
        self.server_params = None
        self.stack=AsyncExitStack()
        self.read_stream=None
        self.write_stream=None
        self.env = env
    async def connect(self):
        self.server_params = StdioServerParameters(
            command=self.commands,
            args=self.args,
            env=self.env
        )
        self.read_stream, self.write_stream = (
        await self.stack.enter_async_context(
        stdio_client(self.server_params)
         )
        )

        self.session = await self.stack.enter_async_context(
        ClientSession(
        self.read_stream,
        self.write_stream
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
    
        
        
        
    