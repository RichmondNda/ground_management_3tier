<script setup lang="ts">
import { Wallet } from 'lucide-vue-next'
import { useCotisationsStore } from '../../../stores/cotisations'
import { useApiClient } from '../../../plugins/api'
import type { CotisationParticipant } from '../../../types/cotisation'

const route = useRoute()
const router = useRouter()
const store = useCotisationsStore()
const api = useApiClient()
const toast = useToastStore()

const id = computed(() => String(route.params.id))

const annee = ref<number | null>(null)
const mois = ref<number | null>(null)
const montant = ref<number | null>(null)
const paye = ref(false)
const participantId = ref('')
const participantNom = ref('')
const participantDetails = ref<CotisationParticipant | null>(null)
const numeroTerrain = ref<number | null>(null)
const loading = ref(true)
const submitting = ref(false)
const error = ref<string | null>(null)

definePageMeta({
  title: 'Édition cotisation'
})

const MOIS_LIBELLES: Record<number, string> = {
  1: 'Janvier', 2: 'Février', 3: 'Mars', 4: 'Avril', 5: 'Mai', 6: 'Juin',
  7: 'Juillet', 8: 'Août', 9: 'Septembre', 10: 'Octobre', 11: 'Novembre', 12: 'Décembre'
}

onMounted(async () => {
  loading.value = true
  error.value = null

  const existing = store.items.find((c) => String(c.id) === id.value)
  if (existing) {
    annee.value = existing.annee
    mois.value = existing.mois
    montant.value = typeof existing.montant === 'string' ? parseFloat(existing.montant) : existing.montant
    paye.value = existing.paye
    participantId.value = existing.participant_id
    participantNom.value = existing.participant
      ? `${existing.participant.nom} ${existing.participant.prenom}`
      : (existing.participant_nom ?? '')
    participantDetails.value = existing.participant ?? null
    numeroTerrain.value = existing.numero_terrain ?? null
  }

  try {
    const c = await api<any>(`/cotisations/${id.value}`)
    if (c) {
      annee.value = c.annee
      mois.value = c.mois
      montant.value = typeof c.montant === 'string' ? parseFloat(c.montant) : c.montant
      paye.value = c.paye
      participantId.value = c.participant_id
      participantNom.value = c.participant
        ? `${c.participant.nom} ${c.participant.prenom}`
        : (c.participant_nom ?? '')
      participantDetails.value = c.participant ?? null
      numeroTerrain.value = c.numero_terrain ?? null
    }
  } catch (e: any) {
    if (!existing) {
      error.value = e?.detail || 'Impossible de charger la cotisation.'
    }
  } finally {
    loading.value = false
  }
})

const onSubmit = async () => {
  error.value = null
  if (annee.value == null || mois.value == null || montant.value == null) {
    error.value = 'Veuillez remplir année, mois et montant.'
    return
  }
  submitting.value = true
  try {
    await store.update(id.value, {
      annee: annee.value,
      mois: mois.value,
      montant: montant.value,
      paye: paye.value,
      participant_id: participantId.value,
      numero_terrain: numeroTerrain.value ?? undefined
    } as any)
    toast.success('Cotisation enregistrée.')
    await router.push('/cotisations')
  } catch (e: any) {
    error.value = e?.detail || 'Impossible de mettre à jour la cotisation.'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center gap-2 text-sm text-gray-500">
      <NuxtLink to="/cotisations" class="hover:text-primary hover:underline">Cotisations</NuxtLink>
      <span aria-hidden="true">/</span>
      <span class="text-gray-700 font-medium">Modifier</span>
    </div>

    <div>
      <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
          <Wallet class="w-5 h-5 text-primary" />
        </div>
        Modifier la cotisation
      </h1>
      <p class="mt-1 text-sm text-gray-500">
        Mettez à jour les informations puis enregistrez. Le participant ne peut pas être modifié.
      </p>
    </div>

    <div
      v-if="loading"
      class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-8 text-center text-gray-500 dark:text-gray-400"
    >
      Chargement…
    </div>

    <form
      v-else
      class="space-y-6 rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-sm"
      @submit.prevent="onSubmit"
    >
      <div class="grid gap-6 md:grid-cols-2">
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
      </div>

      <div class="grid gap-6 md:grid-cols-2">
        <div class="space-y-2">
          <label class="block text-sm font-medium text-gray-700">Montant (F)</label>
          <input
            v-model.number="montant"
            type="number"
            min="0"
            step="0.01"
            required
            class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
        </div>
        <div class="space-y-2">
          <label class="block text-sm font-medium text-gray-700">Participant</label>
          <div class="rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 px-4 py-2.5 text-sm text-gray-700 dark:text-gray-300">
            <p class="font-medium">{{ participantNom || participantId || '—' }}</p>
            <p v-if="numeroTerrain != null" class="mt-1 text-xs text-gray-600">Terrain {{ numeroTerrain }}</p>
            <template v-if="participantDetails">
              <p v-if="participantDetails.telephone" class="mt-1 text-xs text-gray-500">{{ participantDetails.telephone }}</p>
              <p v-if="participantDetails.email" class="text-xs text-gray-500">{{ participantDetails.email }}</p>
            </template>
          </div>
          <p class="mt-1 text-xs text-gray-500">Le participant ne peut pas être modifié sur une cotisation existante.</p>
        </div>
      </div>

      <div class="flex items-center gap-3 rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-700/30 px-4 py-2.5">
        <input id="paye" v-model="paye" type="checkbox" class="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary">
        <label for="paye" class="text-sm font-medium text-gray-700">Cotisation payée</label>
      </div>

      <p v-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">{{ error }}</p>

      <div class="flex flex-wrap justify-end gap-2 border-t border-gray-200 pt-4">
        <NuxtLink to="/cotisations" class="rounded-xl border border-gray-200 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50">
          Annuler
        </NuxtLink>
        <button
          type="submit"
          :disabled="submitting"
          class="rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600 disabled:opacity-50"
        >
          {{ submitting ? 'Enregistrement…' : 'Enregistrer' }}
        </button>
      </div>
    </form>
  </div>
</template>
