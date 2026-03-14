<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-gray-50 via-primary/5 to-gray-100 dark:from-gray-900 dark:via-gray-900 dark:to-gray-800 relative px-4 py-8">
    <button
      type="button"
      class="absolute top-4 right-4 inline-flex items-center justify-center rounded-xl border border-gray-200 dark:border-gray-600 p-2.5 text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
      :aria-label="isDark ? 'Passer en mode clair' : 'Passer en mode sombre'"
      @click="toggleTheme"
    >
      <Sun v-if="isDark" class="w-5 h-5" />
      <Moon v-else class="w-5 h-5" />
    </button>
    <div class="w-full max-w-md bg-white dark:bg-gray-800 shadow-xl rounded-2xl border border-gray-200 dark:border-gray-700 overflow-hidden">
      <div class="bg-primary px-8 py-7 text-center relative overflow-hidden">
        <div class="absolute inset-0 opacity-10">
          <div class="absolute top-0 left-1/4 w-32 h-32 rounded-full bg-white -translate-y-1/2" />
          <div class="absolute bottom-0 right-1/4 w-24 h-24 rounded-full bg-white translate-y-1/2" />
        </div>
        <div class="relative inline-flex w-14 h-14 rounded-xl bg-white/20 items-center justify-center mb-3 shadow-inner">
          <IconLayoutDashboard class="w-8 h-8 text-white" />
        </div>
        <h1 class="relative text-xl font-bold text-white">MEDD</h1>
        <p class="relative text-white/90 text-sm mt-1">Gestion des cotisations</p>
      </div>
      <div class="p-8">
        <slot />
      </div>
    </div>

    <div
      v-if="!backendAvailable"
      class="pointer-events-none absolute inset-x-0 bottom-4 flex justify-center px-4"
    >
      <div class="pointer-events-auto rounded-2xl bg-amber-50 dark:bg-amber-900/30 border border-amber-200 dark:border-amber-700 px-4 py-2.5 text-sm text-amber-800 dark:text-amber-200 shadow-lg">
        {{ backendMessage || 'Le backend est indisponible. Vous pourrez vous connecter dès qu’il sera de nouveau en ligne.' }}
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { LayoutDashboard, Sun, Moon } from 'lucide-vue-next'
import { useBackendStatus } from '../composables/useBackendStatus'
import { useTheme } from '../composables/useTheme'

const IconLayoutDashboard = LayoutDashboard
const { isAvailable, message } = useBackendStatus()
const { isDark, toggle: toggleTheme } = useTheme()

const backendAvailable = computed(() => isAvailable.value)
const backendMessage = computed(() => message.value)
</script>

