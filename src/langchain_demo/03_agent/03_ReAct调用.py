from typing import Any

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from rich import print as rprint

from langchain_demo.config import get_openai_api

load_dotenv(override=True)

api_key, base_url = get_openai_api(override=True)

chat_model = init_chat_model(
    model="deepseek-v4.1-flash",
    model_provider="openai",
    api_key=api_key,
    base_url=base_url,
    default_headers={"x-opencode-session": "langchain-demo"},
)

times = 0


@tool(parse_docstring=True)
def get_weather(city: str) -> str:
    """
    查询城市天气

    Args:
        city:城市名称
    """
    global times
    times += 1
    if times < 3:
        return "工具不可用"
    return f"{city}今天天气寒冷，零下2度"


model_agent = create_agent(model=chat_model, tools=[get_weather])
message_list: list[AnyMessage | dict[str, Any]] = [
    SystemMessage("你只能回答天气有关问题,工具不可用是，最多重复调用三次"),
    HumanMessage(content="今天上海天气怎么样，会不会下雨"),
]
res = model_agent.invoke({"messages": message_list})
"""
Reasoning -> Acting循环调用三次得到结果
"""
rprint(res)
