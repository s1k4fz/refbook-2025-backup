from openai import AsyncOpenAI

from agent.book.core.client import get_client
from agent.book.core import datatype as core_datatype

class MyAgent:
    """自制Agent类，封装OpenAI API调用"""

    def __init__(
        self,
        model_name: str = "gpt-4o-mini",
        temperature: float = 0.0,
        max_tokens: int = 8192,
    ):
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.client = get_client()

    def add_input(self, input_text: str):
        """添加新的input，同时更新上下文history"""
        message = core_datatype.Message(role="user", content=input_text)