<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { useDebounceFn } from '@vueuse/core'
import { Search, Plus, User, Phone, Mail, MapPin, Eye, Pencil, Trash2, ChevronLeft, ChevronRight, X } from 'lucide-vue-next'
import { useParticipantsStore } from '../../stores/participants'
import type { Participant } from '../../types/participant'

definePageMeta({
  title: 'Participants'
})

const store = useParticipantsStore()
const toast = useToastStore()
const { items, loading, error, meta } = storeToRefs(store)

const searchQuery = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const pageSizeOptions = [10, 20, 50, 100]

/** Recherche API (debounce 300 ms), remet à la page 1 */
const fetchSearch = useDebounceFn((term: string) => {
  currentPage.value = 1
  store.fetch(1, pageSize.value, term)
}, 300)

/** Affichage : liste courante (page serveur) */
const displayedItems = computed(() => items.value)

/** Numéros de page à afficher (avec -1 pour les ellipses) */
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

watch(searchQuery, (val) => {
  fetchSearch(val.trim())
}, { immediate: false })

function goToPage (page: number) {
  if (page < 1 || (meta.value && page > meta.value.pages)) return
  currentPage.value = page
  store.fetch(page, pageSize.value, searchQuery.value.trim())
}

function changePageSize (size: number) {
  pageSize.value = size
  currentPage.value = 1
  store.fetch(1, size, searchQuery.value.trim())
}

function clearSearch () {
  searchQuery.value = ''
  currentPage.value = 1
  store.fetch(1, pageSize.value, '')
}

async function removeParticipant (participantId: string) {
  try {
    await store.remove(participantId)
    toast.success('Participant supprimé.')
  } catch {
    // error already in store.error
  }
}

watch(meta, (m) => {
  if (m && m.page !== currentPage.value) currentPage.value = m.page
}, { immediate: true })

