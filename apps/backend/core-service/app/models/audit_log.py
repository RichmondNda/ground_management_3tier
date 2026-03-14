import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from ..database import Base


class AuditLog(Base):
    """Journal des actions (création, modification, suppression) sur les entités."""

    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    action = Column(String(20), nullable=False)  # create, update, delete
    entity_type = Column(String(50), nullable=False, index=True)  # participant, cotisation, user
    entity_id = Column(String(36), nullable=True, index=True)  # UUID de l'entité concernée

    summary = Column(Text, nullable=False)  # Résumé lisible (ex: "Participant Dupont Jean créé")
    details = Column(JSONB, nullable=True)  # Anciennes/nouvelles valeurs ou métadonnées

    __table_args__ = (
        Index("idx_audit_logs_created_at", "created_at"),
        Index("idx_audit_logs_entity", "entity_type", "entity_id"),
    )
