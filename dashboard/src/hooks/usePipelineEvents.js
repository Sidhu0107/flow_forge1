"""React component hooks."""

import { useEffect, useState } from "react"
import { useStore } from "../store"


export function usePipelineEvents(pipelineId) {
  const [events, setEvents] = useState([])
  const [connected, setConnected] = useState(false)
  const wsRef = { current: null }

  useEffect(() => {
    const state = useStore.getState()
    if (!state.apiKey) return

    // Would connect to WebSocket
    // wsRef.current = new WebSocket(`ws://localhost:8000/ws/pipeline/${pipelineId}?token=${state.apiKey}`)

    setConnected(true)

    return () => {
      // Cleanup
      setConnected(false)
    }
  }, [pipelineId])

  return { events, connected }
}


# WebSocket hook that would be used in the dashboard
export function useWebSocket(url, onMessage) {
  const [ws, setWs] = useState(null)

  useEffect(() => {
    if (!url) return

    const ws = new WebSocket(url)

    ws.onmessage = (e) => {
      onMessage(JSON.parse(e.data))
    }

    setWs(ws)

    return () => ws.close()
  }, [url])

  return ws
}