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
import {
  LayoutDashboard,
  Users,
  MapPin,
  Banknote,
  TrendingUp,
  AlertCircle,
  Percent,
  Target,
  Info
} from 'lucide-vue-next'
import { useApiClient } from '../../plugins/api'
import type { DashboardStats, StatsMois } from '../../types/dashboard'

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

definePageMeta({
  layout: 'default',
  title: 'Tableau de bord'
})

const api = useApiClient()

const loading = ref(true)
const error = ref<string | null>(null)
const stats = ref<DashboardStats | null>(null)
const statsParMois = ref<StatsMois[]>([])
const anneeFiltre = ref<number | null>(new Date().getFullYear())
const anneesDisponibles = [new Date().getFullYear() + 1, new Date().getFullYear(), new Date().getFullYear() - 1, new Date().getFullYear() - 2]

const chartBarRef = ref<HTMLCanvasElement | null>(null)
const chartDoughnutRef = ref<HTMLCanvasElement | null>(null)
let chartBarInstance: Chart | null = null
let chartDoughnutInstance: Chart | null = null

const MOIS_LABELS = ['Janv', 'Fév', 'Mar', 'Avr', 'Mai', 'Juin', 'Juil', 'Août', 'Sept', 'Oct', 'Nov', 'Déc']

const CHART_COLORS = {
  primary: 'rgba(10, 6, 244, 0.85)',
  primaryBorder: 'rgb(10, 6, 244)',
  primaryLight: 'rgba(10, 6, 244, 0.15)',
  gray: 'rgba(156, 163, 175, 0.7)',
  grayBorder: 'rgb(156, 163, 175)',
  amber: 'rgba(245, 158, 11, 0.85)',
  amberBorder: 'rgb(245, 158, 11)'
}

function formatMontant (v: number): string {
  return new Intl.NumberFormat('fr-FR', { minimumFractionDigits: 2 }).format(v)
}

function formatTaux (v: number): string {
  return `${(v * 100).toFixed(1)} %`
}

/** Couleur et libellé selon le taux de recouvrement (indicateur pro) */
const recouvrementStatus = computed(() => {
  if (!stats.value) return { label: '—', color: 'gray', bg: 'bg-gray-50', text: 'text-gray-700', sub: '' }
  const t = stats.value.taux_recouvrement * 100
  if (t >= 90) return { label: 'Excellent', color: 'emerald', bg: 'bg-emerald-50', text: 'text-emerald-800', sub: 'Recouvrement très satisfaisant' }
  if (t >= 70) return { label: 'Bon', color: 'primary', bg: 'bg-primary/5', text: 'text-primary-700', sub: 'Recouvrement dans la norme' }
  if (t >= 50) return { label: 'À surveiller', color: 'amber', bg: 'bg-amber-50', text: 'text-amber-800', sub: 'Relancer les impayés' }
  return { label: 'Critique', color: 'red', bg: 'bg-red-50', text: 'text-red-800', sub: 'Action de recouvrement recommandée' }
})

async function chargerStats () {
  loading.value = true
  error.value = null
  try {
    const query = anneeFiltre.value ? { annee: anneeFiltre.value } : {}
    stats.value = await api<DashboardStats>('/dashboard/stats', { query })
    if (anneeFiltre.value) {
      statsParMois.value = await api<StatsMois[]>('/dashboard/stats-par-mois', {
        query: { annee: anneeFiltre.value }
      })
    } else {
      statsParMois.value = []
    }
  } catch (e: any) {
    error.value = e?.detail || 'Impossible de charger les statistiques.'
    statsParMois.value = []
  } finally {
    loading.value = false
  }
}

