import uuid
from datetime import datetime, date

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID

from ..database import Base


class Cotisation(Base):
    __tablename__ = "cotisations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    participant_id = Column(UUID(as_uuid=True), ForeignKey("participants.id", ondelete="CASCADE"), nullable=False, index=True)
    mois = Column(Integer, nullable=False)
    annee = Column(Integer, nullable=False)
    montant = Column(Numeric(15, 2), nullable=False)
    paye = Column(Boolean, nullable=False, default=False)
    date_paiement = Column(Date, nullable=True)
    numero_terrain = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    __table_args__ = (
        UniqueConstraint("participant_id", "mois", "annee", "numero_terrain", name="uq_cotisation_part_mois_annee_terrain"),
        CheckConstraint("mois BETWEEN 1 AND 12", name="ck_cotisation_mois"),
        CheckConstraint("annee >= 2025", name="ck_cotisation_annee"),
        Index("idx_cotisations_annee", "annee"),
        Index("idx_cotisations_paye", "paye"),
        Index("idx_cotisations_annee_mois", "annee", "mois"),
        Index("idx_cotisations_participant_annee", "participant_id", "annee"),
    )

