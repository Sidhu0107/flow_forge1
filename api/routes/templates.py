"""Templates API routes (Section 7)."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_templates():
    """List all 7 project templates (Section 7, Table 6)."""
    return {"templates": [
        {"id": "rest-api", "category": "Backend"},
        {"id": "web-application", "category": "Web"},
        {"id": "mobile-app", "category": "Mobile"},
        {"id": "authentication-system", "category": "Security"},
        {"id": "data-pipeline", "category": "Data"},
        {"id": "payment-integration", "category": "Fintech"},
        {"id": "admin-dashboard", "category": "Internal Tools"},
    ]}


@router.get("/{template_id}")
async def get_template(template_id: str):
    """Get template details."""
    # Would load from templates/*.json
    return {"id": template_id}


@router.post("/fill")
async def fill_template():
    """Render filled sections."""
    return {"content": ""}


__all__ = ["router"]