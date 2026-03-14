import { defineNuxtRouteMiddleware, navigateTo } from '#app'
import { useAuthStore } from '../stores/auth'

/** Routes réservées aux administrateurs */
function requiresAdmin (path: string): boolean {
  return path.startsWith('/admin') || path === '/historique'
}

export default defineNuxtRouteMiddleware(async (to) => {
  const auth = useAuthStore()

  // Accueil et login accessibles sans auth
  if (to.path === '/' || to.path === '/login') {
    return
  }

  // Côté serveur (SSR), on ne peut pas lire localStorage ni les cookies de session :
  // ne pas rediriger ici, laisser le client restaurer la session au chargement.
  if (import.meta.server) {
    return
  }

  // Côté client : restaurer la session (localStorage ou cookie refresh) puis vérifier
  if (!auth.isAuthenticated) {
    await auth.restoreFromStorage()
  }

  if (!auth.isAuthenticated) {
    return navigateTo('/login')
  }

  // Routes admin / historique : réservées aux utilisateurs avec rôle admin
  if (requiresAdmin(to.path) && auth.user?.role !== 'admin') {
    return navigateTo('/dashboard')
  }
})

