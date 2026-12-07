from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Float,
    DateTime,
    Integer,
    UniqueConstraint
)

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Incident(Base):
    __tablename__ = "incidents"

    __table_args__ = (
        UniqueConstraint("event_id", name="uq_incidents_event_id"),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    event_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False
    )

    device_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    incident_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="fall"
    )

    confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    people_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    evidence_hits: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    evidence_total: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    image_path: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )