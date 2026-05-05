"""Design Architecture Agent - produces system design document."""

import json
from typing import Any

from agents.base_agent import call_model, strip_markdown_fences
from graph.state import DesignDoc


def design(user_stories, raw_requirements: str) -> dict[str, Any]:
    """Design system architecture.

    Returns:
        {"design_doc": DesignDoc}
    """
    system_prompt = _load_prompt("design.md")
    user_stories_text = "\n".join([f"- {s.title}: {s.description}" for s in user_stories])
    user_prompt = f"User Stories:\n{user_stories_text}\n\nRequirements:\n{raw_requirements}"

    result = call_model("design_architecture", system_prompt, user_prompt)
    parsed = json.loads(strip_markdown_fences(result["content"]))

    design_doc = DesignDoc(**parsed)

    return {"design_doc": design_doc}


def _load_prompt(name: str) -> str:
    """Load prompt from prompts/ directory."""
    from pathlib import Path

    prompt_file = Path(__file__).parent.parent / "prompts" / name
    if prompt_file.exists():
        return prompt_file.read_text()
    return ""


__all__ = ["design"]