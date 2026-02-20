import os
from crewai import Agent, LLM
from dotenv import load_dotenv

load_dotenv()

def create_planner_agent():
    llm = LLM(
        model="groq/llama-3.1-8b-instant",  # Smaller, stable model
        temperature=0.2
    )

    return Agent(
        role="Senior Project Planner",
        goal="Break website goal into structured development plan.",
        backstory="Expert technical project planner.",
        verbose=True,
        allow_delegation=False,  # IMPORTANT: disable delegation
        llm=llm
    )