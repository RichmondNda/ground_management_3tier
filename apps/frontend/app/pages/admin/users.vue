<script setup lang="ts">
import { Users, Plus, Pencil, Trash2 } from 'lucide-vue-next'
import { useApiClient } from '../../plugins/api'
import { useAuthStore } from '../../stores/auth'
import type { User, UserCreatePayload, UserUpdatePayload } from '../../types/user'

definePageMeta({
  title: 'Administration – Utilisateurs'
})

const api = useApiClient()
const auth = useAuthStore()
const toast = useToastStore()

const currentUserId = computed(() => auth.user?.id ?? null)
const isCurrentUser = (user: User) => user.id === currentUserId.value

const users = ref<User[]>([])
const loading = ref(false)
const error = ref<string | null>(null)

const showCreateModal = ref(false)
const showEditModal = ref(false)
const showDeleteModal = ref(false)
const selectedUser = ref<User | null>(null)
const userToDelete = ref<User | null>(null)

const createForm = ref<UserCreatePayload>({
  username: '',
  password: '',
  email: '',
  nom: '',
  role: 'user',
  is_active: true
})

const editForm = ref<UserUpdatePayload>({
  username: '',
  password: '',
  email: '',
  nom: '',
  role: 'user',
  is_active: true
})

async function fetchUsers () {
  loading.value = true
  error.value = null
  try {
    users.value = await api<User[]>('/auth/users')
  } catch (e: any) {
    const status = e?.status ?? e?.statusCode
    if (status === 403) {
      error.value = 'Accès réservé aux administrateurs.'
    } else {
      error.value = e?.detail ?? e?.message ?? 'Impossible de charger les utilisateurs.'
    }
    users.value = []
  } finally {
    loading.value = false
  }
}

function openCreate () {
  createForm.value = {
    username: '',
    password: '',
    email: '',
    nom: '',
    role: 'user',
    is_active: true
  }
  showCreateModal.value = true
}

function openEdit (user: User) {
  selectedUser.value = user
  editForm.value = {
    username: user.username,
    password: '',
    email: user.email ?? '',
    nom: user.nom,
    role: user.role,
    is_active: user.is_active
  }
  showEditModal.value = true
}

function openDelete (user: User) {
  userToDelete.value = user
  showDeleteModal.value = true
}

function closeModals () {
  showCreateModal.value = false
  showEditModal.value = false
  showDeleteModal.value = false
  selectedUser.value = null
  userToDelete.value = null
}

async function submitCreate () {
  error.value = null
  try {
    const payload = {
      ...createForm.value,
      email: createForm.value.email || undefined
    }
    await api('/auth/users', { method: 'POST', body: payload })
    closeModals()
    toast.success('Utilisateur créé.')
    await fetchUsers()
  } catch (e: any) {
    error.value = e?.detail ?? e?.message ?? 'Erreur lors de la création.'
  }
}

async function submitEdit () {
  if (!selectedUser.value) return
  error.value = null
  try {
    const payload: UserUpdatePayload = {
      username: editForm.value.username,
      nom: editForm.value.nom,
      role: editForm.value.role,
      is_active: editForm.value.is_active,
      email: editForm.value.email || undefined
    }
    if (editForm.value.password?.trim()) {
      payload.password = editForm.value.password
    }
    await api(`/auth/users/${selectedUser.value.id}`, { method: 'PUT', body: payload })
    closeModals()
    toast.success('Utilisateur enregistré.')
    await fetchUsers()
  } catch (e: any) {
    error.value = e?.detail ?? e?.message ?? 'Erreur lors de la modification.'
  }
}

async function confirmDelete () {
  if (!userToDelete.value) return
  error.value = null
  try {
    await api(`/auth/users/${userToDelete.value.id}`, { method: 'DELETE' })
    closeModals()
    toast.success('Utilisateur supprimé.')
    await fetchUsers()
  } catch (e: any) {
    error.value = e?.detail ?? e?.message ?? 'Erreur lors de la suppression.'
  }
}

