"""SSE 流式响应处理模块"""
import json
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.types import Command

from app.common.logger import logger
from app.agents.my_email_assistant.utils import serialize


class SSEHandler:
    """处理 SSE 事件流的生成"""

    def __init__(self, agent):
        self.agent = agent

    async def generate_stream(self, thread_id: str, message: str, interrupt_decision: dict):
        """生成 SSE 事件流
        
        Args:
            thread_id: 会话线程 ID
            message: 用户消息内容
            interrupt_decision: 中断决策（如果有）
            
        Yields:
            SSE 事件字典
        """
        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        # 使用 HumanMessage 封装用户消息
        messages = {"messages": [HumanMessage(content=message)]}
        
        # 判断是消息还是 command
        _input = messages
        if interrupt_decision:
            _input = Command(resume={
                "decisions": [interrupt_decision]
            })

        logger.info(f"调用agent，Input：{_input}")
        
        try:
            # 使用 astream 流式获取事件
            async for chunk in self.agent.astream(
                _input,
                config=config,
                stream_mode=["messages", "updates"],
                version="v2"
            ):
                event_type = chunk["type"]
                data = chunk["data"]

                # 1. messages - LLM 流式输出（token 级别）
                if event_type == "messages":
                    token, metadata = data
                    content = None
                    if isinstance(token, AIMessage) and hasattr(token, "content"):
                        content = token.content

                    if content:
                        yield {
                            "event": "message",
                            "data": json.dumps(
                                {"type": "message", "content": content},
                                ensure_ascii=False
                            )
                        }

                # 2. updates - 节点完成的 state 更新
                elif event_type == "updates":
                    # 2a. 中断事件
                    if "__interrupt__" in data:
                        interrupt_data = data['__interrupt__']
                        details = serialize(interrupt_data)
                        yield {
                            "event": "interrupt",
                            "data": json.dumps(
                                {
                                    "type": "interrupt",
                                    "reason": "需要人工确认",
                                    "details": details
                                },
                                ensure_ascii=False, default=str
                            )
                        }

            # 无中断 → 流正常结束
            yield {
                "event": "done",
                "data": json.dumps({"type": "done", "content": "处理完成"}, ensure_ascii=False)
            }

        except Exception as e:
            logger.error(f"SSE 流中断: {e}", exc_info=True)
            yield {
                "event": "error",
                "data": json.dumps({"type": "error", "error": str(e)}, ensure_ascii=False)
            }
