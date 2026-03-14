<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { Wallet } from 'lucide-vue-next'
import { useCotisationsStore } from '../../stores/cotisations'
import { useParticipantsStore } from '../../stores/participants'
import type { Participant } from '../../types/participant'

definePageMeta({
  title: 'Nouvelle cotisation'
})

const cotisationsStore = useCotisationsStore()
const participantsStore = useParticipantsStore()
const toast = useToastStore()
const router = useRouter()

const { items: participants } = storeToRefs(participantsStore)

const MOIS_LIBELLES: Record<number, string> = {
  1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril', 5: 'Mai', 6: 'Juin',
  7: 'Juillet', 8: 'Août', 9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'
}

type ModeCreation = 'un_terrain' | 'tous_terrains'

const mode = ref<ModeCreation>('un_terrain')
const annee = ref(new Date().getFullYear())
const mois = ref(new Date().getMonth() + 1)
const montant = ref<number | null>(null)
const montantTotal = ref<number | null>(null)
const numeroTerrain = ref<number | null>(null)
const paye = ref(false)
const participantId = ref('')
const error = ref<string | null>(null)
const submitting = ref(false)

const selectedParticipant = computed<Participant | null>(() =>
  participants.value.find(p => p.id === participantId.value) ?? null
)

const nombreTerrains = computed(() => {
  const p = selectedParticipant.value
  if (!p) return 0
  return (p as any).nombre_terrains ?? p.terrains ?? 0
})

const optionsTerrains = computed(() => {
  const n = nombreTerrains.value
  return Array.from({ length: n }, (_, i) => i + 1)
})

onMounted(async () => {
  if (participants.value.length === 0) {
    await participantsStore.fetch()
  }
})

