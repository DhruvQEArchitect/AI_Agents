import os
import json
import requests
import sys
import re
from openai import OpenAI
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from helper import Helper

load_dotenv()


class PRReviewAgent:

    def __init__(self):
        self.github_token = (os.getenv("GITHUB_TOKEN") or "").strip()
        self.groq_api_key = (os.getenv("GROQ_API_KEY") or "").strip()
        self.model_path = (os.getenv("MODEL_PATH") or "qwen/qwen3.8-27b").strip()

        if not self.github_token:
            raise ValueError("Missing GITHUB_TOKEN environment variable.")
        if not self.groq_api_key:
            raise ValueError("Missing GROQ_API_KEY environment variable.")

        base_prompt = Helper.read_prompts(Helper.select_prompt("PRReviewerAgent.md"))
        pr_skills = self._load_pr_skills()
        self.system_prompt = (
            f"{base_prompt}\n\n### Additional Skills & Review Standards\n{pr_skills}"
            if pr_skills
            else base_prompt
        )

        self.github_headers = {
            "Authorization": f"Bearer {self.github_token}",
            "Accept": "application/vnd.github+json"
        }

        self.llm = OpenAI(
            api_key=self.groq_api_key,
            base_url="https://api.groq.com/openai/v1"
        )

    def _load_pr_skills(self) -> str:
        """Reads only the BddAgent section from AI_Agents/skills/pr_review-test-automation/skills.md."""
        skills_file = Path(__file__).parent.parent / "skills/pr_review-test-automation/SKILL.md"
        if not skills_file.exists():
            return ""

        content = skills_file.read_text(encoding="utf-8")
        # Extract only the '## BddAgent' section so other agents' rules don't waste tokens
        match = re.search(r"(##\s+pr_review.*?)(?=\n##\s+|\Z)", content, flags=re.DOTALL | re.IGNORECASE)
        return match.group(1).strip() if match else content.strip()

    def get_pr_files(self, owner: str, repo: str, pr_number: int):
        url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files"
        all_files = []
        page = 1

        while True:
            response = requests.get(
                url,
                headers=self.github_headers,
                params={"per_page": 100, "page": page},
                timeout=30
            )
            response.raise_for_status()
            batch = response.json()

            if not batch:
                break

            all_files.extend(batch)
            if len(batch) < 100:
                break
            page += 1

        return all_files

    def build_diff(self, files):
        diffs = []

        for file in files:
            patch = file.get("patch")

            if not patch:
                continue

            diffs.append(
                f"FILE: {file['filename']}\n"
                f"STATUS: {file.get('status', 'unknown')}\n"
                f"```diff\n{patch}\n```"
            )

        return "\n\n".join(diffs)

    def review_with_groq(self, diff_content):
        response = self.llm.chat.completions.create(
            model=self.model_path,
            temperature=0.1,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": self.system_prompt
                },
                {
                    "role": "user",
                    "content": diff_content
                }
            ]
        )

        return json.loads(response.choices[0].message.content)

    def format_review_comment(self, review):
        comment = "## 🤖 AI PR Review Report\n\n"

        comment += "### 📋 Summary\n"
        comment += f"{review.get('summary', 'No summary available.')}\n\n"

        issues = review.get("issues", [])

        comment += "### 🔍 Review Findings\n\n"

        if not issues:
            comment += "✅ No issues identified.\n\n"
        else:
            for index, issue in enumerate(issues, start=1):
                comment += f"#### Issue {index}\n\n"
                comment += f"**Severity:** {issue.get('severity', 'N/A')}\n\n"
                comment += f"**File:** `{issue.get('file', 'N/A')}`\n\n"
                comment += f"**Category:** {issue.get('category', 'N/A')}\n\n"
                comment += f"**Issue:** {issue.get('comment', 'N/A')}\n\n"
                comment += f"**Recommendation:** {issue.get('recommendation', 'N/A')}\n\n"
                comment += "---\n\n"

        comment += "### 🎯 Final Recommendation\n\n"

        recommendation = review.get("recommendation", "N/A")

        if recommendation == "APPROVE":
            comment += "✅ **Approve**"
        elif recommendation == "APPROVE_WITH_SUGGESTIONS":
            comment += "⚠️ **Approve with Suggestions**"
        elif recommendation == "REQUEST_CHANGES":
            comment += "❌ **Request Changes**"
        else:
            comment += recommendation

        comment += "\n\n---\n"
        comment += "*Generated by Groq-powered PR Review Agent.*"

        return comment

    def review_pr(
            self,
            owner: str,
            repo: str,
            pr_number: int,
            post_comments: bool = True
    ):
        print(f"Reviewing PR #{pr_number} in {owner}/{repo}")

        # Step 1: Fetch PR files
        files = self.get_pr_files(owner, repo, pr_number)
        print(f"Fetched {len(files)} changed file(s) from PR #{pr_number}.")

        # Step 2: Generate code diff
        diff_content = self.build_diff(files)

        if not diff_content:
            print(f"⚠️ No reviewable patch found across {len(files)} file(s).")
            review = {
                "summary": "No reviewable code changes found (e.g., empty commit or binary-only files).",
                "issues": [],
                "recommendation": "NOT_REVIEWED"
            }
            if post_comments:
                self.post_review(owner, repo, pr_number, review)
            return review

        # Step 3: Review with Groq
        print("Analyzing PR using Groq...")
        review = self.review_with_groq(diff_content)
        print("Code review completed!")

        # Step 4: Post review to GitHub
        if post_comments:
            print("Posting review comments to GitHub...")
            self.post_review(owner, repo, pr_number, review)

        # Step 5: Return review results
        return review

    def post_review(self, owner, repo, pr_number, review):
        url = f"https://api.github.com/repos/{owner}/{repo}/issues/{pr_number}/comments"

        review_text = self.format_review_comment(review)
        payload = {"body": review_text}

        response = requests.post(
            url,
            headers=self.github_headers,
            json=payload,
            timeout=30
        )

        response.raise_for_status()
        result = response.json()
        print("✅ Review posted successfully!")
        print("Comment URL:", result.get("html_url"))

        return result


if __name__ == "__main__":
    # Set working directory to the root AI_Agents folder so relative paths resolve cleanly
    os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

    agent = PRReviewAgent()

    target_repo = os.getenv("TARGET_REPO")
    if target_repo and "/" in target_repo:
        owner, repo = target_repo.split("/", 1)
    else:
        owner = os.getenv("GITHUB_OWNER")
        repo = os.getenv("GITHUB_REPO")

    pr_number = int(os.getenv("PR_NUMBER", 0))

    if not all([owner, repo, pr_number]):
        raise ValueError(
            "Missing required environment variables: TARGET_REPO (or GITHUB_OWNER/REPO) and PR_NUMBER."
        )

    review = agent.review_pr(
        owner=owner,
        repo=repo,
        pr_number=pr_number,
        post_comments=True
    )

    print("\n========== PR REVIEW ==========\n")
    print(json.dumps(review, indent=2))
