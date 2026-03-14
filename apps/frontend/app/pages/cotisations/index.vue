<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { onClickOutside } from '@vueuse/core'
import {
  Wallet,
  Plus,
  Calendar,
  User,
  MapPin,
  Banknote,
  Pencil,
  Trash2,
  ChevronLeft,
  ChevronRight,
  X,
  ChevronDown
} from 'lucide-vue-next'
import { useCotisationsStore } from '../../stores/cotisations'
import { useParticipantsStore } from '../../stores/participants'
import type { Cotisation } from '../../types/cotisation'

definePageMeta({
  title: 'Cotisations'
})

const route = useRoute()
const router = useRouter()
const store = useCotisationsStore()
const participantsStore = useParticipantsStore()
const toast = useToastStore()
const { items, loading, error, meta } = storeToRefs(store)
const { items: participants } = storeToRefs(participantsStore)

const participantId = ref<string | undefined>(
  (route.query.participant_id as string) || undefined
)
const participantSearch = ref('')
const participantDropdownOpen = ref(false)
const participantDropdownRef = ref<HTMLElement | null>(null)
const participantSearchInputRef = ref<HTMLInputElement | null>(null)
const filtres = ref<{ annee?: number; mois?: number; paye?: boolean; numero_terrain?: number }>({})
const currentPage = ref(1)
const pageSize = ref(10)
const pageSizeOptions = [10, 20, 50, 100]

/** Participants filtrés par le champ de recherche (nom / prénom) pour le filtre cotisations */
const filteredParticipants = computed(() => {
  const term = participantSearch.value.trim().toLowerCase()
  if (!term) return participants.value
  const list = participants.value.filter((p) => {
    const nom = (p.nom ?? '').toLowerCase()
    const prenom = (p.prenom ?? '').toLowerCase()
    return nom.includes(term) || prenom.includes(term) || `${nom} ${prenom}`.includes(term)
  })
  const selected = participantId.value ? participants.value.find((p) => p.id === participantId.value) : null
  if (selected && !list.some((p) => p.id === selected.id)) return [selected, ...list]
  return list
})

const selectedParticipantLabel = computed(() => {
  if (!participantId.value) return 'Tous les participants'
  const p = participants.value.find((x) => x.id === participantId.value)
  return p ? `${p.nom} ${p.prenom}` : 'Tous les participants'
})

function selectParticipant (id: string | undefined) {
  participantId.value = id
  participantDropdownOpen.value = false
  participantSearch.value = ''
  appliquerFiltres()
}

onClickOutside(participantDropdownRef, () => {
  participantDropdownOpen.value = false
})

watch(participantDropdownOpen, (open) => {
  if (open) nextTick(() => participantSearchInputRef.value?.focus())
})

const MOIS_LIBELLES: Record<number, string> = {
  1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril', 5: 'Mai', 6: 'Juin',
  7: 'Juillet', 8: 'Août', 9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'
}

function libelleMois (mois: number): string {
  return MOIS_LIBELLES[mois] ?? String(mois)
}

function nomParticipant (c: Cotisation): string {
  if (c.participant) return `${c.participant.nom} ${c.participant.prenom}`
  return c.participant_nom ?? c.participant_id
}

function formatMontant (montant: number | string): string {
  const n = typeof montant === 'string' ? parseFloat(montant) : montant
  return new Intl.NumberFormat('fr-FR', { style: 'decimal', minimumFractionDigits: 2 }).format(n)
}

const cotisationToRemove = ref<string | null>(null)

function demanderSuppression (id: string) {
  cotisationToRemove.value = id
}

function annulerSuppression () {
  cotisationToRemove.value = null
}

async function confirmerSuppression () {
  if (!cotisationToRemove.value) return
  await store.remove(cotisationToRemove.value)
  cotisationToRemove.value = null
  toast.success('Cotisation supprimée.')
}