const onSubmit = async () => {
  error.value = null
  if (!participantId.value) {
    error.value = 'Veuillez sélectionner un participant.'
    return
  }

  if (mode.value === 'tous_terrains') {
    if (montantTotal.value == null || montantTotal.value < 0) {
      error.value = 'Veuillez saisir un montant total valide.'
      return
    }
    if (nombreTerrains.value < 1) {
      error.value = 'Ce participant doit avoir au moins un terrain.'
      return
    }
    submitting.value = true
    try {
      await cotisationsStore.createTousTerrains({
        participant_id: participantId.value,
        mois: mois.value,
        annee: annee.value,
        montant_total: montantTotal.value,
        paye: paye.value
      })
      toast.success('Cotisations créées.')
      await router.push('/cotisations')
    } catch (e: any) {
      error.value = e?.detail || 'Impossible de créer les cotisations.'
    } finally {
      submitting.value = false
    }
    return
  }

  if (montant.value == null || montant.value < 0) {
    error.value = 'Veuillez saisir un montant valide.'
    return
  }
  if (numeroTerrain.value == null && nombreTerrains.value > 0) {
    error.value = 'Veuillez sélectionner un numéro de terrain.'
    return
  }
  submitting.value = true
  try {
    await cotisationsStore.create({
      annee: annee.value,
      mois: mois.value,
      montant: montant.value,
      paye: paye.value,
      participant_id: participantId.value,
      numero_terrain: numeroTerrain.value ?? undefined
    } as any)
    toast.success('Cotisation créée.')
    await router.push('/cotisations')
  } catch (e: any) {
    error.value = e?.detail || 'Impossible de créer la cotisation.'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center gap-2 text-sm text-gray-500">
      <NuxtLink to="/cotisations" class="hover:text-primary hover:underline">
        Cotisations
      </NuxtLink>
      <span aria-hidden="true">/</span>
      <span class="text-gray-700 font-medium">Nouvelle</span>
    </div>

    <div>
      <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
          <Wallet class="w-5 h-5 text-primary" />
        </div>
        Nouvelle cotisation
      </h1>
      <p class="mt-1 text-sm text-gray-500">
        Choisissez un terrain spécifique ou créez une cotisation pour tous les terrains du participant (montant réparti automatiquement).
      </p>
    </div>

    <form
      class="space-y-6 rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-sm"
      @submit.prevent="onSubmit"
    >
      <div class="space-y-3 rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-700/30 p-4">
        <p class="text-sm font-medium text-gray-700">Type de création</p>
        <div class="flex gap-6">
          <label class="flex cursor-pointer items-center gap-2">
            <input v-model="mode" type="radio" value="un_terrain" class="text-primary focus:ring-primary">
            <span class="text-sm text-gray-700">Un terrain spécifique</span>
          </label>
          <label class="flex cursor-pointer items-center gap-2">
            <input v-model="mode" type="radio" value="tous_terrains" class="text-primary focus:ring-primary">
            <span class="text-sm text-gray-700">Tous les terrains (montant réparti)</span>
          </label>
        </div>
      </div>

      <div class="grid gap-6 md:grid-cols-2">
        <div class="space-y-2">
          <label class="block text-sm font-medium text-gray-700">Participant</label>
          <select
            v-model="participantId"
            required
            class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option value="" disabled>Sélectionnez un participant</option>
            <option v-for="p in participants" :key="p.id" :value="p.id">
              {{ p.nom }} {{ p.prenom }}
              <template v-if="((p as any).nombre_terrains ?? p.terrains) > 0">
                ({{ (p as any).nombre_terrains ?? p.terrains }} terrain(s))
              </template>
            </option>
          </select>
        </div>
        <div class="space-y-2">
          <label class="block text-sm font-medium text-gray-700">Année</label>
          <input
            v-model.number="annee"
            type="number"
            min="2025"
            max="2100"
            required
            class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
        </div>
        <div class="space-y-2">
          <label class="block text-sm font-medium text-gray-700">Mois</label>
          <select
            v-model.number="mois"
            required
            class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option v-for="(lib, num) in MOIS_LIBELLES" :key="num" :value="num">{{ lib }}</option>
          </select>
        </div>
        <template v-if="mode === 'un_terrain'">
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">Numéro de terrain</label>
            <select
              v-model.number="numeroTerrain"
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
              <option :value="null" disabled>{{ nombreTerrains > 0 ? 'Sélectionnez' : 'Aucun terrain' }}</option>
              <option v-for="t in optionsTerrains" :key="t" :value="t">Terrain {{ t }}</option>
            </select>
          </div>
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">Montant (F)</label>
            <input
              v-model.number="montant"
              type="number"
              min="0"
              step="0.01"
              placeholder="0.00"
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
          </div>
        </template>
        <template v-else>
          <div class="space-y-2 md:col-span-2">
            <label class="block text-sm font-medium text-gray-700">Montant total (F) — réparti entre les {{ nombreTerrains }} terrain(s)</label>
            <input
              v-model.number="montantTotal"
              type="number"
              min="0"
              step="0.01"
              placeholder="0.00"
              class="w-full max-w-xs rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
            <p v-if="nombreTerrains > 0 && montantTotal != null && montantTotal > 0" class="mt-1 text-xs text-gray-500">
              Soit {{ (montantTotal / nombreTerrains).toFixed(2) }} F par terrain
            </p>
          </div>
        </template>
      </div>

      <div class="flex items-center gap-3 rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-700/30 px-4 py-2.5">
        <input id="paye-new" v-model="paye" type="checkbox" class="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary">
        <label for="paye-new" class="text-sm font-medium text-gray-700">Cotisation(s) payée(s)</label>
      </div>

      <p v-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">
        {{ error }}
      </p>

      <div class="flex flex-wrap justify-end gap-2 border-t border-gray-200 pt-4">
        <NuxtLink
          to="/cotisations"
          class="rounded-xl border border-gray-200 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Annuler
        </NuxtLink>
        <button
          type="submit"
          :disabled="submitting"
          class="rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600 disabled:opacity-50"
        >
          {{ submitting ? 'Création…' : (mode === 'tous_terrains' ? 'Créer les cotisations' : 'Créer la cotisation') }}
        </button>
      </div>
    </form>
  </div>
</template>
