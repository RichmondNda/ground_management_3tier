import { defineStore } from 'pinia'
import { useApiClient } from '../plugins/api'
import type { Cotisation } from '../types/cotisation'

interface PaginationMeta {
  page: number
  size: number
  total: number
  pages: number
}

interface CotisationsState {
  items: Cotisation[]
  meta: PaginationMeta | null
  loading: boolean
  error: string | null
}

export const useCotisationsStore = defineStore('cotisations', {
  state: (): CotisationsState => ({
    items: [],
    meta: null,
    loading: false,
    error: null
  }),
  actions: {
    async fetch(page = 1, size = 10, filters?: { annee?: number; mois?: number; paye?: boolean; participant_id?: string; numero_terrain?: number }) {
      const api = useApiClient()
      this.loading = true
      this.error = null
      try {
        const query: Record<string, string | number | boolean> = { page, size }
        if (filters?.annee != null) query.annee = filters.annee
        if (filters?.mois != null) query.mois = filters.mois
        if (filters?.paye != null) query.paye = filters.paye
        if (filters?.participant_id) query.participant_id = filters.participant_id
        if (filters?.numero_terrain != null) query.numero_terrain = filters.numero_terrain
        const res = await api<any>('/cotisations', { query })
        this.items = res.data ?? (Array.isArray(res) ? res : [])
        this.meta = res.meta ?? (Array.isArray(res) ? null : null)
      } catch (e: any) {
        this.error = e?.detail || 'Impossible de charger les cotisations.'
      } finally {
        this.loading = false
      }
    },
    async create(payload: Partial<Cotisation>) {
      const api = useApiClient()
      const body: any = {
        ...payload,
        montant: payload.montant != null ? String(payload.montant) : undefined
      }
      await api('/cotisations', { method: 'POST', body })
      await this.fetch()
    },
    async createTousTerrains(payload: { participant_id: string; mois: number; annee: number; montant_total: number; paye?: boolean }) {
      const api = useApiClient()
      const body = {
        ...payload,
        montant_total: String(payload.montant_total),
        paye: payload.paye ?? false
      }
      await api('/cotisations/pour-tous-terrains', { method: 'POST', body })
      await this.fetch()
    },
    async update(id: string, payload: Partial<Cotisation>) {
      const api = useApiClient()
      const body: any = {
        ...payload,
        montant: payload.montant != null ? String(payload.montant) : undefined
      }
      await api(`/cotisations/${id}`, {
        method: 'PUT',
        body
      })
      await this.fetch()
    },
    async remove(id: string) {
      const api = useApiClient()
      await api(`/cotisations/${id}`, {
        method: 'DELETE'
      })
      await this.fetch()
    }
  }
})

