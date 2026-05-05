"""Requirements analysis node."""

from graph.state import PipelineState, UserStory
from agents import requirements_agent


def run(state: PipelineState) -> PipelineState:
    """Run requirements analysis."""
    # Call requirements agent
    result = requirements_agent.analyze(state.raw_requirements)
    state.user_stories = result["user_stories"]
    state.requirements_iteration += 1
    return state


__all__ = ["run"]