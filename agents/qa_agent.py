"""QA Agent - debugs failing tests and produces risk reports."""

import json
from typing import Any

from agents.base_agent import call_model, strip_markdown_fences
from graph.state import DesignDoc, GeneratedFile, QAResults


def fix(failed_tests: list[dict], generated_files: list[GeneratedFile]) -> dict[str, Any]:
    """Fix failing tests.

    Returns:
        {"fixed_files": list[GeneratedFile]}
    """
    system_prompt = _load_prompt("qa_analysis.md")
    failed_text = "\n".join([str(t) for t in failed_tests])
    user_prompt = f"Failed tests:\n{failed_text}\n\nFiles: {[f.path for f in generated_files]}"

    result = call_model("qa_debug_fix", system_prompt, user_prompt)
    parsed = json.loads(strip_markdown_fences(result["content"]))

    fixed = [GeneratedFile(**f) for f in parsed.get("fixed_files", [])]

    return {"fixed_files": fixed}


def analyze_risk(qa_results: QAResults, design_doc: DesignDoc) -> dict[str, Any]:
    """Produce QA risk report.

    Returns:
        {"risk_report": dict}
    """
    system_prompt = _load_prompt("qa_report.md")
    user_prompt = f"QA Results: {qa_results}\n\nDesign: {design_doc.summary}"

    result = call_model("qa_risk_report", system_prompt, user_prompt)
    parsed = json.loads(strip_markdown_fences(result["content"]))

    return {"risk_report": parsed}


def _load_prompt(name: str) -> str:
    """Load prompt from prompts/ directory."""
    from pathlib import Path

    prompt_file = Path(__file__).parent.parent / "prompts" / name
    if prompt_file.exists():
        return prompt_file.read_text()
    return ""


__all__ = ["fix", "analyze_risk"]