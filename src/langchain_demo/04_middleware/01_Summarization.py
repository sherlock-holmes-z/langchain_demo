from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain.agents.middleware.summarization import ContextSize, TriggerClause
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage

from langchain_demo.config import get_openai_api

api_key, base_url = get_openai_api()

chat_model = init_chat_model(
    model="deepseek-v4.1-flash",
    model_provider="openai",
    api_key=api_key,
    base_url=base_url,
    profile={
        # 指定模型上下文大小，用于trigger中的fraction无法生效，不指定agent初始化时会报异常ValueError
        "max_input_tokens": 128_000
    },
    default_headers={"x-opencode-session": "default-session"},
)

summary_triggers: list[ContextSize | TriggerClause] = [
    ("fraction", 0.8),
    ("tokens", 128),
    ("messages", 5),
]

model_agent = create_agent(
    model=chat_model,
    middleware=[
        # 压缩上下文中间件
        # 将摘要结果作为humanMessage放在消息最开始的位置
        SummarizationMiddleware(
            model=chat_model,  # 指定压缩消息用的llm，可以使用其他模型进行总结
            # 触发压缩条件，or有一个满足就触发
            trigger=summary_triggers,
            # 压缩目标：
            # keep 控制最近消息的保留预算，实际保留数量可能因工具调用配对而增加，
            # messages：尽量保留最近 N 条消息
            # tokens：尽量保留最近 token 预算内的消息后缀
            # fraction：尽量保留 max_input_tokens * fraction token 预算内的消息后缀
            keep=("messages", 2),
            summary_prompt="对历史消息的摘要，如下：\n{messages}",
        )
    ],
    system_prompt="你是一个天气查询助手",
)

messages: list[AnyMessage | dict[str, Any]] = [
    # SystemMessage("你是一个天气查询助手"),不建议在消息中使用systemMessage，压缩后会丢失，建议写在system_prompt中
    HumanMessage("上海天气怎么样"),
    AIMessage("上海今天零下五度"),
    HumanMessage("北京天气怎么样"),
    AIMessage("北京今天很热"),
    HumanMessage("南京天气怎么样"),
]
res = model_agent.invoke({"messages": messages})

# 压缩后的消息会放在开头的HumanMessage中，之后尽可能保留最后的两条消息，再根据以上内容回答AiMessage
for m in res["messages"]:
    m.pretty_print()
