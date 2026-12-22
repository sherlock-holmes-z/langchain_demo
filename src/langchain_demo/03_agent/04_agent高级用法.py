from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage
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


@tool(parse_docstring=True)
def get_weather(city: str):
    """
    查询城市天气

    Args:
        city:城市名称
    """
    return f"{city}今天天气寒冷，零下2度"


"""
name存在于上下文的AiMessage中
主要作用在多agent场景中，区分输出内容属于哪个agent
"""
model_agent = create_agent(model=chat_model, tools=[get_weather], name="agent_01")
message_list: list = [
    SystemMessage("你只能回答天气有关问题"),
    HumanMessage(content="今天上海天气怎么样，会不会下雨"),
]
res = model_agent.invoke({"messages": message_list})

rprint(res)