onMounted(() => {
  store.fetch(1, pageSize.value, '')
})
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
            <User class="w-5 h-5 text-primary" />
          </div>
          Participants
        </h1>
        <p class="mt-1 text-sm text-gray-500">
          Consultez et recherchez les participants par nom ou prénom.
        </p>
      </div>
      <NuxtLink
        to="/participants/new"
        class="inline-flex items-center justify-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600 transition-colors"
      >
        <Plus class="w-4 h-4" />
        Nouveau participant
      </NuxtLink>
    </div>

    <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-4 shadow-sm">
      <div class="flex flex-wrap items-end gap-3">
        <div class="flex-1 min-w-[220px]">
          <label for="search-participants" class="block text-xs font-medium text-gray-500 mb-1">
            Rechercher
          </label>
          <div class="relative">
            <Search class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              id="search-participants"
              v-model="searchQuery"
              type="search"
              autocomplete="off"
              placeholder="Nom ou prénom…"
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/80 dark:bg-gray-700/50 pl-10 pr-4 py-2.5 text-sm text-gray-900 dark:text-gray-100 placeholder:text-gray-400 dark:placeholder:text-gray-500 focus:border-primary focus:bg-white dark:focus:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
          </div>
        </div>
        <button
          v-if="searchQuery.trim()"
          type="button"
          class="inline-flex items-center gap-1.5 rounded-xl border border-gray-200 px-4 py-2.5 text-sm text-gray-600 hover:bg-gray-50"
          @click="clearSearch"
        >
          <X class="w-4 h-4" />
          Réinitialiser
        </button>
      </div>
      <p v-if="searchQuery.trim()" class="mt-3 text-sm text-gray-500">
        Résultats pour « {{ searchQuery.trim() }} »
        <span v-if="loading"> — Mise à jour…</span>
        <span v-else-if="meta"> — {{ meta.total }} participant(s)</span>
      </p>
    </div>

    <p v-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">
      {{ error }}
    </p>

    <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 shadow-sm overflow-hidden">
      <div class="overflow-x-auto">
        <table class="min-w-full text-left text-sm">
          <thead>
            <tr class="border-b border-gray-200 dark:border-gray-700 bg-gray-50/80 dark:bg-gray-700/50">
              <th class="px-4 py-3 font-semibold text-gray-700 dark:text-gray-300">
                Nom
              </th>
              <th class="px-4 py-3 font-semibold text-gray-700">
                Prénom
              </th>
              <th class="px-4 py-3 font-semibold text-gray-700">
                Téléphone
              </th>
              <th class="px-4 py-3 font-semibold text-gray-700">
                E-mail
              </th>
              <th class="px-4 py-3 font-semibold text-gray-700">
                Terrains
              </th>
              <th class="px-4 py-3 text-right font-semibold text-gray-700">
                Actions
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading && !searchQuery.trim()">
              <td colspan="6" class="px-4 py-12 text-center text-gray-500">
                Chargement…
              </td>
            </tr>
            <tr v-else-if="displayedItems.length === 0">
              <td colspan="6" class="px-4 py-12 text-center text-gray-500">
                {{ searchQuery.trim() ? 'Aucun participant ne correspond à la recherche.' : 'Aucun participant.' }}
              </td>
            </tr>
            <tr
              v-for="p in displayedItems"
              v-else
              :key="p.id"
              class="border-t border-gray-100 dark:border-gray-700 hover:bg-gray-50/50 dark:hover:bg-gray-700/50 transition-colors"
            >
              <td class="px-4 py-3 font-medium text-gray-900 dark:text-gray-100">
                {{ p.nom }}
              </td>
              <td class="px-4 py-3 text-gray-700 dark:text-gray-300">
                {{ p.prenom }}
              </td>
              <td class="px-4 py-3 text-gray-600 dark:text-gray-400">
                <span v-if="p.telephone" class="inline-flex items-center gap-1">
                  <Phone class="w-3.5 h-3.5 text-gray-400" />
                  {{ p.telephone }}
                </span>
                <span v-else class="text-gray-400">—</span>
              </td>
              <td class="px-4 py-3 text-gray-600 dark:text-gray-400">
                <span v-if="p.email" class="inline-flex items-center gap-1">
                  <Mail class="w-3.5 h-3.5 text-gray-400" />
                  {{ p.email }}
                </span>
                <span v-else class="text-gray-400">—</span>
              </td>
              <td class="px-4 py-3 text-gray-600 dark:text-gray-400">
                <span class="inline-flex items-center gap-1">
                  <MapPin class="w-3.5 h-3.5 text-gray-400" />
                  {{ p.nombre_terrains ?? p.terrains ?? '—' }}
                </span>
              </td>
              <td class="px-4 py-3 text-right">
                <div class="flex items-center justify-end gap-1">
                  <NuxtLink
                    :to="`/participants/${p.id}`"
                    class="inline-flex items-center gap-1 rounded-lg p-2 text-gray-600 hover:bg-primary/10 hover:text-primary transition-colors"
                    title="Détail"
                  >
                    <Eye class="w-4 h-4" />
                  </NuxtLink>
                  <NuxtLink
                    :to="`/participants/${p.id}/edit`"
                    class="inline-flex items-center gap-1 rounded-lg p-2 text-gray-600 hover:bg-primary/10 hover:text-primary transition-colors"
                    title="Modifier"
                  >
                    <Pencil class="w-4 h-4" />
                  </NuxtLink>
                  <button
                    type="button"
                    class="inline-flex items-center gap-1 rounded-lg p-2 text-gray-600 hover:bg-red-50 hover:text-red-600 transition-colors"
                    title="Supprimer"
                    @click="removeParticipant(p.id)"
                  >
                    <Trash2 class="w-4 h-4" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div
        v-if="meta && meta.pages > 1"
        class="flex flex-wrap items-center justify-between gap-3 border-t border-gray-200 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-700/30 px-4 py-3"
      >
        <div class="flex items-center gap-2 text-sm text-gray-600">
          <span>Par page</span>
          <select
            :value="pageSize"
            class="rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 dark:text-gray-100 px-2.5 py-1.5 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            @change="changePageSize(Number(($event.target as HTMLSelectElement).value))"
          >
            <option
              v-for="s in pageSizeOptions"
              :key="s"
              :value="s"
            >
              {{ s }}
            </option>
          </select>
          <span class="text-gray-500">{{ meta.total }} participant(s)</span>
        </div>
        <div class="flex items-center gap-1">
          <button
            type="button"
            class="inline-flex items-center rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 p-2 text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-600 disabled:opacity-50 disabled:cursor-not-allowed"
            :disabled="currentPage <= 1 || loading"
            @click="goToPage(currentPage - 1)"
          >
            <ChevronLeft class="w-4 h-4" />
          </button>
          <template v-for="p in pageNumbers" :key="p">
            <button
              v-if="p !== -1"
              type="button"
              class="min-w-[2.25rem] rounded-lg border px-2.5 py-1.5 text-sm font-medium transition-colors"
              :class="p === currentPage ? 'border-primary bg-primary text-white' : 'border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 dark:text-gray-200 text-gray-600 hover:bg-gray-50 dark:hover:bg-gray-600'"
              @click="goToPage(p)"
            >
              {{ p }}
            </button>
            <span v-else class="px-1 text-gray-400">…</span>
          </template>
          <button
            type="button"
            class="inline-flex items-center rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 p-2 text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-600 disabled:opacity-50 disabled:cursor-not-allowed"
            :disabled="currentPage >= meta.pages || loading"
            @click="goToPage(currentPage + 1)"
          >
            <ChevronRight class="w-4 h-4" />
          </button>
        </div>
      </div>
      <div
        v-else-if="meta"
        class="border-t border-gray-200 dark:border-gray-700 px-4 py-2.5 text-sm text-gray-500 dark:text-gray-400"
      >
        {{ meta.total }} participant(s)
      </div>
    </div>
  </div>
</template>


