"""Code generation node."""

from graph.state import PipelineState
from agents import code_agent


def run(state: PipelineState) -> PipelineState:
    """Run code generation."""
    if not state.design_doc:
        raise ValueError("No design_doc, must run design first")

    result = code_agent.generate(
        design_doc=state.design_doc,
        user_stories=state.user_stories,
    )
    state.generated_files = result["files"]
    return state


__all__ = ["run"]