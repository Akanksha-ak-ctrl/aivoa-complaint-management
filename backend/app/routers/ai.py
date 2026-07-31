"""AI endpoints: analyze text, analyze uploaded document, and chat."""
from fastapi import APIRouter, File, HTTPException, UploadFile

from app.agent import run_intake_agent
from app.agent.prompts import CHAT_SYSTEM
from app.config import settings
from app.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    ChatRequest,
    ChatResponse,
)
from app.utils.document import extract_text

router = APIRouter(prefix="/api/ai", tags=["ai"])

MAX_BYTES = 10 * 1024 * 1024  # 10 MB, matching the UI hint.


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_text(req: AnalyzeRequest) -> AnalyzeResponse:
    """Run the LangGraph agent on pasted complaint text."""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Complaint text is empty.")
    result = run_intake_agent(req.text, source_type="text")
    return AnalyzeResponse(**result)


@router.post("/analyze-document", response_model=AnalyzeResponse)
async def analyze_document(file: UploadFile = File(...)) -> AnalyzeResponse:
    """Parse an uploaded PDF/DOCX/TXT/EML then run the LangGraph agent."""
    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 10MB limit.")
    try:
        text = extract_text(file.filename, data)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=422, detail=f"Could not read document: {exc}")
    if not text.strip():
        raise HTTPException(status_code=422, detail="No readable text found in document.")
    result = run_intake_agent(text, source_type="document")
    return AnalyzeResponse(**result)


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    """Free-form assistant chat about the current complaint."""
    if settings.groq_enabled:
        try:
            from app.agent.llm import call_text

            user = req.message
            if req.context:
                user = f"Current complaint context:\n{req.context}\n\nQuestion: {req.message}"
            reply = call_text(CHAT_SYSTEM, user)
            return ChatResponse(reply=reply, engine=f"groq:{settings.groq_model}")
        except Exception as exc:  # noqa: BLE001
            return ChatResponse(
                reply=(
                    "The AI assistant is temporarily unavailable "
                    f"({exc.__class__.__name__}). You can still fill the form manually."
                ),
                engine="error",
            )
    return ChatResponse(
        reply=(
            "AI chat needs a GROQ_API_KEY to be configured. The extraction and "
            "risk features still work in offline demo mode."
        ),
        engine="offline-fallback",
    )
