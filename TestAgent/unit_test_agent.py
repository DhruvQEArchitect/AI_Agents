import glob
import os
from pathlib import Path
from openai import OpenAI
from TestAgent.jira_client import fetch_jira_issue
from TestAgent.models import UnitTestOutput

from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)


def collect_code_context(
        source_dir: str,
        unit_test_dir: str,
        keywords: list[str],
        max_files: int = 8,
) -> str:
    """Finds relevant source files matching Jira keywords plus sample existing unit tests."""
    matched_sources = []
    sample_tests = []
    lower_keywords = [k.lower() for k in keywords if len(k) > 3]

    # 1. Scan production source files relevant to the Jira story
    if os.path.exists(source_dir):
        for filepath in glob.glob(f"{source_dir}/**/*", recursive=True):
            if os.path.isfile(filepath) and filepath.endswith((".java", ".py", ".ts", ".js")):
                content = Path(filepath).read_text(encoding="utf-8")
                if any(kw in filepath.lower() or kw in content.lower() for kw in lower_keywords):
                    matched_sources.append(f"### SOURCE FILE: {filepath}\n{content[:4000]}")
                    if len(matched_sources) >= max_files:
                        break

    # 2. Grab up to 2 existing unit tests as style/mocking templates
    if os.path.exists(unit_test_dir):
        for filepath in glob.glob(f"{unit_test_dir}/**/*", recursive=True):
            if os.path.isfile(filepath) and any(
                    tag in os.path.basename(filepath).lower() for tag in ("test", "spec")
            ):
                content = Path(filepath).read_text(encoding="utf-8")
                sample_tests.append(f"### EXISTING UNIT TEST TEMPLATE: {filepath}\n{content[:3000]}")
                if len(sample_tests) >= 2:
                    break

    return "\n\n".join(matched_sources + sample_tests) or "No matching source files found."


def run_unit_test_agent(
        jira_input: str,
        source_dir: str = "src/main/java",
        unit_test_dir: str = "src/test/java",
        unit_tech_stack: str = "Java 17 + JUnit 5 + Mockito + AssertJ",
) -> UnitTestOutput:
    story = fetch_jira_issue(jira_input)

    # Extract keywords from summary & labels to locate relevant source classes
    keywords = story["summary"].split() + story["labels"]
    code_context = collect_code_context(source_dir, unit_test_dir, keywords)

    system_prompt = (
        f"You are UnitTestAgent, a Staff Software Engineer specializing in {unit_tech_stack}.\n"
        "Given a Jira story and the repository's source code + existing unit test templates:\n"
        "1. Identify the exact class/module responsible for the Jira requirement.\n"
        "2. Write isolated, fast unit tests covering happy paths, null/empty inputs, boundary values, and thrown exceptions.\n"
        "3. Mock external dependencies (DBs, HTTP clients, services) using the same framework conventions shown in EXISTING UNIT TEST TEMPLATE.\n"
        "4. Never invent methods or imports that do not exist in SOURCE FILE."
    )

    user_prompt = (
        f"Jira Key: {story['key']}\n"
        f"Summary: {story['summary']}\n"
        f"Description & Acceptance Criteria:\n{story['description']}\n\n"
        f"--- REPOSITORY SOURCE & TEST TEMPLATES ---\n{code_context}"
    )

    completion = client.beta.chat.completions.parse(
        model=(os.getenv("MODEL_PATH") or "qwen/qwen3.8-27b").strip(),
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format=UnitTestOutput,
    )
    result = completion.choices[0].message.parsed

    # Write the generated unit test file to disk
    out_path = Path(result.test_file_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(result.unit_test_code, encoding="utf-8")

    return result
