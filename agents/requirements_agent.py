"""Requirements Agent - analyzes raw requirements into user stories."""

import json
from typing import Any

from agents.base_agent import call_model, strip_markdown_fences
from graph.state import UserStory


def analyze(raw_requirements: str) -> dict[str, Any]:
    """Analyze requirements into UserStory[].

    Returns:
        {"user_stories": list[UserStory], "confidence": float, "gaps_found": list[str]}
    """
    system_prompt = _load_prompt("requirements.md")
    user_prompt = f"Analyze these requirements:\n\n{raw_requirements}"

    result = call_model("requirements_analysis", system_prompt, user_prompt)
    content = result["content"]

    # Parse JSON from response
    parsed = json.loads(strip_markdown_fences(content))

    user_stories = [UserStory(**s) for s in parsed.get("user_stories", [])]

    return {
        "user_stories": user_stories,
        "confidence": parsed.get("confidence", 0.8),
        "gaps_found": parsed.get("gaps_found", []),
    }


def _load_prompt(name: str) -> str:
    """Load prompt from prompts/ directory."""
    from pathlib import Path

    prompt_file = Path(__file__).parent.parent / "prompts" / name
    if prompt_file.exists():
        return prompt_file.read_text()
    return ""


__all__ = ["analyze"]