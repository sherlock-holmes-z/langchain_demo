from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.tools import tool
from langchain_core.utils.function_calling import convert_to_openai_tool
from rich import print as rprint
from tenacity import retry, stop_after_attempt

from langchain_demo.config import get_opencode_api

MAX_TOOL_ROUNDS = 5

api_key, api_url = get_opencode_api(override=True)

chat_model = init_chat_model(
    model="deepseek-v4.1-flash",
    model_provider="openai",  # OpenCode 是 OpenAI 兼容网关
    api_key=api_key,
    base_url=api_url,
    temperature=0,
    default_headers={"x-opencode-session": "langchain-demo"},
)

"""
强烈建议工具返回字符串
因为大模型的本质是处理文本信息，如果染回其他类型，langchain在强制转为字符串的时候，可能会出现编码与格式问题
"""


@tool
def get_company(company: str) -> str:
    """查询公司信息。

    Args:
        company: 公司名称。
    """
    return f"{company}是个好公司。"


# parse_docstring=True可以让实际发给模型的工具结构包含字段详细信息
@tool(parse_docstring=True)
@retry(stop=stop_after_attempt(3))  # 先尝试一次，失败后最多尝试两次
def get_money(company: str) -> str:
    """查询公司市值。

    Args:
        company: 公司名称。
    """
    return f"{company}值1000万"


rprint(convert_to_openai_tool(get_company))
rprint(convert_to_openai_tool(get_money))

tools_by_name = {t.name: t for t in (get_company, get_money)}
print(tools_by_name)
final_chat_model = chat_model.bind_tools(list(tools_by_name.values()))

messages: list[BaseMessage] = [HumanMessage("小米公司信息和市值,有多少人")]

for _ in range(MAX_TOOL_ROUNDS):
    ai_message = final_chat_model.invoke(messages)
    messages.append(ai_message)

    if not ai_message.tool_calls:
        print("没有工具调用，返回答案")
        break

    for tool_call in ai_message.tool_calls:
        selected_tool = tools_by_name.get(tool_call["name"])
        if selected_tool is None:
            raise ValueError(f"模型调用了未注册的工具：{tool_call['name']}")
        messages.append(selected_tool.invoke(tool_call))
else:
    raise RuntimeError(f"工具调用超过最大轮数：{MAX_TOOL_ROUNDS}")

for msg in messages:
    msg.pretty_print()
