import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver

def get_sqlite_checkpointer():
    # 初始化checkpointer
    checkpointer = SqliteSaver(sqlite3.connect("db/my_guide.db", check_same_thread=False))
    # 自动建表
    checkpointer.setup()
    return checkpointer


