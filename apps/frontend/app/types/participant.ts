export interface Participant {
  id: string
  nom: string
  prenom: string
  telephone: string
  email?: string | null
  terrains: number
  /** Nombre de terrains (API) */
  nombre_terrains?: number
}

