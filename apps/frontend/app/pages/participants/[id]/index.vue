<script setup lang="ts">
import {
  Chart,
  BarController,
  BarElement,
  CategoryScale,
  LinearScale,
  DoughnutController,
  ArcElement,
  Tooltip,
  Legend,
  type ChartConfiguration
} from 'chart.js'
import { User, FileDown, Wallet, Pencil, ArrowLeft, TrendingUp, Percent, AlertCircle } from 'lucide-vue-next'
import { useApiClient } from '../../../plugins/api'
import { useRuntimeConfig } from '#app'
import { useAuthStore } from '../../../stores/auth'
import type { Cotisation } from '../../../types/cotisation'

Chart.register(
  BarController,
  BarElement,
  CategoryScale,
  LinearScale,
  DoughnutController,
  ArcElement,
  Tooltip,
  Legend
)

const route = useRoute()
const config = useRuntimeConfig()
const auth = useAuthStore()
const api = useApiClient()

const id = computed(() => route.params.id as string)
const participant = ref<any | null>(null)
const stats = ref<{ nb_cotisations: number; nb_cotisations_payees: number; total_paye: number } | null>(null)
const cotisations = ref<Cotisation[]>([])
const loading = ref(true)
const error = ref<string | null>(null)

const chartBarRef = ref<HTMLCanvasElement | null>(null)
const chartDoughnutRef = ref<HTMLCanvasElement | null>(null)
let chartBarInstance: Chart | null = null
let chartDoughnutInstance: Chart | null = null

const CHART_COLORS = {
  primary: 'rgba(10, 6, 244, 0.85)',
  primaryBorder: 'rgb(10, 6, 244)',
  gray: 'rgba(156, 163, 175, 0.7)',
  grayBorder: 'rgb(156, 163, 175)',
  amber: 'rgba(245, 158, 11, 0.85)',
  amberBorder: 'rgb(245, 158, 11)'
}

function formatMontant (v: number): string {
  return new Intl.NumberFormat('fr-FR', { minimumFractionDigits: 2 }).format(v)
}

/** Agrégation des cotisations par année pour les graphiques */
const statsByYear = computed(() => {
  const byYear: Record<number, { attendu: number; paye: number; nbPayees: number; nbImpayees: number }> = {}
  for (const c of cotisations.value) {
    const annee = c.annee
    const montant = typeof c.montant === 'string' ? parseFloat(c.montant) : Number(c.montant)
    if (!byYear[annee]) {
      byYear[annee] = { attendu: 0, paye: 0, nbPayees: 0, nbImpayees: 0 }
    }
    byYear[annee].attendu += montant
    if (c.paye) {
      byYear[annee].paye += montant
      byYear[annee].nbPayees += 1
    } else {
      byYear[annee].nbImpayees += 1
    }
  }
  return Object.entries(byYear)
    .map(([y, v]) => ({ annee: Number(y), ...v }))
    .sort((a, b) => a.annee - b.annee)
})

const totalAttendu = computed(() => {
  return cotisations.value.reduce((sum, c) => sum + (typeof c.montant === 'string' ? parseFloat(c.montant) : Number(c.montant)), 0)
})

const totalImpaye = computed(() => {
  return cotisations.value
    .filter(c => !c.paye)
    .reduce((sum, c) => sum + (typeof c.montant === 'string' ? parseFloat(c.montant) : Number(c.montant)), 0)
})

const tauxRegularite = computed(() => {
  if (!stats.value || stats.value.nb_cotisations === 0) return 0
  return (stats.value.nb_cotisations_payees / stats.value.nb_cotisations) * 100
})

definePageMeta({
  title: 'Détail participant'
})

async function fetchAllCotisations (): Promise<Cotisation[]> {
  const out: Cotisation[] = []
  let page = 1
  const size = 100
  while (true) {
    const res = await api<{ data: Cotisation[]; meta: { pages: number; total: number } }>('/cotisations', {
      query: { participant_id: id.value, page, size }
    })
    out.push(...(res.data ?? []))
    if (!res.meta || res.meta.pages <= page) break
    page += 1
  }
  return out
}

