"""Pydantic schemas — the API contract shared with the React frontend."""
from typing import Optional

from pydantic import BaseModel, Field


class ExtractedFields(BaseModel):
    """The structured complaint fields the AI agent extracts.

    Every field is optional: real complaint emails rarely contain all of them,
    and the frontend simply leaves blanks for the reviewer to fill in.
    """

    complaint_source: Optional[str] = ""
    customer_name: Optional[str] = ""
    product_name: Optional[str] = ""
    product_strength: Optional[str] = ""
    batch_number: Optional[str] = ""
    manufacturing_date: Optional[str] = ""
    expiry_date: Optional[str] = ""
    quantity_affected: Optional[str] = ""
    complaint_type: Optional[str] = ""
    complaint_date: Optional[str] = ""
    description: Optional[str] = ""
    initial_severity: Optional[str] = ""
    priority: Optional[str] = ""


class RiskAssessment(BaseModel):
    """Output of the AI Risk Classification node (bonus feature)."""

    risk_level: str = "Unknown"          # Critical | Major | Minor
    patient_safety_impact: str = "Unknown"  # High | Medium | Low | None
    regulatory_reportable: bool = False
    recommended_priority: str = ""       # Urgent | High | Medium | Low
    rationale: str = ""
    key_factors: list[str] = Field(default_factory=list)


class AnalyzeRequest(BaseModel):
    """Request to analyze pasted complaint text."""

    text: str


class AnalyzeResponse(BaseModel):
    """Everything the agent produced, returned to the frontend in one shot."""

    source_type: str                      # "text" | "document"
    extracted: ExtractedFields
    risk: RiskAssessment
    engine: str                           # "groq:gemma2-9b-it" | "offline-fallback"
    notes: list[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    message: str
    context: Optional[str] = ""           # current form/complaint context


class ChatResponse(BaseModel):
    reply: str
    engine: str


class ComplaintCreate(ExtractedFields):
    risk_level: Optional[str] = ""
    risk_rationale: Optional[str] = ""
    patient_safety_impact: Optional[str] = ""
    regulatory_reportable: Optional[bool] = False
    status: Optional[str] = "Pending Triage"


class ComplaintOut(ComplaintCreate):
    id: int
    created_at: Optional[str] = None

    class Config:
        from_attributes = True
