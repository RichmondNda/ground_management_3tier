<script setup lang="ts">
import { LayoutDashboard } from 'lucide-vue-next'
const route = useRoute()
const annee = computed(() => route.params.annee)
definePageMeta({ title: 'Dashboard par année' })
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center gap-2 text-sm text-gray-500">
      <NuxtLink to="/dashboard" class="hover:text-primary hover:underline">Tableau de bord</NuxtLink>
      <span aria-hidden="true">/</span>
      <span class="text-gray-700 dark:text-gray-300 font-medium">Année {{ annee }}</span>
    </div>
    <div>
      <h1 class="text-2xl font-bold text-gray-900 dark:text-gray-100 flex items-center gap-2">
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
          <LayoutDashboard class="w-5 h-5 text-primary" />
        </div>
        Dashboard – Année {{ annee }}
      </h1>
      <p class="mt-1 text-sm text-gray-500">
      Vue de démonstration pour l’année sélectionnée. Les statistiques réelles seront affichées ici
      lorsque le backend sera connecté.
      </p>
    </div>
  </div>
</template>

