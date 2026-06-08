"""历史消息管理模块"""
from langchain_core.messages import HumanMessage, AIMessage

from app.common.logger import logger
from app.agents.my_email_assistant.utils import serialize


class HistoryManager:
    """管理会话历史记录和中断状态"""

    def __init__(self, agent):
        self.agent = agent

    async def get_messages(self, thread_id: str) -> dict:
        """获取会话历史，如果存在中断则返回中断信息
        
        Args:
            thread_id: 会话线程 ID
            
        Returns:
            包含消息列表和中断信息的字典
        """
        logger.info(f"获取历史消息，thread_id: {thread_id}")

        config = {"configurable": {"thread_id": thread_id}}
        state = await self.agent.aget_state(config)
        
        if state is None or not state.values:
            return {"messages": []}

        messages = state.values.get("messages", [])

        # 转换消息格式
        result = []
        for msg in messages:
            if not msg.content:
                continue
            if isinstance(msg, HumanMessage):
                result.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                result.append({"role": "assistant", "content": msg.content})

        response = {"messages": result}

        # 检查是否存在中断
        interrupts = self._extract_interrupts(state)

        if interrupts:
            response["has_interrupt"] = True
            response["interrupt"] = {
                "reason": "需要人工确认",
                "details": serialize(interrupts)
            }

        return response

    @staticmethod
    def _extract_interrupts(state) -> list:
        """从 state 中提取中断信息
        
        Args:
            state: LangGraph state 对象
            
        Returns:
            中断信息列表，如果没有中断则返回 None
        """
        interrupts = None
        
        if hasattr(state, 'interrupts') and state.interrupts:
            interrupts = state.interrupts
        elif hasattr(state, 'tasks') and state.tasks:
            for task in state.tasks:
                if hasattr(task, 'interrupts') and task.interrupts:
                    interrupts = task.interrupts
                    break

        return interrupts