onMounted(async () => {
  loading.value = true
  error.value = null
  cotisations.value = []
  try {
    const [p, s, list] = await Promise.all([
      api(`/participants/${id.value}`),
      api(`/participants/${id.value}/stats`).catch(() => null),
      fetchAllCotisations().catch(() => [])
    ])
    participant.value = p
    stats.value = s
    cotisations.value = list
  } catch (e: any) {
    error.value = e?.detail || 'Impossible de charger le participant.'
  } finally {
    loading.value = false
  }
})

function buildBarChart () {
  if (!chartBarRef.value || !statsByYear.value.length) return
  if (chartBarInstance) {
    chartBarInstance.destroy()
    chartBarInstance = null
  }
  const labels = statsByYear.value.map(x => String(x.annee))
  const attendu = statsByYear.value.map(x => x.attendu)
  const paye = statsByYear.value.map(x => x.paye)
  const config: ChartConfiguration<'bar'> = {
    type: 'bar',
    data: {
      labels,
      datasets: [
        {
          label: 'Attendu (F)',
          data: attendu,
          backgroundColor: CHART_COLORS.gray,
          borderColor: CHART_COLORS.grayBorder,
          borderWidth: 1,
          borderRadius: 6,
          borderSkipped: false
        },
        {
          label: 'Encaissé (F)',
          data: paye,
          backgroundColor: CHART_COLORS.primary,
          borderColor: CHART_COLORS.primaryBorder,
          borderWidth: 1,
          borderRadius: 6,
          borderSkipped: false
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      layout: { padding: { top: 12, right: 16, bottom: 4, left: 4 } },
      plugins: {
        legend: {
          position: 'top',
          align: 'end',
          labels: { useBorderRadius: true, borderRadius: 4, padding: 14, font: { size: 11 }, color: '#374151' }
        },
        tooltip: {
          backgroundColor: 'rgba(255,255,255,0.98)',
          borderColor: '#e5e7eb',
          borderWidth: 1,
          padding: 10,
          cornerRadius: 8,
          callbacks: {
            label: (ctx) => ` ${ctx.dataset.label}: ${formatMontant(ctx.raw as number)} F`
          }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { font: { size: 10 }, color: '#6b7280', maxRotation: 0 }
        },
        y: {
          beginAtZero: true,
          grid: { color: 'rgba(0,0,0,0.04)' },
          ticks: {
            font: { size: 10 },
            color: '#6b7280',
            callback: (v) => `${Number(v).toLocaleString('fr-FR')} F`
          }
        }
      }
    }
  }
  chartBarInstance = new Chart(chartBarRef.value, config)
}

function buildDoughnutChart () {
  if (!chartDoughnutRef.value || !stats.value) return
  const totalPaye = Number(stats.value.total_paye)
  if (totalPaye === 0 && totalImpaye.value === 0) return
  if (chartDoughnutInstance) {
    chartDoughnutInstance.destroy()
    chartDoughnutInstance = null
  }
  const config: ChartConfiguration<'doughnut'> = {
    type: 'doughnut',
    data: {
      labels: ['Encaissé', 'Impayé'],
      datasets: [
        {
          data: [totalPaye, totalImpaye.value],
          backgroundColor: [CHART_COLORS.primary, CHART_COLORS.amber],
          borderColor: [CHART_COLORS.primaryBorder, CHART_COLORS.amberBorder],
          borderWidth: 2,
          hoverOffset: 6
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '58%',
      layout: { padding: 12 },
      plugins: {
        legend: {
          position: 'bottom',
          labels: { useBorderRadius: true, borderRadius: 4, padding: 12, font: { size: 11 }, color: '#374151' }
        },
        tooltip: {
          backgroundColor: 'rgba(255,255,255,0.98)',
          borderColor: '#e5e7eb',
          borderWidth: 1,
          padding: 10,
          cornerRadius: 8,
          callbacks: {
            label: (ctx) => {
              const total = (ctx.dataset.data as number[]).reduce((a, b) => a + b, 0)
              const pct = total > 0 ? ((Number(ctx.raw) / total) * 100).toFixed(1) : '0'
              return ` ${ctx.label}: ${formatMontant(Number(ctx.raw))} F (${pct} %)`
            }
          }
        }
      }
    }
  }
  chartDoughnutInstance = new Chart(chartDoughnutRef.value, config)
}

watch([stats, cotisations, statsByYear, totalImpaye], () => {
  nextTick(() => {
    buildBarChart()
    buildDoughnutChart()
  })
}, { deep: true })

onBeforeUnmount(() => {
  chartBarInstance?.destroy()
  chartDoughnutInstance?.destroy()
})

async function telechargerPdf () {
  try {
    const url = `${config.public.apiBase}/participants/${id.value}/rapport.pdf`
    const blob = await $fetch<Blob>(url, {
      headers: { Authorization: `Bearer ${auth.accessToken}` },
      responseType: 'blob'
    })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = `rapport_${participant?.value?.nom ?? 'participant'}_${participant?.value?.prenom ?? ''}.pdf`
    link.click()
    URL.revokeObjectURL(link.href)
  } catch (e: any) {
    error.value = e?.data?.detail || 'Impossible de télécharger le rapport PDF.'
  }
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center gap-2 text-sm text-gray-500">
      <NuxtLink to="/participants" class="hover:text-primary hover:underline">Participants</NuxtLink>
      <span aria-hidden="true">/</span>
      <span class="text-gray-700 font-medium">Fiche</span>
    </div>

    <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
      <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
          <User class="w-5 h-5 text-primary" />
        </div>
        Fiche participant
      </h1>
      <div class="flex flex-wrap gap-2">
        <button
          type="button"
          class="inline-flex items-center gap-2 rounded-xl border border-gray-200 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
          @click="telechargerPdf"
        >
          <FileDown class="w-4 h-4" />
          Télécharger le rapport PDF
        </button>
        <NuxtLink
          :to="`/cotisations?participant_id=${id}`"
          class="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2 text-sm font-semibold text-white shadow-md hover:bg-primary-600"
        >
          <Wallet class="w-4 h-4" />
          Voir les cotisations
        </NuxtLink>
        <NuxtLink
          :to="`/participants/${id}/edit`"
          class="inline-flex items-center gap-2 rounded-xl border border-primary px-4 py-2 text-sm font-medium text-primary hover:bg-primary/5"
        >
          <Pencil class="w-4 h-4" />
          Modifier
        </NuxtLink>
        <NuxtLink
          to="/participants"
          class="inline-flex items-center gap-2 rounded-xl border border-gray-200 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          <ArrowLeft class="w-4 h-4" />
          Retour
        </NuxtLink>
      </div>
    </div>

    <div v-if="loading" class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-8 text-center text-gray-500 dark:text-gray-400">
      Chargement…
    </div>

    <div v-else-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">
      {{ error }}
    </div>

    <template v-else-if="participant">
      <!-- Infos civiles -->
      <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-sm">
        <h2 class="mb-4 text-sm font-semibold uppercase tracking-wider text-gray-500 dark:text-gray-400">
          Informations
        </h2>
        <dl class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <dt class="text-xs font-medium text-gray-500 dark:text-gray-400">Nom</dt>
            <dd class="mt-0.5 font-medium text-gray-900 dark:text-gray-100">{{ participant.nom }}</dd>
          </div>
          <div>
            <dt class="text-xs font-medium text-gray-500 dark:text-gray-400">Prénom</dt>
            <dd class="mt-0.5 font-medium text-gray-900 dark:text-gray-100">{{ participant.prenom }}</dd>
          </div>
          <div>
            <dt class="text-xs font-medium text-gray-500 dark:text-gray-400">Téléphone</dt>
            <dd class="mt-0.5 text-gray-700 dark:text-gray-300">{{ participant.telephone || '—' }}</dd>
          </div>
          <div>
            <dt class="text-xs font-medium text-gray-500 dark:text-gray-400">E-mail</dt>
            <dd class="mt-0.5 text-gray-700 dark:text-gray-300">{{ participant.email || '—' }}</dd>
          </div>
          <div>
            <dt class="text-xs font-medium text-gray-500 dark:text-gray-400">Nombre de terrains</dt>
            <dd class="mt-0.5 text-gray-700 dark:text-gray-300">{{ participant.nombre_terrains ?? participant.terrains ?? '—' }}</dd>
          </div>
        </dl>
      </div>

      <!-- KPIs -->
      <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-sm">
        <h2 class="mb-4 text-sm font-semibold uppercase tracking-wider text-gray-500 dark:text-gray-400">
          Indicateurs clés
        </h2>
        <div class="grid gap-4 grid-cols-2 sm:grid-cols-3 lg:grid-cols-5">
          <div class="rounded-xl border border-gray-100 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-700/50 p-4">
            <p class="text-xs font-medium text-gray-500 dark:text-gray-400 flex items-center gap-1">
              <Wallet class="w-3.5 h-3.5" />
              Cotisations
            </p>
            <p class="mt-1 text-xl font-semibold tabular-nums text-gray-900 dark:text-gray-100">
              {{ stats?.nb_cotisations ?? 0 }}
            </p>
          </div>
          <div class="rounded-xl border border-gray-100 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-700/50 p-4">
            <p class="text-xs font-medium text-gray-500 dark:text-gray-400">Payées</p>
            <p class="mt-1 text-xl font-semibold tabular-nums text-gray-900 dark:text-gray-100">
              {{ stats?.nb_cotisations_payees ?? 0 }}
            </p>
          </div>
          <div class="rounded-xl border border-emerald-100 bg-emerald-50/50 p-4">
            <p class="text-xs font-medium text-emerald-700 flex items-center gap-1">
              <TrendingUp class="w-3.5 h-3.5" />
              Total encaissé
            </p>
            <p class="mt-1 text-xl font-semibold tabular-nums text-emerald-900">
              {{ stats ? formatMontant(Number(stats.total_paye)) : '0,00' }} F
            </p>
          </div>
          <div class="rounded-xl border border-gray-100 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-700/50 p-4">
            <p class="text-xs font-medium text-gray-500 dark:text-gray-400">Total attendu</p>
            <p class="mt-1 text-xl font-semibold tabular-nums text-gray-900 dark:text-gray-100">
              {{ formatMontant(totalAttendu) }} F
            </p>
          </div>
          <div class="rounded-xl border border-amber-100 bg-amber-50/50 p-4">
            <p class="text-xs font-medium text-amber-700 flex items-center gap-1">
              <AlertCircle class="w-3.5 h-3.5" />
              Impayé
            </p>
            <p class="mt-1 text-xl font-semibold tabular-nums text-amber-900">
              {{ formatMontant(totalImpaye) }} F
            </p>
          </div>
        </div>
        <div class="mt-4 pt-4 border-t border-gray-100 dark:border-gray-700">
          <div class="inline-flex items-center gap-2 rounded-xl bg-primary/5 dark:bg-primary/10 border border-primary/20 dark:border-primary/30 px-4 py-2">
            <Percent class="w-4 h-4 text-primary" />
            <span class="text-sm font-medium text-gray-700 dark:text-gray-300">Taux de régularité</span>
            <span class="text-lg font-bold tabular-nums text-primary">{{ tauxRegularite.toFixed(1) }} %</span>
          </div>
        </div>
      </div>

      <!-- Graphiques -->
      <div class="grid gap-6 lg:grid-cols-2">
        <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-5 shadow-sm">
          <h2 class="mb-3 text-sm font-semibold text-gray-800 dark:text-gray-200">
            Évolution par année (attendu vs encaissé)
          </h2>
          <div v-if="!statsByYear.length" class="flex h-64 items-center justify-center text-sm text-gray-500 dark:text-gray-400">
            Aucune cotisation pour afficher l'évolution.
          </div>
          <div v-else class="h-64 min-h-[240px]">
            <canvas ref="chartBarRef" />
          </div>
        </div>

        <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-5 shadow-sm">
          <h2 class="mb-3 text-sm font-semibold text-gray-800 dark:text-gray-200">
            Répartition encaissé / impayé
          </h2>
          <div v-if="stats && (Number(stats.total_paye) === 0 && totalImpaye === 0)" class="flex h-64 items-center justify-center text-sm text-gray-500 dark:text-gray-400">
            Aucune donnée à afficher.
          </div>
          <div v-else class="h-64 min-h-[240px]">
            <canvas ref="chartDoughnutRef" />
          </div>
        </div>
      </div>
    </template>
  </div>
</template>
