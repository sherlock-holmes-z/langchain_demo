import uuid
from typing import Any

from langchain.agents import create_agent
from langchain.agents.structured_output import (
    MultipleStructuredOutputsError,
    StructuredOutputValidationError,
    ToolStrategy,
)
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


def error_handler(err: Exception) -> str:
    """自定义错误处理器"""
    print(f"异常类型：{type(err).__name__}")
    print(f"异常信息{err.__str__()}")

    if isinstance(err, MultipleStructuredOutputsError):
        return "检测到多个结构化响应异常，请选择最相关的一个返回"
    elif isinstance(err, StructuredOutputValidationError):
        return "请检查数据格式是否有误"
    else:
        return "其他异常不处理"


model_agent = create_agent(
    model=chat_model,
    # tool_message_content：
    # 设置toolMessage中的content对话提示信息内容（原content包含提示信息和完整的结构化数据内容）
    # 后续对话发送toolMessage消息历史时节省token
    response_format=ToolStrategy(
        schema=HumanInfo | AnimalInfo,
        tool_message_content="结构化数据成功",
        # 1.默认行为，将错误信息作为toolMessage的content反馈给模型，在递归限制内重试recursion_limit，默认9999
        # handle_errors=True,
        # 2.False不反馈给模型重试，而是直接向调用方抛出异常，终止当前 invoke 调用
        # handle_errors=False,
        # 3.指定异常类型，langchain会默认拦截异常并提醒模型重试，异常没有捕获就会直接抛出结束调用
        #   StructuredOutputValidationError：输出格式不符合结构化要求时
        #   MultipleStructuredOutputsError：返回的结构化工具大于1时
        # handle_errors=(StructuredOutputValidationError, MultipleStructuredOutputsError),
        # 4.将错误信息替换为该字符串，之后反馈给模型，还是会递归重试直到成功
        # handle_errors="请检查输入的数据",
        # 5.自定义异常处理函数
        handle_errors=error_handler,
    ),
)
message_list: list[AnyMessage | dict[str, Any]] = [
    HumanMessage(content="提取一下文本中的内容：张三今年23岁，有只小猫不会飞"),
]

if __name__ == "__main__":
    res = model_agent.invoke({"messages": message_list})
    rprint(res)

    for message in res["messages"]:
        message.pretty_print()
