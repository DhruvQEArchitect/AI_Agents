import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

JIRA_URL = os.environ["JIRA_BASE_URL"].rstrip("/")
JIRA_EMAIL = os.environ["JIRA_EMAIL"]
JIRA_TOKEN = os.environ["JIRA_API_TOKEN"]


def extract_jira_key(jira_input: str) -> str:
    """Accepts 'PROJ-123' or 'https://org.atlassian.net/browse/PROJ-123'."""
    match = re.search(r"([A-Z][A-Z0-9]+-\d+)", jira_input.strip().upper())
    if not match:
        raise ValueError(f"Invalid Jira ID or URL: {jira_input}")
    return match.group(1)


def _flatten_adf(node) -> str:
    """Recursively extracts plain text from Jira Atlassian Document Format JSON."""
    if not node:
        return ""
    if isinstance(node, str):
        return node
    if isinstance(node, dict):
        if node.get("type") == "text":
            return node.get("text", "")
        parts = [_flatten_adf(child) for child in node.get("content", [])]
        sep = "\n" if node.get("type") in {"paragraph", "bulletList", "orderedList", "listItem"} else ""
        return sep.join(p for p in parts if p)
    if isinstance(node, list):
        return "\n".join(_flatten_adf(item) for item in node if item)
    return ""


def fetch_jira_issue(jira_input: str) -> dict:
    """Fetches summary, flattened description, and labels from Jira."""
    key = extract_jira_key(jira_input)
    resp = requests.get(
        f"{JIRA_URL}/rest/api/3/issue/{key}",
        params={"fields": "summary,description,issuetype,labels"},
        auth=(JIRA_EMAIL, JIRA_TOKEN),
        headers={"Accept": "application/json"},
        timeout=15,
    )
    resp.raise_for_status()
    fields = resp.json()["fields"]

    return {
        "key": key,
        "issue_type": fields.get("issuetype", {}).get("name", "Story"),
        "summary": fields.get("summary", ""),
        "description": _flatten_adf(fields.get("description")),
        "labels": fields.get("labels", []),
    }
