"""Test generation node."""

from graph.state import PipelineState
from agents import test_agent


def run(state: PipelineState) -> PipelineState:
    """Run test generation (parallel with code_gen)."""
    if not state.design_doc:
        raise ValueError("No design_doc, must run design first")

    result = test_agent.generate(
        design_doc=state.design_doc,
        user_stories=state.user_stories,
    )
    state.test_cases = result["test_cases"]
    return state


__all__ = ["run"]