import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from app.agents.my_personal_guide import memory_config
from app.agents.my_personal_guide.system_prompt import system_prompt
from app.agents.my_personal_guide.tools import web_search
from app.mcp.mcp_client import get_mcp_tools

# 加载环境变量
load_dotenv()

# 初始化LLM
llm = init_chat_model(
    model="deepseek-v4-flash",
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url=os.environ.get('DEEPSEEK_BASE_URL')
)

checkpointer = None

# LangGraph CLI 需要的 Graph 工厂函数
async def agent():
    """返回 Agent graph 实例（用于 LangGraph CLI）"""
    return await init_agent()

# Agent 实例（延迟初始化）
_agent_instance = None

async def init_checkpointer():
    """异步初始化 Checkpointer"""
    global checkpointer
    if checkpointer is None:
        checkpointer = await memory_config.get_async_sqlite_checkpointer()
    return checkpointer

async def init_agent():
    """异步初始化 Agent，获取 MCP 工具并创建 Agent"""
    global _agent_instance
    if _agent_instance is not None:
        return _agent_instance

    # 确保 checkpointer 已初始化
    cp = await init_checkpointer()
    
    mcp_tools = await get_mcp_tools()
    _agent_instance = create_agent(
        model=llm,
        tools=[web_search] + mcp_tools,
        system_prompt=system_prompt,
        checkpointer=cp
    )
    return _agent_instance



