"""Email Agent 主模块 - 协调各子模块完成邮箱助手功能"""
from app.agents.my_email_assistant.checkpointer import CheckpointerManager
from app.agents.my_email_assistant.agent_builder import AgentBuilder
from app.agents.my_email_assistant.sse_handler import SSEHandler
from app.agents.my_email_assistant.history_manager import HistoryManager
from app.common.logger import logger


class EmailAgent:
    """邮箱助手 Agent 主类，负责协调各子模块"""

    def __init__(self):
        # 依赖组件
        self._checkpointer_manager = CheckpointerManager()
        self._agent_builder = AgentBuilder()
        self._sse_handler = None
        self._history_manager = None
        
        # Agent 实例（延迟初始化）
        self.agent = None

    async def init(self, db_path: str = "./db/mail_fiend.db"):
        """初始化 Email Agent 及其依赖组件
        
        Args:
            db_path: 数据库文件路径
        """
        await self._init_checkpointer(db_path)
        await self._init_agent()
        
        # 初始化处理器（需要 agent 实例）
        self._sse_handler = SSEHandler(self.agent)
        self._history_manager = HistoryManager(self.agent)
        
        logger.info("Email Agent 初始化完成 ....")

    async def _init_checkpointer(self, db_path: str):
        """初始化检查点管理器"""
        await self._checkpointer_manager.initialize(db_path)
        logger.info("Checkpointer 初始化完成 ....")

    async def _init_agent(self):
        """初始化 Agent"""
        self.agent = self._agent_builder.build(
            checkpointer=self._checkpointer_manager.saver
        )
        logger.info("Agent 构建完成 ....")

    async def close(self):
        """关闭资源"""
        await self._checkpointer_manager.close()

    # ==================== SSE 流式响应 ====================
    async def generate_sse(self, thread_id: str, message: str, interrupt_decision: dict):
        """生成 SSE 事件流
        
        Args:
            thread_id: 会话线程 ID
            message: 用户消息内容
            interrupt_decision: 中断决策（如果有）
            
        Yields:
            SSE 事件字典
        """
        async for event in self._sse_handler.generate_stream(thread_id, message, interrupt_decision):
            yield event

    async def get_messages(self, thread_id: str) -> dict:
        """获取会话历史，如果存在中断则返回中断信息
        
        Args:
            thread_id: 会话线程 ID
            
        Returns:
            包含消息列表和中断信息的字典
        """
        return await self._history_manager.get_messages(thread_id)


email_agent = EmailAgent()

__all__ = ["email_agent"]
