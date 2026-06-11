"""Review Page for gate artifact review."""

import { useParams, useNavigate } from "react-router-dom"
import { useState } from "react"
import { useMutation } from "@tanstack/react-query"
import { getPipelineReview, approveGate } from "../api/client"


export default function ReviewPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { data: artifact, isLoading } = useQuery({
    queryKey: ["review", id],
    queryFn: () => getPipelineReview(id),
  })
  const [notes, setNotes] = useState("")
  const mutation = useMutation({
    mutationFn: (data) => approveGate(id, data),
    onSuccess: () => navigate(`/pipeline/${id}`),
  })

  if (isLoading) return <div>Loading...</div>

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Review</h1>

      <div className="bg-gray-800 rounded-lg p-6">
        <pre className="whitespace-pre-wrap">{JSON.stringify(artifact, null, 2)}</pre>
      </div>

      <div className="mt-6">
        <textarea
          className="w-full bg-gray-800 rounded p-4 text-white"
          rows={4}
          placeholder="Notes (optional)"
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
        />
      </div>

      <div className="flex space-x-4 mt-4">
        <button
          onClick={() => mutation.mutate({ gate_name: "current", approved: true, notes })}
          className="bg-green-600 px-6 py-2 rounded"
        >
          Approve
        </button>
        <button
          onClick={() => mutation.mutate({ gate_name: "current", approved: false, notes })}
          className="bg-red-600 px-6 py-2 rounded"
        >
          Deny
        </button>
      </div>
    </div>
  )
}