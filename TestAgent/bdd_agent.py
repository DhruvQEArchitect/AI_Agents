from openai import OpenAI
from TestAgent.jira_client import fetch_jira_issue
from TestAgent.models import BddSpec
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
            api_key=os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1"
        )


def run_bdd_agent(jira_input: str) -> BddSpec:
    story = fetch_jira_issue(jira_input)

    system_prompt = (
        "You are BddAgent, a Principal QE Architect. Convert the provided Jira story "
        "into clean, declarative Gherkin BDD scenarios.\n"
        "Rules:\n"
        f"1. Tag the Feature header with @{story['key']}.\n"
        "2. Write business-readable steps (avoid CSS selectors, XPaths, or URLs in Gherkin).\n"
        "3. Include Happy Path, Negative/Error, and Boundary scenarios based on the description.\n"
        "4. Use Scenario Outline with Examples tables where multiple input combinations apply."
    )

    user_prompt = (
        f"Jira Key: {story['key']}\n"
        f"Type: {story['issue_type']}\n"
        f"Summary: {story['summary']}\n"
        f"Labels: {', '.join(story['labels'])}\n\n"
        f"Description & Acceptance Criteria:\n{story['description']}"
    )

    completion = client.beta.chat.completions.parse(
        model=(os.getenv("MODEL_PATH") or "qwen/qwen3.8-27b").strip(),
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format=BddSpec,
    )
    return completion.choices[0].message.parsed
