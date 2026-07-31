"""ORM models for the complaint management system."""
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from app.database import Base


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)

    # 1. Origin & customer details
    complaint_source = Column(String(255))
    customer_name = Column(String(255))

    # 2. Product & batch identification
    product_name = Column(String(255))
    product_strength = Column(String(255))
    batch_number = Column(String(255))
    manufacturing_date = Column(String(64))
    expiry_date = Column(String(64))
    quantity_affected = Column(String(128))

    # 3. Complaint details
    complaint_type = Column(String(255))
    complaint_date = Column(String(64))
    description = Column(Text)

    # 4. Initial assessment & priority
    initial_severity = Column(String(64))
    priority = Column(String(64))

    # AI risk assessment (bonus feature)
    risk_level = Column(String(64))
    risk_rationale = Column(Text)
    patient_safety_impact = Column(String(64))
    regulatory_reportable = Column(String(16))

    status = Column(String(64), default="Pending Triage")
    created_at = Column(DateTime, default=datetime.utcnow)

    def as_dict(self) -> dict:
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
