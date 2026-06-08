"""状态定义模块"""
from langchain.agents import AgentState


class AuthenticatedState(AgentState):
    """邮箱助手状态，记录用户是否授权邮箱操作"""
    authenticated: bool
