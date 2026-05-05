"""FlowForge FastAPI Server."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Server lifecycle."""
    logger.info("Starting FlowForge server...")
    # Startup: SQLite -> PostgreSQL -> Redis -> S3
    yield
    # Shutdown
    logger.info("Shutting down FlowForge server...")


# Create app
app = FastAPI(
    title="FlowForge",
    description="AI-Native Product Engineering Platform",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.dashboard_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Import routes
from api.routes import approve, jira, pipeline, templates

app.include_router(pipeline.router, prefix="/pipeline", tags=["pipeline"])
app.include_router(approve.router, prefix="/pipeline", tags=["approve"])
app.include_router(templates.router, prefix="/templates", tags=["templates"])
app.include_router(jira.router, prefix="/jira", tags=["jira"])


# Health check
@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}


# Root
@app.get("/")
async def root():
    """Root endpoint."""
    return {"name": "FlowForge", "version": "0.1.0"}


__all__ = ["app"]