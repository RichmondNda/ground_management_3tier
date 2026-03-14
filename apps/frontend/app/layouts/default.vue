<template>
  <div class="min-h-screen flex bg-gray-50/80 dark:bg-gray-900">
    <!-- Sidebar desktop -->
    <aside class="hidden md:flex w-64 flex-col rounded-r-2xl border-r-0 bg-primary shadow-xl">
      <div class="px-5 py-6 flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-white/20 flex items-center justify-center shadow-inner">
          <IconLayoutDashboard class="w-5 h-5 text-white" />
        </div>
        <span class="text-lg font-bold text-white tracking-tight">MEDD</span>
      </div>
      <nav class="flex-1 px-3 space-y-1">
        <NuxtLink
          v-for="item in menu"
          :key="item.to"
          :to="item.to"
          class="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-white/90 transition-all hover:bg-white/15 hover:text-white"
          active-class="!bg-white !text-primary shadow-md"
          exact-active-class="!bg-white !text-primary shadow-md"
        >
          <component :is="item.icon" class="w-5 h-5 shrink-0 opacity-90" />
          {{ item.label }}
        </NuxtLink>
      </nav>
    </aside>

    <div class="flex-1 flex flex-col min-w-0">
      <!-- Top bar -->
      <header class="h-14 shrink-0 border-b border-gray-200 dark:border-gray-700 bg-white/95 dark:bg-gray-800/95 backdrop-blur flex items-center justify-between px-4 md:px-6 shadow-sm">
        <div class="flex items-center gap-3">
          <button
            type="button"
            class="md:hidden inline-flex items-center justify-center rounded-xl border border-gray-200 dark:border-gray-600 p-2.5 text-gray-600 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 hover:border-primary/20"
            @click="toggleMobileMenu"
          >
            <IconMenu class="w-5 h-5" />
            <span class="sr-only">Menu</span>
          </button>
          <span class="font-semibold text-gray-900 dark:text-gray-100">
            {{ currentTitle }}
          </span>
        </div>
        <div class="flex items-center gap-2">
          <button
            type="button"
            class="inline-flex items-center justify-center rounded-xl border border-gray-200 dark:border-gray-600 p-2.5 text-gray-600 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 hover:border-primary/20"
            :aria-label="isDark ? 'Passer en mode clair' : 'Passer en mode sombre'"
            @click="toggleTheme"
          >
            <IconSun v-if="isDark" class="w-5 h-5" />
            <IconMoon v-else class="w-5 h-5" />
          </button>
          <button
            type="button"
            class="inline-flex items-center gap-2 rounded-xl border border-gray-200 dark:border-gray-600 px-4 py-2 text-sm font-medium text-gray-600 dark:text-gray-300 hover:bg-primary/5 hover:border-primary/20 hover:text-primary transition-colors"
            @click="onLogout"
          >
            <IconLogOut class="w-4 h-4" />
            Se déconnecter
          </button>
        </div>
      </header>

      <!-- Mobile sidebar -->
      <transition name="fade">
        <div
          v-if="mobileMenuOpen"
          class="md:hidden fixed inset-0 z-20 bg-black/50 backdrop-blur-sm"
          @click.self="mobileMenuOpen = false"
        >
          <aside class="absolute left-0 top-0 bottom-0 w-72 rounded-r-2xl bg-primary flex flex-col shadow-2xl">
            <div class="px-5 py-6 flex items-center justify-between">
              <div class="flex items-center gap-2">
                <div class="w-9 h-9 rounded-xl bg-white/20 flex items-center justify-center">
                  <IconLayoutDashboard class="w-5 h-5 text-white" />
                </div>
                <span class="text-lg font-bold text-white">MEDD</span>
              </div>
              <button
                type="button"
                class="rounded-xl p-2.5 text-white/80 hover:bg-white/15 hover:text-white transition-colors"
                @click="mobileMenuOpen = false"
              >
                <IconX class="w-5 h-5" />
              </button>
            </div>
            <nav class="flex-1 px-3 space-y-1 overflow-y-auto">
              <NuxtLink
                v-for="item in menu"
                :key="item.to"
                :to="item.to"
                class="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-white/90 hover:bg-white/15 transition-colors"
                active-class="!bg-white !text-primary shadow-md"
                exact-active-class="!bg-white !text-primary shadow-md"
                @click="mobileMenuOpen = false"
              >
                <component :is="item.icon" class="w-5 h-5 shrink-0" />
                {{ item.label }}
              </NuxtLink>
            </nav>
          </aside>
        </div>
      </transition>

      <main class="flex-1 p-4 md:p-6 relative min-h-0 bg-gray-50/80 dark:bg-gray-900">
        <NuxtPage />

        <div
          v-if="!backendAvailable"
          class="pointer-events-none absolute inset-x-0 bottom-0 flex justify-center"
        >
          <div class="pointer-events-auto mb-4 rounded-2xl bg-amber-50 dark:bg-amber-900/30 border border-amber-200 dark:border-amber-700 px-4 py-2.5 text-sm text-amber-800 dark:text-amber-200 shadow-lg">
            {{ backendMessage || 'Le backend est indisponible.' }}
          </div>
        </div>
      </main>

      <footer class="h-12 shrink-0 border-t border-gray-200 dark:border-gray-700 bg-white/80 dark:bg-gray-800/80 flex items-center justify-center text-xs text-gray-500 dark:text-gray-400">
        <span class="border-r border-primary/20 dark:border-primary/40 pr-2 mr-2 font-medium text-primary/70 dark:text-primary-300">MEDD</span>
        &copy; {{ new Date().getFullYear() }} — Gestion des cotisations
      </footer>

      <AppToastContainer />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from '#app'
