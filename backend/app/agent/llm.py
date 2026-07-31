"""Groq LLM access via langchain-groq, plus robust JSON parsing.

The LangGraph nodes call these helpers. Keeping the Groq specifics here means
the graph logic stays clean and the model is easy to swap.
"""
import json
import re
from functools import lru_cache

from app.config import settings


@lru_cache
def get_llm(model: str | None = None, temperature: float = 0.0):
    """Return a cached ChatGroq client.

    Imported lazily so the module doesn't hard-fail if langchain-groq isn't
    installed in an environment that only exercises the offline path.
    """
    from langchain_groq import ChatGroq

    return ChatGroq(
        api_key=settings.groq_api_key,
        model=model or settings.groq_model,
        temperature=temperature,
        max_retries=2,
    )


def _extract_json(text: str) -> dict:
    """Best-effort JSON extraction from an LLM response.

    Small models occasionally wrap JSON in prose or ```json fences; we strip
    those and grab the first balanced object.
    """
    text = text.strip()
    # Remove code fences if present.
    text = re.sub(r"^```(?:json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Fall back to the first {...} block.
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass
    raise ValueError(f"Could not parse JSON from model output: {text[:200]!r}")


def call_json(system: str, user: str, model: str | None = None) -> dict:
    """Call Groq expecting a JSON object back."""
    from langchain_core.messages import HumanMessage, SystemMessage

    llm = get_llm(model)
    # Groq supports JSON mode for these models; it strongly nudges valid JSON.
    llm_json = llm.bind(response_format={"type": "json_object"})
    resp = llm_json.invoke([SystemMessage(content=system), HumanMessage(content=user)])
    return _extract_json(resp.content)


def call_text(system: str, user: str, model: str | None = None) -> str:
    """Call Groq expecting free-form text back (used by the chat assistant)."""
    from langchain_core.messages import HumanMessage, SystemMessage

    llm = get_llm(model)
    resp = llm.invoke([SystemMessage(content=system), HumanMessage(content=user)])
    return resp.content.strip()
