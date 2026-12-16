from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.tools import tool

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


@tool
def get_company(company: str) -> str:
    """查询公司信息。

    Args:
        company: 公司名称。
    """
    return f"{company}是个好公司。"


@tool
def get_money(company: str) -> str:
    """查询公司市值。

    Args:
        company: 公司名称。
    """
    return f"{company}值1000万"


tools_by_name = {t.name: t for t in (get_company, get_money)}
print(tools_by_name)
final_chat_model = chat_model.bind_tools(list(tools_by_name.values()))

messages: list[BaseMessage] = [HumanMessage("小米公司信息和市值")]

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
