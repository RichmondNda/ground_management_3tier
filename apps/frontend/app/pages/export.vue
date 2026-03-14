<script setup lang="ts">
import { Download } from 'lucide-vue-next'
import { useRuntimeConfig } from '#app'
import { useAuthStore } from '../stores/auth'

definePageMeta({
  title: 'Export Excel'
})

const config = useRuntimeConfig()
const auth = useAuthStore()

const annee = ref<number | null>(new Date().getFullYear())
const mois = ref<number | null>(null)
const paye = ref<boolean | null>(null)
const loading = ref(false)
const error = ref<string | null>(null)

const annees = [new Date().getFullYear() + 1, new Date().getFullYear(), new Date().getFullYear() - 1, new Date().getFullYear() - 2]

async function telechargerExcel () {
  loading.value = true
  error.value = null
  try {
    const params = new URLSearchParams()
    if (annee.value != null) params.set('annee', String(annee.value))
    if (mois.value != null) params.set('mois', String(mois.value))
    if (paye.value !== null) params.set('paye', String(paye.value))
    const url = `${config.public.apiBase}/export/excel?${params.toString()}`
    const blob = await $fetch<Blob>(url, {
      headers: { Authorization: `Bearer ${auth.accessToken}` },
      responseType: 'blob'
    })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = `export_medd_${new Date().toISOString().slice(0, 10)}.xlsx`
    link.click()
    URL.revokeObjectURL(link.href)
  } catch (e: any) {
    error.value = e?.data?.detail || e?.detail || 'Erreur lors du téléchargement.'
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
      <span class="text-gray-700 font-medium">Export Excel</span>
    </div>

    <div>
      <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
          <Download class="w-5 h-5 text-primary" />
        </div>
        Export Excel
      </h1>
      <p class="mt-1 text-sm text-gray-500">
        Téléchargez les participants (tous) et les cotisations (filtrées) en fichier .xlsx.
      </p>
    </div>

    <p v-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">{{ error }}</p>

    <div class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-800 p-6">
      <h2 class="mb-4 text-sm font-semibold text-gray-700 dark:text-gray-300">Filtres (cotisations uniquement)</h2>
      <div class="flex flex-wrap items-end gap-4">
        <div class="space-y-2">
          <label class="block text-xs font-medium text-gray-600 dark:text-gray-400">Année</label>
          <select
            v-model.number="annee"
            class="rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option :value="null">Toutes</option>
            <option v-for="y in annees" :key="y" :value="y">{{ y }}</option>
          </select>
        </div>
        <div class="space-y-2">
          <label class="block text-xs font-medium text-gray-600 dark:text-gray-400">Mois</label>
          <select
            v-model.number="mois"
            class="rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option :value="null">Tous</option>
            <option v-for="m in 12" :key="m" :value="m">{{ m }}</option>
          </select>
        </div>
        <div class="space-y-2">
          <label class="block text-xs font-medium text-gray-600 dark:text-gray-400">Statut</label>
          <select
            v-model="paye"
            class="rounded-xl border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-700 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option :value="null">Tous</option>
            <option :value="true">Payé</option>
            <option :value="false">Impayé</option>
          </select>
        </div>
        <button
          type="button"
          class="rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600 disabled:opacity-50"
          :disabled="loading"
          @click="telechargerExcel"
        >
          {{ loading ? 'Téléchargement…' : 'Télécharger le fichier Excel' }}
        </button>
      </div>
    </div>
  </div>
</template>
