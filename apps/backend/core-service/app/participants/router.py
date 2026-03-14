from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..audit.service import log_audit
from ..auth.security import get_current_user
from ..database import get_db_session
from ..models.cotisation import Cotisation
from ..models.participant import Participant
from ..models.user import User
from .pdf_report import build_rapport_html, html_to_pdf
from ..schemas.common import PaginationMeta
from ..schemas.participant import (
    ParticipantCreate,
    ParticipantListResponse,
    ParticipantOut,
    ParticipantStats,
    ParticipantUpdate,
)


router = APIRouter(prefix="/participants", tags=["participants"])


def _norm(s: str) -> str:
    return (s or "").strip().lower()


async def _participant_doublon_exists(
    session: AsyncSession,
    nom: str,
    prenom: str,
    exclude_id: Optional[UUID] = None,
) -> bool:
    """True si un participant avec le même nom+prénom existe déjà (insensible à la casse)."""
    stmt = select(Participant).where(
        func.lower(func.trim(Participant.nom)) == _norm(nom),
        func.lower(func.trim(Participant.prenom)) == _norm(prenom),
    )
    if exclude_id is not None:
        stmt = stmt.where(Participant.id != exclude_id)
    result = await session.execute(stmt.limit(1))
    return result.first() is not None


@router.get("", response_model=ParticipantListResponse)
async def list_participants(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    offset = (page - 1) * size
    conditions = []
    if search:
        pattern = f"%{search}%"
        conditions.append(
            func.lower(Participant.nom).like(func.lower(pattern))
            | func.lower(Participant.prenom).like(func.lower(pattern))
        )
    # Total count (même filtres)
    count_stmt = select(func.count()).select_from(Participant)
    if conditions:
        count_stmt = count_stmt.where(*conditions)
    total = (await session.execute(count_stmt)).scalar() or 0
    pages = max(1, (total + size - 1) // size) if total else 1
    # Liste paginée
    stmt = select(Participant)
    if conditions:
        stmt = stmt.where(*conditions)
    stmt = stmt.order_by(Participant.nom, Participant.prenom).offset(offset).limit(size)
    result = await session.execute(stmt)
    data = result.scalars().all()
    return ParticipantListResponse(
        data=data,
        meta=PaginationMeta(page=page, size=size, total=total, pages=pages),
    )


@router.post("", response_model=ParticipantOut, status_code=status.HTTP_201_CREATED)
async def create_participant(
    payload: ParticipantCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    if await _participant_doublon_exists(session, payload.nom, payload.prenom):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un participant avec ce nom et ce prénom existe déjà.",
        )
    participant = Participant(**payload.model_dump())
    session.add(participant)
    await session.flush()
    await log_audit(
        session,
        current_user.id,
        "create",
        "participant",
        str(participant.id),
        f"Participant {payload.nom} {payload.prenom} créé",
        details={"nom": payload.nom, "prenom": payload.prenom},
    )
    await session.commit()
    await session.refresh(participant)
    return participant


@router.get("/{participant_id}/rapport.pdf", response_class=Response)
async def get_participant_rapport_pdf(
    participant_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    """Génère et retourne le rapport PDF du participant (cotisations, montants)."""
    participant = await session.get(Participant, participant_id)
    if not participant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant not found")
    stmt = (
        select(Cotisation)
        .where(Cotisation.participant_id == participant_id)
        .order_by(Cotisation.annee, Cotisation.mois)
    )
    result = await session.execute(stmt)
    cotisations = result.scalars().all()
    rows = [
        {
            "mois": c.mois,
            "annee": c.annee,
            "montant": c.montant,
            "paye": c.paye,
            "numero_terrain": c.numero_terrain,
        }
        for c in cotisations
    ]
    html = build_rapport_html(
        participant.nom,
        participant.prenom,
        participant.telephone,
        participant.email,
        participant.nombre_terrains or 0,
        rows,
    )
    pdf_bytes = html_to_pdf(html)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="rapport_{participant.nom}_{participant.prenom}.pdf"'},
    )


@router.get("/{participant_id}", response_model=ParticipantOut)
async def get_participant(
    participant_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    participant = await session.get(Participant, participant_id)
    if not participant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant not found")
    return participant


@router.get("/{participant_id}/stats", response_model=ParticipantStats)
async def get_participant_stats(
    participant_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    """Statistiques des cotisations du participant : nombre total, nombre payées, montant total payé."""
    participant = await session.get(Participant, participant_id)
    if not participant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant not found")
    stmt = select(
        func.count().label("nb"),
        func.count().filter(Cotisation.paye.is_(True)).label("nb_payees"),
        func.coalesce(func.sum(Cotisation.montant).filter(Cotisation.paye.is_(True)), 0).label("total_paye"),
    ).select_from(Cotisation).where(Cotisation.participant_id == participant_id)
    row = (await session.execute(stmt)).one()
    return ParticipantStats(
        nb_cotisations=row.nb or 0,
        nb_cotisations_payees=row.nb_payees or 0,
        total_paye=row.total_paye,
    )


@router.put("/{participant_id}", response_model=ParticipantOut)
async def update_participant(
    participant_id: UUID,
    payload: ParticipantUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    participant = await session.get(Participant, participant_id)
    if not participant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant not found")
    if await _participant_doublon_exists(session, payload.nom, payload.prenom, exclude_id=participant_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un participant avec ce nom et ce prénom existe déjà.",
        )
    old_values = {k: getattr(participant, k) for k in payload.model_dump() if hasattr(participant, k)}
    for field, value in payload.model_dump().items():
        setattr(participant, field, value)
    await session.flush()
    await log_audit(
        session,
        current_user.id,
        "update",
        "participant",
        str(participant.id),
        f"Participant {participant.nom} {participant.prenom} modifié",
        details={"changed": {k: {"old": old_values.get(k), "new": v} for k, v in payload.model_dump().items() if old_values.get(k) != v}},
    )
    await session.commit()
    await session.refresh(participant)
    return participant


@router.delete("/{participant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_participant(
    participant_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    participant = await session.get(Participant, participant_id)
    if not participant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant not found")
    nom, prenom = participant.nom, participant.prenom
    await log_audit(
        session,
        current_user.id,
        "delete",
        "participant",
        str(participant_id),
        f"Participant {nom} {prenom} supprimé",
        details={"nom": nom, "prenom": prenom},
    )
    await session.delete(participant)
    await session.commit()
    return None

