<script setup lang="ts">
import { MessageCircle } from 'lucide-vue-next'
import { useApiClient } from '../plugins/api'
import type { RelanceParticipant } from '../types/relances'

definePageMeta({
  title: 'Relances WhatsApp'
})

const api = useApiClient()
const loading = ref(true)
const error = ref<string | null>(null)
const list = ref<RelanceParticipant[]>([])

const MOIS_LABELS: Record<number, string> = {
  1: 'Janv.', 2: 'Fév.', 3: 'Mars', 4: 'Avr.', 5: 'Mai', 6: 'Juin',
  7: 'Juil.', 8: 'Août', 9: 'Sept.', 10: 'Oct.', 11: 'Nov.', 12: 'Déc.'
}

function libelleMois (mois: number): string {
  return MOIS_LABELS[mois] ?? String(mois)
}

function formatMontant (v: number): string {
  return new Intl.NumberFormat('fr-FR', { minimumFractionDigits: 2 }).format(v)
}

/** Périodes impayées en texte court (ex. "Janv. 2026, Fév. 2026") */
function periodesTexte (item: RelanceParticipant): string {
  return item.cotisations_impayees
    .map((c) => `${libelleMois(c.mois)} ${c.annee}`)
    .join(', ')
}

/** Message de relance personnalisé */
function messageRelance (item: RelanceParticipant): string {
  const total = formatMontant(item.montant_total_impaye)
  const periodes = periodesTexte(item)
  return `Bonjour ${item.prenom} ${item.nom},\n\nVous avez des cotisations impayées pour un total de ${total} F (périodes : ${periodes}).\nMerci de régulariser votre situation.`
}

/** Normalise le numéro pour wa.me (chiffres uniquement, sans + ni espaces) */
function phoneForWhatsApp (tel: string | null): string | null {
  if (!tel) return null
  const digits = tel.replace(/\D/g, '')
  return digits.length >= 8 ? digits : null
}

/** URL wa.me avec message pré-rempli */
function waMeUrl (item: RelanceParticipant): string | null {
  const num = phoneForWhatsApp(item.telephone)
  if (!num) return null
  const text = encodeURIComponent(messageRelance(item))
  return `https://wa.me/${num}?text=${text}`
}

onMounted(async () => {
  loading.value = true
  error.value = null
  try {
    list.value = await api<RelanceParticipant[]>('/relances/impayes')
  } catch (e: any) {
    error.value = e?.detail || 'Impossible de charger la liste des impayés.'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center gap-2 text-sm text-gray-500">
      <NuxtLink to="/dashboard" class="hover:text-primary hover:underline">Tableau de bord</NuxtLink>
      <span aria-hidden="true">/</span>
      <span class="text-gray-700 font-medium">Relances WhatsApp</span>
    </div>

    <div>
      <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
          <MessageCircle class="w-5 h-5 text-primary" />
        </div>
        Relances WhatsApp
      </h1>
      <p class="mt-1 text-sm text-gray-500">
        Participants avec cotisations impayées, triés par montant décroissant. Ouvrez WhatsApp pour envoyer un message de relance personnalisé.
      </p>
    </div>

    <p v-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">{{ error }}</p>

    <div v-if="loading" class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-8 text-center text-sm text-gray-500 dark:text-gray-400">
      Chargement…
    </div>

    <div v-else-if="list.length === 0" class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-8 text-center text-sm text-gray-500 dark:text-gray-400">
      Aucun participant avec cotisation impayée.
    </div>

    <div v-else class="overflow-x-auto rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 shadow-sm">
      <table class="min-w-full text-left text-sm">
        <thead class="border-b border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-700/50 text-xs font-semibold uppercase tracking-wider text-gray-600 dark:text-gray-400">
          <tr>
            <th class="px-4 py-3">Participant</th>
            <th class="px-4 py-3">Téléphone</th>
            <th class="px-4 py-3">Montant impayé</th>
            <th class="px-4 py-3">Périodes</th>
            <th class="px-4 py-3 text-right">Action</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="item in list"
            :key="item.participant_id"
            class="border-t border-gray-100 dark:border-gray-700 hover:bg-gray-50/50 dark:hover:bg-gray-700/50"
          >
            <td class="px-4 py-3 font-medium text-gray-900 dark:text-gray-100">{{ item.nom }} {{ item.prenom }}</td>
            <td class="px-4 py-3 text-gray-600 dark:text-gray-400">{{ item.telephone || '—' }}</td>
            <td class="px-4 py-3 tabular-nums font-medium text-amber-700">{{ formatMontant(item.montant_total_impaye) }} F</td>
            <td class="px-4 py-3 text-gray-600 dark:text-gray-400">{{ periodesTexte(item) }}</td>
            <td class="px-4 py-3 text-right">
              <a
                v-if="waMeUrl(item)"
                :href="waMeUrl(item)!"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-700"
              >
                Ouvrir WhatsApp
              </a>
              <span v-else class="text-xs text-gray-400">Pas de numéro</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