import {
  LayoutDashboard,
  Users,
  Wallet,
  Upload,
  Download,
  MessageCircle,
  History,
  Settings,
  Wrench,
  LogOut,
  Menu,
  X,
  Sun,
  Moon
} from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'
import { useBackendStatus } from '../composables/useBackendStatus'
import { useTheme } from '../composables/useTheme'

const route = useRoute()
const auth = useAuthStore()
const { isAvailable, message } = useBackendStatus()

const IconLayoutDashboard = LayoutDashboard
const IconUsers = Users
const IconWallet = Wallet
const IconUpload = Upload
const IconDownload = Download
const IconMessageCircle = MessageCircle
const IconHistory = History
const IconSettings = Settings
const IconWrench = Wrench
const IconLogOut = LogOut
const IconMenu = Menu
const IconX = X
const IconSun = Sun
const IconMoon = Moon

const { isDark, toggle: toggleTheme } = useTheme()
const backendAvailable = computed(() => isAvailable.value)
const backendMessage = computed(() => message.value)
const mobileMenuOpen = ref(false)

const isAdmin = computed(() => auth.user?.role === 'admin')

const menu = computed(() => {
  const items = [
    { to: '/dashboard', label: 'Tableau de bord', icon: IconLayoutDashboard },
    { to: '/participants', label: 'Participants', icon: IconUsers },
    { to: '/cotisations', label: 'Cotisations', icon: IconWallet },
    { to: '/import', label: 'Import', icon: IconUpload },
    { to: '/export', label: 'Export', icon: IconDownload },
    { to: '/relances', label: 'Relances', icon: IconMessageCircle }
  ]
  if (isAdmin.value) {
    items.push(
      { to: '/historique', label: 'Historique', icon: IconHistory },
      { to: '/admin/users', label: 'Administration', icon: IconSettings },
      { to: '/admin/cotisations', label: 'Outils cotisations', icon: IconWrench }
    )
  }
  return items
})

const currentTitle = computed(() => {
  if (route.path === '/dashboard' || route.path.startsWith('/dashboard/')) return 'Tableau de bord'
  if (route.path.startsWith('/participants')) return 'Participants'
  if (route.path.startsWith('/cotisations')) return 'Cotisations'
  if (route.path.startsWith('/import')) return 'Import Excel'
  if (route.path.startsWith('/export')) return 'Export Excel'
  if (route.path.startsWith('/relances')) return 'Relances WhatsApp'
  if (route.path.startsWith('/historique')) return 'Historique'
  if (route.path.startsWith('/admin/cotisations')) return 'Outils cotisations'
  if (route.path.startsWith('/admin')) return 'Administration'
  return 'MEDD'
})

const onLogout = () => {
  auth.logout()
}

const toggleMobileMenu = () => {
  mobileMenuOpen.value = !mobileMenuOpen.value
}
</script>