function buildBarChart () {
  if (!chartBarRef.value || !statsParMois.value.length) return
  if (chartBarInstance) {
    chartBarInstance.destroy()
    chartBarInstance = null
  }
  const labels = statsParMois.value.map((m) => MOIS_LABELS[m.mois - 1])
  const attendu = statsParMois.value.map((m) => Number(m.montant_attendu))
  const encaisse = statsParMois.value.map((m) => Number(m.montant_encaisse))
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
          data: encaisse,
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
          labels: {
            useBorderRadius: true,
            borderRadius: 4,
            padding: 16,
            font: { size: 12, weight: '500' },
            color: '#374151'
          }
        },
        tooltip: {
          backgroundColor: 'rgba(255, 255, 255, 0.98)',
          titleColor: '#111827',
          bodyColor: '#374151',
          borderColor: '#e5e7eb',
          borderWidth: 1,
          padding: 12,
          cornerRadius: 8,
          callbacks: {
            label: (ctx) => ` ${ctx.dataset.label}: ${formatMontant(ctx.raw as number)} F`
          }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { font: { size: 11 }, color: '#6b7280', maxRotation: 0 }
        },
        y: {
          beginAtZero: true,
          grid: { color: 'rgba(0,0,0,0.04)' },
          ticks: {
            font: { size: 11 },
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
  if (chartDoughnutInstance) {
    chartDoughnutInstance.destroy()
    chartDoughnutInstance = null
  }
  const encaisse = Number(stats.value.total_encaisse)
  const impaye = Number(stats.value.montant_impaye)
  if (encaisse === 0 && impaye === 0) return
  const config: ChartConfiguration<'doughnut'> = {
    type: 'doughnut',
    data: {
      labels: ['Encaissé', 'Impayé'],
      datasets: [
        {
          data: [encaisse, impaye],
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
      layout: { padding: 16 },
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            useBorderRadius: true,
            borderRadius: 4,
            padding: 14,
            font: { size: 12, weight: '500' },
            color: '#374151'
          }
        },
        tooltip: {
          backgroundColor: 'rgba(255, 255, 255, 0.98)',
          titleColor: '#111827',
          bodyColor: '#374151',
          borderColor: '#e5e7eb',
          borderWidth: 1,
          padding: 12,
          cornerRadius: 8,
          callbacks: {
            label: (ctx) => {
              const total = ctx.dataset.data.reduce((a, b) => a + Number(b), 0)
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

onMounted(() => {
  chargerStats()
})

watch(anneeFiltre, () => {
  chargerStats()
})

watch([stats, statsParMois, loading], () => {
  nextTick(() => {
    buildBarChart()
    buildDoughnutChart()
  })
}, { deep: true })

onBeforeUnmount(() => {
  chartBarInstance?.destroy()
  chartDoughnutInstance?.destroy()
})
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
          <LayoutDashboard class="w-5 h-5 text-primary" />
        </div>
        Tableau de bord
      </h1>
      <div class="flex items-center gap-2">
        <label for="annee-dash" class="text-sm font-medium text-gray-600">Année</label>
        <select
          id="annee-dash"
          v-model.number="anneeFiltre"
          class="rounded-xl border border-gray-200 bg-white px-4 py-2 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
        >
          <option :value="null">
            Toutes
          </option>
          <option v-for="y in anneesDisponibles" :key="y" :value="y">
            {{ y }}
          </option>
        </select>
      </div>
    </div>

    <p class="text-sm text-gray-500">
      Vue d’ensemble des indicateurs clés. Les montants sont calculés sur l’ensemble des cotisations
      <template v-if="anneeFiltre">
        pour l’année {{ anneeFiltre }}.
      </template>
      <template v-else>
        (toutes années).
      </template>
    </p>

    <p v-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">{{ error }}</p>

    <!-- En un coup d'œil -->
    <div v-if="!loading && stats" class="rounded-2xl border border-primary/20 bg-primary/5 p-5">
      <h2 class="text-sm font-semibold text-gray-700 mb-4 flex items-center gap-2">
        <Target class="w-4 h-4 text-primary" />
        En un coup d'œil
      </h2>
      <div class="grid gap-6 sm:grid-cols-3">
        <div>
          <p class="text-xs font-medium text-gray-500">Encaissé à ce jour</p>
          <p class="mt-1 text-2xl font-bold tabular-nums text-emerald-700">
            {{ formatMontant(Number(stats.total_encaisse)) }} F
          </p>
        </div>
        <div>
          <p class="text-xs font-medium text-gray-500">Taux de recouvrement</p>
          <p class="mt-1 text-2xl font-bold tabular-nums text-primary">
            {{ formatTaux(stats.taux_recouvrement) }}
          </p>
          <p class="text-xs text-gray-500 mt-0.5">{{ recouvrementStatus.sub }}</p>
        </div>
        <div>
          <p class="text-xs font-medium text-gray-500">Reste à recouvrer</p>
          <p class="mt-1 text-2xl font-bold tabular-nums text-amber-700">
            {{ formatMontant(Number(stats.montant_impaye)) }} F
          </p>
          <p v-if="stats.nb_impayees > 0" class="text-xs text-gray-500 mt-0.5">{{ stats.nb_impayees }} cotisation(s) impayée(s)</p>
        </div>
      </div>
    </div>

    <!-- Performance de recouvrement -->
    <div v-if="!loading && stats" class="rounded-2xl border-2 p-6 shadow-sm" :class="[recouvrementStatus.bg, recouvrementStatus.color === 'emerald' ? 'border-emerald-200' : recouvrementStatus.color === 'red' ? 'border-red-200' : recouvrementStatus.color === 'amber' ? 'border-amber-200' : 'border-primary/30']">
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div class="flex items-center gap-4">
          <div class="w-14 h-14 rounded-xl flex items-center justify-center bg-white/80 shadow-sm">
            <Percent class="w-7 h-7" :class="recouvrementStatus.text" />
          </div>
          <div>
            <p class="text-sm font-semibold text-gray-600">Performance de recouvrement</p>
            <p class="text-3xl font-bold tabular-nums mt-0.5" :class="recouvrementStatus.text">
              {{ formatTaux(stats.taux_recouvrement) }}
            </p>
            <p class="text-xs text-gray-500 mt-1">{{ recouvrementStatus.label }} — {{ recouvrementStatus.sub }}</p>
          </div>
        </div>
        <div class="text-right text-sm text-gray-600">
          <p>{{ formatMontant(Number(stats.total_encaisse)) }} F encaissés sur {{ formatMontant(Number(stats.montant_total_attendu)) }} F attendus</p>
        </div>
      </div>
    </div>

    <h2 class="text-sm font-semibold text-gray-700 mt-6 mb-3 flex items-center gap-2">
      <Info class="w-4 h-4 text-primary" />
      Détail des indicateurs
    </h2>
    <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-5 shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-wider text-gray-500 dark:text-gray-400 flex items-center gap-1.5">
          <Users class="w-3.5 h-3.5" />
          Participants
        </p>
        <p class="mt-2 text-2xl font-semibold text-gray-900 dark:text-gray-100 tabular-nums">
          <span v-if="!loading && stats">{{ stats.nb_participants }}</span>
          <span v-else>—</span>
        </p>
        <p class="mt-1 text-xs text-gray-500 dark:text-gray-400">Adhérents actifs</p>
      </div>
      <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-5 shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-wider text-gray-500 dark:text-gray-400 flex items-center gap-1.5">
          <MapPin class="w-3.5 h-3.5" />
          Total terrains
        </p>
        <p class="mt-2 text-2xl font-semibold text-gray-900 dark:text-gray-100 tabular-nums">
          <span v-if="!loading && stats">{{ stats.total_terrains }}</span>
          <span v-else>—</span>
        </p>
        <p class="mt-1 text-xs text-gray-500">Parcelles déclarées</p>
      </div>
      <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-5 shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-wider text-gray-500 dark:text-gray-400 flex items-center gap-1.5">
          <Banknote class="w-3.5 h-3.5" />
          Chiffre d'affaires attendu
        </p>
        <p class="mt-2 text-2xl font-semibold text-gray-900 dark:text-gray-100 tabular-nums">
          <span v-if="!loading && stats">{{ formatMontant(stats.montant_total_attendu) }} F</span>
          <span v-else>—</span>
        </p>
        <p class="mt-1 text-xs text-gray-500 dark:text-gray-400">Total des cotisations dues</p>
      </div>
      <div class="rounded-2xl border border-emerald-200 dark:border-emerald-800 bg-emerald-50/50 dark:bg-emerald-900/30 p-5 shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-wider text-emerald-700 flex items-center gap-1.5">
          <TrendingUp class="w-3.5 h-3.5" />
          Total encaissé
        </p>
        <p class="mt-2 text-2xl font-semibold text-emerald-900 tabular-nums">
          <span v-if="!loading && stats">{{ formatMontant(stats.total_encaisse) }} F</span>
          <span v-else>—</span>
        </p>
        <p class="mt-1 text-xs text-emerald-700">Montants déjà réglés</p>
      </div>
      <div class="rounded-2xl border border-amber-200 bg-amber-50/50 p-5 shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-wider text-amber-700 flex items-center gap-1.5">
          <AlertCircle class="w-3.5 h-3.5" />
          À recouvrer
        </p>
        <p class="mt-2 text-2xl font-semibold text-amber-900 tabular-nums">
          <span v-if="!loading && stats">{{ stats.nb_impayees }}</span>
          <span v-else>—</span>
          <span v-if="!loading && stats" class="text-base font-medium text-amber-700"> cotisation(s)</span>
        </p>
        <p v-if="!loading && stats && Number(stats.montant_impaye) > 0" class="mt-1 text-sm font-medium text-amber-800">
          {{ formatMontant(stats.montant_impaye) }} F à recouvrer
        </p>
      </div>
      <div class="rounded-2xl border border-primary/30 bg-primary/5 p-5 shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-wider text-primary-700 flex items-center gap-1.5">
          <Percent class="w-3.5 h-3.5" />
          Taux de recouvrement
        </p>
        <p class="mt-2 text-2xl font-bold text-primary tabular-nums">
          <span v-if="!loading && stats">{{ formatTaux(stats.taux_recouvrement) }}</span>
          <span v-else>—</span>
        </p>
        <p class="mt-1 text-xs text-gray-600 dark:text-gray-400">Part des montants attendus déjà encaissés</p>
      </div>
    </div>

    <!-- Graphiques -->
    <div class="grid gap-6 lg:grid-cols-2">
      <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-5 shadow-sm">
        <h2 class="mb-3 text-sm font-semibold text-gray-800 dark:text-gray-200">
          Évolution mensuelle (attendu vs encaissé)
        </h2>
        <div v-if="!anneeFiltre" class="flex h-64 items-center justify-center text-sm text-gray-500 dark:text-gray-400">
          Choisir une année pour afficher le graphique.
        </div>
        <div v-else class="h-72 min-h-[280px]">
          <canvas ref="chartBarRef" />
        </div>
      </div>

      <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-5 shadow-sm">
        <h2 class="mb-3 text-sm font-semibold text-gray-800 dark:text-gray-200">
          Répartition encaissé / impayé
        </h2>
        <div v-if="!loading && stats && stats.total_encaisse === 0 && stats.montant_impaye === 0" class="flex h-72 min-h-[280px] items-center justify-center text-sm text-gray-500 dark:text-gray-400">
          Aucune donnée à afficher.
        </div>
        <div v-else class="h-72 min-h-[280px]">
          <canvas ref="chartDoughnutRef" />
        </div>
      </div>
    </div>

    <!-- Point d'attention -->
    <div
      v-if="!loading && stats && (stats.nb_impayees > 0 || Number(stats.montant_impaye) > 0)"
      class="rounded-2xl border border-amber-200 dark:border-amber-800 bg-amber-50/50 dark:bg-amber-900/30 p-4 flex items-start gap-3"
    >
      <AlertCircle class="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
      <div>
        <p class="font-semibold text-amber-900">Point d'attention</p>
        <p class="text-sm text-amber-800 mt-0.5">
          {{ stats.nb_impayees }} cotisation(s) restante(s) à recouvrer pour un montant de {{ formatMontant(Number(stats.montant_impaye)) }} F.
          <NuxtLink to="/relances" class="font-medium text-primary hover:underline">Consulter les relances WhatsApp</NuxtLink> pour contacter les participants concernés.
        </p>
      </div>
    </div>
  </div>
</template>