onMounted(() => {
  fetchUsers()
})
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center gap-2 text-sm text-gray-500">
      <NuxtLink to="/dashboard" class="hover:text-primary hover:underline">Tableau de bord</NuxtLink>
      <span aria-hidden="true">/</span>
      <span class="text-gray-700 font-medium">Administration – Utilisateurs</span>
    </div>
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
            <Users class="w-5 h-5 text-primary" />
          </div>
          Administration – Utilisateurs
        </h1>
        <p class="mt-1 text-sm text-gray-500">
          Créez et gérez les comptes utilisateurs (réservé aux administrateurs).
        </p>
      </div>
      <button
        type="button"
        class="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600"
        @click="openCreate"
      >
        <Plus class="w-4 h-4" />
        Nouvel utilisateur
      </button>
    </div>

    <p v-if="error" class="rounded-xl bg-red-50 border border-red-100 px-4 py-2.5 text-sm text-red-700">{{ error }}</p>

    <div class="overflow-x-auto rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 shadow-sm">
      <table class="min-w-full text-left text-sm">
        <thead class="border-b border-gray-200 bg-gray-50 text-xs font-semibold text-gray-600">
          <tr>
            <th class="px-4 py-3">Identifiant</th>
            <th class="px-4 py-3">Nom</th>
            <th class="px-4 py-3">E-mail</th>
            <th class="px-4 py-3">Rôle</th>
            <th class="px-4 py-3">Actif</th>
            <th class="px-4 py-3 text-right">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="6" class="px-4 py-6 text-center text-gray-500">Chargement…</td>
          </tr>
          <tr v-else-if="users.length === 0">
            <td colspan="6" class="px-4 py-6 text-center text-gray-500">Aucun utilisateur.</td>
          </tr>
          <tr v-for="u in users" v-else :key="u.id" class="border-t border-gray-100 hover:bg-gray-50/50">
            <td class="px-4 py-3 font-medium text-gray-900">{{ u.username }}</td>
            <td class="px-4 py-3 text-gray-700">{{ u.nom }}</td>
            <td class="px-4 py-3 text-gray-600">{{ u.email || '—' }}</td>
            <td class="px-4 py-3">
              <span
                :class="u.role === 'admin' ? 'bg-primary/10 text-primary' : 'bg-gray-100 text-gray-700'"
                class="inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium"
              >
                {{ u.role === 'admin' ? 'Admin' : 'Utilisateur' }}
              </span>
            </td>
            <td class="px-4 py-3">
              <span :class="u.is_active ? 'text-emerald-600' : 'text-gray-400'">{{ u.is_active ? 'Oui' : 'Non' }}</span>
            </td>
            <td class="px-4 py-3 text-right flex items-center justify-end gap-2">
              <button
                type="button"
                class="rounded-lg p-1.5 text-gray-600 hover:bg-primary/10 hover:text-primary"
                title="Modifier"
                @click="openEdit(u)"
              >
                <Pencil class="w-4 h-4" />
              </button>
              <button
                type="button"
                class="rounded-lg p-1.5 text-gray-600 hover:bg-red-50 hover:text-red-600 disabled:opacity-50 disabled:cursor-not-allowed"
                :disabled="isCurrentUser(u)"
                :title="isCurrentUser(u) ? 'Vous ne pouvez pas supprimer votre propre compte.' : 'Supprimer'"
                @click="openDelete(u)"
              >
                <Trash2 class="w-4 h-4" />
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Modal création -->
    <div
      v-if="showCreateModal"
      class="fixed inset-0 z-30 flex items-center justify-center bg-black/50 p-4"
      @click.self="closeModals"
    >
      <div class="w-full max-w-md rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-xl">
        <h2 class="text-lg font-bold text-gray-900 mb-4">Nouvel utilisateur</h2>
        <form class="space-y-4" @submit.prevent="submitCreate">
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">Identifiant *</label>
            <input
              v-model="createForm.username"
              type="text"
              required
              minlength="3"
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
          </div>
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">Mot de passe *</label>
            <input
              v-model="createForm.password"
              type="password"
              required
              minlength="8"
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
          </div>
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">Nom *</label>
            <input
              v-model="createForm.nom"
              type="text"
              required
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
          </div>
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">E-mail</label>
            <input
              v-model="createForm.email"
              type="email"
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
          </div>
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">Rôle</label>
            <select
              v-model="createForm.role"
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
              <option value="user">Utilisateur</option>
              <option value="admin">Administrateur</option>
            </select>
          </div>
          <div class="flex items-center gap-2">
            <input id="create-active" v-model="createForm.is_active" type="checkbox" class="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary">
            <label for="create-active" class="text-sm font-medium text-gray-700">Compte actif</label>
          </div>
          <div class="flex justify-end gap-2 pt-2 border-t border-gray-200">
            <button type="button" class="rounded-xl border border-gray-200 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50" @click="closeModals">
              Annuler
            </button>
            <button type="submit" class="rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600">
              Créer
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal édition -->
    <div
      v-if="showEditModal"
      class="fixed inset-0 z-30 flex items-center justify-center bg-black/50 p-4"
      @click.self="closeModals"
    >
      <div class="w-full max-w-md rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-xl">
        <h2 class="text-lg font-bold text-gray-900 mb-4">Modifier l'utilisateur</h2>
        <form class="space-y-4" @submit.prevent="submitEdit">
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">Identifiant *</label>
            <input
              v-model="editForm.username"
              type="text"
              required
              minlength="3"
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
          </div>
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">Nouveau mot de passe (vide = ne pas changer)</label>
            <input
              v-model="editForm.password"
              type="password"
              minlength="8"
              placeholder="••••••••"
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
          </div>
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">Nom *</label>
            <input
              v-model="editForm.nom"
              type="text"
              required
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
          </div>
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">E-mail</label>
            <input
              v-model="editForm.email"
              type="email"
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
          </div>
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700">Rôle</label>
            <select
              v-model="editForm.role"
              class="w-full rounded-xl border border-gray-200 dark:border-gray-600 bg-gray-50/50 dark:bg-gray-700/50 dark:text-gray-100 px-3 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
              <option value="user">Utilisateur</option>
              <option value="admin">Administrateur</option>
            </select>
          </div>
          <div class="flex items-center gap-2">
            <input
              id="edit-active"
              v-model="editForm.is_active"
              type="checkbox"
              class="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary"
              :disabled="selectedUser && isCurrentUser(selectedUser)"
            >
            <label for="edit-active" class="text-sm font-medium text-gray-700">Compte actif</label>
            <span v-if="selectedUser && isCurrentUser(selectedUser)" class="text-xs text-gray-500">(vous ne pouvez pas désactiver votre propre compte)</span>
          </div>
          <div class="flex justify-end gap-2 pt-2 border-t border-gray-200">
            <button type="button" class="rounded-xl border border-gray-200 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50" @click="closeModals">Annuler</button>
            <button type="submit" class="rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-primary-600">Enregistrer</button>
          </div>
        </form>
      </div>
    </div>

    <div
      v-if="showDeleteModal && userToDelete"
      class="fixed inset-0 z-30 flex items-center justify-center bg-black/50 p-4"
      @click.self="closeModals"
    >
      <div class="w-full max-w-sm rounded-2xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-6 shadow-xl">
        <h2 class="text-lg font-bold text-gray-900 mb-2">Supprimer l'utilisateur</h2>
        <p class="text-sm text-gray-600 mb-4">
          Êtes-vous sûr de vouloir supprimer l'utilisateur <strong>{{ userToDelete.username }}</strong> ({{ userToDelete.nom }}) ? Cette action est irréversible.
        </p>
        <div class="flex justify-end gap-2">
          <button type="button" class="rounded-xl border border-gray-200 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50" @click="closeModals">Annuler</button>
          <button type="button" class="rounded-xl bg-red-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-red-700" @click="confirmDelete">Supprimer</button>
        </div>
      </div>
    </div>
  </div>
</template>
