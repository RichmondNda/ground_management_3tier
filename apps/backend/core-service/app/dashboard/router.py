from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.security import get_current_user
from ..database import get_db_session
from ..models.cotisation import Cotisation
from ..models.participant import Participant
from ..models.user import User
from ..schemas.cotisation import DashboardStats, StatsMois

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    annee: Optional[int] = Query(None, ge=2025, le=2100),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    """
    Indicateurs du tableau de bord : participants, terrains, montants attendu/encaissé/impayé, taux de recouvrement.
    Si `annee` est fourni, les montants et le taux concernent uniquement cette année.
    """
    # Nombre de participants et total des terrains
    nb_participants_stmt = select(func.count()).select_from(Participant)
    nb_result = await session.execute(nb_participants_stmt)
    nb_participants = nb_result.scalar() or 0

    total_terrains_stmt = select(func.coalesce(func.sum(Participant.nombre_terrains), 0)).select_from(Participant)
    terrains_result = await session.execute(total_terrains_stmt)
    total_terrains = int(terrains_result.scalar() or 0)

    # Base cotisations (optionnellement filtrée par année)
    base = select(
        func.coalesce(func.sum(Cotisation.montant), 0).label("total"),
        func.coalesce(func.sum(Cotisation.montant).filter(Cotisation.paye.is_(True)), 0).label("encaisse"),
        func.count().filter(Cotisation.paye.is_(False)).label("nb_impayees"),
        func.coalesce(func.sum(Cotisation.montant).filter(Cotisation.paye.is_(False)), 0).label("montant_impaye"),
    ).select_from(Cotisation)
    if annee is not None:
        base = base.where(Cotisation.annee == annee)

    row = (await session.execute(base)).one()
    montant_total_attendu = Decimal(str(row.total))
    total_encaisse = Decimal(str(row.encaisse))
    nb_impayees = row.nb_impayees or 0
    montant_impaye = Decimal(str(row.montant_impaye))

    taux_recouvrement = (
        float(total_encaisse / montant_total_attendu) if montant_total_attendu > 0 else 0.0
    )

    return DashboardStats(
        nb_participants=nb_participants,
        total_terrains=total_terrains,
        montant_total_attendu=montant_total_attendu,
        total_encaisse=total_encaisse,
        nb_impayees=nb_impayees,
        montant_impaye=montant_impaye,
        taux_recouvrement=round(taux_recouvrement, 4),
    )


@router.get("/stats-par-mois", response_model=list[StatsMois])
async def get_dashboard_stats_par_mois(
    annee: int = Query(..., ge=2020, le=2100),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    """
    Statistiques par mois pour une année donnée (pour graphiques).
    Retourne 12 entrées (mois 1 à 12) avec montant_attendu, montant_encaisse, nb_payees, nb_impayees.
    """
    stmt = (
        select(
            Cotisation.mois,
            func.coalesce(func.sum(Cotisation.montant), 0).label("montant_attendu"),
            func.coalesce(func.sum(Cotisation.montant).filter(Cotisation.paye.is_(True)), 0).label("montant_encaisse"),
            func.count().filter(Cotisation.paye.is_(True)).label("nb_payees"),
            func.count().filter(Cotisation.paye.is_(False)).label("nb_impayees"),
        )
        .select_from(Cotisation)
        .where(Cotisation.annee == annee)
        .group_by(Cotisation.mois)
    )
    result = await session.execute(stmt)
    rows = {r.mois: r for r in result.all()}

    out = []
    for mois in range(1, 13):
        r = rows.get(mois)
        out.append(
            StatsMois(
                mois=mois,
                montant_attendu=Decimal(str(r.montant_attendu)) if r else Decimal(0),
                montant_encaisse=Decimal(str(r.montant_encaisse)) if r else Decimal(0),
                nb_payees=int(r.nb_payees or 0) if r else 0,
                nb_impayees=int(r.nb_impayees or 0) if r else 0,
            )
        )
    return out
