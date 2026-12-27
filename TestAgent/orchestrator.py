import argparse
import subprocess
from TestAgent.bdd_agent import run_bdd_agent
from TestAgent.test_implementer import run_conductor
from TestAgent.unit_test_agent import run_unit_test_agent


def create_git_branch(jira_key: str) -> str:
    branch_name = f"feat/tests-{jira_key.lower()}"
    subprocess.run(["git", "checkout", "-b", branch_name], check=True)
    return branch_name


def main():
    parser = argparse.ArgumentParser(description="Jira-driven Test Generation Agents")
    parser.add_argument("jira_id", help="Jira key (e.g., PROJ-101) or full URL")
    parser.add_argument(
        "--mode",
        choices=["bdd", "unit", "all"],
        default="all",
        help="Run BDD agent, UnitTestAgent, or both",
    )
    parser.add_argument(
        "--stack",
        default="Java 17 + Cucumber + Playwright / RestAssured",
        help="Target framework / tech stack",
    )
    parser.add_argument(
        "--no-branch",
        action="store_true",
        help="Skip creating a new Git branch before writing files",
    )
    args = parser.parse_args()

    if args.mode in ("bdd", "all"):
        print(f"[1/2] BddAgent reading Jira '{args.jira_id}'...")
        bdd_spec = run_bdd_agent(args.jira_id)
        print(f"  -> Generated Gherkin: {bdd_spec.feature_filename}")

        if not args.no_branch:
            branch = create_git_branch(bdd_spec.jira_key)
            print(f"  -> Switched to branch: {branch}")

        print("[2/2] Conductor implementing step definitions...")
        bdd_out = run_conductor(bdd_spec, tech_stack=args.stack)
        print(f"  -> Saved feature: {bdd_out.feature_file_path}")
        print(f"  -> Saved steps:   {bdd_out.step_def_file_path}")

    if args.mode in ("unit", "all"):
        print(f"[UnitTestAgent] Generating developer unit tests for '{args.jira_id}'...")
        unit_out = run_unit_test_agent(args.jira_id, tech_stack=args.stack)
        print(f"  -> Saved unit tests: {unit_out.test_file_path}")


if __name__ == "__main__":
    main()
