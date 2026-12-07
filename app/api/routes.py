from datetime import datetime, timezone
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile
)

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.incident_repository import IncidentRepository
from app.api.security import verify_api_key
from app.services.evidence_service import save_evidence
from app.services.telegram_service import TelegramService


router = APIRouter(
    prefix="/api/v1",
    tags=["Incidents"]
)


@router.post("/incidents")
async def receive_incident(
    event_id: str = Form(...),
    device_id: str = Form(...),
    incident_type: str = Form("fall"),
    people_count: int = Form(...),
    evidence_hits: int = Form(...),
    evidence_total: int = Form(...),
    occurred_at: str = Form(...),
    confidence: float | None = Form(None),
    image: UploadFile = File(...),
    authenticated: bool = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    try:
        parsed_uuid = UUID(event_id)
        event_id = str(parsed_uuid)
    except ValueError:
        raise HTTPException(400, "Invalid event_id")

    if not device_id.strip() or len(device_id) > 100:
        raise HTTPException(400, "Invalid device_id")

    if incident_type != "fall":
        raise HTTPException(400, "Unsupported incident type")

    if people_count < 0:
        raise HTTPException(400, "Invalid people_count")

    if evidence_hits < 0 or evidence_total < 1:
        raise HTTPException(400, "Invalid evidence values")

    if evidence_hits > evidence_total:
        raise HTTPException(400, "Evidence hits cannot exceed total")

    if confidence is not None and not 0 <= confidence <= 1:
        raise HTTPException(400, "Invalid confidence")

    try:
        timestamp = datetime.fromisoformat(
            occurred_at.replace("Z", "+00:00")
        )

        if timestamp.tzinfo is None:
            raise ValueError("Timezone is required")

        timestamp = timestamp.astimezone(timezone.utc)

    except ValueError:
        raise HTTPException(400, "Invalid occurred_at timestamp")

    # Idempotency: do not register the same event twice.
    existing = IncidentRepository.get_by_event_id(db, event_id)

    if existing:
        return {
            "status": "duplicate",
            "event_id": event_id,
            "message": "Incident was already received"
        }

    image_path = await save_evidence(event_id, image)

    try:
        incident = IncidentRepository.create(
            db=db,
            event_id=event_id,
            device_id=device_id,
            incident_type=incident_type,
            confidence=confidence,
            people_count=people_count,
            evidence_hits=evidence_hits,
            evidence_total=evidence_total,
            image_path=str(image_path),
            occurred_at=timestamp
        )

    except IntegrityError:
        db.rollback()
        image_path.unlink(missing_ok=True)

        existing = IncidentRepository.get_by_event_id(
            db,
            event_id
        )

        if existing:
            return {
                "status": "duplicate",
                "event_id": event_id,
                "message": "Incident was already received"
            }

        raise HTTPException(
            500,
            "Could not save incident"
        )

    except Exception:
        db.rollback()
        image_path.unlink(missing_ok=True)
        raise

    # The database record is already committed.
    caption = (
        "FALL DETECTED\n\n"
        f"Device: {device_id}\n"
        f"Date: {timestamp.isoformat()}\n"
        f"People detected: {people_count}\n"
        f"Evidence: {evidence_hits}/{evidence_total}\n"
        f"Confidence: {confidence if confidence is not None else 'N/A'}"
    )

    telegram = TelegramService()
    telegram.send_photo_path(image_path, caption)

    return {
        "status": "received",
        "event_id": event_id,
        "incident_id": incident.id,
        "message": "Incident stored successfully"
    }


@router.get("/incidents")
def list_incidents(
    db: Session = Depends(get_db),
    authenticated: bool = Depends(verify_api_key)
):
    incidents = IncidentRepository.get_all(db)

    return [
        {
            "id": item.id,
            "event_id": item.event_id,
            "device_id": item.device_id,
            "incident_type": item.incident_type,
            "confidence": item.confidence,
            "people_count": item.people_count,
            "evidence_hits": item.evidence_hits,
            "evidence_total": item.evidence_total,
            "occurred_at": item.occurred_at.isoformat(),
            "created_at": item.created_at.isoformat()
        }
        for item in incidents
    ]