import uuid
from typing import Any

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.chat_models import init_chat_model
from langchain_core.messages import AnyMessage, HumanMessage
from pydantic import BaseModel, Field
from rich import print as rprint

from langchain_demo.config import get_openai_api

api_key, base_url = get_openai_api(override=True)

chat_model = init_chat_model(
    model="deepseek-v4.1-flash",
    model_provider="openai",
    api_key=api_key,
    base_url=base_url,
    default_headers={"x-opencode-session": str(uuid.uuid4())},
)


class HumanInfo(BaseModel):
    name: str = Field(description="姓名")
    age: int = Field(description="年龄")


class AnimalInfo(BaseModel):
    type: str = Field(description="动物种类")
    can_fly: bool = Field(description="是否能飞")


model_agent = create_agent(
    model=chat_model,
    # tool_message_content：
    # 设置toolMessage中的content对话提示信息内容（原content包含提示信息和完整的结构化数据内容）
    # 后续对话发送toolMessage消息历史时节省token
    response_format=ToolStrategy(
        schema=HumanInfo | AnimalInfo,
        tool_message_content="结构化数据成功",
        # 默认行为，将错误信息作为toolMessage的content反馈给模型，在递归限制内重试recursion_limit，默认9999
        handle_errors=True,
        # handle_errors=False,
        # handle_errors=StructuredOutputError,
        # handle_errors=True,
    ),
)
message_list: list[AnyMessage | dict[str, Any]] = [
    HumanMessage(content="提取一下文本中的内容：张三今年23岁，有只小猫不会飞"),
]

if __name__ == '__main__':
    res = model_agent.invoke({"messages": message_list})
    rprint(res)

    for message in res["messages"]:
        message.pretty_print()
