import { defineNuxtPlugin, useRuntimeConfig, navigateTo } from '#app'
import { ofetch } from 'ofetch'
import type { ApiError } from '../types/api'
import { useBackendStatus } from '../composables/useBackendStatus'
import { useAuthStore } from '../stores/auth'

const TOKEN_KEY = 'medd_access_token'

export default defineNuxtPlugin(() => {
  const config = useRuntimeConfig()
  const backendStatus = useBackendStatus()

  /** Une seule requête refresh à la fois ; les 401 concurrents attendent le même résultat. */
  let refreshPromise: Promise<string | null> | null = null

  async function tryRefresh(): Promise<string | null> {
    if (refreshPromise) return refreshPromise
    refreshPromise = (async () => {
      const auth = useAuthStore()
      try {
        const res = await $fetch<{ access_token: string }>(`${config.public.apiBase}/auth/refresh`, {
          method: 'POST',
          credentials: 'include'
        })
        if (res?.access_token) {
          auth.accessToken = res.access_token
          if (import.meta.client) {
            localStorage.setItem(TOKEN_KEY, res.access_token)
          }
          return res.access_token
        }
      } catch {
        auth.accessToken = null
        if (import.meta.client) {
          localStorage.removeItem(TOKEN_KEY)
        }
        await navigateTo('/login')
        return null
      } finally {
        refreshPromise = null
      }
      return null
    })()
    return refreshPromise
  }

  const rawApi = ofetch.create({
    baseURL: config.public.apiBase,
    credentials: 'include',
    onRequest({ options }) {
      const auth = useAuthStore()
      const accessToken = auth.accessToken
      if (accessToken) {
        options.headers = {
          ...(options.headers || {}),
          Authorization: `Bearer ${accessToken}`
        }
      }
    },
    onResponse({ response }) {
      if (response.ok) {
        backendStatus.setAvailable()
      }
    },
    async onResponseError({ response }) {
      if (!response) {
        backendStatus.setUnavailable('Impossible de joindre le serveur backend.')
        throw new Error('Backend unreachable')
      }

      if (response.status >= 500) {
        backendStatus.setUnavailable('Le serveur rencontre un problème. Veuillez réessayer plus tard.')
      }

      const data = (await response.json().catch(() => null)) as ApiError | null
      const errorPayload = data ? { ...data, status: response.status } : { status: response.status }
      throw errorPayload
    },
    onRequestError() {
      backendStatus.setUnavailable('Impossible de joindre le serveur backend.')
    }
  })

  /** Client API avec retry automatique sur 401 : refresh du token (cookie) puis nouvelle tentative. */
  async function api<T = unknown>(url: string, options?: Parameters<typeof rawApi>[1]): Promise<T> {
    try {
      return await rawApi<T>(url, options as any)
    } catch (err: any) {
      const status = err?.statusCode ?? err?.status
      if (status === 401 && !String(url || '').endsWith('/auth/refresh')) {
        const newToken = await tryRefresh()
        if (newToken) {
          return await rawApi<T>(url, options as any)
        }
      }
      throw err
    }
  }

  return {
    provide: {
      api
    }
  }
})

export function useApiClient() {
  const nuxtApp = useNuxtApp()
  return nuxtApp.$api as ReturnType<typeof ofetch.create>
}

