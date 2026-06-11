"""FlowForge PostgreSQL Storage (Section 9)."""

import logging
from typing import Optional

import asyncpg

from config import settings

logger = logging.getLogger(__name__)


class AsyncPostgresDB:
    """Async PostgreSQL client with connection pool."""

    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self):
        """Connect to PostgreSQL."""
        if not settings.database_url:
            logger.warning("DATABASE_URL not set, skipping PostgreSQL")
            return

        self.pool = await asyncpg.create_pool(
            settings.database_url,
            min_size=2,
            max_size=10,
        )
        logger.info("Connected to PostgreSQL")

    async def close(self):
        """Close connection pool."""
        if self.pool:
            await self.pool.close()

    async def save_pipeline_run(self, state):
        """Save pipeline run."""
        # Would insert/update pipeline_runs table
        pass

    async def update_pipeline_run(self, pipeline_id: str, **kwargs):
        """Update pipeline run."""
        pass

    async def record_gate_decision(self, pipeline_id: str, gate_name: str, decision: str):
        """Record human gate decision."""
        pass

    async def add_audit_event(self, pipeline_id: str, event_type: str, event_data: dict):
        """Add audit log event."""
        pass

    async def get_pipeline_history(self, pipeline_id: str):
        """Get pipeline history."""
        return []

    async def record_agent_output(self, pipeline_id: str, stage: str, output: dict):
        """Record agent output."""
        pass

    async def list_pipeline_runs(self, limit: int = 20):
        """List recent pipeline runs."""
        return []


# Singleton
db = AsyncPostgresDB()


__all__ = ["AsyncPostgresDB", "db"]