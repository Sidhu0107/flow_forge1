"""Merge build node - validates both code and test outputs."""

from graph.state import PipelineState


def run(state: PipelineState) -> PipelineState:
    """Fan-in: validate both outputs non-empty."""
    if not state.generated_files:
        raise ValueError("No generated files from code_gen")
    if not state.test_cases:
        raise ValueError("No test cases from test_gen")

    # Emit workspace_ready event
    state.metadata["workspace_ready"] = {
        "app_name": state.app_name,
        "repo": state.repo,
        "file_count": len(state.generated_files),
        "test_count": len(state.test_cases),
    }
    return state


__all__ = ["run"]