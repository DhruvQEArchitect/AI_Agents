from openai import OpenAI
from TestAgent.jira_client import fetch_jira_issue
from TestAgent.models import BddSpec
import os
from pathlib import Path
from dotenv import load_dotenv
import re

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)


def _load_bdd_skills() -> str:
    """Reads only the BddAgent section from AI_Agents/skills/jira-gherkin-authoring/skills.md."""
    skills_file = Path(__file__).parent.parent / "skills/jira-gherkin-authoring/SKILL.md"
    if not skills_file.exists():
        return ""

    content = skills_file.read_text(encoding="utf-8")
    # Extract only the '## BddAgent' section so other agents' rules don't waste tokens
    match = re.search(r"(##\s+BddAgent.*?)(?=\n##\s+|\Z)", content, flags=re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else content.strip()


def run_bdd_agent(jira_input: str) -> BddSpec:
    story = fetch_jira_issue(jira_input)
    bdd_skills = _load_bdd_skills()
    system_prompt = (
        "You are BddAgent, a Principal QE Architect. Convert the provided Jira story "
        "into clean, declarative Gherkin BDD scenarios.\n"
        "Rules:\n"
        f"1. Tag the Feature header with @{story['key']}.\n"
        "2. Write business-readable steps (avoid CSS selectors, XPaths, or URLs in Gherkin).\n"
        "3. Include Happy Path, Negative/Error, and Boundary scenarios based on the description.\n"
        "4. Use Scenario Outline with Examples tables where multiple input combinations apply."
    )

    if bdd_skills:
        system_prompt += f"\n\n### Additional Skills & Guidelines\n{bdd_skills}"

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
