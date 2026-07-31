"""Deterministic offline fallback.

When no GROQ_API_KEY is configured (or a Groq call fails), these heuristics keep
the app fully demoable: they do a light regex-based extraction and a rule-based
risk classification. This is NOT meant to rival the LLM — it's a safety net so
the end-to-end workflow never breaks during a demo.
"""
import re

FIELD_PATTERNS = {
    "customer_name": r"(?:from|customer|complainant|regards,|sincerely,)\s*[:\-]?\s*([A-Z][A-Za-z.\-]+(?:\s+[A-Z][A-Za-z.\-]+){0,3})",
    "product_name": r"(?:product|drug|medication|item)\s*(?:name)?\s*[:\-]\s*([A-Za-z0-9 \-]+)",
    "product_strength": r"(\d+\s?(?:mg|mcg|ml|g|%|IU)(?:/\s?\d+\s?(?:mg|ml|g))?)",
    "batch_number": r"(?:batch|lot)(?:\s*(?:no|number|#))?\.?\s*[:#\-]?\s*([A-Za-z]{1,4}(?:[-/][A-Za-z]{1,4})?[-/]?\d[A-Za-z0-9\-/]*)",
    "manufacturing_date": r"(?:mfg|manufacturing|mfd|manufactured)\s*(?:date)?\s*[:\-]?\s*([A-Za-z0-9 /\-]+\d{2,4})",
    "expiry_date": r"(?:exp|expiry|expiration|use by)\s*(?:date)?\s*[:\-]?\s*([A-Za-z0-9 /\-]+\d{2,4})",
    "quantity_affected": r"(\d+\s*(?:units|tablets|vials|bottles|strips|boxes|kg|g|packs))",
    "complaint_date": r"(?:date|dated|on)\s*[:\-]?\s*(\d{1,2}[ /\-][A-Za-z0-9]+[ /\-]\d{2,4})",
}

TYPE_KEYWORDS = {
    "Foreign Particulate Matter": ["particle", "particulate", "foreign matter", "black spot", "fiber"],
    "Contamination": ["contaminat", "mold", "fungus", "microbial", "sterility"],
    "Discoloration": ["discolor", "colour change", "color change", "yellowing", "brown"],
    "Packaging Defect": ["packaging", "seal", "leak", "cap", "blister", "damaged pack"],
    "Labeling Error": ["label", "mislabel", "wrong label", "printing error"],
    "Broken/Damaged Product": ["broken", "cracked", "shattered", "crushed", "damaged tablet"],
    "Out of Specification": ["out of specification", "oos", "assay", "dissolution", "impurit"],
    "Adverse Event": ["adverse", "reaction", "hospital", "side effect", "rash", "nausea", "injury"],
    "Efficacy Complaint": ["not working", "ineffective", "no effect", "lack of efficacy"],
}

CRITICAL_HINTS = ["adverse", "hospital", "sterility", "contaminat", "death", "wrong product", "injury", "reaction"]
MAJOR_HINTS = ["particulate", "out of specification", "oos", "mislabel", "impurit", "discolor", "foreign"]


def _first(pattern: str, text: str) -> str:
    m = re.search(pattern, text, re.IGNORECASE)
    return m.group(1).strip() if m else ""


def extract_fields(text: str) -> dict:
    fields = {k: "" for k in (
        "complaint_source", "customer_name", "product_name", "product_strength",
        "batch_number", "manufacturing_date", "expiry_date", "quantity_affected",
        "complaint_type", "complaint_date", "description", "initial_severity",
        "priority",
    )}
    lower = text.lower()

    for key, pat in FIELD_PATTERNS.items():
        fields[key] = _first(pat, text)

    # Complaint type by keyword.
    for ctype, kws in TYPE_KEYWORDS.items():
        if any(kw in lower for kw in kws):
            fields["complaint_type"] = ctype
            break

    # Source heuristic.
    if "@" in text or "email" in lower or "subject:" in lower:
        fields["complaint_source"] = "Email"
    elif "call" in lower or "phone" in lower:
        fields["complaint_source"] = "Phone Call"

    # Description: first ~600 chars of the body.
    fields["description"] = text.strip()[:600]

    risk = classify_risk(fields, text)
    fields["initial_severity"] = risk["risk_level"]
    fields["priority"] = risk["recommended_priority"]
    return fields


def classify_risk(fields: dict, text: str = "") -> dict:
    blob = (text + " " + " ".join(str(v) for v in fields.values())).lower()

    if any(h in blob for h in CRITICAL_HINTS):
        level, safety, reportable, priority = "Critical", "High", True, "Urgent"
    elif any(h in blob for h in MAJOR_HINTS):
        level, safety, reportable, priority = "Major", "Medium", False, "High"
    else:
        level, safety, reportable, priority = "Minor", "Low", False, "Medium"

    factors = [h for h in (CRITICAL_HINTS + MAJOR_HINTS) if h in blob][:4]
    return {
        "risk_level": level,
        "patient_safety_impact": safety,
        "regulatory_reportable": reportable,
        "recommended_priority": priority,
        "rationale": (
            f"Rule-based classification: matched risk indicators {factors or 'none'}. "
            "Configure GROQ_API_KEY for LLM-based reasoning."
        ),
        "key_factors": factors or ["No high-risk keywords detected"],
    }
