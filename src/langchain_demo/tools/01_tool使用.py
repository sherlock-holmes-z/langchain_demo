from typing import Literal

from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool
from pydantic import BaseModel, Field

from rich import print as rprint


@tool
def get_weather(city: str) -> str:
    """
    根据城市查询天气
    """
    return f"{city}今天天气真好"


response = get_weather.invoke({"city": "shanghai"})
print(response)


class Info(BaseModel):
    city: str = Field(default="shanghai", description="城市")
    weather: Literal["good", "bad"] = Field(default="good", description="好坏")


@tool(description="获取信息", args_schema=Info)
def get_info(info: Info) -> str:
    return ""


rprint(convert_to_openai_tool(get_info))
