"""Shared state object that flows through the LangGraph nodes.

LangGraph passes this dict from node to node. Each node reads what it needs
and returns a partial dict that LangGraph merges back into the state.
"""
from typing import TypedDict


class IntakeState(TypedDict, total=False):
    # --- inputs ---
    raw_text: str          # complaint text (pasted or parsed from a document)
    source_type: str       # "text" | "document"

    # --- produced by nodes ---
    extracted: dict        # structured complaint fields (extract_fields node)
    risk: dict             # risk classification (assess_risk node)

    # --- bookkeeping ---
    engine: str            # which LLM path handled the request
    notes: list            # human-readable trace / warnings
