"""Design architecture node."""

from graph.state import PipelineState
from agents import design_agent


def run(state: PipelineState) -> PipelineState:
    """Run architecture design."""
    result = design_agent.design(
        user_stories=state.user_stories,
        raw_requirements=state.raw_requirements,
    )
    state.design_doc = result["design_doc"]
    return state


__all__ = ["run"]