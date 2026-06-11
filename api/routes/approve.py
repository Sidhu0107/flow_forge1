"""Approval API routes (Section 7)."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Header

from config import settings
from graph.state import ApprovalDecision, ApprovalRequest, HumanApproval

router = APIRouter()


def verify_api_key(x_api_key: Optional[str] = Header(None)) -> str:
    """Verify API key."""
    if not settings.api_key:
        return "dev"
    if not x_api_key:
        raise HTTPException(status_code=401, detail="X-API-Key required")
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key


@router.post("/approve")
async def approve_gate(
    request: ApprovalRequest,
    api_key: str = Depends(verify_api_key),
):
    """Approve/reject a gate (Section 7, Table 5)."""
    # Would load state and validate gate
    # Then call graph.aupdate_state() to resume
    return {"status": "approved"}


@router.post("/slack-callback")
async def slack_callback():
    """Slack interactive callback (Section 7, Table 5)."""
    # Would verify HMAC
    # Route to approval logic
    return {"ok": True}


__all__ = ["router"]