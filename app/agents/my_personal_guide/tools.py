import os

from dotenv import load_dotenv
from langchain_tavily import TavilySearch

# web搜索工具,LangChain已封装，不需要@tool
load_dotenv()
web_search = TavilySearch(
    max_results=5,
    topic="general",
    api_key=os.environ.get("TAVILY_API_KEY"),
)