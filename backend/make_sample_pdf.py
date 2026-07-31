"""Generate a sample complaint PDF from one of the text samples.

Run once (optional) to produce a PDF you can drag into the UI during the demo:
    pip install reportlab
    python make_sample_pdf.py
"""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

SRC = Path("sample_complaints/complaint_email_particulate.eml")
OUT = Path("sample_complaints/complaint_email_particulate.pdf")


def main() -> None:
    text = SRC.read_text()
    doc = SimpleDocTemplate(str(OUT), pagesize=A4)
    styles = getSampleStyleSheet()
    flow = []
    for line in text.splitlines():
        if line.strip():
            flow.append(Paragraph(line.replace(" ", "&nbsp;", 0), styles["Normal"]))
        else:
            flow.append(Spacer(1, 8))
    doc.build(flow)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
