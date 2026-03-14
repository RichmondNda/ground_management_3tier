from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from .common import PaginationMeta


class AuditLogOut(BaseModel):
    id: UUID
    user_id: Optional[UUID] = None
    created_at: datetime
    action: str
    entity_type: str
    entity_id: Optional[str] = None
    summary: str
    details: Optional[Dict[str, Any]] = None

    # Pour l'affichage : nom de l'utilisateur ayant agi
    user_username: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class AuditLogListResponse(BaseModel):
    data: List[AuditLogOut]
    meta: PaginationMeta
