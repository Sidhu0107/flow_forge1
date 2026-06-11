"""Pipeline Detail Page."""

import { useParams, Link } from "react-router-dom"
import { useQuery } from "@tanstack/react-query"
import { getPipelineStatus, stopPipeline } from "../api/client"


export default function PipelineDetail() {
  const { id } = useParams()
  const { data: status, isLoading } = useQuery({
    queryKey: ["pipeline", id],
    queryFn: () => getPipelineStatus(id),
  })

  if (isLoading) return <div>Loading...</div>
  if (!status) return <div>Pipeline not found</div>

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">{status.app_name}</h1>
        <button
          onClick={() => stopPipeline(id)}
          className="bg-red-600 px-4 py-2 rounded"
        >
          Stop
        </button>
      </div>

      {/* Error Banner */}
      {status.status === "failed" && (
        <div className="bg-red-900 border border-red-700 rounded-lg p-4 mb-6">
          <div className="font-bold text-red-400">
            {status.error_message || "Pipeline failed"}
          </div>
          {status.failed_stage && (
            <div className="text-gray-400">Stage: {status.failed_stage}</div>
          )}
        </div>
      )}

      {/* Phase Timeline */}
      <div className="bg-gray-800 rounded-lg p-6 mb-6">
        <h2 className="font-bold mb-4">Phase</h2>
        <div className="flex items-center space-x-4">
          {["requirements", "design", "build", "qa", "deploy"].map((phase) => {
            const isActive = status.phase === phase
            const isComplete = status.phase !== phase &&
              ["requirements", "design", "build", "qa", "deploy"].indexOf(status.phase) >
              ["requirements", "design", "build", "qa", "deploy"].indexOf(phase)
            return (
              <div
                key={phase}
                className={`px-4 py-2 rounded ${
                  isActive ? "bg-blue-600" : isComplete ? "bg-green-600" : "bg-gray-700"
                }`}
              >
                {phase}
              </div>
            )
          })}
        </div>
      </div>

      {/* Cost Table */}
      <div className="bg-gray-800 rounded-lg p-6 mb-6">
        <h2 className="font-bold mb-4">Cost</h2>
        <div className="text-2xl">${status.total_cost_usd?.toFixed(4)}</div>
      </div>

      {/* Gate Decision Cards */}
      {["gate_requirements", "gate_design", "gate_build", "gate_qa"].map((gate) => (
        <div key={gate} className="bg-gray-800 rounded-lg p-6 mb-4">
          <h3 className="font-bold mb-2">{gate}</h3>
          <div className="text-gray-400">
            {status.human_approvals?.[gate]?.decision || "pending"}
          </div>
          {status.status === "awaiting_approval" && status.awaiting_gate === gate && (
            <Link
              to={`/pipeline/${id}/review`}
              className="bg-blue-600 px-4 py-2 rounded inline-block mt-2"
            >
              Review
            </Link>
          )}
        </div>
      ))}

      {/* Tabs */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h2 className="font-bold mb-4">Overview</h2>
        <div className="text-gray-400">No data yet</div>
      </div>
    </div>
  )
}