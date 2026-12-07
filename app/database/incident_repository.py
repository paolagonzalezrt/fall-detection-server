from sqlalchemy.orm import Session

from app.database.models import Incident


class IncidentRepository:

    @staticmethod
    def get_by_event_id(db: Session, event_id: str):
        return (
            db.query(Incident)
            .filter(Incident.event_id == event_id)
            .first()
        )

    @staticmethod
    def create(
        db: Session,
        event_id: str,
        device_id: str,
        incident_type: str,
        confidence: float | None,
        people_count: int,
        evidence_hits: int,
        evidence_total: int,
        image_path: str,
        occurred_at
    ):
        incident = Incident(
            event_id=event_id,
            device_id=device_id,
            incident_type=incident_type,
            confidence=confidence,
            people_count=people_count,
            evidence_hits=evidence_hits,
            evidence_total=evidence_total,
            image_path=image_path,
            occurred_at=occurred_at
        )

        db.add(incident)
        db.commit()
        db.refresh(incident)

        return incident

    @staticmethod
    def get_all(db: Session):
        return (
            db.query(Incident)
            .order_by(Incident.created_at.desc())
            .all()
        )