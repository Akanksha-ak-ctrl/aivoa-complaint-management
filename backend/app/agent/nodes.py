"""LangGraph node functions.

Each node takes the shared IntakeState and returns a partial update. Nodes try
the Groq LLM first and gracefully fall back to the offline heuristics if Groq is
unavailable or errors — so the graph always produces a result.
"""
import json

from app.agent import fallback
from app.agent.prompts import (
    EXTRACTION_SYSTEM,
    EXTRACTION_USER,
    RISK_SYSTEM,
    RISK_USER,
)
from app.agent.state import IntakeState
from app.config import settings
from app.schemas import ExtractedFields, RiskAssessment

GROQ_ENGINE = f"groq:{settings.groq_model}"
OFFLINE_ENGINE = "offline-fallback"


def ingest_node(state: IntakeState) -> IntakeState:
    """Normalize the incoming text and initialize bookkeeping."""
    raw = (state.get("raw_text") or "").strip()
    notes = list(state.get("notes", []))
    if not raw:
        notes.append("No complaint text provided.")
    notes.append(f"Ingested {len(raw)} characters from {state.get('source_type', 'text')} source.")
    return {"raw_text": raw, "notes": notes}


def extract_node(state: IntakeState) -> IntakeState:
    """Extract structured complaint fields (Groq, with offline fallback)."""
    raw = state.get("raw_text", "")
    notes = list(state.get("notes", []))

    if settings.groq_enabled:
        try:
            from app.agent.llm import call_json

            data = call_json(
                EXTRACTION_SYSTEM,
                EXTRACTION_USER.format(complaint=raw),
            )
            # Validate/normalize against our schema (drops junk keys, fills blanks).
            extracted = ExtractedFields(**data).model_dump()
            notes.append("Field extraction: Groq LLM.")
            return {"extracted": extracted, "engine": GROQ_ENGINE, "notes": notes}
        except Exception as exc:  # noqa: BLE001 - fall back rather than 500
            notes.append(f"Groq extraction failed ({exc.__class__.__name__}); using offline fallback.")

    extracted = ExtractedFields(**fallback.extract_fields(raw)).model_dump()
    notes.append("Field extraction: offline heuristic.")
    return {"extracted": extracted, "engine": OFFLINE_ENGINE, "notes": notes}


def risk_node(state: IntakeState) -> IntakeState:
    """Classify complaint risk (bonus feature: AI Risk Classification)."""
    extracted = state.get("extracted", {})
    raw = state.get("raw_text", "")
    notes = list(state.get("notes", []))

    if settings.groq_enabled and state.get("engine") == GROQ_ENGINE:
        try:
            from app.agent.llm import call_json

            data = call_json(
                RISK_SYSTEM,
                RISK_USER.format(complaint_json=json.dumps(extracted, ensure_ascii=False)),
            )
            risk = RiskAssessment(**data).model_dump()
            notes.append("Risk classification: Groq LLM.")
            return {"risk": risk, "notes": notes}
        except Exception as exc:  # noqa: BLE001
            notes.append(f"Groq risk step failed ({exc.__class__.__name__}); using offline fallback.")

    risk = RiskAssessment(**fallback.classify_risk(extracted, raw)).model_dump()
    notes.append("Risk classification: offline heuristic.")
    return {"risk": risk, "notes": notes}


def finalize_node(state: IntakeState) -> IntakeState:
    """Reconcile fields with the risk result and close out the trace."""
    extracted = dict(state.get("extracted", {}))
    risk = state.get("risk", {})
    notes = list(state.get("notes", []))

    # If the reviewer-facing severity/priority are blank, seed them from risk.
    if not extracted.get("initial_severity") and risk.get("risk_level"):
        extracted["initial_severity"] = risk["risk_level"]
    if not extracted.get("priority") and risk.get("recommended_priority"):
        extracted["priority"] = risk["recommended_priority"]

    notes.append("Finalized intake result.")
    return {"extracted": extracted, "notes": notes}
