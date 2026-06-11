"""FlowForge Dashboard Shell component."""

import { Link, useLocation } from "react-router-dom"


export default function Shell({ children }) {
  const location = useLocation()

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      {/* Nav */}
      <nav className="bg-gray-800 border-b border-gray-700">
        <div className="max-w-7xl mx-auto px-4">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-8">
              <Link to="/" className="text-xl font-bold text-blue-400">
                FlowForge
              </Link>
              <div className="flex space-x-4">
                <Link
                  to="/"
                  className={`px-3 py-2 rounded ${
                    location.pathname === "/" ? "bg-gray-700" : ""
                  }`}
                >
                  Pipelines
                </Link>
                <Link
                  to="/manager"
                  className={`px-3 py-2 rounded ${
                    location.pathname === "/manager" ? "bg-gray-700" : ""
                  }`}
                >
                  Manager
                </Link>
                <Link
                  to="/qa"
                  className={`px-3 py-2 rounded ${
                    location.pathname === "/qa" ? "bg-gray-700" : ""
                  }`}
                >
                  QA
                </Link>
              </div>
            </div>
            <Link
              to="/new"
              className="bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded"
            >
              New Pipeline
            </Link>
          </div>
        </div>
      </nav>

      {/* Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">{children}</main>
    </div>
  )
}