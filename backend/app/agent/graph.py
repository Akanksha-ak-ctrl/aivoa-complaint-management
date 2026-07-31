"""LangGraph workflow definition.

Flow:

    ingest → extract_fields → assess_risk → finalize → END

- ingest:        normalize the incoming complaint text
- extract_fields: Groq (gemma2-9b-it) pulls structured intake fields
- assess_risk:   Groq classifies patient-safety / regulatory risk (bonus)
- finalize:      reconcile severity/priority and emit the result

The graph is intentionally linear and readable — the value of LangGraph here is
an explicit, inspectable state machine you can extend (e.g. add a completeness
check or CAPA node) without rewiring the callers.
"""
from functools import lru_cache

from langgraph.graph import END, StateGraph

from app.agent.nodes import (
    extract_node,
    finalize_node,
    ingest_node,
    risk_node,
)
from app.agent.state import IntakeState


@lru_cache
def build_graph():
    graph = StateGraph(IntakeState)

    graph.add_node("ingest", ingest_node)
    graph.add_node("extract_fields", extract_node)
    graph.add_node("assess_risk", risk_node)
    graph.add_node("finalize", finalize_node)

    graph.set_entry_point("ingest")
    graph.add_edge("ingest", "extract_fields")
    graph.add_edge("extract_fields", "assess_risk")
    graph.add_edge("assess_risk", "finalize")
    graph.add_edge("finalize", END)

    return graph.compile()


def run_intake_agent(text: str, source_type: str = "text") -> dict:
    """Run the full intake workflow and return a normalized result dict."""
    app_graph = build_graph()
    final_state = app_graph.invoke({
        "raw_text": text,
        "source_type": source_type,
        "notes": [],
    })
    return {
        "source_type": source_type,
        "extracted": final_state.get("extracted", {}),
        "risk": final_state.get("risk", {}),
        "engine": final_state.get("engine", "offline-fallback"),
        "notes": final_state.get("notes", []),
    }
