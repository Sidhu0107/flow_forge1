"""QA fix node - self-healing."""

from graph.state import PipelineState, GeneratedFile
from agents import qa_agent


def run(state: PipelineState) -> PipelineState:
    """Self-healing QA fix."""
    if not state.qa_results:
        raise ValueError("No QA results")

    latest = state.qa_results[-1]

    result = qa_agent.fix(
        failed_tests=latest.failed_test_details,
        generated_files=state.generated_files,
    )

    # Merge fixes by path
    fixes_by_path = {f.path: f for f in result.get("fixed_files", [])}
    for gf in state.generated_files:
        if gf.path in fixes_by_path:
            gf.content = fixes_by_path[gf.path].content

    return state


__all__ = ["run"]