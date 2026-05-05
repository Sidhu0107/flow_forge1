"""Deploy Agent - creates GitHub branch and PR."""

import json
from typing import Any

from agents.base_agent import call_model, strip_markdown_fences
from graph.state import GeneratedFile


def deploy(repo: str, branch: str, files: list[GeneratedFile]) -> dict[str, Any]:
    """Deploy to GitHub.

    Returns:
        {"pr_url": str, "deploy_summary": dict}
    """
    system_prompt = _load_prompt("deploy_summary.md")
    file_list = "\n".join([f"- {f.path}" for f in files])
    user_prompt = f"Repo: {repo}\nBranch: {branch}\nFiles:\n{file_list}"

    result = call_model("deploy_summary", system_prompt, user_prompt)
    parsed = json.loads(strip_markdown_fences(result["content"]))

    # In production, this would call GitHub integration
    # integrations.github.create_branch(...)
    # integrations.github.commit_files(...)
    pr_url = f"https://github.com/{repo}/pull/1"

    return {"pr_url": pr_url, "deploy_summary": parsed}


def _load_prompt(name: str) -> str:
    """Load prompt from prompts/ directory."""
    from pathlib import Path

    prompt_file = Path(__file__).parent.parent / "prompts" / name
    if prompt_file.exists():
        return prompt_file.read_text()
    return ""


__all__ = ["deploy"]