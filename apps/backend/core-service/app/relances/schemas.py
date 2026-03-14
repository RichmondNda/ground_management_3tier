"""Schémas pour les relances (participants avec impayés)."""
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class CotisationImpayeeItem(BaseModel):
    mois: int
    annee: int
    montant: Decimal
    numero_terrain: int | None = None


class RelanceParticipant(BaseModel):
    """Un participant avec au moins une cotisation impayée, pour relance WhatsApp."""
    participant_id: UUID
    nom: str
    prenom: str
    telephone: str | None
    cotisations_impayees: list[CotisationImpayeeItem]
    montant_total_impaye: Decimal
