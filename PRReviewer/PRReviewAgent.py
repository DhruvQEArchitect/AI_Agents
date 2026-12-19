import os
import json
import requests
from openai import OpenAI
from dotenv import load_dotenv
from helper import Helper
load_dotenv()

class PRReviewAgent:

    def __init__(self):
        self.github_token = os.getenv("GITHUB_TOKEN")
        self.groq_api_key = os.getenv("GROQ_API_KEY")

        self.github_headers = {
            "Authorization": f"Bearer {self.github_token}",
            "Accept": "application/vnd.github+json"
        }

        self.llm = OpenAI(
            api_key=self.groq_api_key,
            base_url="https://api.groq.com/openai/v1"
        )

        self.system_prompt = Helper.read_prompts(Helper.select_prompt())

    def get_pr_files(self, owner: str, repo: str, pr_number: int):
        url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files"

        response = requests.get(
            url,
            headers=self.github_headers,
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    def build_diff(self, files):
        diffs = []

        for file in files:
            patch = file.get("patch")

            if not patch:
                continue

            diffs.append(
                f"""
    FILE: {file['filename']}
    """)
        return "\n\n".join(diffs)

    def review_with_groq(self, diff_content):
        response = self.llm.chat.completions.create(
            model=os.getenv("MODEL_PATH"),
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

    def review_pr(self, owner: str, repo: str, pr_number: int):
        print(f"Reviewing PR #{pr_number}")

        files = self.get_pr_files(owner, repo, pr_number)
        diff_content = self.build_diff(files)

        if not diff_content:
            return {
                "summary": "No reviewable changes found.",
                "issues": [],
                "recommendation": "APPROVE"
            }

        return self.review_with_groq(diff_content)

    def post_review(self, owner, repo, pr_number, review_text):
        url = f"https://api.github.com/repos/{owner}/{repo}/issues/{pr_number}/comments"

        payload = {
            "body": review_text
        }

        response = requests.post(
            url,
            headers=self.github_headers,
            json=payload,
            timeout=30
        )

        response.raise_for_status()


if __name__ == "__main__":
    agent = PRReviewAgent()

    review = agent.review_pr(
        owner=os.getenv("GITHUB_OWNER"),
        repo=os.getenv("GITHUB_REPO"),
        pr_number=1
    )

    print(json.dumps(review, indent=2))
