# PRReviewAgent

An automated AI agent designed to analyze GitHub Pull Requests, review code changes, and automatically post actionable
review comments directly on the PR.

## 📁 Project Structure

```text
PRReviewer/
├── .env                # Environment variables and API keys
├── PRReviewAgent.py    # Core agent logic for fetching diffs and posting PR comments
└── README.md           # Project documentation
```

## ✨ Features

```text
Automated Diff Analysis: Inspects modified files and code changes within a pull request.

Actionable Feedback: Identifies potential bugs, code quality issues, and improvement opportunities.

GitHub Integration: Automatically posts generated review comments directly onto the target Pull Request.
```

## 🛠️ Prerequisites

```text 
Python 3.9+

A GitHub Personal Access Token (PAT) with repo / pull_request permissions

An LLM API Key (e.g., OpenAI, Gemini, Anthropic)
```

## 🚀 Setup & Installation

```text 
Clone the repository:
```

```Bash
git clone [https://github.com/DhruvQEArchitect/AI_Agents.git](https://github.com/DhruvQEArchitect/AI_Agents.git)
cd AI_Agents/PRReviewer
Install dependencies:
(Uses the root requirements.txt)
```

```Bash
pip install -r ../requirements.txt
```

```text
Configure environment variables:
Update the .env file in the PRReviewer directory with your credentials:
GITHUB_TOKEN=your_github_personal_access_token
LLM_API_KEY=your_llm_api_key
REPO_NAME=DhruvQEArchitect/AI_Agents
```

## 💻 Usage

```text 
Run the agent script against a target Pull Request:
```

```Bash
python PRReviewAgent.py
(Note: Depending on your implementation in PRReviewAgent.py or .github workflows, this can also be triggered automatically via GitHub Actions on pull_request events.)
```

## 🔒 Security Note

```text 
Ensure .env is listed in your root .gitignore file before pushing updates so sensitive API keys and GitHub tokens are not exposed in version control.
```