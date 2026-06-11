"""FlowForge Configuration - All environment variables via pydantic-settings."""

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class FlowForgeSettings(BaseSettings):
    """All configuration via environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Required - server crashes without these
    anthropic_api_key: str = Field(default="", description="Anthropic API key (sk-ant-...)")
    openai_api_key: str = Field(default="", description="OpenAI API key (sk-...)")
    api_key: str = Field(default="", description="Static API key for auth")

    # Optional - features degrade gracefully if absent
    database_url: str = Field(default="", description="PostgreSQL connection URL")
    redis_url: str = Field(default="", description="Redis connection URL")
    github_token: str = Field(default="", description="GitHub personal access token")
    github_org: str = Field(default="", description="GitHub organization")
    slack_bot_token: str = Field(default="", description="Slack bot token (xoxb-...)")
    slack_signing_secret: str = Field(default="", description="Slack signing secret")
    slack_approval_channel: str = Field(default="#flowforge-approvals", description="Slack channel for approvals")
    jira_url: str = Field(default="", description="Jira instance URL")
    jira_username: str = Field(default="", description="Jira username")
    jira_api_token: str = Field(default="", description="Jira API token")
    jira_project_key: str = Field(default="", description="Default Jira project key")
    notion_token: str = Field(default="", description="Notion integration token")
    notion_database_id: str = Field(default="", description="Notion database ID")
    datadog_api_key: str = Field(default="", description="Datadog API key")
    aws_access_key_id: str = Field(default="", description="AWS access key")
    aws_secret_access_key: str = Field(default="", description="AWS secret key")
    aws_region: str = Field(default="us-east-1", description="AWS region")
    s3_bucket: str = Field(default="flowforge-artifacts", description="S3 bucket for artifacts")
    langsmith_api_key: str = Field(default="", description="LangSmith API key")
    langchain_tracing_v2: bool = Field(default=False, description="Enable LangChain tracing")

    # Server configuration
    dashboard_origin: str = Field(default="http://localhost:5173", description="CORS origin for dashboard")
    max_qa_iterations: int = Field(default=3, description="Max self-healing QA iterations")
    pipeline_timeout_seconds: int = Field(default=3600, description="Pipeline timeout")
    env: str = Field(default="development", description="Environment")


@lru_cache
def get_settings() -> FlowForgeSettings:
    """Get cached settings instance."""
    return FlowForgeSettings()


settings = get_settings()