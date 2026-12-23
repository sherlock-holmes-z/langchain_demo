from langchain.chat_models import init_chat_model
from langchain_core.messages import AnyMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from rich import print as rprint

from langchain_demo.config import get_openai_api

api_key, base_url = get_openai_api(override=True)

model = init_chat_model(
    model="deepseek-v4.1-flash",
    api_key=api_key,
    base_url=base_url,
    temperature=0,
    default_headers={"x-opencode-session": "langchain-demo"},
)


@tool
def get_weather(city: str) -> str:
    """
    根据城市查询天气
    """
    return f"{city}今天天气真好"


@tool
def get_people(city: str) -> str:
    """
    根据城市查询人口
    """
    return f"{city}100人"


tools_map = {"get_weather": get_weather, "get_people": get_people}

model_with_tools = model.bind_tools([get_weather, get_people])

message: list[AnyMessage] = [HumanMessage("上海天气怎么样")]
response = model_with_tools.invoke(message)
message.append(response)  # 追加模型的 AIMessage

for tool_call in response.tool_calls:
    selected_tool = tools_map[tool_call["name"]]
    result = selected_tool.invoke(tool_call["args"])
    message.append(ToolMessage(content=str(result), tool_call_id=tool_call["id"]))

rprint(message)

# 将整个消息链的humanMessage,aiMessage,toolMessage全丢给模型，整合输出
response = model_with_tools.invoke(message)
rprint(response)
