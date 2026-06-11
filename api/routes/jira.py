"""Jira API routes (Section 7)."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/ticket/{key}")
async def get_ticket(key: str):
    """Get Jira ticket (Section 7, Table 7)."""
    return {"key": key, "summary": ""}


@router.get("/search")
async def search_tickets(q: str):
    """Search Jira tickets."""
    return {"tickets": []}


__all__ = ["router"]