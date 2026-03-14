from decimal import Decimal, ROUND_HALF_UP
from datetime import date
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..audit.service import log_audit
from ..auth.security import get_current_user
from ..config import get_settings
from ..database import get_db_session
from ..models.cotisation import Cotisation
from ..models.participant import Participant
from ..models.user import User
from ..schemas.participant import ParticipantOut
from ..schemas.cotisation import (
    CotisationBase,
    CotisationCreate,
    CotisationCreateTousTerrains,
    CotisationListResponse,
    CotisationOut,
    CotisationOutWithParticipant,
    CotisationStatusUpdate,
    GenererMensuelPayload,
    GenererMensuelResult,
    ModifierMassePayload,
    ModifierMasseResult,
    SupprimerPeriodePayload,
    SupprimerPeriodeResult,
)
from ..schemas.common import PaginationMeta


router = APIRouter(prefix="/cotisations", tags=["cotisations"])


@router.get("", response_model=CotisationListResponse)
async def list_cotisations(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    annee: Optional[int] = Query(None),
    mois: Optional[int] = Query(None, ge=1, le=12),
    paye: Optional[bool] = Query(None),
    participant_id: Optional[UUID] = Query(None),
    numero_terrain: Optional[int] = Query(None, ge=1),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    offset = (page - 1) * size
    conditions = []
    if annee is not None:
        conditions.append(Cotisation.annee == annee)
    if mois is not None:
        conditions.append(Cotisation.mois == mois)
    if paye is not None:
        conditions.append(Cotisation.paye == paye)
    if participant_id is not None:
        conditions.append(Cotisation.participant_id == participant_id)
    if numero_terrain is not None:
        conditions.append(Cotisation.numero_terrain == numero_terrain)

    # Total count (même filtres)
    count_stmt = select(func.count()).select_from(Cotisation)
    if conditions:
        count_stmt = count_stmt.where(and_(*conditions))
    total = (await session.execute(count_stmt)).scalar() or 0
    pages = max(1, (total + size - 1) // size) if total else 1

    # Liste paginée
    stmt = (
        select(Cotisation, Participant)
        .join(Participant, Cotisation.participant_id == Participant.id)
    )
    if conditions:
        stmt = stmt.where(and_(*conditions))
    stmt = stmt.order_by(Cotisation.annee, Cotisation.mois).offset(offset).limit(size)
    result = await session.execute(stmt)
    rows = result.all()
    out = []
    for cotisation, participant in rows:
        data = CotisationOut.model_validate(cotisation).model_dump()
        data["participant_nom"] = f"{participant.nom} {participant.prenom}".strip()
        data["participant"] = ParticipantOut.model_validate(participant)
        out.append(CotisationOutWithParticipant(**data))
    return CotisationListResponse(
        data=out,
        meta=PaginationMeta(page=page, size=size, total=total, pages=pages),
    )


@router.post("", response_model=CotisationOut, status_code=status.HTTP_201_CREATED)
async def create_cotisation(
    payload: CotisationCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    # Vérifier l'existence du participant
    participant = await session.get(Participant, payload.participant_id)
    if not participant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Participant with id '{payload.participant_id}' does not exist",
        )

    # Vérifier qu'aucune cotisation n'existe déjà pour ce participant / période / terrain
    stmt_exists = select(Cotisation).where(
        Cotisation.participant_id == payload.participant_id,
        Cotisation.mois == payload.mois,
        Cotisation.annee == payload.annee,
        Cotisation.numero_terrain == payload.numero_terrain if payload.numero_terrain is not None else Cotisation.numero_terrain.is_(None),
    ).limit(1)
    existing = (await session.execute(stmt_exists)).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Une cotisation existe déjà pour ce participant, période et terrain.",
        )

    cotisation = Cotisation(**payload.model_dump())
    if cotisation.paye and cotisation.date_paiement is None:
        cotisation.date_paiement = date.today()
    session.add(cotisation)
    await session.flush()
    part_nom = f"{participant.nom} {participant.prenom}".strip()
    await log_audit(
        session,
        current_user.id,
        "create",
        "cotisation",
        str(cotisation.id),
        f"Cotisation créée : {part_nom}, {payload.mois}/{payload.annee}" + (f" terrain {payload.numero_terrain}" if payload.numero_terrain else ""),
        details={"participant_id": str(payload.participant_id), "mois": payload.mois, "annee": payload.annee},
    )
    await session.commit()
    await session.refresh(cotisation)
    return cotisation


@router.post(
    "/pour-tous-terrains",
    response_model=List[CotisationOut],
    status_code=status.HTTP_201_CREATED,
)
async def create_cotisations_tous_terrains(
    payload: CotisationCreateTousTerrains,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    """
    Crée une cotisation pour chaque terrain du participant (mois/année),
    avec le montant total réparti équitablement entre les terrains.
    """
    participant = await session.get(Participant, payload.participant_id)
    if not participant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Participant with id '{payload.participant_id}' does not exist",
        )
    n = participant.nombre_terrains
    if n < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le participant doit avoir au moins un terrain.",
        )
    # Vérifier qu'aucune cotisation n'existe déjà pour ce participant / période (tous terrains 1..n)
    stmt_exists = select(Cotisation).where(
        Cotisation.participant_id == payload.participant_id,
        Cotisation.mois == payload.mois,
        Cotisation.annee == payload.annee,
        Cotisation.numero_terrain.in_(list(range(1, n + 1))),
    ).limit(1)
    if (await session.execute(stmt_exists)).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Une ou plusieurs cotisations existent déjà pour ce participant et cette période.",
        )
    montant_par_terrain = (payload.montant_total / n).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    created = []
    for i in range(1, n + 1):
        cotisation = Cotisation(
            participant_id=payload.participant_id,
            mois=payload.mois,
            annee=payload.annee,
            montant=montant_par_terrain,
            paye=payload.paye,
            numero_terrain=i,
        )
        if cotisation.paye:
            cotisation.date_paiement = date.today()
        session.add(cotisation)
        await session.flush()
        created.append(cotisation)
    await session.commit()
    for c in created:
        await session.refresh(c)
    return created


