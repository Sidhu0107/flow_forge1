"""Alembic migrations setup."""

import logging
from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import create_async_engine

from config import settings

logger = logging.getLogger(__name__)


def get_url():
    """Get database URL."""
    return settings.database_url.replace("postgresql+asyncpg", "postgresql")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    url = get_url()
    if not url:
        logger.warning("DATABASE_URL not set, skipping migration")
    else:
        engine = create_async_engine(url, poolclass=pool.NullPool)

        with engine.connect() as conn:
            context.configure(conn=conn, target_metadata=None)
            context.run_migrations()


# This would be the actual migration file
migration_sql = """
-- Pipeline runs table
CREATE TABLE IF NOT EXISTS pipeline_runs (
    id UUID PRIMARY KEY,
    project_id VARCHAR(36) UNIQUE,
    status VARCHAR(30),
    current_phase VARCHAR(30),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    cost_usd NUMERIC(10,4),
    metadata JSONB
);

-- Agent outputs table
CREATE TABLE IF NOT EXISTS agent_outputs (
    id UUID PRIMARY KEY,
    project_id VARCHAR(36) REFERENCES pipeline_runs(project_id),
    stage VARCHAR(50),
    model_id VARCHAR(100),
    tokens_in INTEGER,
    tokens_out INTEGER,
    cost_usd NUMERIC(10,6),
    latency_ms INTEGER,
    created_at TIMESTAMPTZ
);

-- Human decisions table
CREATE TABLE IF NOT EXISTS human_decisions (
    id UUID PRIMARY KEY,
    project_id VARCHAR(36) REFERENCES pipeline_runs(project_id),
    gate_name VARCHAR(50),
    decision VARCHAR(30),
    reviewer_id VARCHAR(200),
    notes TEXT,
    decided_at TIMESTAMPTZ
);

-- Audit log table
CREATE TABLE IF NOT EXISTS audit_log (
    id UUID PRIMARY KEY,
    project_id VARCHAR(36) REFERENCES pipeline_runs(project_id),
    event_type VARCHAR(80),
    event_data JSONB,
    created_at TIMESTAMPTZ
);
"""