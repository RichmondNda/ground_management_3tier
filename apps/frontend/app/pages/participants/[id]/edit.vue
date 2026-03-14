<script setup lang="ts">
import { User } from 'lucide-vue-next'
import { useParticipantsStore } from '../../../stores/participants'
import { useApiClient } from '../../../plugins/api'

const route = useRoute()
const router = useRouter()
const store = useParticipantsStore()
const api = useApiClient()
const toast = useToastStore()

const id = computed(() => String(route.params.id))

const nom = ref('')
const prenom = ref('')
const telephone = ref('')
const email = ref('')
const terrains = ref(1)
const loading = ref(true)
const error = ref<string | null>(null)

definePageMeta({
  title: 'Édition participant'
})

onMounted(async () => {
  loading.value = true
  error.value = null

  // 1) Tenter de remplir à partir du store s'il contient déjà la liste
  const existing = store.items.find((p) => String(p.id) === id.value)
  if (existing) {
    nom.value = existing.nom
    prenom.value = existing.prenom
    telephone.value = existing.telephone ?? ''
    email.value = (existing as any).email ?? ''
    terrains.value =
      (existing as any).terrains ??
      (existing as any).nombre_terrains ??
      (existing as any).nb_terrains ??
      1
  }

  // 2) Tenter de rafraîchir depuis l’API (sans bloquer si on a déjà des données)
  try {
    const p = await api<any>(`/participants/${id.value}`)
    if (p) {
      nom.value = p.nom
      prenom.value = p.prenom
      telephone.value = p.telephone ?? ''
      email.value = p.email ?? ''
      terrains.value =
        (p as any).terrains ??
        (p as any).nombre_terrains ??
        (p as any).nb_terrains ??
        terrains.value
    }
  } catch (e: any) {
    if (!existing) {
      error.value = e?.detail || 'Impossible de charger le participant.'
    }
  } finally {
    loading.value = false
  }
})

const onSubmit = async () => {
  error.value = null
  try {
    const payload = {
      nom: nom.value,
      prenom: prenom.value,
      telephone: telephone.value,
      email: email.value || undefined,
      nombre_terrains: terrains.value
    }

    await api(`/participants/${id.value}`, {
      method: 'PUT',
      body: payload
    })

    toast.success('Participant enregistré.')
    store.fetch(1, 10, '').catch(() => {})
    router.push('/participants')
  } catch (e: any) {
    console.error('[participants/edit] error', e)
    error.value = e?.detail || 'Impossible de mettre à jour le participant.'
  }
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center gap-2 text-sm text-gray-500">
      <NuxtLink to="/participants" class="hover:text-primary hover:underline">Participants</NuxtLink>
      <span aria-hidden="true">/</span>
      <span class="text-gray-700 font-medium">Modifier</span>
    </div>

    <div>
      <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
          <User class="w-5 h-5 text-primary" />
        </div>
        Modifier le participant
      </h1>
      <p class="mt-1 text-sm text-gray-500">
        Mettez à jour les informations du participant puis enregistrez.
      </p>
    </div>

    <div v-if="loading" class="rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-8 text-center text-gray-500 dark:text-gray-400">
      Chargement…
    </div>

    <form
      v-else
      class="space-y-6 rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-sm"
      @submit.prevent="onSubmit"
    >
      <div class="grid gap-6 md:grid-cols-2">
        <div class="space-y-2">
          <label class="block text-sm font-medium text-gray-700">Nom</label>
          <input
            v-model="nom"
            type="text"
            required
            class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
        </div>
        <div class="space-y-2">
          <label class="block text-sm font-medium text-gray-700">Prénom</label>
          <input
            v-model="prenom"
            type="text"
            required
            class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
        </div>
      </div>

      <div class="grid gap-6 md:grid-cols-2">
        <div class="space-y-2">
          <label class="block text-sm font-medium text-gray-700">Téléphone</label>
          <input
            v-model="telephone"
            type="tel"
            class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
        </div>
        <div class="space-y-2">
          <label class="block text-sm font-medium text-gray-700">E-mail</label>
          <input
            v-model="email"
            type="email"
            placeholder="optionnel"
            class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
        </div>
        <div class="space-y-2">
          <label class="block text-sm font-medium text-gray-700">Nombre de terrains</label>
          <input
            v-model.number="terrains"
            type="number"
            min="1"
            class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
        </div>
      </div>

      <p v-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">{{ error }}</p>

      <div class="flex flex-wrap justify-end gap-2 border-t border-gray-200 pt-4">
        <NuxtLink to="/participants" class="rounded-xl border border-gray-200 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50">
          Annuler
        </NuxtLink>
        <button
          type="submit"
          class="rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600"
        >
          Enregistrer
        </button>
      </div>
    </form>
  </div>
</template>


