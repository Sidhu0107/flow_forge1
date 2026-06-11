"""Test Generation Agent - writes test cases from spec."""

import json
from typing import Any

from agents.base_agent import call_model, strip_markdown_fences
from graph.state import DesignDoc, TestCase, UserStory


def generate(design_doc: DesignDoc, user_stories: list[UserStory]) -> dict[str, Any]:
    """Generate test cases from specification (not implementation).

    Returns:
        {"test_cases": list[TestCase]}
    """
    system_prompt = _load_prompt("tests.md")
    user_prompt = f"Design:\n{design_doc.summary}\n\nUser Stories: {user_stories}"

    result = call_model("test_generation", system_prompt, user_prompt)
    parsed = json.loads(strip_markdown_fences(result["content"]))

    test_cases = [TestCase(**t) for t in parsed.get("test_cases", [])]

    return {"test_cases": test_cases}


def _load_prompt(name: str) -> str:
    """Load prompt from prompts/ directory."""
    from pathlib import Path

    prompt_file = Path(__file__).parent.parent / "prompts" / name
    if prompt_file.exists():
        return prompt_file.read_text()
    return ""


__all__ = ["generate"]