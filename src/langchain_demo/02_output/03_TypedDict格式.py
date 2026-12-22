from typing import Annotated, TypedDict

from langchain.chat_models import init_chat_model
from rich import print as rprint

from langchain_demo.config import get_opencode_api

api_key, api_url = get_opencode_api(override=True)

chat_model = init_chat_model(
    model="deepseek-v4-pro",
    model_provider="openai",  # OpenCode 是 OpenAI 兼容网关
    api_key=api_key,
    base_url=api_url,
    default_headers={"x-opencode-session": "langchain-demo"},
)


class MovieTypedDict(TypedDict):
    title: Annotated[str, "电影名称"]
    year: Annotated[int, "上映时间"]
    director: Annotated[str, "导演"]
    rating: Annotated[float, "豆瓣评分"]


# 获取结构化结果的方式
# include_raw=True  输出整个aiMessage,解析后的结果在parsed属性中
structured_model = chat_model.with_structured_output(MovieTypedDict, include_raw=True)
res = structured_model.invoke("给我介绍一下电影【复仇者联盟5】")
rprint(res)
