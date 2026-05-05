"""FlowForge pytest fixtures."""

import pytest


@pytest.fixture
def mock_state():
    """Mock PipelineState."""
    from graph.state import PipelineState, UserStory

    return PipelineState(
        project_id="test-123",
        app_name="test-app",
        repo="testorg/test-repo",
        raw_requirements="Build a login API",
        user_stories=[
            UserStory(
                id="story-1",
                title="User login",
                description="As a user, I can log in",
                acceptance_criteria=["Valid credentials work"],
                priority="high",
                story_points=3,
            )
        ],
    )


@pytest.fixture
def mock_agents(monkeypatch):
    """Mock agent calls."""
    def mock_call_model(task, system, user):
        return {"content": '{"user_stories": []}', "tokens_in": 100, "tokens_out": 50, "cost_usd": 0.001}

    monkeypatch.setattr("agents.base_agent.call_model", mock_call_model)


__all__ = ["mock_state", "mock_agents"]