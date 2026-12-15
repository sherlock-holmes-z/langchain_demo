from langchain.chat_models import init_chat_model
from langchain_demo.config import get_opencode_api
from langchain_core.tools import tool
from openai import api_key, base_url

api_key, base_url = get_opencode_api(override=True)

model = init_chat_model(
    model='deepseek-v4.1-flash',
    model_provider='deepseek',
    api_key=api_key,
    base_url=base_url,
    default_headers={"x-opencode-session": "langchain-demo"})


@tool
def get_weather(city: str) -> str:
    """
    根据城市查询天气
    """
    return f'{city}今天天气真好'


# 绑定工具
model_with_tools = model.bind_tools([get_weather])

# 只负责让模型表达调用工具的意图，返回工具及工具使用的参数，并不会直接给执行结果；
# 执行工具并将工具结果返回给模型这一步，需要开发手动调用
response = model_with_tools.invoke("上海天气怎么样")
# response = model_with_tools.invoke("1+1=？")
if response.tool_calls:
    print('ai want use:', response.tool_calls)
    print('tools no answer:', response.content)
else:
    print('answer:' + response.content)
