from langchain_mcp_adapters.client import MultiServerMCPClient

async def get_mcp_tools():
    client = MultiServerMCPClient(
        {
            "time": {
                "transport": "stdio",
                "command": "uvx",
                "args": [
                    "mcp-server-time",
                    "--local-timezone=Asia/Shanghai"
                ]
            },
            "kiwi-com-flight-search": {
                "transport": "sse",
                "url": "https://mcp.kiwi.com"
            }
        }
    )
    return await client.get_tools()

