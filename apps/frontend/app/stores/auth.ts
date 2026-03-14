import { defineStore } from 'pinia'
import { navigateTo } from '#app'
import type { User } from '../types/user'
import { useApiClient } from '../plugins/api'

const TOKEN_KEY = 'medd_access_token'

interface Credentials {
  username: string
  password: string
}

interface AuthState {
  user: User | null
  loading: boolean
  accessToken: string | null
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    user: null,
    loading: false,
    accessToken: null
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.user)
  },
  actions: {
    async fetchMe() {
      try {
        const api = useApiClient()
        const me = await api<User>('/auth/me')
        this.user = me
      } catch {
        this.user = null
      }
    },
    async login(credentials: Credentials) {
      this.loading = true
      try {
        const api = useApiClient()
        const body = new URLSearchParams()
        body.append('username', credentials.username)
        body.append('password', credentials.password)

        const res = await api<{ access_token?: string; token_type?: string; expires_in?: number }>('/auth/login', {
          method: 'POST',
          body
        })

        if (res?.access_token) {
          this.accessToken = res.access_token
          if (import.meta.client) {
            localStorage.setItem(TOKEN_KEY, res.access_token)
          }
        }

        await this.fetchMe()
      } finally {
        this.loading = false
      }
    },
    /** Restaure la session : token en localStorage, ou refresh via cookie HttpOnly si pas de token. */
    async restoreFromStorage() {
      if (!import.meta.client) return

      const token = localStorage.getItem(TOKEN_KEY)
      if (token) {
        this.accessToken = token
        try {
          await this.fetchMe()
          return
        } catch {
          this.accessToken = null
          localStorage.removeItem(TOKEN_KEY)
        }
      }

      // Pas de token ou token invalide : tenter un refresh (cookie HttpOnly)
      try {
        const api = useApiClient()
        const res = await api<{ access_token?: string }>('/auth/refresh', { method: 'POST' })
        if (res?.access_token) {
          this.accessToken = res.access_token
          localStorage.setItem(TOKEN_KEY, res.access_token)
          await this.fetchMe()
        }
      } catch {
        this.accessToken = null
      }
    },
    async logout() {
      try {
        const api = useApiClient()
        await api('/auth/logout', { method: 'POST' })
      } catch {
        // ignore (cookie sera quand même supprimé côté backend si la requête arrive)
      }
      this.user = null
      this.accessToken = null
      if (import.meta.client) {
        localStorage.removeItem(TOKEN_KEY)
      }
      await navigateTo('/login')
    }
  }
})

