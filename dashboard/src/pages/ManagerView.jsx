"""Manager View Page."""


export default function ManagerView() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Manager Dashboard</h1>

      <div className="grid grid-cols-3 gap-4 mb-8">
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="text-xl font-bold">0</div>
          <div className="text-gray-400">Pending Approvals</div>
        </div>
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="text-xl font-bold">0</div>
          <div className="text-gray-400">Completed This Week</div>
        </div>
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="text-xl font-bold">0%</div>
          <div className="text-gray-400">Success Rate</div>
        </div>
      </div>

      <div className="bg-gray-800 rounded-lg p-6">
        <h2 className="font-bold mb-4">Recent Completions</h2>
        <div className="text-gray-400">No recent pipelines</div>
      </div>
    </div>
  )
}