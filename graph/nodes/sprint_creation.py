"""Sprint creation node (Jira integration)."""

import logging

from config import settings

logger = logging.getLogger(__name__)


def run(state: PipelineState) -> PipelineState:
    """Create Jira sprint if configured."""
    if not state.metadata.get("jira_project_key"):
        logger.info("No Jira project key, skipping sprint creation")
        return state

    # This would call Jira integration
    # integrations.jira.create_sprint(...)
    logger.info(f"Would create sprint for {state.metadata['jira_project_key']}")
    return state


__all__ = ["run"]