<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { useToastStore } from '../stores/toast'

const toastStore = useToastStore()
const { toasts } = storeToRefs(toastStore)

function typeClass (type: string) {
  switch (type) {
    case 'success':
      return 'bg-primary text-white'
    case 'error':
      return 'bg-red-600 text-white'
    default:
      return 'bg-gray-700 text-white'
  }
}
</script>

<template>
  <div
    class="fixed bottom-4 right-4 z-50 flex flex-col gap-2 max-w-sm"
    aria-live="polite"
  >
    <TransitionGroup name="toast">
      <div
        v-for="t in toasts"
        :key="t.id"
        :class="typeClass(t.type)"
        class="rounded-lg px-4 py-3 text-sm shadow-lg flex items-center justify-between gap-3"
      >
        <span>{{ t.message }}</span>
        <button
          type="button"
          class="shrink-0 opacity-80 hover:opacity-100"
          aria-label="Fermer"
          @click="toastStore.remove(t.id)"
        >
          ✕
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.toast-enter-active,
.toast-leave-active {
  transition: all 0.25s ease;
}
.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateX(1rem);
}
</style>
