from langchain_demo.config import get_opencode_api
from langchain_core.tools import tool

@tool
def get_weather(city: str) -> str:
    """
    根据城市查询天气
    """
    return  f'{city}今天天气真好'

response = get_weather.invoke({'city':'shanghai'})
print(response)

