"""Service d'audit : enregistrement des actions sur les entités."""
from typing import Any, Dict, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from ..models.audit_log import AuditLog


async def log_audit(
    session: AsyncSession,
    user_id: Optional[UUID],
    action: str,
    entity_type: str,
    entity_id: Optional[str],
    summary: str,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    """Enregistre une entrée dans le journal d'audit."""
    entry = AuditLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id else None,
        summary=summary,
        details=details,
    )
    session.add(entry)
