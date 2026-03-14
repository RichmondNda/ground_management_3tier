<script setup lang="ts">
import { User, Lock, Eye, EyeOff } from 'lucide-vue-next'

definePageMeta({
  layout: 'auth',
  title: 'Connexion'
})

const auth = useAuthStore()

const username = ref('')
const password = ref('')
const showPassword = ref(false)
const error = ref<string | null>(null)

function getErrorMessage (e: any): string {
  const msg = e?.detail ?? e?.message
  if (typeof msg === 'string') return msg
  if (Array.isArray(msg)) return msg.map((x: any) => x?.msg ?? String(x)).join('. ')
  return 'Identifiants invalides ou serveur indisponible.'
}

const onSubmit = async () => {
  error.value = null
  try {
    await auth.login({ username: username.value, password: password.value })
    await navigateTo('/dashboard', { replace: true })
  } catch (e: any) {
    error.value = getErrorMessage(e)
  }
}
</script>

<template>
  <form class="space-y-5" @submit.prevent="onSubmit">
    <h2 class="text-lg font-semibold text-gray-800 dark:text-gray-100">
      Connexion
    </h2>

    <div class="space-y-2">
      <label for="login-username" class="block text-sm font-medium text-gray-700 dark:text-gray-300">
        Nom d'utilisateur
      </label>
      <div class="relative">
        <User class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 dark:text-gray-500" />
        <input
          id="login-username"
          v-model="username"
          type="text"
          name="username"
          autocomplete="username"
          required
          class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 pl-10 pr-4 py-2.5 text-sm text-gray-900 dark:text-gray-100 placeholder:text-gray-400 dark:placeholder:text-gray-500 focus:border-primary focus:bg-white dark:focus:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-primary/20"
          placeholder="Saisir votre identifiant"
        >
      </div>
    </div>

    <div class="space-y-2">
      <label for="login-password" class="block text-sm font-medium text-gray-700 dark:text-gray-300">
        Mot de passe
      </label>
      <div class="relative">
        <Lock class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 dark:text-gray-500" />
        <input
          id="login-password"
          v-model="password"
          :type="showPassword ? 'text' : 'password'"
          name="password"
          autocomplete="current-password"
          required
          class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 pl-10 pr-12 py-2.5 text-sm text-gray-900 dark:text-gray-100 placeholder:text-gray-400 dark:placeholder:text-gray-500 focus:border-primary focus:bg-white dark:focus:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-primary/20"
          placeholder="Saisir votre mot de passe"
        >
        <button
          type="button"
          class="absolute right-3 top-1/2 -translate-y-1/2 p-1 text-gray-400 dark:text-gray-500 hover:text-gray-600 dark:hover:text-gray-300"
          aria-label="Afficher le mot de passe"
          @click="showPassword = !showPassword"
        >
          <Eye v-if="!showPassword" class="w-4 h-4" />
          <EyeOff v-else class="w-4 h-4" />
        </button>
      </div>
    </div>

    <p v-if="error" class="rounded-xl bg-red-50 dark:bg-red-900/30 border border-red-100 dark:border-red-800 px-4 py-2.5 text-sm text-red-700 dark:text-red-200" role="alert">
      {{ error }}
    </p>

    <button
      type="submit"
      class="w-full rounded-xl bg-primary py-3 text-sm font-semibold text-white shadow-md hover:bg-primary-600 disabled:opacity-50 focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 transition-colors"
      :disabled="auth.loading"
    >
      {{ auth.loading ? 'Connexion...' : 'Se connecter' }}
    </button>
  </form>
</template>

