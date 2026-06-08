"""检查点管理器模块 - 负责 SQLite Checkpointer 的初始化和生命周期管理"""
import os
import aiosqlite
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.common.logger import logger


class CheckpointerManager:
    """管理 SQLite Checkpointer 的连接和初始化"""

    def __init__(self):
        self.conn: aiosqlite.Connection = None
        self.checkpointer: BaseCheckpointSaver = None

    async def initialize(self, db_path: str = "./db/mail_fiend.db"):
        """初始化检查点管理器
        
        Args:
            db_path: 数据库文件路径
        """
        await self._init_connection(db_path)
        await self._init_checkpointer()

    async def _init_connection(self, db_path: str):
        """建立 SQLite 连接"""
        # 确保目录存在
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # 建立连接
        self.conn = await aiosqlite.connect(db_path)
        logger.info("SQLite connection 完成 ....")

    async def _init_checkpointer(self):
        """初始化 Checkpointer"""
        self.checkpointer = AsyncSqliteSaver(conn=self.conn)
        # 自动建表
        await self.checkpointer.setup()
        logger.info("Checkpointer 初始化完成 ....")

    async def close(self):
        """关闭数据库连接"""
        if self.conn:
            await self.conn.close()
            logger.info("SQLite connection 关闭 ....")

    @property
    def saver(self) -> BaseCheckpointSaver:
        """获取 checkpointer 实例"""
        if self.checkpointer is None:
            raise RuntimeError("Checkpointer 未初始化，请先调用 initialize()")
        return self.checkpointer
