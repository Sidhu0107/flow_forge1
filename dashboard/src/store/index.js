"""Zustand store."""

import { create } from "zustand"


export const useStore = create((set) => ({
  toasts: [],
  apiKey: "",
  theme: "dark",
  addToast: (toast) => set((state) => ({ toasts: [...state.toasts, toast] })),
  removeToast: (id) => set((state) => ({ toasts: state.toasts.filter((t) => t.id !== id) })),
  setApiKey: (key) => set({ apiKey: key }),
}))


export default useStore