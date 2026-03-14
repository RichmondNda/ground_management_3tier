export interface Cotisation {
  id: string
  annee: number
  mois: number
  montant: number
  paye: boolean
  participant_id: string
  /** Numéro de terrain (1, 2, …) ou null */
  numero_terrain?: number | null
  /** Nom complet du participant (nom + prénom), renvoyé par l’API pour liste et détail */
  participant_nom?: string | null
  /** Informations du participant (liste et détail) */
  participant?: CotisationParticipant | null
}

/** Participant tel que renvoyé dans une cotisation */
export interface CotisationParticipant {
  id: string
  nom: string
  prenom: string
  nombre_terrains?: number
  telephone?: string | null
  email?: string | null
  created_at?: string
  updated_at?: string
}

