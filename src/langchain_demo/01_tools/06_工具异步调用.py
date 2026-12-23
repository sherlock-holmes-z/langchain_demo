import asyncio

from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.tools import tool

from langchain_demo.config import get_openai_api

MAX_TOOL_ROUNDS = 5

api_key, api_url = get_openai_api(override=True)

chat_model = init_chat_model(
    model="deepseek-v4.1-flash",
    model_provider="openai",  # OpenCode 是 OpenAI 兼容网关
    api_key=api_key,
    base_url=api_url,
    temperature=0,
    default_headers={"x-opencode-session": "langchain-demo"},
)


@tool
def get_area(city: str) -> str:
    """
    根据城市查询面积
    """
    return f"{city}有1000平方公里"


async def async_get_people(city: str) -> str:
    return f"{city}有200人"


@tool
async def get_people(city: str) -> str:
    """
    根据城市查询人数
    """
    return await async_get_people(city)


async def main() -> None:
    tool_dict = {t.get_name(): t for t in [get_people, get_area]}

    final_chat_model = chat_model.bind_tools(list(tool_dict.values()))

    messages: list[BaseMessage] = [HumanMessage("上海多大，多少人")]

    for _ in range(MAX_TOOL_ROUNDS):
        ai_message = await final_chat_model.ainvoke(messages)
        messages.append(ai_message)

        if not ai_message.tool_calls:
            print("没有工具调用，返回答案")
            break

        for tool_call in ai_message.tool_calls:
            selected_tool = tool_dict.get(tool_call["name"])
            if selected_tool is None:
                raise ValueError(f"模型调用了未注册的工具：{tool_call['name']}")
            messages.append(await selected_tool.ainvoke(tool_call))
    else:
        raise RuntimeError(f"工具调用超过最大轮数：{MAX_TOOL_ROUNDS}")

    for msg in messages:
        msg.pretty_print()


if __name__ == "__main__":
    asyncio.run(main())
