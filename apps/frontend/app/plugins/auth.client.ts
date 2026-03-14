import { defineNuxtPlugin, navigateTo, useRouter } from '#app'
import { useAuthStore } from '../stores/auth'

export default defineNuxtPlugin(async () => {
  const auth = useAuthStore()
  const router = useRouter()
  await auth.restoreFromStorage()

  // Après restauration côté client : si toujours pas connecté sur une route protégée, rediriger
  const route = router.currentRoute
  if (!auth.isAuthenticated && route?.path && route.path !== '/' && route.path !== '/login') {
    await navigateTo('/login')
  }
})

