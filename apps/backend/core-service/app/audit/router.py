from datetime import date, datetime, timedelta, timezone
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.security import get_current_admin
from ..database import get_db_session
from ..models.audit_log import AuditLog
from ..models.user import User
from ..schemas.audit import AuditLogListResponse, AuditLogOut
from ..schemas.common import PaginationMeta

router = APIRouter(prefix="/audit", tags=["audit"])


def _dt(date_val: date) -> datetime:
    return datetime.combine(date_val, datetime.min.time().replace(tzinfo=timezone.utc))


@router.get(
    "",
    response_model=AuditLogListResponse,
    summary="Liste des entrées d’audit (admin)",
    description="Retourne les modifications enregistrées (participants, cotisations, utilisateurs) avec pagination et filtres.",
)
async def list_audit_logs(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    entity_type: Optional[str] = Query(None, description="participant, cotisation, user"),
    action: Optional[str] = Query(None, description="create, update, delete"),
    user_id: Optional[str] = Query(None, description="UUID de l’utilisateur ayant agi"),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_admin),
):
    offset = (page - 1) * size
    conditions = []
    if entity_type:
        conditions.append(AuditLog.entity_type == entity_type)
    if action:
        conditions.append(AuditLog.action == action)
    if user_id:
        try:
            conditions.append(AuditLog.user_id == UUID(user_id))
        except (ValueError, TypeError):
            pass
    if date_from:
        conditions.append(AuditLog.created_at >= _dt(date_from))
    if date_to:
        conditions.append(AuditLog.created_at < _dt(date_to) + timedelta(days=1))

    count_stmt = select(func.count()).select_from(AuditLog)
    if conditions:
        count_stmt = count_stmt.where(*conditions)
    total = (await session.execute(count_stmt)).scalar() or 0
    pages = max(1, (total + size - 1) // size) if total else 1

    stmt = (
        select(AuditLog, User.username)
        .outerjoin(User, AuditLog.user_id == User.id)
    )
    if conditions:
        stmt = stmt.where(*conditions)
    stmt = stmt.order_by(AuditLog.created_at.desc()).offset(offset).limit(size)
    result = await session.execute(stmt)
    rows = result.all()

    data = [
        AuditLogOut(
            id=log.id,
            user_id=log.user_id,
            created_at=log.created_at,
            action=log.action,
            entity_type=log.entity_type,
            entity_id=log.entity_id,
            summary=log.summary,
            details=log.details,
            user_username=username,
        )
        for log, username in rows
    ]
    return AuditLogListResponse(
        data=data,
        meta=PaginationMeta(page=page, size=size, total=total, pages=pages),
    )
