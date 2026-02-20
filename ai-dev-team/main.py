import os
import re
import json
import time
from pathlib import Path
from dotenv import load_dotenv
from crewai import Crew, Task, Process

from agents.planner import create_planner_agent
from agents.developer import create_developer_agent
from agents.reviewer import create_reviewer_agent

from tools.github_tool import setup_repo, commit_and_push, list_website_files
from tools.file_tool import write_file, read_file

load_dotenv()

WEBSITE_DIR = "website"


# ==========================================================
# RATE LIMIT SAFE EXECUTION
# ==========================================================

def run_with_retry(crew, max_retries=3, base_wait=25):
    """
    Runs crew.kickoff() with automatic retry
    if Groq rate limit is hit.
    """

    for attempt in range(max_retries):
        try:
            return crew.kickoff()

        except Exception as e:
            error_msg = str(e)

            if "RateLimitError" in error_msg or "rate_limit" in error_msg:
                wait_time = base_wait + (attempt * 15)
                print(f"\n⚠️ Rate limit hit. Waiting {wait_time} seconds before retry...")
                time.sleep(wait_time)
                continue
            else:
                raise

    raise Exception("❌ Max retries reached. Try again later.")


# ==========================================================
# FILE SAVING LOGIC
# ==========================================================

def save_files_from_output(output: str):
    import re

    pattern = r'FILE:\s*(.*?)\s*```(?:\w+)?\n(.*?)```'
    matches = re.findall(pattern, output, re.DOTALL)

    if not matches:
        print("⚠ Could not parse structured files. Saving raw output...")
        write_file("output.txt", output)
        return

    for filename, content in matches:

        filename = filename.strip()

        # Clean markdown artifacts
        filename = filename.replace("**", "")
        filename = filename.replace("`", "")
        filename = filename.replace(":", "")

        # Remove accidental website prefix
        if filename.startswith("website/"):
            filename = filename.replace("website/", "")

        # Prevent path issues
        filename = filename.split("/")[-1]

        write_file(filename, content.strip())
        print(f"✅ Saved: {filename}")


# ==========================================================
# BUILD WEBSITE
# ==========================================================

def build_website(user_goal: str):
    print("\n🚀 AI Dev Team Starting...\n")
    print(f"📋 Goal: {user_goal}\n")

    setup_repo()

    planner = create_planner_agent()
    developer = create_developer_agent()
    reviewer = create_reviewer_agent()

    planning_task = Task(
        description=f"""
        User goal: {user_goal}

        Create a detailed website plan:
        - List all files needed
        - Explain purpose of each file
        - Structure of folders
        """,
        agent=planner,
        expected_output="Clear structured development plan"
    )

    development_task = Task(
        description="""
        Based on the planner's output, build the complete website.

        STRICT FORMAT:

        FILE: filename
        ```language
        full code
        ```

        Do NOT add explanations outside FILE blocks.
        """,
        agent=developer,
        context=[planning_task],
        expected_output="Complete code files"
    )

    review_task = Task(
        description="""
        Review developer code carefully:
        - Add meta tags
        - Improve responsiveness
        - Improve accessibility
        - Fix bugs

        Output ONLY FILE blocks.
        """,
        agent=reviewer,
        context=[development_task],
        expected_output="Improved final code"
    )

    crew = Crew(
        agents=[planner, developer, reviewer],
        tasks=[planning_task, development_task, review_task],
        process=Process.sequential,
        verbose=True
    )

    try:
        result = run_with_retry(crew)
    except Exception as e:
        print("❌ Crew execution failed:", e)
        return

    save_files_from_output(str(result))

    files = list_website_files()

    if files:
        commit_and_push(
            files=files,   # <-- DO NOT prefix website/
            message=f"Built website: {user_goal[:50]}"
        )

    print("\n✅ Website built and pushed!\n")


# ==========================================================
# ADD FEATURE
# ==========================================================

def add_feature(feature_description: str):
    print(f"\n🔧 Adding feature: {feature_description}\n")

    setup_repo()

    existing_files = list_website_files()

    # Prevent token explosion
    existing_code = ""
    for f in existing_files:
        if f.endswith((".html", ".css", ".js")):
            content = read_file(os.path.join(WEBSITE_DIR, f))
            existing_code += f"\n\n=== {f} ===\n{content}"

    developer = create_developer_agent()
    reviewer = create_reviewer_agent()

    dev_task = Task(
        description=f"""
        Add this feature: {feature_description}

        Existing website code:
        {existing_code}

        Output ONLY modified FILE blocks.
        """,
        agent=developer,
        expected_output="Updated files"
    )

    review_task = Task(
        description="""
        Review modifications and fix issues.
        Output ONLY FILE blocks.
        """,
        agent=reviewer,
        context=[dev_task],
        expected_output="Final reviewed files"
    )

    crew = Crew(
        agents=[developer, reviewer],
        tasks=[dev_task, review_task],
        process=Process.sequential,
        verbose=True
    )

    try:
        result = run_with_retry(crew)
    except Exception as e:
        print("❌ Feature update failed:", e)
        return

    save_files_from_output(str(result))

    files = list_website_files()

    if files:
        commit_and_push(
            files=files,
            message=f"Feature added: {feature_description[:50]}"
        )

    print("\n✅ Feature added and committed!\n")


# ==========================================================
# MAIN ENTRY
# ==========================================================

if __name__ == "__main__":
    print("🤖 AI Dev Team - Multi Agent Builder")
    print("=" * 45)
    print("1. Build new website")
    print("2. Add a feature")

    choice = input("\nChoose (1 or 2): ").strip()

    if choice == "1":
        goal = input("Describe your website: ")
        build_website(goal)

    elif choice == "2":
        feature = input("Describe the feature to add: ")
        add_feature(feature)

    else:
        print("Invalid choice.")