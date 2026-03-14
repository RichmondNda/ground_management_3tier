<script setup lang="ts">
import { History } from 'lucide-vue-next'
import { useApiClient } from '../plugins/api'
import type { AuditLogEntry, AuditLogListResponse } from '../types/audit'

definePageMeta({
  title: 'Historique des modifications'
})

const api = useApiClient()

const items = ref<AuditLogEntry[]>([])
const meta = ref<AuditLogListResponse['meta'] | null>(null)
const loading = ref(false)
const error = ref<string | null>(null)

const currentPage = ref(1)
const pageSize = ref(20)
const pageSizeOptions = [10, 20, 50, 100]

const filters = ref({
  entity_type: '',
  action: '',
  date_from: '',
  date_to: ''
})

const entityTypes = [
  { value: '', label: 'Tous les types' },
  { value: 'participant', label: 'Participant' },
  { value: 'cotisation', label: 'Cotisation' },
  { value: 'user', label: 'Utilisateur' }
]

const actions = [
  { value: '', label: 'Toutes les actions' },
  { value: 'create', label: 'Création' },
  { value: 'update', label: 'Modification' },
  { value: 'delete', label: 'Suppression' }
]

async function fetchAudit () {
  loading.value = true
  error.value = null
  try {
    const params: Record<string, string> = {
      page: String(currentPage.value),
      size: String(pageSize.value)
    }
    if (filters.value.entity_type) params.entity_type = filters.value.entity_type
    if (filters.value.action) params.action = filters.value.action
    if (filters.value.date_from) params.date_from = filters.value.date_from
    if (filters.value.date_to) params.date_to = filters.value.date_to

    const res = await api<AuditLogListResponse>('/audit', { query: params })
    items.value = res.data ?? []
    meta.value = res.meta ?? null
  } catch (e: any) {
    const status = e?.status ?? e?.statusCode
    if (status === 403) {
      error.value = 'Accès réservé aux administrateurs.'
    } else {
      error.value = e?.detail ?? e?.message ?? 'Impossible de charger l’historique.'
    }
    items.value = []
    meta.value = null
  } finally {
    loading.value = false
  }
}

function appliquerFiltres () {
  currentPage.value = 1
  fetchAudit()
}

function reinitialiserFiltres () {
  filters.value = { entity_type: '', action: '', date_from: '', date_to: '' }
  currentPage.value = 1
  fetchAudit()
}

const pageNumbers = computed(() => {
  const m = meta.value
  if (!m || m.pages <= 0) return []
  const total = m.pages
  if (total <= 7) return Array.from({ length: total }, (_, i) => i + 1)
  const cur = currentPage.value
  const out: number[] = [1]
  if (cur > 3) out.push(-1)
  for (let i = Math.max(2, cur - 1); i <= Math.min(total - 1, cur + 1); i++) {
    if (!out.includes(i)) out.push(i)
  }
  if (cur < total - 2) out.push(-1)
  if (total > 1) out.push(total)
  return out
})

function goToPage (page: number) {
  if (page < 1 || (meta.value && page > meta.value.pages)) return
  currentPage.value = page
  fetchAudit()
}

function changePageSize (size: number) {
  pageSize.value = size
  currentPage.value = 1
  fetchAudit()
}

function formatDate (iso: string): string {
  if (!iso) return '—'
  const d = new Date(iso)
  return new Intl.DateTimeFormat('fr-FR', {
    dateStyle: 'short',
    timeStyle: 'medium'
  }).format(d)
}

function actionLabel (action: string): string {
  const map: Record<string, string> = {
    create: 'Création',
    update: 'Modification',
    delete: 'Suppression'
  }
  return map[action] ?? action
}

function entityTypeLabel (type: string): string {
  const map: Record<string, string> = {
    participant: 'Participant',
    cotisation: 'Cotisation',
    user: 'Utilisateur'
  }
  return map[type] ?? type
}

watch(meta, (m) => {
  if (m && m.page !== currentPage.value) currentPage.value = m.page
}, { immediate: true })

