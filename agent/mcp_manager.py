from langchain_mcp_adapters.tools import load_mcp_tools

from agent.mcp_client import MCPClient
from agent.mcpstreamablehttp.streamableclient import MCPHTTPClient

from config.settings import GIT_TOKEN


class MCPManager:

    def __init__(self):

        #self.github = None
        self.gmail = None
        #self.filesystem = None
        self.career = None

        self.all_tools = []

    async def startup(self):

        # self.github = MCPClient(
        #     commands="npx",
        #     args=[
        #         "-y",
        #         "@modelcontextprotocol/server-github"
        #     ],
        #     env={
        #         "GITHUB_TOKEN": GIT_TOKEN
        #     }
        # )

        self.gmail = MCPClient(
            commands="npx",
            args=[
                "-y",
                "@mjamei/gmail-mcp"
            ]
        )

        # self.filesystem = MCPClient(
        #     commands="npx",
        #     args=[
        #         "-y",
        #         "@modelcontextprotocol/server-filesystem",
        #         "D:/AI MODELS/major projects/mcp"
        #     ]
        # )

        self.career = MCPHTTPClient()

        # await self.github.connect()
        await self.gmail.connect()
        # await self.filesystem.connect()
        await self.career.connect()

        # github_tools = await load_mcp_tools(
        #     self.github.session
        # )

        gmail_tools = await load_mcp_tools(
            self.gmail.session
        )

        # filesystem_tools = await load_mcp_tools(
        #     self.filesystem.session
        # )

        career_tools = await load_mcp_tools(
            self.career.session
        )

        self.all_tools = (
            # github_tools +
            gmail_tools +
            # filesystem_tools +
            career_tools
        )

        print(
            f"Loaded {len(self.all_tools)} MCP tools"
        )

    async def shutdown(self):

        await self.career.close()
        # await self.filesystem.close()
        await self.gmail.close()
        # await self.github.close()

    def get_tools(self):
        return self.all_tools