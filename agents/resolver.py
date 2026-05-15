from langchain_deepseek import ChatDeepSeek
import os

class SinchL2Agent:
    def __init__(self):
        self.llm = ChatDeepSeek(
            model=os.getenv("AGENT_MODEL"),
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            api_base=os.getenv("DEEPSEEK_BASE_URL"),
            temperature=0.2 # L2 排障需要严谨，建议低随机性
        )
