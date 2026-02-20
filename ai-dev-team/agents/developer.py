import os
from crewai import Agent, LLM
from dotenv import load_dotenv

load_dotenv()

def create_developer_agent():
    llm = LLM(
        model="groq/llama-3.1-8b-instant",
        temperature=0.3
    )

    return Agent(
        role="Full Stack Web Developer",
        goal="Write complete, production-ready website code.",
        backstory="Expert full-stack engineer who writes clean code.",
        verbose=True,
        allow_delegation=False,
        llm=llm
    )