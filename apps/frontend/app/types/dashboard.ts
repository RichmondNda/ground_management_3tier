/** Statistiques du tableau de bord (alignées sur l’API GET /dashboard/stats) */
export interface DashboardStats {
  nb_participants: number
  total_terrains: number
  montant_total_attendu: number
  total_encaisse: number
  nb_impayees: number
  montant_impaye: number
  taux_recouvrement: number
}

/** Statistiques par mois (GET /dashboard/stats-par-mois?annee=) */
export interface StatsMois {
  mois: number
  montant_attendu: number
  montant_encaisse: number
  nb_payees: number
  nb_impayees: number
}
