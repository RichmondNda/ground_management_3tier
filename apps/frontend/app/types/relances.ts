/** Élément cotisation impayée (réponse API relances) */
export interface CotisationImpayeeItem {
  mois: number
  annee: number
  montant: number
  numero_terrain?: number | null
}

/** Participant avec impayés pour relance WhatsApp */
export interface RelanceParticipant {
  participant_id: string
  nom: string
  prenom: string
  telephone: string | null
  cotisations_impayees: CotisationImpayeeItem[]
  montant_total_impaye: number
}
