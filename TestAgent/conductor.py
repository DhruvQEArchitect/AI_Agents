import glob
import os
from pathlib import Path
from openai import OpenAI
from TestAgent.models import BddSpec, ConductorOutput
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)


def scan_repo_context(steps_dir: str, pages_dir: str) -> str:
    """Collects existing step definitions and Page Object signatures for context."""
    context_blocks = []

    for label, directory in [("EXISTING STEP DEFINITIONS", steps_dir), ("EXISTING PAGE OBJECTS", pages_dir)]:
        if not os.path.exists(directory):
            continue
        for filepath in glob.glob(f"{directory}/**/*", recursive=True):
            if os.path.isfile(filepath) and filepath.endswith((".java", ".py", ".ts")):
                code = Path(filepath).read_text(encoding="utf-8")
                context_blocks.append(f"### {label}: {filepath}\n{code[:3500]}")

    return "\n\n".join(context_blocks) if context_blocks else "No existing files found."


def run_conductor(
        spec: BddSpec,
        features_dir: str = "src/test/resources/features",
        steps_dir: str = "src/test/java/stepdefinitions",
        pages_dir: str = "src/test/java/pages",
        tech_stack: str = "Java 17 + Cucumber + Playwright / RestAssured",
) -> ConductorOutput:
    repo_context = scan_repo_context(steps_dir, pages_dir)

    system_prompt = (
        f"You are Conductor, a Senior SDET working in {tech_stack}.\n"
        "Given a Gherkin BddSpec and the repository's existing step definitions and Page Objects:\n"
        "1. Do NOT recreate steps that already exist in EXISTING STEP DEFINITIONS.\n"
        "2. Implement only the missing steps using the exact package structure, imports, and Page Objects in the repo.\n"
        "3. Ensure the generated step definition file compiles cleanly without placeholder TODOs."
    )

    user_prompt = (
        f"Target Feature Directory: {features_dir}\n"
        f"Target Steps Directory: {steps_dir}\n"
        f"Feature Filename: {spec.feature_filename}\n\n"
        f"--- GHERKIN SPEC ---\n{spec.gherkin_content}\n\n"
        f"--- REPOSITORY CONTEXT ---\n{repo_context}"
    )

    completion = client.beta.chat.completions.parse(
        model=(os.getenv("MODEL_PATH") or "qwen/qwen3.8-27b").strip(),
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format=ConductorOutput,
    )
    result = completion.choices[0].message.parsed

    # Write the .feature file to disk
    feature_path = Path(result.feature_file_path)
    feature_path.parent.mkdir(parents=True, exist_ok=True)
    feature_path.write_text(spec.gherkin_content, encoding="utf-8")

    # Write the step definition code to disk
    step_path = Path(result.step_def_file_path)
    step_path.parent.mkdir(parents=True, exist_ok=True)
    step_path.write_text(result.step_def_code, encoding="utf-8")

    return result
