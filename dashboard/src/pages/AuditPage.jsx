"""Audit Page."""

import { useParams } from "react-router-dom"
import { useQuery } from "@tanstack/react-query"
import { getPipelineHistory } from "../api/client"


export default function AuditPage() {
  const { id } = useParams()
  const { data: history = [], isLoading } = useQuery({
    queryKey: ["history", id],
    queryFn: () => getPipelineHistory(id),
  })

  if (isLoading) return <div>Loading...</div>

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Audit Log</h1>

      <div className="space-y-4">
        {history.length === 0 ? (
          <div className="text-gray-400">No events yet</div>
        ) : (
          history.map((event) => (
            <div key={event.id} className="bg-gray-800 rounded-lg p-4">
              <div className="flex items-center space-x-2">
                <span className="text-blue-400">{event.event_type}</span>
                <span className="text-gray-400 text-sm">
                  {new Date(event.created_at).toLocaleString()}
                </span>
              </div>
              <pre className="mt-2 text-gray-400 text-sm">
                {JSON.stringify(event.event_data, null, 2)}
              </pre>
            </div>
          ))
        )}
      </div>
    </div>
  )
}