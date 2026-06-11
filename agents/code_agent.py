"""Code Generation Agent - generates source code files."""

import json
from typing import Any

from agents.base_agent import call_model, strip_markdown_fences
from graph.state import DesignDoc, GeneratedFile, UserStory


def generate(design_doc: DesignDoc, user_stories: list[UserStory]) -> dict[str, Any]:
    """Generate source code.

    Returns:
        {"files": list[GeneratedFile]}
    """
    system_prompt = _load_prompt("code.md")
    user_prompt = f"Design:\n{design_doc.summary}\n\nComponents: {design_doc.components}"

    result = call_model("code_generation", system_prompt, user_prompt)
    parsed = json.loads(strip_markdown_fences(result["content"]))

    files = [GeneratedFile(**f) for f in parsed.get("files", [])]

    return {"files": files}


def _load_prompt(name: str) -> str:
    """Load prompt from prompts/ directory."""
    from pathlib import Path

    prompt_file = Path(__file__).parent.parent / "prompts" / name
    if prompt_file.exists():
        return prompt_file.read_text()
    return ""


__all__ = ["generate"]