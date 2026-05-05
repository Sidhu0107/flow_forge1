"""Pipeline API routes (Section 7)."""

import asyncio
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import ValidationError

from config import settings
from graph.state import (
    ApprovalRequest,
    PipelineState,
    PipelineStartRequest,
    PipelineStatusResponse,
)
from storage import db

router = APIRouter()


# Active pipeline tasks
_active_tasks: dict[str, asyncio.Task] = {}


def verify_api_key(x_api_key: Optional[str] = Header(None)) -> str:
    """Verify API key."""
    if not settings.api_key:
        return "dev"
    if not x_api_key:
        raise HTTPException(status_code=401, detail="X-API-Key required")
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key


@router.post("/start")
async def start_pipeline(
    request: PipelineStartRequest,
    api_key: str = Depends(verify_api_key),
):
    """Start a new pipeline (Section 7, Table 4)."""
    # Validate request
    if not request.raw_text and not request.md_content and not request.jira_ticket_id:
        raise HTTPException(
            status_code=422,
            detail="At least one of raw_text, md_content, or jira_ticket_id required",
        )

    # Create state
    state = PipelineState(
        project_id=str(uuid.uuid4()),
        app_name=request.app_name,
        repo=request.repo,
        raw_requirements=request.raw_text or request.md_content or "",
    )

    # Start background task
    task = asyncio.create_task(run_pipeline(state))
    _active_tasks[state.project_id] = task

    return {"pipeline_id": state.project_id}


async def run_pipeline(state: PipelineState):
    """Run pipeline in background."""
    from graph.pipeline import pipeline as langgraph

    try:
        async for event in langgraph.astream(state):
            # Handle events
            pass
    except Exception as e:
        state.status = "failed"
        state.last_error = str(e)
    finally:
        if state.project_id in _active_tasks:
            del _active_tasks[state.project_id]


@router.get("/list")
async def list_pipelines(api_key: str = Depends(verify_api_key)):
    """List recent pipelines (Section 7, Table 4)."""
    # Get from checkpoint + DB
    return {"pipelines": []}


@router.get("/{pipeline_id}/status")
async def get_pipeline_status(
    pipeline_id: str,
    api_key: str = Depends(verify_api_key),
):
    """Get pipeline status (Section 7, Table 4)."""
    # Would load from checkpoint
    raise HTTPException(status_code=404, detail="Pipeline not found")


@router.get("/{pipeline_id}/review")
async def get_pipeline_review(
    pipeline_id: str,
    api_key: str = Depends(verify_api_key),
):
    """Get gate artifact (Section 7, Table 4)."""
    raise HTTPException(status_code=404, detail="Pipeline not found")


@router.get("/{pipeline_id}/history")
async def get_pipeline_history(
    pipeline_id: str,
    api_key: str = Depends(verify_api_key),
):
    """Get audit log (Section 7, Table 4)."""
    raise HTTPException(status_code=404, detail="Pipeline not found")


@router.post("/{pipeline_id}/stop")
async def stop_pipeline(
    pipeline_id: str,
    api_key: str = Depends(verify_api_key),
):
    """Stop a running pipeline (Section 7, Table 4)."""
    if pipeline_id in _active_tasks:
        _active_tasks[pipeline_id].cancel()
        del _active_tasks[pipeline_id]
        return {"status": "cancelled"}

    raise HTTPException(status_code=404, detail="Pipeline not found")


__all__ = ["router"]