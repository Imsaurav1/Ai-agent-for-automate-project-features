import os
from crewai import Agent, LLM
from dotenv import load_dotenv

load_dotenv()

def create_reviewer_agent():
    llm = LLM(
        model="groq/llama-3.1-8b-instant",
        temperature=0.2
    )

    return Agent(
        role="Code Reviewer",
        goal="Review and improve developer code.",
        backstory="Senior developer who ensures quality and responsiveness.",
        verbose=True,
        allow_delegation=False,
        llm=llm
    )