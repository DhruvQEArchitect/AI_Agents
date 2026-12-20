import os
from pathlib import Path


def read_prompts(filename):
    data_folder = Path(__file__).parent.parent / "prompts"
    file_path = data_folder / filename

    try:
        return file_path.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        print(f"⚠️ Warning: Prompt file '{filename}' not found at {file_path}")
        return ""


def select_prompt(default_prompt=None):
    prompt = default_prompt or os.getenv("PROMPT_FILE")
    if prompt:
        return prompt

    user_input = input('Select agent: ')
    if user_input == "1":
        return "SeniorQA.md"
    if user_input == "2":
        return "BDDScripter.md"
    if user_input == "3":
        return "BDDScenarioWriter.md"
    if user_input == "4":
        return "PRReviewerAgent.md"
    return user_input
