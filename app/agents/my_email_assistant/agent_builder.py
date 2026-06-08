"""Agent 构建模块 - 负责创建和配置 Email Agent"""
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware

from app.agents.my_email_assistant.state import AuthenticatedState
from app.agents.my_email_assistant.tools import check_inbox, send_email, authenticate
from app.agents.my_email_assistant.middleware import dynamic_tool_call, dynamic_prompt_func


class AgentBuilder:
    """负责构建 Email Agent"""

    @staticmethod
    def build(checkpointer):
        """创建并返回配置好的 Agent
        
        Args:
            checkpointer: 检查点保存器实例
            
        Returns:
            配置好的 Agent 实例
        """
        agent = create_agent(
            "deepseek-chat",
            tools=[authenticate, check_inbox, send_email],
            state_schema=AuthenticatedState,
            checkpointer=checkpointer,
            middleware=[
                dynamic_tool_call,
                dynamic_prompt_func,
                HumanInTheLoopMiddleware(
                    interrupt_on={
                        "authenticate": False,
                        "check_inbox": False,
                        "send_email": True,
                    }
                )
            ],
        )
        return agent
