from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.tools import tool
from pydantic import BaseModel, Field

from langchain_demo.config import get_openai_api

api_key, api_url = get_openai_api()

chat_model = init_chat_model(
    api_key=api_key,
    base_url=api_url,
    model="deepseek-v4.1-flash",
    default_headers={"x-opencode-session": "langchain-demo"},
)


class WeatherInfo(BaseModel):
    city: str = Field(description="City name")
    need_tomorrow: bool = Field(description="Need tomorrow weather details")


@tool(description="查询城市天气", args_schema=WeatherInfo)
def get_weather(city: str, need_tomorrow: bool) -> str:
    res = f"{city}今天天气很好。"
    if need_tomorrow:
        res = res + "明天天气也不错"
    return res


final_chat_model = chat_model.bind_tools([get_weather])

messages: list[BaseMessage] = [HumanMessage("上海今天天气怎么样，明天呢")]

# 1.调用模型，得到ai_message
res_message = final_chat_model.invoke(messages)
# 2.将ai_message加入对话上下文
messages.append(res_message)

for tool_call in res_message.tool_calls:
    if tool_call["name"] == "get_weather":
        tool_call_res = get_weather.invoke(tool_call)
        # 3.将tool_message加入上下文
        messages.append(tool_call_res)

# 4.将整个上下文交给模型
final_message = final_chat_model.invoke(messages)
# 5.最终结果加入上下文
messages.append(final_message)

for msg in messages:
    msg.pretty_print()
