from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field
from pydantic import ConfigDict

from .common import PaginationMeta
from .participant import ParticipantOut


class CotisationBase(BaseModel):
    participant_id: UUID
    mois: int = Field(..., ge=1, le=12)
    annee: int = Field(..., ge=2025, le=2100)
    montant: Decimal = Field(..., ge=0, decimal_places=2)
    paye: bool = False
    numero_terrain: Optional[int] = None


class CotisationCreate(CotisationBase):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "participant_id": "f3c1b4b2-1a2b-4c5d-8e9f-0123456789ab",
                "mois": 3,
                "annee": 2026,
                "montant": "1000.00",
                "paye": False,
                "numero_terrain": 1,
            }
        }
    )


class CotisationUpdate(BaseModel):
    mois: Optional[int] = Field(None, ge=1, le=12)
    annee: Optional[int] = Field(None, ge=2025, le=2100)
    montant: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    paye: Optional[bool] = None
    numero_terrain: Optional[int] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "mois": 3,
                "annee": 2026,
                "montant": "1500.00",
                "paye": True,
                "numero_terrain": 1,
            }
        }
    )


class CotisationCreateTousTerrains(BaseModel):
    """Création d'une cotisation pour tous les terrains du participant (montant réparti)."""
    participant_id: UUID
    mois: int = Field(..., ge=1, le=12)
    annee: int = Field(..., ge=2025, le=2100)
    montant_total: Decimal = Field(..., ge=0, decimal_places=2)
    paye: bool = False

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "participant_id": "f3c1b4b2-1a2b-4c5d-8e9f-0123456789ab",
                "mois": 3,
                "annee": 2026,
                "montant_total": "3000.00",
                "paye": False,
            }
        }
    )


class CotisationStatusUpdate(BaseModel):
    paye: bool
    montant: Optional[Decimal] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "paye": True,
                "montant": "1000.00",
            }
        }
    )


class CotisationOut(CotisationBase):
    id: UUID
    date_paiement: Optional[date] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CotisationOutWithParticipant(CotisationOut):
    """Réponse cotisation avec les informations du participant (liste et détail)."""
    participant_nom: Optional[str] = None
    participant: Optional[ParticipantOut] = None


class CotisationListResponse(BaseModel):
    data: List[CotisationOutWithParticipant]
    meta: PaginationMeta


class DashboardStats(BaseModel):
    nb_participants: int
    total_terrains: int
    montant_total_attendu: Decimal
    total_encaisse: Decimal
    nb_impayees: int
    montant_impaye: Decimal
    taux_recouvrement: float


class StatsMois(BaseModel):
    """Statistiques agrégées pour un mois donné (pour graphiques)."""
    mois: int  # 1-12
    montant_attendu: Decimal
    montant_encaisse: Decimal
    nb_payees: int
    nb_impayees: int


# --- Phase 8 : outils avancés ---


class GenererMensuelPayload(BaseModel):
    """Génération des cotisations pour un mois donné (tous les participants)."""
    annee: int = Field(..., ge=2020, le=2100)
    mois: int = Field(..., ge=1, le=12)


class GenererMensuelResult(BaseModel):
    created: int


class ModifierMassePayload(BaseModel):
    """Modification en masse : filtre période + champs à mettre à jour."""
    annee: int = Field(..., ge=2020, le=2100)
    mois: Optional[int] = Field(None, ge=1, le=12)
    paye: Optional[bool] = None
    montant: Optional[Decimal] = Field(None, ge=0)


class ModifierMasseResult(BaseModel):
    updated: int


class SupprimerPeriodePayload(BaseModel):
    """Suppression de toutes les cotisations d'une période (mois donné)."""
    annee: int = Field(..., ge=2020, le=2100)
    mois: int = Field(..., ge=1, le=12)


class SupprimerPeriodeResult(BaseModel):
    deleted: int

