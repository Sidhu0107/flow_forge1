"""Pipeline List Page."""

import { useQuery } from "@tanstack/react-query"
import { Link } from "react-router-dom"
import { listPipelines } from "../api/client"


export default function PipelineList() {
  const { data: pipelines = [], isLoading } = useQuery({
    queryKey: ["pipelines"],
    queryFn: listPipelines,
  })

  if (isLoading) return <div className="text-gray-400">Loading...</div>

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Pipelines</h1>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4 mb-8">
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="text-3xl font-bold text-blue-400">{pipelines.length}</div>
          <div className="text-gray-400">Total</div>
        </div>
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="text-3xl font-bold text-yellow-400">0</div>
          <div className="text-gray-400">Running</div>
        </div>
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="text-3xl font-bold text-green-400">0</div>
          <div className="text-gray-400">Completed</div>
        </div>
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="text-3xl font-bold text-red-400">0</div>
          <div className="text-gray-400">Failed</div>
        </div>
      </div>

      {/* Pipeline Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {pipelines.length === 0 ? (
          <div className="col-span-full text-center py-12 text-gray-400">
            No pipelines yet.{" "}
            <Link to="/new" className="text-blue-400 hover:underline">
              Create one
            </Link>
          </div>
        ) : (
          pipelines.map((p) => (
            <Link
              key={p.id}
              to={`/pipeline/${p.id}`}
              className="bg-gray-800 rounded-lg p-4 hover:bg-gray-700"
            >
              <div className="font-bold">{p.app_name}</div>
              <div className="text-gray-400 text-sm">{p.repo}</div>
              <div className="mt-2 text-sm">{p.status}</div>
            </Link>
          ))
        )}
      </div>
    </div>
  )
}