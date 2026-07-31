"""Lightweight document text extraction.

Supports PDF, DOCX, TXT and EML. Production-grade OCR is explicitly out of scope
per the assignment — this just pulls the text layer so the agent has something
to read.
"""
import io
from email import message_from_bytes
from email.policy import default as email_default


def _from_pdf(data: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def _from_docx(data: bytes) -> str:
    import docx

    doc = docx.Document(io.BytesIO(data))
    return "\n".join(p.text for p in doc.paragraphs)


def _from_eml(data: bytes) -> str:
    msg = message_from_bytes(data, policy=email_default)
    parts = []
    subject = msg.get("subject")
    sender = msg.get("from")
    if subject:
        parts.append(f"Subject: {subject}")
    if sender:
        parts.append(f"From: {sender}")
    body = msg.get_body(preferencelist=("plain", "html"))
    if body is not None:
        parts.append(body.get_content())
    else:
        parts.append(msg.get_payload())
    return "\n".join(str(p) for p in parts)


def extract_text(filename: str, data: bytes) -> str:
    """Dispatch on file extension and return plain text."""
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        return _from_pdf(data)
    if name.endswith(".docx"):
        return _from_docx(data)
    if name.endswith(".eml"):
        return _from_eml(data)
    # txt and anything else: decode best-effort.
    return data.decode("utf-8", errors="ignore")
