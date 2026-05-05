"""Deploy node - creates GitHub PR."""

from graph.state import PipelineState, PipelinePhase
from agents import deploy_agent
from config import settings


def run(state: PipelineState) -> PipelineState:
    """Deploy to GitHub - create PR."""
    if not state.repo or "/" not in state.repo:
        raise ValueError("Invalid repo format")

    state.current_phase = PipelinePhase.DEPLOY
    state.branch_name = f"flowforge/{state.app_name}-{state.project_id[:8]}"

    # Get all files (generated + developer edits)
    all_files = state.generated_files + state.developer_files

    # Deploy via GitHub integration
    result = deploy_agent.deploy(
        repo=state.repo,
        branch=state.branch_name,
        files=all_files,
    )

    state.pr_url = result.get("pr_url", "")
    state.deploy_summary = result.get("deploy_summary", {})
    return state


__all__ = ["run"]