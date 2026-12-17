"""
可选字段，默认值，枚举
"""
from enum import Enum
from typing import Optional, List

from langchain.chat_models import init_chat_model
from langchain_demo.config import get_opencode_api
from pydantic import BaseModel, Field

from rich import print as rprint

api_key, api_url = get_opencode_api(override=True)

chat_model = init_chat_model(
    model="deepseek-v4-pro",
    model_provider="openai",  # OpenCode 是 OpenAI 兼容网关
    api_key=api_key,
    base_url=api_url,
    default_headers={"x-opencode-session": "langchain-demo"},
)


class Address(BaseModel):
    """住址信息"""
    street_address: str
    city: str


class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"


class Person(BaseModel):
    """人物信息"""
    name: str = Field(description='姓名', default='zhangsan')  # 设置默认值，但不是所有模型都支持默认值，deepseek-v4.1-flash不支持
    age: Optional[int] = Field(description="年龄")  # Optional标记为可选字段，没有信息会返回None
    gender: Gender = Field(description='性别')  # 枚举
    hoppy: List[str] = Field(description='爱好')  # 列表
    address: Address = Field(description='住址信息')  # 嵌套结构
    old_addr: List[Address] = Field(description='故乡')  # 多层嵌套，最好不要超过四层，模型弱可能出错，必要时拆分调用
    height: int = Field(description='身高', le=2)  # 限制条件


structured_nodel = chat_model.with_structured_output(
    Person,
    # method="function_calling"  # 将 Pydantic 模型转换成工具定义，让模型调用工具,限制条件才会生效
)

res = structured_nodel.invoke('李四是男的，身高4米。喜欢唱歌跳舞打篮球，住在上海市上城区，故乡是河南和河北')
rprint(res)
print(res.gender.value)
