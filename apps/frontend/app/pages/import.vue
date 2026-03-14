<script setup lang="ts">
import { Upload } from 'lucide-vue-next'
import { useRuntimeConfig } from '#app'
import { useAuthStore } from '../stores/auth'

definePageMeta({
  title: 'Import Excel'
})

const config = useRuntimeConfig()
const auth = useAuthStore()

const file = ref<File | null>(null)
const loading = ref(false)
const error = ref<string | null>(null)
const result = ref<{
  participants_created: number
  participants_updated: number
  cotisations_created: number
  errors: Array<{ sheet: string; row: number; message: string }>
} | null>(null)

async function telechargerModele () {
  try {
    const url = `${config.public.apiBase}/import/template`
    const blob = await $fetch<Blob>(url, {
      headers: { Authorization: `Bearer ${auth.accessToken}` },
      responseType: 'blob'
    })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = 'modele_import_medd.xlsx'
    link.click()
    URL.revokeObjectURL(link.href)
  } catch (e: any) {
    error.value = e?.data?.detail || 'Erreur lors du téléchargement du modèle.'
  }
}

function onFileChange (e: Event) {
  const input = e.target as HTMLInputElement
  file.value = input.files?.[0] ?? null
  result.value = null
  error.value = null
}

async function soumettreImport () {
  if (!file.value) {
    error.value = 'Veuillez sélectionner un fichier.'
    return
  }
  loading.value = true
  error.value = null
  result.value = null
  try {
    const formData = new FormData()
    formData.append('file', file.value)
    const url = `${config.public.apiBase}/import/excel`
    const data = await $fetch<typeof result.value>(url, {
      method: 'POST',
      headers: { Authorization: `Bearer ${auth.accessToken}` },
      body: formData
    })
    result.value = data
  } catch (e: any) {
    error.value = e?.data?.detail || e?.detail || 'Erreur lors de l\'import.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center gap-2 text-sm text-gray-500">
      <NuxtLink to="/dashboard" class="hover:text-primary hover:underline">Tableau de bord</NuxtLink>
      <span aria-hidden="true">/</span>
      <span class="text-gray-700 font-medium">Import Excel</span>
    </div>

    <div>
      <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
          <Upload class="w-5 h-5 text-primary" />
        </div>
        Import Excel
      </h1>
      <p class="mt-1 text-sm text-gray-500">
        Importez des participants et des cotisations depuis un fichier Excel (.xlsx). Téléchargez d'abord le modèle, remplissez-le puis déposez le fichier ci-dessous.
      </p>
    </div>

    <p v-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">{{ error }}</p>

    <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-sm">
      <h2 class="mb-3 text-sm font-semibold text-gray-700 dark:text-gray-300">Fichier modèle</h2>
      <button
        type="button"
        class="rounded-xl border border-gray-200 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
        @click="telechargerModele"
      >
        Télécharger le modèle Excel
      </button>
      <p class="mt-2 text-xs text-gray-500 dark:text-gray-400">
        Feuille « Participants » : nom, prenom, nombre_terrains, telephone, email. Feuille « Cotisations » : nom, prenom, mois, annee, montant, paye (oui/non), numero_terrain.
      </p>
    </div>

    <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-800 p-6">
      <h2 class="mb-3 text-sm font-semibold text-gray-700 dark:text-gray-300">Importer un fichier</h2>
      <input
        type="file"
        accept=".xlsx,.xls"
        class="block w-full text-sm text-gray-600 file:mr-4 file:rounded-xl file:border-0 file:bg-primary file:px-4 file:py-2.5 file:text-sm file:font-medium file:text-white file:hover:bg-primary-600"
        @change="onFileChange"
      >
      <button
        type="button"
        class="mt-4 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600 disabled:opacity-50"
        :disabled="!file || loading"
        @click="soumettreImport"
      >
        {{ loading ? 'Import en cours…' : 'Lancer l\'import' }}
      </button>
    </div>

    <div v-if="result" class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-sm">
      <h2 class="mb-3 text-sm font-semibold text-gray-700 dark:text-gray-300">Résultat de l'import</h2>
      <ul class="space-y-1 text-sm text-gray-700 dark:text-gray-300">
        <li>Participants créés : {{ result.participants_created }}</li>
        <li>Participants mis à jour : {{ result.participants_updated }}</li>
        <li>Cotisations créées : {{ result.cotisations_created }}</li>
      </ul>
      <div v-if="result.errors.length" class="mt-4">
        <p class="text-xs font-medium text-amber-700">Erreurs ({{ result.errors.length }})</p>
        <ul class="mt-1 max-h-48 overflow-y-auto rounded-xl border border-amber-200 bg-amber-50/50 p-3 text-xs text-amber-900">
          <li v-for="(err, i) in result.errors" :key="i">{{ err.sheet }} ligne {{ err.row }} : {{ err.message }}</li>
        </ul>
      </div>
    </div>
  </div>
</template>