onMounted(() => {
  fetchAudit()
})
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center gap-2 text-sm text-gray-500">
      <NuxtLink to="/dashboard" class="hover:text-primary hover:underline">Tableau de bord</NuxtLink>
      <span aria-hidden="true">/</span>
      <span class="text-gray-700 font-medium">Historique</span>
    </div>
    <div>
      <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
          <History class="w-5 h-5 text-primary" />
        </div>
        Historique des modifications
      </h1>
      <p class="mt-1 text-sm text-gray-500">
        Consultez les actions effectuées sur les participants, cotisations et utilisateurs (réservé aux administrateurs).
      </p>
    </div>

    <!-- Filtres -->
    <div class="flex flex-wrap items-end gap-4 rounded-2xl border border-gray-200 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-800 p-4">
      <div class="space-y-1">
        <label for="filter-entity" class="block text-xs font-medium text-gray-600">Type d’entité</label>
        <select
          id="filter-entity"
          v-model="filters.entity_type"
          class="rounded-md border border-slate-300 dark:border-gray-600 bg-white dark:bg-gray-700 dark:text-gray-100 px-4 py-3 text-sm"
        >
          <option
            v-for="opt in entityTypes"
            :key="opt.value"
            :value="opt.value"
          >
            {{ opt.label }}
          </option>
        </select>
      </div>
      <div class="space-y-2">
        <label for="filter-action" class="block text-xs font-medium text-gray-600">Action</label>
        <select
          id="filter-action"
          v-model="filters.action"
          class="rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 dark:text-gray-100 px-4 py-3.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
        >
          <option
            v-for="opt in actions"
            :key="opt.value"
            :value="opt.value"
          >
            {{ opt.label }}
          </option>
        </select>
      </div>
      <div class="space-y-2">
        <label for="filter-date-from" class="block text-xs font-medium text-gray-600">Du</label>
        <input
          id="filter-date-from"
          v-model="filters.date_from"
          type="date"
          class="rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 dark:text-gray-100 px-4 py-3.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
        >
      </div>
      <div class="space-y-2">
        <label for="filter-date-to" class="block text-xs font-medium text-gray-600">Au</label>
        <input
          id="filter-date-to"
          v-model="filters.date_to"
          type="date"
          class="rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 dark:text-gray-100 px-4 py-3.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
        >
      </div>
      <button
        type="button"
        class="rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600"
        @click="appliquerFiltres"
      >
        Appliquer
      </button>
      <button
        type="button"
        class="rounded-xl border border-gray-200 dark:border-gray-600 px-4 py-2.5 text-sm font-medium text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700"
        @click="reinitialiserFiltres"
      >
        Réinitialiser
      </button>
    </div>

    <p v-if="error" class="rounded-md bg-red-50 px-4 py-3 text-sm text-red-700">
      {{ error }}
    </p>

    <div class="overflow-x-auto rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 shadow-sm">
      <table class="min-w-full text-left text-sm">
        <thead class="border-b border-gray-200 dark:border-gray-700 bg-slate-50 dark:bg-gray-700/50 text-xs font-medium text-gray-500 dark:text-gray-400">
          <tr>
            <th class="px-4 py-3">
              Date
            </th>
            <th class="px-4 py-3">
              Utilisateur
            </th>
            <th class="px-4 py-3">
              Action
            </th>
            <th class="px-4 py-3">
              Type
            </th>
            <th class="px-4 py-3">
              Résumé
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="5" class="px-3 py-4 text-center text-gray-500">
              Chargement…
            </td>
          </tr>
          <tr v-else-if="items.length === 0">
            <td colspan="5" class="px-3 py-4 text-center text-gray-500">
              Aucune entrée d’historique.
            </td>
          </tr>
          <tr
            v-for="entry in items"
            v-else
            :key="entry.id"
            class="border-t border-gray-100 dark:border-gray-700 hover:bg-gray-50/50 dark:hover:bg-gray-700/50"
          >
            <td class="px-4 py-3 text-gray-600 dark:text-gray-400">
              {{ formatDate(entry.created_at) }}
            </td>
            <td class="px-4 py-3 text-gray-900 dark:text-gray-100">
              {{ entry.user_username ?? '—' }}
            </td>
            <td class="px-4 py-3">
              <span
                :class="{
                  'bg-emerald-100 text-emerald-800': entry.action === 'create',
                  'bg-amber-100 text-amber-800': entry.action === 'update',
                  'bg-red-100 text-red-800': entry.action === 'delete'
                }"
                class="inline-flex rounded-full px-2 py-0.5 text-xs font-medium"
              >
                {{ actionLabel(entry.action) }}
              </span>
            </td>
            <td class="px-4 py-3 text-gray-700 dark:text-gray-300">
              {{ entityTypeLabel(entry.entity_type) }}
            </td>
            <td class="px-4 py-3 text-gray-800 dark:text-gray-200">
              {{ entry.summary }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="meta && meta.pages > 1" class="flex flex-wrap items-center justify-between gap-3 border-t border-gray-200 pt-4">
      <div class="flex items-center gap-2 text-sm text-gray-600">
        <span>Par page</span>
        <select
          :value="pageSize"
          class="rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 dark:text-gray-100 px-4 py-3 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          @change="changePageSize(Number(($event.target as HTMLSelectElement).value))"
        >
          <option v-for="s in pageSizeOptions" :key="s" :value="s">{{ s }}</option>
        </select>
        <span class="text-gray-500">{{ meta.total }} entrée(s) au total</span>
      </div>
      <div class="flex items-center gap-1">
        <button
          type="button"
          class="rounded-xl border border-gray-200 px-4 py-3 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          :disabled="currentPage <= 1 || loading"
          @click="goToPage(currentPage - 1)"
        >
          Précédent
        </button>
        <template v-for="p in pageNumbers" :key="p">
          <button
            v-if="p !== -1"
            type="button"
            class="min-w-[2.25rem] rounded-xl border px-4 py-3 text-sm font-medium transition-colors"
            :class="p === currentPage ? 'border-primary bg-primary text-white' : 'border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-700 dark:text-gray-200 hover:bg-gray-50 dark:hover:bg-gray-600'"
            @click="goToPage(p)"
          >
            {{ p }}
          </button>
          <span v-else class="px-1 text-gray-400">…</span>
        </template>
        <button
          type="button"
          class="rounded-xl border border-gray-200 px-4 py-3 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          :disabled="currentPage >= meta.pages || loading"
          @click="goToPage(currentPage + 1)"
        >
          Suivant
        </button>
      </div>
    </div>
    <div v-else-if="meta" class="border-t border-gray-200 dark:border-gray-700 pt-4 text-sm text-gray-500 dark:text-gray-400">
      {{ meta.total }} entrée(s)
    </div>
  </div>
</template>
