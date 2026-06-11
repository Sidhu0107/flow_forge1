"""API client for dashboard."""

import axios from "axios"
import useStore from "../store"


const api = axios.create({
  baseURL: "/api",
})


# Add interceptor for API key
api.interceptors.request.use((config) => {
  const state = useStore.getState()
  if (state.apiKey) {
    config.headers["X-API-Key"] = state.apiKey
  }
  return config
})


# Pipeline API
export async function startPipeline(data) {
  const res = await api.post("/pipeline/start", data)
  return res.data
}


export async function listPipelines() {
  try {
    const res = await api.get("/pipeline/list")
    return res.data.pipelines || []
  } catch {
    return []
  }
}


export async function getPipelineStatus(id) {
  const res = await api.get(`/pipeline/${id}/status`)
  return res.data
}


export async function getPipelineReview(id) {
  const res = await api.get(`/pipeline/${id}/review`)
  return res.data
}


export async function getPipelineHistory(id) {
  const res = await api.get(`/pipeline/${id}/history`)
  return res.data.events || []
}


export async function stopPipeline(id) {
  const res = await api.post(`/pipeline/${id}/stop`)
  return res.data
}


export async function approveGate(id, data) {
  const res = await api.post("/pipeline/approve", { pipeline_id: id, ...data })
  return res.data
}


# Templates API
export async function listTemplates() {
  try {
    const res = await api.get("/templates")
    return res.data.templates || []
  } catch {
    return []
  }
}


export async function getTemplate(id) {
  const res = await api.get(`/templates/${id}`)
  return res.data
}


export default api