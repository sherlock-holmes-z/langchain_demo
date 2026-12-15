"""opencode module."""

import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

load_dotenv(override=True)

opencode_api_key = os.getenv("OPENCODE_API_KEY")
opencode_api_base = os.getenv("OPENCODE_API_BASE")

# 2. 初始化 ChatOpenAI，关键参数是 base_url
llm = ChatOpenAI(
    model="deepseek-v4.1-flash",
    api_key=SecretStr(opencode_api_key) if opencode_api_key else None,
    base_url=opencode_api_base,
    temperature=0.7,
    max_completion_tokens= 1024,
    default_headers={"x-opencode-session": "langchain-demo"}
)

print(llm)

# 3. 调用模型
response = llm.invoke("用一句话解释什么是量子纠缠。")
print(response.content)
