"""FlowForge Main Entry Point."""

import uvicorn
from api.server import app
from config import settings


def main():
    """Run the FlowForge server."""
    uvicorn.run(
        "api.server:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.env == "development",
        log_level=settings.env.lower(),
    )


if __name__ == "__main__":
    main()