@router.get("/{cotisation_id}", response_model=CotisationOutWithParticipant)
async def get_cotisation(
    cotisation_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    cotisation = await session.get(Cotisation, cotisation_id)
    if not cotisation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cotisation not found")
    participant = await session.get(Participant, cotisation.participant_id)
    data = CotisationOut.model_validate(cotisation).model_dump()
    data["participant_nom"] = (
        f"{participant.nom} {participant.prenom}".strip() if participant else ""
    )
    data["participant"] = ParticipantOut.model_validate(participant) if participant else None
    return CotisationOutWithParticipant(**data)


@router.put("/{cotisation_id}", response_model=CotisationOut)
async def update_cotisation(
    cotisation_id: UUID,
    payload: CotisationBase,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    cotisation = await session.get(Cotisation, cotisation_id)
    if not cotisation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cotisation not found")
    participant = await session.get(Participant, payload.participant_id)
    if not participant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Participant with id '{payload.participant_id}' does not exist",
        )
    for field, value in payload.model_dump().items():
        setattr(cotisation, field, value)
    if cotisation.paye and cotisation.date_paiement is None:
        cotisation.date_paiement = date.today()
    elif not cotisation.paye:
        cotisation.date_paiement = None
    await session.flush()
    part_nom = f"{participant.nom} {participant.prenom}".strip()
    await log_audit(
        session,
        current_user.id,
        "update",
        "cotisation",
        str(cotisation_id),
        f"Cotisation modifiée : {part_nom}, {cotisation.mois}/{cotisation.annee}",
        details={"participant_id": str(cotisation.participant_id), "mois": cotisation.mois, "annee": cotisation.annee},
    )
    await session.commit()
    await session.refresh(cotisation)
    return cotisation


@router.put("/{cotisation_id}/status", response_model=CotisationOut)
async def update_cotisation_status(
    cotisation_id: UUID,
    payload: CotisationStatusUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    cotisation = await session.get(Cotisation, cotisation_id)
    if not cotisation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cotisation not found")
    cotisation.paye = payload.paye
    if payload.montant is not None:
        cotisation.montant = payload.montant
    cotisation.date_paiement = date.today() if payload.paye else None
    await session.flush()
    participant = await session.get(Participant, cotisation.participant_id)
    part_nom = f"{participant.nom} {participant.prenom}".strip() if participant else ""
    await log_audit(
        session,
        current_user.id,
        "update",
        "cotisation",
        str(cotisation_id),
        f"Statut cotisation mis à jour : {part_nom}, {cotisation.mois}/{cotisation.annee} (payé={payload.paye})",
        details={"paye": payload.paye, "montant": float(cotisation.montant) if cotisation.montant else None},
    )
    await session.commit()
    await session.refresh(cotisation)
    return cotisation


# --- Phase 8 : génération mensuelle, modification en masse, suppression par période ---


@router.post("/generer-mensuel", response_model=GenererMensuelResult)
async def generer_cotisations_mensuelles(
    payload: GenererMensuelPayload,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    """
    Génère les cotisations pour tous les participants pour le mois donné.
    Pour chaque participant avec au moins un terrain, crée une cotisation par terrain (1..n)
    avec le montant configuré (prix_terrain_mois). Ne crée pas de doublon si une cotisation
    existe déjà pour ce participant / période / terrain.
    """
    settings = get_settings()
    montant = Decimal(str(settings.prix_terrain_mois))
    stmt_p = select(Participant).where(Participant.nombre_terrains >= 1)
    result_p = await session.execute(stmt_p)
    participants = result_p.scalars().all()
    created = 0
    for p in participants:
        n = p.nombre_terrains or 1
        for num_t in range(1, n + 1):
            stmt_ex = select(Cotisation).where(
                Cotisation.participant_id == p.id,
                Cotisation.mois == payload.mois,
                Cotisation.annee == payload.annee,
                Cotisation.numero_terrain == num_t,
            ).limit(1)
            if (await session.execute(stmt_ex)).first():
                continue
            cot = Cotisation(
                participant_id=p.id,
                mois=payload.mois,
                annee=payload.annee,
                montant=montant,
                paye=False,
                numero_terrain=num_t,
            )
            session.add(cot)
            created += 1
    if created > 0:
        await log_audit(
            session,
            current_user.id,
            "create",
            "cotisation",
            None,
            f"Génération mensuelle : {payload.mois}/{payload.annee}, {created} cotisation(s) créée(s)",
            details={"mois": payload.mois, "annee": payload.annee, "count": created},
        )
    await session.commit()
    return GenererMensuelResult(created=created)


@router.patch("/masse", response_model=ModifierMasseResult)
async def modifier_cotisations_masse(
    payload: ModifierMassePayload,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    """
    Modifie en masse les cotisations selon le filtre (année obligatoire, mois optionnel).
    Au moins un des champs paye ou montant doit être fourni.
    """
    if payload.paye is None and payload.montant is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Indiquez au moins paye ou montant à appliquer.",
        )
    conditions = [Cotisation.annee == payload.annee]
    if payload.mois is not None:
        conditions.append(Cotisation.mois == payload.mois)
    stmt = select(Cotisation).where(and_(*conditions))
    result = await session.execute(stmt)
    cotisations = result.scalars().all()
    for cot in cotisations:
        if payload.paye is not None:
            cot.paye = payload.paye
            cot.date_paiement = date.today() if payload.paye else None
        if payload.montant is not None:
            cot.montant = payload.montant
    updated = len(cotisations)
    if updated > 0:
        await log_audit(
            session,
            current_user.id,
            "update",
            "cotisation",
            None,
            f"Modification en masse : {payload.annee}" + (f" mois {payload.mois}" if payload.mois else "") + f", {updated} cotisation(s)",
            details={"annee": payload.annee, "mois": payload.mois, "paye": payload.paye, "count": updated},
        )
    await session.commit()
    return ModifierMasseResult(updated=updated)


@router.post("/supprimer-periode", response_model=SupprimerPeriodeResult)
async def supprimer_cotisations_periode(
    payload: SupprimerPeriodePayload,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    """
    Supprime toutes les cotisations du mois donné (année + mois).
    Action irréversible.
    """
    stmt = delete(Cotisation).where(
        Cotisation.annee == payload.annee,
        Cotisation.mois == payload.mois,
    )
    result = await session.execute(stmt)
    deleted = result.rowcount
    if deleted > 0:
        await log_audit(
            session,
            current_user.id,
            "delete",
            "cotisation",
            None,
            f"Suppression par période : {payload.mois}/{payload.annee}, {deleted} cotisation(s) supprimée(s)",
            details={"annee": payload.annee, "mois": payload.mois, "count": deleted},
        )
    await session.commit()
    return SupprimerPeriodeResult(deleted=deleted)

