import { defineStore } from 'pinia'
import type { Participant } from '../types/participant'
import { useApiClient } from '../plugins/api'

interface PaginationMeta {
  page: number
  size: number
  total: number
  pages: number
}

interface ParticipantsState {
  items: Participant[]
  meta: PaginationMeta | null
  loading: boolean
  error: string | null
}

export const useParticipantsStore = defineStore('participants', {
  state: (): ParticipantsState => ({
    items: [],
    meta: null,
    loading: false,
    error: null
  }),
  actions: {
    async fetch(page = 1, size = 10, search = '') {
      const api = useApiClient()
      this.loading = true
      this.error = null
      try {
        const res = await api<any>('/participants', {
          query: { page, size, search }
        })
        this.items = res.data ?? (Array.isArray(res) ? res : [])
        this.meta = res.meta ?? (Array.isArray(res) ? null : null)
      } catch (e: any) {
        this.error = e?.detail || 'Impossible de charger les participants.'
      } finally {
        this.loading = false
      }
    },
    async create(payload: Partial<Participant>) {
      const api = useApiClient()
      console.log('[participants/store] create payload', payload)
      await api('/participants', {
        method: 'POST',
        body: payload
      })
      await this.fetch()
    },
    async update(id: string, payload: Partial<Participant>) {
      const api = useApiClient()
      await api(`/participants/${id}`, {
        method: 'PUT',
        body: payload
      })
      await this.fetch()
    },
    async remove(id: string) {
      const api = useApiClient()
      console.log('[participants/store] remove', id)
      await api(`/participants/${id}`, {
        method: 'DELETE'
      })
      await this.fetch()
    }
  }
})

