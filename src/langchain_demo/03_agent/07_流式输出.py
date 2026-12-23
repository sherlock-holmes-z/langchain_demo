from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import InputAgentState
from langchain.chat_models import init_chat_model
from langchain_core.messages import AnyMessage, BaseMessageChunk, HumanMessage
from langchain_core.tools import tool

from langchain_demo.config import get_openai_api


@tool(parse_docstring=True)
def get_weather(city: str) -> str:
    """查询指定城市的天气。

    Args:
        city: 城市名称。
    """
    return f"{city}天气很好"


@tool(parse_docstring=True)
def get_foods(city: str) -> str:
    """查询指定城市的特色美食。

    Args:
        city: 城市名称。
    """
    return f"{city}有小笼包、汉堡包、炸薯条和臭豆腐"


def main() -> None:
    api_key, base_url = get_openai_api()

    chat_model = init_chat_model(
        model="deepseek-v4.1-flash",
        model_provider="openai",
        api_key=api_key,
        base_url=base_url,
        default_headers={"x-opencode-session": "default-session"},
    )

    model_agent = create_agent(
        model=chat_model,
        tools=[get_weather, get_foods],
    )

    messages: list[AnyMessage | dict[str, Any]] = [HumanMessage(content="查询上海的天气和美食")]
    agent_input: InputAgentState = {"messages": messages}

    # messages	输出模型生成文本，实现打字机效果	最高，聊天类必需
    # updates	通知节点、工具执行开始或完成,增量更新步骤发生变化的内容 	高，Agent 执行进度(默认类型)
    # messages + updates	Token 与执行进度同时输出	Agent 产品中最常用
    # custom	业务自定义进度，例如“正在查询订单”“正在生成报告”	中高，长任务常用
    # tools	工具调用开始、流式执行、完成和失败	中，需要展示工具细节
    # values	全量更新每一步输出完整状态	低，主要用于调试或教学
    # debug / checkpoints / tasks	调试、审计、恢复、内部监控	不作为客户端协议
    #
    # 总结：
    # 实现实时对话交互，优先选择messages模式；
    # 观察Agent的思考与执行步骤，优先选择updates模式；
    # 需要查看每一步状态优先选择values/tasks/debug模式；
    # 在工具执行时输出自定义业务日志优先选择custom模式。
    for chunk in model_agent.stream(
        agent_input,
        stream_mode="messages",
    ):
        # updates  values
        # rprint(chunk)
        # print("-" * 50)

        # messages
        message_chunk, metadata = chunk
        if not isinstance(message_chunk, BaseMessageChunk):
            continue
        print(message_chunk.content, end="", flush=True)


if __name__ == "__main__":
    main()
