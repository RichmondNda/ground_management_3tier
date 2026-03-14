"""Export Excel : participants + cotisations avec filtres."""
from datetime import date
from io import BytesIO
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.security import get_current_user
from ..database import get_db_session
from ..models.cotisation import Cotisation
from ..models.participant import Participant
from ..models.user import User


router = APIRouter(prefix="/export", tags=["export"])


def _apply_column_widths(ws):
    for col in range(1, ws.max_column + 1):
        ws.column_dimensions[get_column_letter(col)].width = 14


@router.get("/excel")
async def export_excel(
    annee: Optional[int] = Query(None, ge=2020, le=2100),
    mois: Optional[int] = Query(None, ge=1, le=12),
    paye: Optional[bool] = Query(None),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    """Exporte participants (tous) et cotisations (filtrées) en fichier Excel .xlsx."""
    # Tous les participants
    stmt_p = select(Participant).order_by(Participant.nom, Participant.prenom)
    result_p = await session.execute(stmt_p)
    participants = result_p.scalars().all()

    # Cotisations avec filtres (sans pagination, limite 20 000)
    conditions = []
    if annee is not None:
        conditions.append(Cotisation.annee == annee)
    if mois is not None:
        conditions.append(Cotisation.mois == mois)
    if paye is not None:
        conditions.append(Cotisation.paye == paye)
    stmt_c = (
        select(Cotisation, Participant.nom, Participant.prenom)
        .join(Participant, Cotisation.participant_id == Participant.id)
    )
    if conditions:
        stmt_c = stmt_c.where(and_(*conditions))
    stmt_c = stmt_c.order_by(Cotisation.annee, Cotisation.mois).limit(20_000)
    result_c = await session.execute(stmt_c)
    rows_c = result_c.all()

    wb = Workbook()
    # Feuille Participants
    ws_p = wb.active
    ws_p.title = "Participants"
    ws_p.append(["ID", "Nom", "Prénom", "Terrains", "Téléphone", "Email"])
    for p in participants:
        ws_p.append([str(p.id), p.nom or "", p.prenom or "", p.nombre_terrains or 0, p.telephone or "", p.email or ""])
    _apply_column_widths(ws_p)

    # Feuille Cotisations
    ws_c = wb.create_sheet("Cotisations", 1)
    ws_c.append(["Participant (nom)", "Participant (prénom)", "Mois", "Année", "Montant", "Payé", "Date paiement", "N° terrain"])
    for cotisation, nom, prenom in rows_c:
        ws_c.append([
            nom or "",
            prenom or "",
            cotisation.mois,
            cotisation.annee,
            float(cotisation.montant),
            "Oui" if cotisation.paye else "Non",
            cotisation.date_paiement.isoformat() if cotisation.date_paiement else "",
            cotisation.numero_terrain or "",
        ])
    _apply_column_widths(ws_c)

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    filename = f"export_medd_{date.today().isoformat()}.xlsx"
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
