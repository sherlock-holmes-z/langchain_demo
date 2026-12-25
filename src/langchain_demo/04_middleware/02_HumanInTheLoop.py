"""
工具调用前中断agent
"""

from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, InputAgentState
from langchain.chat_models import init_chat_model
from langchain_core.messages import AnyMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from rich import print as rprint

from langchain_demo.config import get_openai_api

api_key, base_url = get_openai_api()

chat_model = init_chat_model(
    model="deepseek-v4.1-flash",
    model_provider="openai",
    api_key=api_key,
    base_url=base_url,
    default_headers={"x-opencode-session": "default-session"},
)


@tool
def get_email(name: str, email_type: str) -> str:
    """查询用户邮箱
    Args:
        name:用户姓名
        email_type:邮箱类型
    """
    if email_type == "qq":
        return f"{name}@qq.com"
    else:
        return f"{name}@gamil.com"


@tool
def get_weather(city: str) -> str:
    """查询城市天气"""
    return f"今天{city}的天气很好"


@tool
def send_email(email_addr: str, is_personal: bool = True) -> str:
    """指定邮箱发送邮件
    Args:
        email_addr:邮箱地址
        is_personal:是否个人邮箱
    """
    if is_personal:
        return f"个人邮箱{email_addr}发送成功"
    return f"公司邮箱{email_addr}发送成功"


config: RunnableConfig = {"configurable": {"thread_id": "1"}}

agent = create_agent(
    model=chat_model,
    name="Human In-The-Loop",
    tools=[get_email, get_weather, send_email],
    checkpointer=InMemorySaver(),
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "get_weather": False,
                "get_email": True,
                "send_email": {
                    # edit 用人工编辑后的完整工具调用替换原来的工具调用
                    # respond 表示不执行这个工具，由人工直接给模型返回一个 ToolMessage，相当于人工代替工具回答。
                    "allowed_decisions": ["approve", "reject", "edit", "respond"],
                    "description": "发送邮件中断了！！！",
                },
            },
            description_prefix="中断了！！！",
        )
    ],
)

ask_msgs: list[AnyMessage | dict[str, Any]] = [
    HumanMessage("我是zhangsan，今天上海天气怎么样，另外给我的gmail邮箱发送一封邮件")
]
agent_input: InputAgentState = {"messages": ask_msgs}
res = agent.invoke(
    agent_input,
    config,
)

rprint(res)

for msg in res["messages"]:
    msg.pretty_print()
