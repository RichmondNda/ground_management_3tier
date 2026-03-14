"""Relances WhatsApp : liste des participants avec cotisations impayées."""
from collections import defaultdict
from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.security import get_current_user
from ..database import get_db_session
from ..models.cotisation import Cotisation
from ..models.participant import Participant
from ..models.user import User
from .schemas import CotisationImpayeeItem, RelanceParticipant


router = APIRouter(prefix="/relances", tags=["relances"])


@router.get("/impayes", response_model=list[RelanceParticipant])
async def list_impayes(
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    """
    Liste des participants ayant au moins une cotisation impayée, avec téléphone,
    détail des cotisations impayées et montant total. Tri par montant total impayé décroissant.
    """
    stmt = (
        select(Participant, Cotisation)
        .join(Cotisation, Cotisation.participant_id == Participant.id)
        .where(Cotisation.paye.is_(False))
        .order_by(Cotisation.annee, Cotisation.mois)
    )
    result = await session.execute(stmt)
    rows = result.all()

    # Grouper par participant et trier par montant total décroissant
    by_participant: dict = defaultdict(lambda: {"participant": None, "cotisations": [], "total": Decimal("0")})
    for participant, cotisation in rows:
        key = participant.id
        if by_participant[key]["participant"] is None:
            by_participant[key]["participant"] = participant
        by_participant[key]["cotisations"].append(
            CotisationImpayeeItem(
                mois=cotisation.mois,
                annee=cotisation.annee,
                montant=cotisation.montant,
                numero_terrain=cotisation.numero_terrain,
            )
        )
        by_participant[key]["total"] += cotisation.montant

    out = []
    for data in by_participant.values():
        p = data["participant"]
        out.append(
            RelanceParticipant(
                participant_id=p.id,
                nom=p.nom or "",
                prenom=p.prenom or "",
                telephone=p.telephone,
                cotisations_impayees=data["cotisations"],
                montant_total_impaye=data["total"],
            )
        )
    out.sort(key=lambda x: x.montant_total_impaye, reverse=True)
    return out
