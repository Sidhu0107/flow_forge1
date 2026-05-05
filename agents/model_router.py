"""FlowForge Model Router - ONLY file that knows model names (Section 5).

All model configuration lives here. Use task keys everywhere else.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class TaskModel:
    """Model configuration for a task."""

    provider: str  # anthropic | openai
    model_id: str
    max_tokens: int
    temperature: float


# =============================================================================
# Task Model Map (Section 5)
# =============================================================================

TASK_MODEL_MAP = {
    "requirements_analysis": TaskModel(
        provider="anthropic",
        model_id="claude-opus-4-5",
        max_tokens=8192,
        temperature=0.3,
    ),
    "design_architecture": TaskModel(
        provider="openai",
        model_id="o3",
        max_tokens=8192,
        temperature=0.2,
    ),
    "code_generation": TaskModel(
        provider="openai",
        model_id="gpt-4o",
        max_tokens=12000,
        temperature=0.1,
    ),
    "code_scaffolding": TaskModel(
        provider="openai",
        model_id="gpt-4o",
        max_tokens=12000,
        temperature=0.1,
    ),
    "test_generation": TaskModel(
        provider="anthropic",
        model_id="claude-sonnet-4-5",
        max_tokens=8192,
        temperature=0.1,
    ),
    "qa_debug_fix": TaskModel(
        provider="anthropic",
        model_id="claude-sonnet-4-5",
        max_tokens=8192,
        temperature=0.1,
    ),
    "qa_risk_report": TaskModel(
        provider="anthropic",
        model_id="claude-opus-4-5",
        max_tokens=4096,
        temperature=0.2,
    ),
    "security_classify": TaskModel(
        provider="anthropic",
        model_id="claude-haiku-4-5-20251001",
        max_tokens=2048,
        temperature=0.0,
    ),
    "pr_summary": TaskModel(
        provider="anthropic",
        model_id="claude-haiku-4-5-20251001",
        max_tokens=2048,
        temperature=0.3,
    ),
    "deploy_summary": TaskModel(
        provider="anthropic",
        model_id="claude-haiku-4-5-20251001",
        max_tokens=2048,
        temperature=0.3,
    ),
    "template_parsing": TaskModel(
        provider="anthropic",
        model_id="claude-haiku-4-5-20251001",
        max_tokens=2048,
        temperature=0.0,
    ),
}


# =============================================================================
# Router
# =============================================================================


def get_model(task: str) -> TaskModel:
    """Get model configuration for a task."""
    if task not in TASK_MODEL_MAP:
        raise ValueError(f"Unknown task: {task}")
    return TASK_MODEL_MAP[task]


def list_tasks() -> list[str]:
    """List all available tasks."""
    return list(TASK_MODEL_MAP.keys())


__all__ = ["TaskModel", "get_model", "list_tasks", "TASK_MODEL_MAP"]