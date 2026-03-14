export type ToastType = 'success' | 'error' | 'info'

export interface Toast {
  id: number
  message: string
  type: ToastType
}

let nextId = 1
const DEFAULT_DURATION = 4000

export const useToastStore = defineStore('toast', {
  state: () => ({
    toasts: [] as Toast[]
  }),
  actions: {
    add (message: string, type: ToastType = 'success', duration = DEFAULT_DURATION) {
      const id = nextId++
      this.toasts.push({ id, message, type })
      if (duration > 0 && import.meta.client) {
        setTimeout(() => this.remove(id), duration)
      }
    },
    remove (id: number) {
      this.toasts = this.toasts.filter(t => t.id !== id)
    },
    success (message: string, duration = DEFAULT_DURATION) {
      this.add(message, 'success', duration)
    },
    error (message: string, duration = DEFAULT_DURATION) {
      this.add(message, 'error', duration)
    }
  }
})
