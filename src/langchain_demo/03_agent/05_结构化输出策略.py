from typing import Any

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.chat_models import init_chat_model
from langchain_core.messages import AnyMessage, HumanMessage
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from rich import print as rprint

from langchain_demo.config import get_openai_api

api_key, base_url = get_openai_api(override=True)

chat_model = init_chat_model(
    model="deepseek-v4.1-flash",
    model_provider="openai",
    api_key=api_key,
    base_url=base_url,
    default_headers={"x-opencode-session": "langchain-demo"},
)


@tool(parse_docstring=True)
def get_weather(city: str) -> str:
    """
    查询城市天气

    Args:
        city:城市名称
    """
    return f"{city}今天天气寒冷，零下2度"


class AnswerInfo(BaseModel):
    content: str = Field(description="答案")
    suggestion: str = Field(description="建议")


# ProviderStrategy
#   前提条件：模型本身支持结构化输出
# ToolStrategy :
#   当模型不支持结构化输出的时候，使用ToolStrategy将结构化输出封装成一次工具化调用，通过模型调用工具的方式将结果结构化
# 两者区别是：
#   providerStrategy是在模型端响应的结构化输出，而ToolStrategy是让模型对相应结果进行一次工具调用返回结构化数据;
#   实际开发中推荐tool,因为所有模型都支持
model_agent = create_agent(
    model=chat_model,
    tools=[get_weather],
    # 直接在agent中定义结构化输出，可能会让agent跳过工具调用直接返回错误的思考结果
    # 推荐不直接定义结构化输出，而是在工具调用之后，再单独进行一次结构化输出，输出过程可以看到一次toolMessage
    response_format=ToolStrategy(schema=AnswerInfo),
)
message_list: list[AnyMessage | dict[str, Any]] = [
    HumanMessage(content="今天上海天气怎么样"),
]
res = model_agent.invoke({"messages": message_list})
rprint(res)

for message in res["messages"]:
    message.pretty_print()
