"""Import Excel : template téléchargeable + upload avec validation."""
from io import BytesIO
from typing import Any, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File as FileParam, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.security import get_current_user
from ..database import get_db_session
from ..models.cotisation import Cotisation
from ..models.participant import Participant
from ..models.user import User


router = APIRouter(prefix="/import", tags=["import"])


def _norm(s: str) -> str:
    return (s or "").strip().lower()


async def _find_participant_by_nom_prenom(session: AsyncSession, nom: str, prenom: str) -> Optional[Participant]:
    stmt = select(Participant).where(
        func.lower(func.trim(Participant.nom)) == _norm(nom),
        func.lower(func.trim(Participant.prenom)) == _norm(prenom),
    ).limit(1)
    result = await session.execute(stmt)
    row = result.one_or_none()
    return row[0] if row else None


async def _participant_doublon_exists(session: AsyncSession, nom: str, prenom: str, exclude_id: Optional[UUID] = None) -> bool:
    stmt = select(Participant).where(
        func.lower(func.trim(Participant.nom)) == _norm(nom),
        func.lower(func.trim(Participant.prenom)) == _norm(prenom),
    )
    if exclude_id is not None:
        stmt = stmt.where(Participant.id != exclude_id)
    result = await session.execute(stmt.limit(1))
    return result.first() is not None


class ImportErrorRow(BaseModel):
    sheet: str
    row: int
    message: str


class ImportResult(BaseModel):
    participants_created: int = 0
    participants_updated: int = 0
    cotisations_created: int = 0
    errors: list[ImportErrorRow] = []


def _cell_value(row: tuple, idx: int) -> Optional[str]:
    if idx >= len(row):
        return None
    v = row[idx]
    if v is None:
        return None
    s = str(v).strip()
    return s if s else None


@router.get("/template")
async def get_import_template(
    current_user: User = Depends(get_current_user),
):
    """Retourne un fichier Excel modèle pour l'import (Participants + Cotisations)."""
    wb = Workbook()
    ws_p = wb.active
    ws_p.title = "Participants"
    ws_p.append(["nom", "prenom", "nombre_terrains", "telephone", "email"])
    ws_p.append(["DUPONT", "Jean", 2, "+221770000000", "jean.dupont@example.com"])
    for col in range(1, 6):
        ws_p.column_dimensions[get_column_letter(col)].width = 18

    ws_c = wb.create_sheet("Cotisations", 1)
    ws_c.append(["nom", "prenom", "mois", "annee", "montant", "paye", "numero_terrain"])
    ws_c.append(["DUPONT", "Jean", 3, 2026, 5000, "oui", 1])
    for col in range(1, 8):
        ws_c.column_dimensions[get_column_letter(col)].width = 14

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="modele_import_medd.xlsx"'},
    )


