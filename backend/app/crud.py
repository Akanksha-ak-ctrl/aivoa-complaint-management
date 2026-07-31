"""Database operations for complaints."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas


def create_complaint(db: Session, data: schemas.ComplaintCreate) -> models.Complaint:
    payload = data.model_dump()
    # Store the boolean as a compact string to keep the column DB-agnostic.
    reportable = payload.pop("regulatory_reportable", False)
    complaint = models.Complaint(
        regulatory_reportable="Yes" if reportable else "No",
        **payload,
    )
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return complaint


def list_complaints(db: Session, limit: int = 100) -> list[models.Complaint]:
    stmt = select(models.Complaint).order_by(models.Complaint.id.desc()).limit(limit)
    return list(db.scalars(stmt).all())


def get_complaint(db: Session, complaint_id: int) -> models.Complaint | None:
    return db.get(models.Complaint, complaint_id)
