from dotenv import load_dotenv
from langchain.agents import create_agent

load_dotenv(override=True)

agent = create_agent(model="openai:deepseek-v4.1-flash")

print(type(agent))