@router.post("/excel", response_model=ImportResult)
async def upload_import_excel(
    file: UploadFile = FileParam(...),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    """
    Importe participants et cotisations depuis un fichier Excel.
    Feuille "Participants" : nom, prenom, nombre_terrains, telephone, email (1ère ligne = en-têtes).
    Feuille "Cotisations" : nom, prenom, mois, annee, montant, paye (oui/non), numero_terrain (1ère ligne = en-têtes).
    Les participants existants (même nom+prénom) sont mis à jour. Les cotisations sont créées si pas déjà existantes.
    """
    if not file.filename or not file.filename.lower().endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Fichier Excel (.xlsx) requis.")
    content = await file.read()
    try:
        wb = load_workbook(BytesIO(content), read_only=True, data_only=True)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Fichier Excel invalide : {e!s}")
    result = ImportResult()
    participant_by_key: dict[str, Participant] = {}  # (nom, prenom) -> Participant

    # Feuille Participants
    if "Participants" in wb.sheetnames:
        ws = wb["Participants"]
        for row_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if row_idx == 1:
                continue
            nom = _cell_value(row, 0)
            prenom = _cell_value(row, 1)
            if not nom or not prenom:
                if any(x for x in row if x is not None):
                    result.errors.append(ImportErrorRow(sheet="Participants", row=row_idx, message="Nom et prénom requis"))
                continue
            try:
                nombre_terrains = int(row[2]) if len(row) > 2 and row[2] is not None else 0
            except (TypeError, ValueError):
                nombre_terrains = 0
            telephone = _cell_value(row, 3)
            email = _cell_value(row, 4)
            if email and "@" not in email:
                email = None
            existing = await _find_participant_by_nom_prenom(session, nom, prenom)
            if existing:
                existing.nombre_terrains = max(0, nombre_terrains)
                existing.telephone = telephone or existing.telephone
                existing.email = email or existing.email
                session.add(existing)
                result.participants_updated += 1
                participant_by_key[_norm(nom) + "|" + _norm(prenom)] = existing
            else:
                if await _participant_doublon_exists(session, nom, prenom):
                    result.errors.append(ImportErrorRow(sheet="Participants", row=row_idx, message="Doublon nom+prénom"))
                    continue
                p = Participant(
                    nom=nom,
                    prenom=prenom,
                    nombre_terrains=max(0, nombre_terrains),
                    telephone=telephone,
                    email=email,
                )
                session.add(p)
                await session.flush()
                result.participants_created += 1
                participant_by_key[_norm(nom) + "|" + _norm(prenom)] = p

    await session.commit()
    # Recharger les participants pour avoir les IDs après commit (pour cotisations)
    for key in list(participant_by_key.keys()):
        nom, prenom = key.split("|", 1)
        p = await _find_participant_by_nom_prenom(session, nom, prenom)
        if p:
            participant_by_key[key] = p

    # Feuille Cotisations
    if "Cotisations" in wb.sheetnames:
        ws = wb["Cotisations"]
        for row_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if row_idx == 1:
                continue
            nom = _cell_value(row, 0)
            prenom = _cell_value(row, 1)
            if not nom or not prenom:
                if any(x for x in row if x is not None):
                    result.errors.append(ImportErrorRow(sheet="Cotisations", row=row_idx, message="Nom et prénom requis"))
                continue
            key = _norm(nom) + "|" + _norm(prenom)
            participant = participant_by_key.get(key)
            if not participant:
                participant = await _find_participant_by_nom_prenom(session, nom, prenom)
                if participant:
                    participant_by_key[key] = participant
            if not participant:
                result.errors.append(ImportErrorRow(sheet="Cotisations", row=row_idx, message="Participant non trouvé (créer d'abord dans la feuille Participants)"))
                continue
            try:
                mois = int(row[2]) if len(row) > 2 and row[2] is not None else None
                annee = int(row[3]) if len(row) > 3 and row[3] is not None else None
                montant = float(row[4]) if len(row) > 4 and row[4] is not None else None
            except (TypeError, ValueError):
                result.errors.append(ImportErrorRow(sheet="Cotisations", row=row_idx, message="Mois, année ou montant invalide"))
                continue
            if not (mois and annee is not None and montant is not None) or not (1 <= mois <= 12) or annee < 2025:
                result.errors.append(ImportErrorRow(sheet="Cotisations", row=row_idx, message="Mois (1-12), année (≥2025) et montant requis"))
                continue
            paye_str = (str(row[5]).strip().lower() if len(row) > 5 and row[5] is not None else "") or "non"
            paye = paye_str in ("1", "true", "oui", "yes", "o", "y")
            numero_terrain = None
            if len(row) > 6 and row[6] is not None:
                try:
                    numero_terrain = int(row[6])
                    if numero_terrain < 1:
                        numero_terrain = None
                except (TypeError, ValueError):
                    pass
            existing_stmt = select(Cotisation).where(
                Cotisation.participant_id == participant.id,
                Cotisation.mois == mois,
                Cotisation.annee == annee,
                Cotisation.numero_terrain == (numero_terrain or None),
            ).limit(1)
            existing_row = (await session.execute(existing_stmt)).one_or_none()
            existing = existing_row[0] if existing_row else None
            if existing:
                existing.montant = montant
                existing.paye = paye
                session.add(existing)
            else:
                cot = Cotisation(
                    participant_id=participant.id,
                    mois=mois,
                    annee=annee,
                    montant=montant,
                    paye=paye,
                    numero_terrain=numero_terrain,
                )
                session.add(cot)
                result.cotisations_created += 1
        await session.commit()

    wb.close()
    return result
