import re
from pathlib import Path

SKILLS_DIR = Path(__file__).parent.resolve()


def parse_skill_file(skill_md_path: Path) -> dict:
    """Parses YAML frontmatter metadata and Markdown body from a SKILL.md file."""
    raw = skill_md_path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.DOTALL)
    if not match:
        return {
            "name": skill_md_path.parent.name,
            "description": "",
            "body": raw.strip(),
            "dir": skill_md_path.parent,
        }

    frontmatter, body = match.groups()
    meta = {}
    for line in frontmatter.splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()

    return {
        "name": meta.get("name", skill_md_path.parent.name),
        "description": meta.get("description", ""),
        "body": body.strip(),
        "dir": skill_md_path.parent,
    }


def list_available_skills() -> list[dict]:
    """Returns lightweight name + description metadata for all skills in AI_Agents/skills/."""
    results = []
    for skill_md in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        parsed = parse_skill_file(skill_md)
        results.append({
            "name": parsed["name"],
            "description": parsed["description"],
        })
    return results


def load_skill(skill_name: str) -> str:
    """Loads full SKILL.md instructions and any bundled templates/ files."""
    skill_md = SKILLS_DIR / skill_name / "SKILL.md"
    if not skill_md.exists():
        available = [s["name"] for s in list_available_skills()]
        raise FileNotFoundError(
            f"Skill '{skill_name}' not found in {SKILLS_DIR}. Available: {available}"
        )

    parsed = parse_skill_file(skill_md)
    sections = [f"## ACTIVE SKILL: {parsed['name']}\n{parsed['body']}"]

    templates_dir = parsed["dir"] / "templates"
    if templates_dir.exists():
        for tmpl in sorted(templates_dir.iterdir()):
            if tmpl.is_file():
                sections.append(
                    f"### BUNDLED TEMPLATE ({tmpl.name}):\n```\n{tmpl.read_text(encoding='utf-8')}\n```"
                )

    return "\n\n".join(sections)
