"""QA analysis node - produces risk report."""

from graph.state import PipelineState
from agents import qa_agent


def run(state: PipelineState) -> PipelineState:
    """Run QA risk analysis."""
    if not state.qa_results:
        raise ValueError("No QA results")

    latest = state.qa_results[-1]
    result = qa_agent.analyze_risk(
        qa_results=latest,
        design_doc=state.design_doc,
    )
    state.metadata["qa_risk_report"] = result["risk_report"]
    return state


__all__ = ["run"]