from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field
from pydantic import ConfigDict

from .common import PaginationMeta


class ParticipantBase(BaseModel):
    nom: str = Field(..., min_length=1, max_length=100)
    prenom: str = Field(..., min_length=1, max_length=100)
    nombre_terrains: int = Field(0, ge=0, le=100)
    telephone: Optional[str] = None
    email: Optional[EmailStr] = None


class ParticipantCreate(ParticipantBase):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "nom": "DUPONT",
                "prenom": "Jean",
                "nombre_terrains": 2,
                "telephone": "+221770000000",
                "email": "jean.dupont@example.com",
            }
        }
    )


class ParticipantUpdate(ParticipantBase):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "nom": "DUPONT",
                "prenom": "Jean",
                "nombre_terrains": 3,
                "telephone": "+221770000000",
                "email": "jean.dupont@example.com",
            }
        }
    )


class ParticipantOut(ParticipantBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ParticipantListResponse(BaseModel):
    data: List[ParticipantOut]
    meta: PaginationMeta


class ParticipantStats(BaseModel):
    """Statistiques individuelles : cotisations et montants."""
    nb_cotisations: int = 0
    nb_cotisations_payees: int = 0
    total_paye: Decimal = Decimal("0")

    class Config:
        from_attributes = True

