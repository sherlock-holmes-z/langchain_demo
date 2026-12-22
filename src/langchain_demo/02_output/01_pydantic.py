from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field
from rich import print as rprint

from langchain_demo.config import get_opencode_api

api_key, api_url = get_opencode_api(override=True)

chat_model = init_chat_model(
    model="deepseek-v4.1-flash",
    model_provider="openai",  # OpenCode 是 OpenAI 兼容网关
    api_key=api_key,
    base_url=api_url,
    default_headers={"x-opencode-session": "langchain-demo"},
)


class Person(BaseModel):
    name: str = Field(description="姓名")
    age: int = Field(description="年龄")
    gender: str = Field(description="性别")


structured_nodel = chat_model.with_structured_output(Person)

res = structured_nodel.invoke("张三是个17岁的男生")
rprint(res)


class MovieInfo(BaseModel):
    leading_actor: str = Field(description="主演名字")
    year: int = Field(description="上映年份")
    info: str = Field(description="剧情概述")


structured_nodel = chat_model.with_structured_output(MovieInfo)

res = structured_nodel.invoke("泰坦尼克号的信息")
rprint(res)
