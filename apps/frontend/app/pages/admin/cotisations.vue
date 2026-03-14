<script setup lang="ts">
import { Settings2, ArrowLeft } from 'lucide-vue-next'
import { useApiClient } from '../../plugins/api'

definePageMeta({
  title: 'Outils cotisations'
})

const api = useApiClient()
const error = ref<string | null>(null)
const success = ref<string | null>(null)

// Génération mensuelle
const genAnnee = ref(new Date().getFullYear())
const genMois = ref(new Date().getMonth() + 1)
const genLoading = ref(false)
const genResult = ref<number | null>(null)

// Modification en masse
const masseAnnee = ref(new Date().getFullYear())
const masseMois = ref<number | null>(null)
const massePaye = ref<boolean | null>(null)
const masseMontant = ref<string>('')
const masseLoading = ref(false)
const masseResult = ref<number | null>(null)

// Suppression période
const delAnnee = ref(new Date().getFullYear())
const delMois = ref(new Date().getMonth() + 1)
const delLoading = ref(false)
const delConfirm = ref('')
const delResult = ref<number | null>(null)

const annees = [new Date().getFullYear() + 1, new Date().getFullYear(), new Date().getFullYear() - 1]

function clearMessages () {
  error.value = null
  success.value = null
}

async function genererMensuel () {
  genLoading.value = true
  genResult.value = null
  clearMessages()
  try {
    const r = await api<{ created: number }>('/cotisations/generer-mensuel', {
      method: 'POST',
      body: { annee: genAnnee.value, mois: genMois.value }
    })
    genResult.value = r.created
    success.value = `${r.created} cotisation(s) créée(s).`
  } catch (e: any) {
    error.value = e?.detail || 'Erreur lors de la génération.'
  } finally {
    genLoading.value = false
  }
}

async function modifierMasse () {
  if (massePaye.value === null && !masseMontant.value.trim()) {
    error.value = 'Indiquez au moins le statut payé ou le montant.'
    return
  }
  masseLoading.value = true
  masseResult.value = null
  clearMessages()
  try {
    const body: { annee: number; mois?: number; paye?: boolean; montant?: number } = { annee: masseAnnee.value }
    if (masseMois.value != null) body.mois = masseMois.value
    if (massePaye.value !== null) body.paye = massePaye.value
    if (masseMontant.value.trim()) body.montant = parseFloat(masseMontant.value.replace(',', '.'))
    const r = await api<{ updated: number }>('/cotisations/masse', {
      method: 'PATCH',
      body
    })
    masseResult.value = r.updated
    success.value = `${r.updated} cotisation(s) mise(s) à jour.`
  } catch (e: any) {
    error.value = e?.detail || 'Erreur lors de la modification.'
  } finally {
    masseLoading.value = false
  }
}

