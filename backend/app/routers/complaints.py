"""Complaint persistence endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/api/complaints", tags=["complaints"])


def _to_out(c) -> schemas.ComplaintOut:
    d = c.as_dict()
    d["regulatory_reportable"] = str(d.get("regulatory_reportable")).lower() in ("yes", "true", "1")
    if d.get("created_at") is not None:
        d["created_at"] = d["created_at"].isoformat()
    return schemas.ComplaintOut(**d)


@router.post("", response_model=schemas.ComplaintOut, status_code=201)
def create_complaint(payload: schemas.ComplaintCreate, db: Session = Depends(get_db)):
    complaint = crud.create_complaint(db, payload)
    return _to_out(complaint)


@router.get("", response_model=list[schemas.ComplaintOut])
def list_complaints(db: Session = Depends(get_db)):
    return [_to_out(c) for c in crud.list_complaints(db)]


@router.get("/{complaint_id}", response_model=schemas.ComplaintOut)
def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    complaint = crud.get_complaint(db, complaint_id)
    if complaint is None:
        raise HTTPException(status_code=404, detail="Complaint not found.")
    return _to_out(complaint)
