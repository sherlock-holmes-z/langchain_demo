from typing import Any

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage
from rich import print as rprint

from langchain_demo.config import get_openai_api

load_dotenv(override=True)

api_key, base_url = get_openai_api(override=True)

agent = create_agent(model="openai:deepseek-v4.1-flash")  # 底层调用的是ChatOpenAI
print(type(agent))

"""
等同于
"""
chat_model = init_chat_model(
    model="deepseek-v4.1-flash",
    model_provider="openai",
    api_key=api_key,
    base_url=base_url,
    default_headers={"x-opencode-session": "langchain-demo"},
)

chat_model_agent = create_agent(model=chat_model)

print(type(chat_model_agent))

res = chat_model_agent.invoke({"messages": [{"role": "user", "content": "你好"}]})
rprint(res)

message_list: list[AnyMessage | dict[str, Any]] = [
    SystemMessage(content="你是一个金融专家，只回答金融问题"),
    HumanMessage(content="今天天气怎么样"),
]
res = chat_model_agent.invoke({"messages": message_list})
rprint(res)