async function supprimerPeriode () {
  if (delConfirm.value !== 'SUPPRIMER') {
    error.value = 'Tapez SUPPRIMER pour confirmer.'
    return
  }
  delLoading.value = true
  delResult.value = null
  clearMessages()
  try {
    const r = await api<{ deleted: number }>('/cotisations/supprimer-periode', {
      method: 'POST',
      body: { annee: delAnnee.value, mois: delMois.value }
    })
    delResult.value = r.deleted
    success.value = `${r.deleted} cotisation(s) supprimée(s).`
    delConfirm.value = ''
  } catch (e: any) {
    error.value = e?.detail || 'Erreur lors de la suppression.'
  } finally {
    delLoading.value = false
  }
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center gap-2 text-sm text-gray-500">
      <NuxtLink to="/admin/users" class="inline-flex items-center gap-1 hover:text-primary hover:underline">
        <ArrowLeft class="w-4 h-4" />
        Administration
      </NuxtLink>
      <span aria-hidden="true">/</span>
      <span class="text-gray-700 font-medium">Outils cotisations</span>
    </div>
    <div>
      <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
          <Settings2 class="w-5 h-5 text-primary" />
        </div>
        Outils cotisations
      </h1>
      <p class="mt-1 text-sm text-gray-500">
        Génération mensuelle, modification en masse et suppression par période. Utilisez avec précaution.
      </p>
    </div>

    <p v-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">{{ error }}</p>
    <p v-if="success" class="rounded-xl bg-emerald-50 border border-emerald-100 px-4 py-2.5 text-sm text-emerald-700">{{ success }}</p>

    <div class="grid gap-6 md:grid-cols-2">
      <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-sm">
        <h2 class="mb-3 text-sm font-semibold text-gray-800">Générer les cotisations du mois</h2>
        <p class="mb-4 text-xs text-gray-500">
          Crée une cotisation par terrain pour chaque participant (montant = prix configuré). Les doublons sont ignorés.
        </p>
        <div class="flex flex-wrap items-end gap-4">
          <div class="space-y-2">
            <label class="block text-xs font-medium text-gray-600">Année</label>
            <select v-model.number="genAnnee" class="rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20">
              <option v-for="y in annees" :key="y" :value="y">{{ y }}</option>
            </select>
          </div>
          <div class="space-y-2">
            <label class="block text-xs font-medium text-gray-600">Mois</label>
            <select v-model.number="genMois" class="rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20">
              <option v-for="m in 12" :key="m" :value="m">{{ m }}</option>
            </select>
          </div>
          <button
            type="button"
            class="rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600 disabled:opacity-50"
            :disabled="genLoading"
            @click="genererMensuel"
          >
            {{ genLoading ? 'Génération…' : 'Générer' }}
          </button>
        </div>
        <p v-if="genResult !== null" class="mt-3 text-sm text-gray-600">{{ genResult }} cotisation(s) créée(s).</p>
      </div>

      <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-sm">
        <h2 class="mb-3 text-sm font-semibold text-gray-800">Modifier en masse</h2>
        <p class="mb-4 text-xs text-gray-500">
          Applique un statut payé ou un montant à toutes les cotisations d'une période (année, optionnellement mois).
        </p>
        <div class="space-y-4">
          <div class="flex flex-wrap gap-4">
            <div class="space-y-2">
              <label class="block text-xs font-medium text-gray-600">Année</label>
              <select v-model.number="masseAnnee" class="rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20">
                <option v-for="y in annees" :key="y" :value="y">{{ y }}</option>
              </select>
            </div>
            <div class="space-y-2">
              <label class="block text-xs font-medium text-gray-600">Mois</label>
              <select v-model.number="masseMois" class="w-24 rounded-xl border border-gray-200 bg-gray-50/50 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20">
                <option :value="null">Tous</option>
                <option v-for="m in 12" :key="m" :value="m">{{ m }}</option>
              </select>
            </div>
          </div>
          <div class="flex flex-wrap gap-4">
            <div class="space-y-2">
              <label class="block text-xs font-medium text-gray-600">Statut payé</label>
              <select v-model="massePaye" class="w-28 rounded-xl border border-gray-200 bg-gray-50/50 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20">
                <option :value="null">—</option>
                <option :value="true">Payé</option>
                <option :value="false">Impayé</option>
              </select>
            </div>
            <div class="space-y-2">
              <label class="block text-xs font-medium text-gray-600">Montant (F)</label>
              <input v-model="masseMontant" type="text" placeholder="Optionnel" class="w-28 rounded-xl border border-gray-200 bg-gray-50/50 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20">
            </div>
          </div>
          <button
            type="button"
            class="rounded-xl border border-primary px-4 py-2.5 text-sm font-medium text-primary hover:bg-primary/5 disabled:opacity-50"
            :disabled="masseLoading || (massePaye === null && !masseMontant.trim())"
            @click="modifierMasse"
          >
            {{ masseLoading ? 'Modification…' : 'Appliquer' }}
          </button>
        </div>
        <p v-if="masseResult !== null" class="mt-3 text-sm text-gray-600">{{ masseResult }} cotisation(s) mise(s) à jour.</p>
      </div>
    </div>

    <div class="rounded-2xl border border-red-200 bg-red-50/30 p-6">
      <h2 class="mb-3 text-sm font-semibold text-red-800">Supprimer une période</h2>
      <p class="mb-4 text-xs text-red-700/80">Supprime toutes les cotisations du mois choisi. Action irréversible.</p>
      <div class="flex flex-wrap items-end gap-4">
        <div class="space-y-2">
          <label class="block text-xs font-medium text-gray-600">Année</label>
          <select v-model.number="delAnnee" class="rounded-xl border border-gray-200 bg-white px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20">
            <option v-for="y in annees" :key="y" :value="y">{{ y }}</option>
          </select>
        </div>
        <div class="space-y-2">
          <label class="block text-xs font-medium text-gray-600">Mois</label>
          <select v-model.number="delMois" class="rounded-xl border border-gray-200 bg-white px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20">
            <option v-for="m in 12" :key="m" :value="m">{{ m }}</option>
          </select>
        </div>
        <div class="space-y-2">
          <label class="block text-xs font-medium text-gray-600">Confirmer : tapez SUPPRIMER</label>
          <input v-model="delConfirm" type="text" placeholder="SUPPRIMER" class="w-40 rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-red-500 focus:outline-none focus:ring-2 focus:ring-red-500/20">
        </div>
        <button
          type="button"
          class="rounded-xl bg-red-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-red-700 disabled:opacity-50"
          :disabled="delLoading || delConfirm !== 'SUPPRIMER'"
          @click="supprimerPeriode"
        >
          {{ delLoading ? 'Suppression…' : 'Supprimer la période' }}
        </button>
      </div>
      <p v-if="delResult !== null" class="mt-3 text-sm text-gray-600">{{ delResult }} cotisation(s) supprimée(s).</p>
    </div>
  </div>
</template>
