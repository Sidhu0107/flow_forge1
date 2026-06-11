"""FlowForge WebSocket Server (Section 8)."""

import asyncio
import json
from typing import Any, Optional

from fastapi import WebSocket, WebSocketDisconnect


class ConnectionManager:
    """WebSocket connection manager with 50-event buffer."""

    def __init__(self):
        self.active: dict[str, set[WebSocket]] = {}
        self.buffers: dict[str, list[dict]] = {}

    async def connect(self, websocket: WebSocket, pipeline_id: str):
        """Connect to pipeline WebSocket."""
        await websocket.accept()

        if pipeline_id not in self.active:
            self.active[pipeline_id] = set()
            self.buffers[pipeline_id] = []

        self.active[pipeline_id].add(websocket)

    def disconnect(self, websocket: WebSocket, pipeline_id: str):
        """Disconnect from pipeline."""
        if pipeline_id in self.active:
            self.active[pipeline_id].discard(websocket)

    async def send(self, pipeline_id: str, event: dict[str, Any]):
        """Send event to all clients."""
        # Buffer
        if pipeline_id in self.buffers:
            self.buffers[pipeline_id].append(event)
            if len(self.buffers[pipeline_id]) > 50:
                self.buffers[pipeline_id] = self.buffers[pipeline_id][-50:]

        # Send to all
        if pipeline_id in self.active:
            for ws in self.active[pipeline_id]:
                try:
                    await ws.send_json(event)
                except Exception:
                    pass

    async def replay(self, websocket: WebSocket, pipeline_id: str):
        """Replay last 50 events."""
        if pipeline_id in self.buffers:
            for event in self.buffers[pipeline_id]:
                await websocket.send_json(event)


# Singleton
manager = ConnectionManager()


__all__ = ["ConnectionManager", "manager"]