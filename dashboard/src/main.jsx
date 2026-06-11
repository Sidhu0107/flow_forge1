"""FlowForge Dashboard - Main entry point."""

import { QueryClient, QueryClientProvider } from "@tanstack/react-query"
import { BrowserRouter, Routes, Route } from "react-router-dom"
import { create } from "zustand"
import React from "react"
import ReactDOM from "react-dom/client"

import PipelineList from "./pages/PipelineList"
import PipelineDetail from "./pages/PipelineDetail"
import ReviewPage from "./pages/ReviewPage"
import AuditPage from "./pages/AuditPage"
import ManagerView from "./pages/ManagerView"
import QAView from "./pages/QAView"
import NewPipeline from "./pages/NewPipeline"
import Shell from "./components/Shell"


# Query client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchInterval: 8000,
    },
  },
})


# Zustand store
export const useStore = create((set) => ({
  toasts: [],
  apiKey: "",
  theme: "dark",
  addToast: (toast) => set((state) => ({ toasts: [...state.toasts, toast] })),
  removeToast: (id) => set((state) => ({ toasts: state.toasts.filter((t) => t.id !== id) })),
  setApiKey: (key) => set({ apiKey: key }),
}))


# App
export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Shell>
          <Routes>
            <Route path="/" element={<PipelineList />} />
            <Route path="/manager" element={<ManagerView />} />
            <Route path="/qa" element={<QAView />} />
            <Route path="/pipeline/:id" element={<PipelineDetail />} />
            <Route path="/pipeline/:id/review" element={<ReviewPage />} />
            <Route path="/pipeline/:id/audit" element={<AuditPage />} />
            <Route path="/new" element={<NewPipeline />} />
          </Routes>
        </Shell>
      </BrowserRouter>
    </QueryClientProvider>
  )
}


# Mount
ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
)