function filtersPayload () {
  return {
    annee: filtres.value.annee,
    mois: filtres.value.mois,
    paye: filtres.value.paye,
    numero_terrain: filtres.value.numero_terrain,
    participant_id: participantId.value
  }
}

function appliquerFiltres () {
  currentPage.value = 1
  const query: Record<string, string> = {}
  if (participantId.value) query.participant_id = participantId.value
  router.replace({ path: '/cotisations', query })
  store.fetch(1, pageSize.value, filtersPayload())
}

function reinitialiserFiltres () {
  filtres.value = {}
  participantId.value = undefined
  participantSearch.value = ''
  currentPage.value = 1
  router.replace({ path: '/cotisations', query: {} })
  store.fetch(1, pageSize.value, filtersPayload())
}

function goToPage (page: number) {
  const m = meta.value
  if (page < 1 || (m && page > m.pages)) return
  currentPage.value = page
  store.fetch(page, pageSize.value, filtersPayload())
}

function changePageSize (size: number) {
  pageSize.value = size
  currentPage.value = 1
  store.fetch(1, size, filtersPayload())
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

onMounted(async () => {
  if (participants.value.length === 0) await participantsStore.fetch(1, 200)
  appliquerFiltres()
})

watch(meta, (m) => {
  if (m && m.page !== currentPage.value) currentPage.value = m.page
}, { immediate: true })

watch(
  () => route.query.participant_id,
  (val) => {
    participantId.value = val || undefined
    currentPage.value = 1
    store.fetch(1, pageSize.value, filtersPayload())
  }
)
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
            <Wallet class="w-5 h-5 text-primary" />
          </div>
          Cotisations
        </h1>
        <p class="mt-1 text-sm text-gray-500">
          Consultez et gérez les cotisations des participants.
        </p>
      </div>
      <NuxtLink
        to="/cotisations/new"
        class="inline-flex items-center justify-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600 transition-colors"
      >
        <Plus class="w-4 h-4" />
        Nouvelle cotisation
      </NuxtLink>
    </div>

    <p v-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">
      {{ error }}
    </p>

    <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-4 shadow-sm">
      <div class="flex flex-wrap items-end gap-3">
        <div class="space-y-1">
          <label class="block text-xs font-medium text-gray-500 dark:text-gray-400">Année</label>
          <select
            v-model="filtres.annee"
            class="rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/80 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            @change="appliquerFiltres"
          >
            <option :value="undefined">Toutes</option>
            <option v-for="y in [2027, 2026, 2025]" :key="y" :value="y">{{ y }}</option>
          </select>
        </div>
        <div class="space-y-1">
          <label class="block text-xs font-medium text-gray-500 dark:text-gray-400">Mois</label>
          <select
            v-model="filtres.mois"
            class="rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/80 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            @change="appliquerFiltres"
          >
            <option :value="undefined">Tous</option>
            <option v-for="(lib, num) in MOIS_LIBELLES" :key="num" :value="num">{{ lib }}</option>
          </select>
        </div>
        <div class="space-y-1">
          <label class="block text-xs font-medium text-gray-500 dark:text-gray-400">Statut</label>
          <select
            v-model="filtres.paye"
            class="rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/80 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            @change="appliquerFiltres"
          >
            <option :value="undefined">Tous</option>
            <option :value="true">Payée</option>
            <option :value="false">Impayée</option>
          </select>
        </div>
        <div class="space-y-1">
          <label class="block text-xs font-medium text-gray-500">Terrain</label>
          <select
            v-model="filtres.numero_terrain"
            class="rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/80 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            @change="appliquerFiltres"
          >
            <option :value="undefined">Tous</option>
            <option v-for="t in 20" :key="t" :value="t">Terrain {{ t }}</option>
          </select>
        </div>
        <div ref="participantDropdownRef" class="relative space-y-1">
          <label class="block text-xs font-medium text-gray-500 dark:text-gray-400">Participant</label>
          <button
            type="button"
            class="flex min-w-[220px] items-center justify-between rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/80 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2 text-left text-sm hover:bg-gray-100 dark:hover:bg-gray-600 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            @click="participantDropdownOpen = !participantDropdownOpen"
          >
            <span class="truncate">{{ selectedParticipantLabel }}</span>
            <ChevronDown class="ml-1 h-4 w-4 shrink-0 text-gray-400" />
          </button>
          <div
            v-show="participantDropdownOpen"
            class="absolute left-0 top-full z-20 mt-1 w-full min-w-[220px] rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 py-1 shadow-lg"
          >
            <div class="border-b border-gray-100 px-2 pb-2">
              <input
                ref="participantSearchInputRef"
                v-model="participantSearch"
                type="text"
                placeholder="Rechercher un nom…"
                class="w-full rounded-lg border border-gray-200 px-2.5 py-1.5 text-sm placeholder:text-gray-400 focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                @click.stop
              >
            </div>
            <div class="max-h-[220px] overflow-y-auto">
              <button
                type="button"
                class="w-full px-3 py-2 text-left text-sm text-gray-900 dark:text-gray-100 hover:bg-gray-50 dark:hover:bg-gray-700"
                :class="{ 'bg-primary/10 font-medium text-primary': !participantId }"
                @click="selectParticipant(undefined)"
              >
                Tous les participants
              </button>
              <button
                v-for="p in filteredParticipants"
                :key="p.id"
                type="button"
                class="w-full px-3 py-2 text-left text-sm text-gray-900 dark:text-gray-100 hover:bg-gray-50 dark:hover:bg-gray-700"
                :class="{ 'bg-primary/10 font-medium text-primary': participantId === p.id }"
                @click="selectParticipant(p.id)"
              >
                {{ p.nom }} {{ p.prenom }}
              </button>
            </div>
          </div>
        </div>
        <button
          type="button"
          class="inline-flex items-center gap-1.5 rounded-xl border border-gray-200 px-4 py-2 text-sm text-gray-600 hover:bg-gray-50"
          @click="reinitialiserFiltres()"
        >
          <X class="w-4 h-4" />
          Réinitialiser
        </button>
      </div>
    </div>

    <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 shadow-sm overflow-hidden">
      <div class="overflow-x-auto">
        <table class="min-w-full text-left text-sm">
          <thead>
            <tr class="border-b border-gray-200 dark:border-gray-700 bg-gray-50/80 dark:bg-gray-700/50">
              <th class="px-4 py-3 font-semibold text-gray-700 dark:text-gray-300">Participant</th>
              <th class="px-4 py-3 font-semibold text-gray-700 dark:text-gray-300">Période</th>
              <th class="px-4 py-3 font-semibold text-gray-700 dark:text-gray-300">Terrain</th>
              <th class="px-4 py-3 font-semibold text-gray-700 dark:text-gray-300">Montant</th>
              <th class="px-4 py-3 font-semibold text-gray-700 dark:text-gray-300">Statut</th>
              <th class="px-4 py-3 text-right font-semibold text-gray-700 dark:text-gray-300">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="6" class="px-4 py-12 text-center text-gray-500">
                Chargement des cotisations…
              </td>
            </tr>
            <tr v-else-if="items.length === 0">
              <td colspan="6" class="px-4 py-12 text-center text-gray-500">
                Aucune cotisation. Créez-en une pour commencer.
              </td>
            </tr>
            <tr
              v-for="c in items"
              v-else
              :key="c.id"
              class="border-t border-gray-100 dark:border-gray-700 hover:bg-gray-50/50 dark:hover:bg-gray-700/50 transition-colors"
            >
              <td class="px-4 py-3">
                <NuxtLink
                  v-if="c.participant"
                  :to="`/participants/${c.participant.id}`"
                  class="inline-flex items-center gap-1.5 font-medium text-primary hover:underline"
                >
                  <User class="w-3.5 h-3.5" />
                  {{ nomParticipant(c) }}
                </NuxtLink>
                <span v-else class="text-gray-700 dark:text-gray-300">{{ nomParticipant(c) }}</span>
              </td>
              <td class="px-4 py-3 text-gray-600">
                <span class="inline-flex items-center gap-1">
                  <Calendar class="w-3.5 h-3.5 text-gray-400" />
                  {{ libelleMois(c.mois) }} {{ c.annee }}
                </span>
              </td>
              <td class="px-4 py-3 text-gray-600">
                <span class="inline-flex items-center gap-1">
                  <MapPin class="w-3.5 h-3.5 text-gray-400" />
                  {{ c.numero_terrain != null ? `Terrain ${c.numero_terrain}` : '—' }}
                </span>
              </td>
              <td class="px-4 py-3 font-medium tabular-nums text-gray-900 dark:text-gray-100">
                <span class="inline-flex items-center gap-1">
                  <Banknote class="w-3.5 h-3.5 text-gray-400" />
                  {{ formatMontant(c.montant) }} F
                </span>
              </td>
              <td class="px-4 py-3">
                <span
                  :class="c.paye
                    ? 'inline-flex rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-medium text-emerald-800'
                    : 'inline-flex rounded-full bg-amber-100 px-2.5 py-0.5 text-xs font-medium text-amber-800'"
                >
                  {{ c.paye ? 'Payée' : 'Impayée' }}
                </span>
              </td>
              <td class="px-4 py-3 text-right">
                <div class="flex items-center justify-end gap-1">
                  <NuxtLink
                    :to="`/cotisations/${c.id}/edit`"
                    class="inline-flex items-center rounded-lg p-2 text-gray-600 hover:bg-primary/10 hover:text-primary transition-colors"
                    title="Modifier"
                  >
                    <Pencil class="w-4 h-4" />
                  </NuxtLink>
                  <button
                    type="button"
                    class="inline-flex items-center rounded-lg p-2 text-gray-600 hover:bg-red-50 hover:text-red-600 transition-colors"
                    title="Supprimer"
                    @click="demanderSuppression(c.id)"
                  >
                    <Trash2 class="w-4 h-4" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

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
            <option v-for="s in pageSizeOptions" :key="s" :value="s">{{ s }}</option>
          </select>
          <span class="text-gray-500">{{ meta.total }} cotisation(s)</span>
        </div>
        <div class="flex items-center gap-1">
          <button
            type="button"
            class="inline-flex items-center rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 p-2 text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-600 disabled:opacity-50"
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
            class="inline-flex items-center rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 p-2 text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-600 disabled:opacity-50"
            :disabled="currentPage >= meta.pages || loading"
            @click="goToPage(currentPage + 1)"
          >
            <ChevronRight class="w-4 h-4" />
          </button>
        </div>
      </div>
      <div v-else-if="meta" class="border-t border-gray-200 dark:border-gray-700 px-4 py-2.5 text-sm text-gray-500 dark:text-gray-400">
        {{ meta.total }} cotisation(s)
      </div>
    </div>

    <Teleport to="body">
      <div
        v-if="cotisationToRemove"
        class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
        @click.self="annulerSuppression"
      >
        <div class="max-w-sm w-full rounded-2xl bg-white dark:bg-gray-800 dark:border dark:border-gray-700 p-6 shadow-xl">
          <h3 class="text-lg font-semibold text-gray-900 dark:text-gray-100">
            Supprimer la cotisation ?
          </h3>
          <p class="mt-2 text-sm text-gray-600 dark:text-gray-400">
            Cette action est irréversible.
          </p>
          <div class="mt-4 flex justify-end gap-2">
            <button
              type="button"
              class="rounded-xl border border-gray-200 dark:border-gray-600 px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-600"
              @click="annulerSuppression"
            >
              Annuler
            </button>
            <button
              type="button"
              class="rounded-xl bg-red-600 px-4 py-2 text-sm font-medium text-white hover:bg-red-700"
              @click="confirmerSuppression"
            >
              Supprimer
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>
