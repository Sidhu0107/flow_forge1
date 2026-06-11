"""QA View Page."""


export default function QAView() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">QA Dashboard</h1>

      <div className="bg-gray-800 rounded-lg p-6">
        <h2 className="font-bold mb-4">QA-Phase Pipelines</h2>
        <div className="text-gray-400">
          No pipelines in QA phase. Run a pipeline to see it here.
        </div>
      </div>
    </div>
  )
}