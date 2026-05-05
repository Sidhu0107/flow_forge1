"""New Pipeline Page."""

import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { useMutation } from "@tanstack/react-query"
import { startPipeline, listTemplates } from "../api/client"


export default function NewPipeline() {
  const navigate = useNavigate()
  const [appName, setAppName] = useState("")
  const [repo, setRepo] = useState("")
  const [rawText, setRawText] = useState("")
  const { data: templates = [] } = useQuery({
    queryKey: ["templates"],
    queryFn: listTemplates,
  })
  const mutation = useMutation({
    mutationFn: startPipeline,
    onSuccess: (data) => navigate(`/pipeline/${data.pipeline_id}`),
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    mutation.mutate({ app_name: appName, repo, raw_text: rawText })
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">New Pipeline</h1>

      <form onSubmit={handleSubmit} className="space-y-6 max-w-2xl">
        <div>
          <label className="block text-sm font-medium mb-2">App Name *</label>
          <input
            type="text"
            required
            minLength={2}
            maxLength={100}
            value={appName}
            onChange={(e) => setAppName(e.target.value)}
            className="w-full bg-gray-800 border border-gray-700 rounded px-4 py-2"
            placeholder="my-app"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Repository *</label>
          <input
            type="text"
            required
            pattern="[a-zA-Z0-9._-]+/[a-zA-Z0-9._-]+"
            value={repo}
            onChange={(e) => setRepo(e.target.value)}
            className="w-full bg-gray-800 border border-gray-700 rounded px-4 py-2"
            placeholder="org/repo"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Requirements</label>
          <textarea
            rows={8}
            value={rawText}
            onChange={(e) => setRawText(e.target.value)}
            className="w-full bg-gray-800 border border-gray-700 rounded px-4 py-2"
            placeholder="Describe what you want to build..."
          />
        </div>

        <button
          type="submit"
          disabled={mutation.isPending}
          className="bg-blue-600 px-6 py-2 rounded disabled:opacity-50"
        >
          {mutation.isPending ? "Starting..." : "Start Pipeline"}
        </button>
      </form>
    </div>
  )
}