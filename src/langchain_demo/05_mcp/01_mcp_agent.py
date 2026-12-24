import asyncio
from pathlib import Path
from typing import Any

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.mcp import MCPAdapter
from langchain_core.messages import AIMessage
from rich import print as rprint

from langchain_demo.config import get_openai_api

SERVER_PATH = Path(__file__).with_name("math_server.py")


async def main() -> None:
    api_key, base_url = get_openai_api(override=True)
    model = init_chat_model(
        model="deepseek-v4.1-flash",
        model_provider="openai",
        api_key=api_key,
        base_url=base_url,
        default_headers={"x-opencode-session": "langchain-demo"},
    )

    async with MCPAdapter(SERVER_PATH) as adapter:
        tools = await adapter.list_tools()
        rprint("已发现 MCP 工具:", [tool.name for tool in tools])

        agent = create_agent(
            model=model,
            tools=tools,
            system_prompt="你是计算助手，必须通过工具完成计算，不要直接心算。",
        )

    result: dict[str, Any] = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "请计算 (12 + 8) * 3 的结果。"}]}
    )
    tool_names = [
        tool_call["name"]
        for message in result["messages"]
        if isinstance(message, AIMessage)
        for tool_call in message.tool_calls
    ]
    rprint("实际调用的 MCP 工具:", tool_names)
    rprint("Agent 回复:", result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
