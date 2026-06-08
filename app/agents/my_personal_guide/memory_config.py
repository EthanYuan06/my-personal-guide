import os
import asyncio
import aiosqlite
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.common.logger import logger

async def get_async_sqlite_checkpointer(db_path: str = "db/my_guide.db"):
    """异步初始化 SQLite Checkpointer
    
    Args:
        db_path: 数据库文件路径
        
    Returns:
        AsyncSqliteSaver 实例
    """
    # 确保目录存在（使用异步方式）
    await asyncio.to_thread(os.makedirs, os.path.dirname(db_path), exist_ok=True)
    
    # 建立异步连接
    conn = await aiosqlite.connect(db_path)
    logger.info("SQLite connection 完成 ....")
    
    # 初始化 AsyncSqliteSaver
    checkpointer = AsyncSqliteSaver(conn=conn)
    # 自动建表
    await checkpointer.setup()
    logger.info("Checkpointer 初始化完成 ....")
    
    return checkpointer


