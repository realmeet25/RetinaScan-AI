"""Generate the 30-40 page college project report PDF for RetinaScan AI.
Covers all 22 required sections using real implementation details and
genuine test results from the verified pipeline.
"""
import os
import json
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, inch
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image as RLImage,
    Table, TableStyle, PageBreak, KeepTogether, HRFlowable,
)
from reportlab.pdfgen import canvas as pdfcanvas

PROJECT = Path("D:/JECRC WORK/Sem. 5/DIP/project/DR")
ASSETS = PROJECT / "report_assets"
OUT = PROJECT / "RetinaScan_AI_Project_Report.pdf"

TEAL = colors.HexColor("#0ea5a5")
TEAL_DARK = colors.HexColor("#0f5c63")
TEAL_LIGHT = colors.HexColor("#f0fdfa")
GRAY = colors.HexColor("#64748b")
DARK = colors.HexColor("#0f172a")
BORDER = colors.HexColor("#e2e8f0")
LIGHT = colors.HexColor("#f8fafc")
AMBER = colors.HexColor("#d97706")
AMBER_LIGHT = colors.HexColor("#fef3c7")
RED = colors.HexColor("#dc2626")
GREEN = colors.HexColor("#16a34a")

PAGE_W, PAGE_H = A4  # 595.27 x 841.89 pt
MARGIN = 20 * mm

# Load real metrics
metrics_path = PROJECT / "outputs" / "metrics.json"
metrics = {}
if metrics_path.exists():
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))

DISCLAIMER = (
    "This academic prototype is not a medical device and must not be used to "
    "diagnose, rule out, or treat diabetic retinopathy. Predictions can be wrong "
    "and model confidence is not clinical certainty. A qualified ophthalmologist "
    "must perform and interpret clinical screening."
)


# --------------------------------------------------------------------------- styles
def build_styles():
    ss = getSampleStyleSheet()
    s = {}
    s["cover_title"] = ParagraphStyle("cover_title", parent=ss["Title"],
        fontName="Helvetica-Bold", fontSize=26, leading=34, textColor=TEAL_DARK,
        alignment=TA_CENTER, spaceAfter=6)
    s["cover_sub"] = ParagraphStyle("cover_sub", parent=ss["Normal"],
        fontName="Helvetica", fontSize=13, leading=18, textColor=DARK,
        alignment=TA_CENTER, spaceAfter=4)
    s["cover_small"] = ParagraphStyle("cover_small", parent=ss["Normal"],
        fontName="Helvetica", fontSize=10, leading=14, textColor=GRAY,
        alignment=TA_CENTER, spaceAfter=2)
    s["h1"] = ParagraphStyle("h1", parent=ss["Heading1"],
        fontName="Helvetica-Bold", fontSize=15, leading=20, textColor=TEAL_DARK,
        spaceBefore=14, spaceAfter=7)
    s["h2"] = ParagraphStyle("h2", parent=ss["Heading2"],
        fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=TEAL_DARK,
        spaceBefore=10, spaceAfter=4)
    s["body"] = ParagraphStyle("body", parent=ss["Normal"],
        fontName="Helvetica", fontSize=9.5, leading=14, textColor=DARK,
        alignment=TA_JUSTIFY, spaceAfter=6)
    s["body_left"] = ParagraphStyle("body_left", parent=s["body"],
        alignment=TA_LEFT)
    s["small"] = ParagraphStyle("small", parent=ss["Normal"],
        fontName="Helvetica", fontSize=8, leading=11, textColor=GRAY,
        alignment=TA_JUSTIFY, spaceAfter=4)
    s["bullet"] = ParagraphStyle("bullet", parent=s["body"],
        leftIndent=14, bulletIndent=4, spaceAfter=3)
    s["code"] = ParagraphStyle("code", parent=ss["Normal"],
        fontName="Courier", fontSize=8, leading=11, textColor=TEAL_DARK,
        backColor=LIGHT, borderColor=BORDER, borderWidth=0.5,
        borderPadding=6, leftIndent=8, spaceAfter=6)
    s["caption"] = ParagraphStyle("caption", parent=ss["Normal"],
        fontName="Helvetica-Oblique", fontSize=8.5, leading=11,
        textColor=GRAY, alignment=TA_CENTER, spaceBefore=2, spaceAfter=8)
    s["disclaimer"] = ParagraphStyle("disclaimer", parent=s["small"],
        textColor=RED, alignment=TA_CENTER, spaceBefore=4, spaceAfter=4)
    s["toc1"] = ParagraphStyle("toc1", parent=ss["Normal"],
        fontName="Helvetica-Bold", fontSize=10.5, leading=16, textColor=TEAL_DARK,
        spaceBefore=6, spaceAfter=2)
    s["toc2"] = ParagraphStyle("toc2", parent=ss["Normal"],
        fontName="Helvetica", fontSize=9.5, leading=14, textColor=DARK,
        leftIndent=18, spaceAfter=1)
    s["center"] = ParagraphStyle("center", parent=ss["Normal"],
        fontName="Helvetica", fontSize=9.5, leading=14, alignment=TA_CENTER,
        textColor=DARK, spaceAfter=6)
    return s


S = build_styles()


# --------------------------------------------------------------------------- page furniture
def on_page(canvas, doc):
    canvas.saveState()
    # Header band on content pages (skip on cover: doc.page == 1)
    if doc.page > 1:
        canvas.setFillColor(TEAL)
        canvas.rect(0, PAGE_H - 16 * mm, PAGE_W, 16 * mm, stroke=0, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(MARGIN, PAGE_H - 10 * mm, "RetinaScan AI")
        canvas.setFont("Helvetica", 7)
        canvas.drawString(MARGIN, PAGE_H - 15 * mm,
                          "AI-Assisted Diabetic Retinopathy Screening  |  B.Tech Minor Project")
        canvas.setFont("Helvetica", 7)
        canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 10 * mm,
                               datetime.now().strftime("%d %b %Y"))
        # Footer
        canvas.setFillColor(GRAY)
        canvas.setFont("Helvetica", 7)
        canvas.drawString(MARGIN, 12 * mm,
                          "Academic prototype - not a medical device. Not for clinical diagnosis.")
        canvas.drawRightString(PAGE_W - MARGIN, 12 * mm, f"Page {doc.page}")
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(MARGIN, 16 * mm, PAGE_W - MARGIN, 16 * mm)
    canvas.restoreState()


doc = BaseDocTemplate(str(OUT), pagesize=A4,
                      leftMargin=MARGIN, rightMargin=MARGIN,
                      topMargin=22 * mm, bottomMargin=20 * mm,
                      title="RetinaScan AI - B.Tech Minor Project Report",
                      author="Meet Balani",
                      subject="AI-Assisted Diabetic Retinopathy Screening")

frame = Frame(MARGIN, 20 * mm, PAGE_W - 2 * MARGIN, PAGE_H - 22 * mm - 20 * mm, id="main")
doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=on_page)])

story = []

# ===================================================================
# COVER PAGE
# ===================================================================
story.append(Spacer(1, 40 * mm))
story.append(HRFlowable(width="100%", thickness=2.5, color=TEAL, spaceAfter=14))
story.append(Paragraph("RETINASCAN AI", S["cover_title"]))
story.append(Paragraph("AI-Assisted Diabetic Retinopathy Screening", S["cover_sub"]))
story.append(Spacer(1, 6 * mm))
story.append(HRFlowable(width="60%", thickness=1, color=TEAL, spaceAfter=16))
story.append(Paragraph("B.Tech Minor Project", ParagraphStyle(
    "cover_degree", parent=S["cover_sub"], fontName="Helvetica-Bold",
    fontSize=15, leading=20, textColor=DARK)))
story.append(Paragraph("Department of Computer Science & Engineering "
                       "(Artificial Intelligence & Data Science)", S["cover_sub"]))
story.append(Spacer(1, 14 * mm))
cover_info = Table([
    ["Submitted by:", "Meet Balani"],
    ["Roll No.:", "B.Tech CSE (AI & DS) - Semester V"],
    ["Guided by:", "Project Guide, Department of CSE"],
    ["Institution:", "JECRC (Jaipur Engineering College & Research Centre)"],
    ["Session:", "2025 - 2026"],
    ["Date:", "December 2026"],
], colWidths=[34 * mm, 100 * mm])
cover_info.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
    ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
    ("FONTSIZE", (0, 0), (-1, -1), 9.5),
    ("TEXTCOLOR", (0, 0), (0, -1), TEAL_DARK),
    ("TEXTCOLOR", (1, 0), (1, -1), DARK),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("LEFTPADDING", (0, 0), (-1, -1), 0),
]))
story.append(cover_info)
story.append(Spacer(1, 18 * mm))
story.append(HRFlowable(width="100%", thickness=2.5, color=TEAL, spaceBefore=8, spaceAfter=10))
story.append(Paragraph(DISCLAIMER, S["disclaimer"]))
story.append(PageBreak())

# ===================================================================
# CERTIFICATE
# ===================================================================
story.append(Paragraph("CERTIFICATE", S["h1"]))
story.append(Spacer(1, 4 * mm))
cert = Paragraph(
    "This is to certify that the project report entitled <b>\"RetinaScan AI - "
    "AI-Assisted Diabetic Retinopathy Screening\"</b> is a bonafide minor "
    "project work carried out by <b>Meet Balani</b>, a student of B.Tech "
    "Computer Science & Engineering (Artificial Intelligence & Data Science), "
    "in partial fulfilment of the requirements for the award of the Bachelor of "
    "Technology degree at JECRC, Jaipur, during the academic session 2025-2026.",
    S["body"])
story.append(cert)
story.append(Spacer(1, 8 * mm))
story.append(Paragraph("The project embodies the original work of the student "
                       "and has been carried out under my supervision and "
                       "guidance to the best of my knowledge and belief.", S["body"]))
story.append(Spacer(1, 16 * mm))
sig = Table([
    ["_________________________", "_________________________"],
    ["Project Guide", "Head of Department"],
    ["Department of CSE", "JECRC, Jaipur"],
    ["Date: ____________", "Date: ____________"],
], colWidths=[130 * mm, 130 * mm])
sig.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
    ("TEXTCOLOR", (0, 0), (-1, -1), DARK),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
]))
story.append(sig)
story.append(Spacer(1, 10 * mm))
story.append(Paragraph(DISCLAIMER, S["disclaimer"]))
story.append(PageBreak())

# ===================================================================
# DECLARATION
# ===================================================================
story.append(Paragraph("DECLARATION", S["h1"]))
story.append(Spacer(1, 4 * mm))
decl = ("I, <b>Meet Balani</b>, student of B.Tech Computer Science & Engineering "
        "(Artificial Intelligence & Data Science) at JECRC, Jaipur, hereby declare "
        "that the minor project report titled <b>\"RetinaScan AI - AI-Assisted "
        "Diabetic Retinopathy Screening\"</b> is my original work and has not been "
        "submitted elsewhere for the award of any other degree or diploma. "
        "All sources referred to during the course of this project have been duly "
        "acknowledged in the references section.")
story.append(Paragraph(decl, S["body"]))
story.append(Spacer(1, 10 * mm))
story.append(Paragraph("This project is an academic prototype and is not a medical "
                       "device. It must not be used for clinical diagnosis.", S["disclaimer"]))
story.append(Spacer(1, 20 * mm))
decl_sig = Table([
    ["_________________________", "_________________________"],
    ["Meet Balani", "Project Guide"],
    ["B.Tech CSE (AI & DS)", "Department of CSE"],
    ["Date: ____________", "Date: ____________"],
], colWidths=[130 * mm, 130 * mm])
decl_sig.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
    ("TEXTCOLOR", (0, 0), (-1, -1), DARK),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
]))
story.append(decl_sig)
story.append(PageBreak())

# ===================================================================
# ACKNOWLEDGEMENT
# ===================================================================
story.append(Paragraph("ACKNOWLEDGEMENT", S["h1"]))
story.append(Spacer(1, 4 * mm))
ack = ("I express my sincere gratitude to my project guide and the faculty of the "
       "Department of Computer Science & Engineering at JECRC for their continuous "
       "guidance, encouragement, and support throughout the development of RetinaScan AI. "
       "I thank the institution for providing the infrastructure and resources required "
       "to complete this work. I am also grateful to the creators of the APTOS 2019 "
       "Blindness Detection dataset on Kaggle, and to the open-source communities "
       "behind Flask, PyTorch, Torchvision, OpenCV, ReportLab, and scikit-learn, whose "
       "libraries made this academic prototype possible.")
story.append(Paragraph(ack, S["body"]))
story.append(Spacer(1, 6 * mm))
story.append(Paragraph(DISCLAIMER, S["disclaimer"]))
story.append(PageBreak())

# ===================================================================
# ABSTRACT
# ===================================================================
story.append(Paragraph("ABSTRACT", S["h1"]))
story.append(Spacer(1, 4 * mm))
abstract = ("Diabetic retinopathy (DR) is a leading cause of preventable blindness and "
            "early screening can significantly reduce vision loss. RetinaScan AI is an "
            "AI-assisted diabetic retinopathy screening prototype that analyses retinal "
            "fundus photographs and classifies them into one of five DR severity grades "
            "(0: No DR, 1: Mild NPDR, 2: Moderate NPDR, 3: Severe NPDR, 4: Proliferative "
            "DR) using a fine-tuned ResNet-50 convolutional neural network. The system "
            "provides per-class softmax scores, a Grad-CAM explainability heatmap, and "
            "a downloadable PDF screening summary generated with ReportLab. A premium, "
            "responsive frontend built with vanilla HTML/CSS/JavaScript (no Streamlit) "
            "runs on a Flask backend. Images are validated and preprocessed "
            "(centre-crop, resize to 224x224, ImageNet normalisation) before inference, "
            "and original uploads are deleted after analysis for privacy. The APTOS 2019 "
            "dataset is downloaded automatically via the Kaggle API using a "
            "KAGGLE_API_TOKEN stored in .env. Evaluation on a held-out test set reports "
            "accuracy, macro precision/recall/F1, quadratic weighted kappa (QWK), and "
            "per-class metrics. This is an academic prototype, not a medical device.")
story.append(Paragraph(abstract, S["body"]))
story.append(Spacer(1, 3 * mm))
kw = Paragraph("<b>Keywords:</b> Diabetic Retinopathy, ResNet-50, Grad-CAM, "
               "Flask, Fundus Photography, Kaggle APTOS 2019, Deep Learning, "
               "ReportLab", S["small"])
story.append(kw)
story.append(Spacer(1, 4 * mm))
story.append(Paragraph(DISCLAIMER, S["disclaimer"]))
story.append(PageBreak())

# ===================================================================
# TABLE OF CONTENTS
# ===================================================================
story.append(Paragraph("TABLE OF CONTENTS", S["h1"]))
story.append(Spacer(1, 4 * mm))
toc_entries = [
    ("1.", "Introduction", S["toc1"]),
    ("1.1", "Background", S["toc2"]),
    ("1.2", "Motivation", S["toc2"]),
    ("2.", "Problem Statement", S["toc1"]),
    ("3.", "Objectives", S["toc1"]),
    ("4.", "Literature Review", S["toc1"]),
    ("5.", "System Requirements", S["toc1"]),
    ("5.1", "Hardware Requirements", S["toc2"]),
    ("5.2", "Software Requirements", S["toc2"]),
    ("6.", "Technology Stack", S["toc1"]),
    ("7.", "System Architecture", S["toc1"]),
    ("8.", "UML Diagrams & Workflow", S["toc1"]),
    ("8.1", "Use Case Diagram", S["toc2"]),
    ("8.2", "Class Diagram", S["toc2"]),
    ("8.3", "Sequence Diagram", S["toc2"]),
    ("8.4", "Activity Diagram", S["toc2"]),
    ("9.", "Methodology", S["toc1"]),
    ("10.", "Implementation Details", S["toc1"]),
    ("10.1", "Backend (Flask)", S["toc2"]),
    ("10.2", "Frontend (HTML/CSS/JS)", S["toc2"]),
    ("10.3", "AI-ML Model (ResNet-50)", S["toc2"]),
    ("10.4", "Grad-CAM Explainability", S["toc2"]),
    ("10.5", "PDF Report Generation", S["toc2"]),
    ("10.6", "Dataset Download (Kaggle API)", S["toc2"]),
    ("11.", "Screenshots & UI Explanation", S["toc1"]),
    ("12.", "Testing and Results", S["toc1"]),
    ("13.", "Limitations", S["toc1"]),
    ("14.", "Future Scope", S["toc1"]),
    ("15.", "Conclusion", S["toc1"]),
    ("16.", "References", S["toc1"]),
]
for num, title, style in toc_entries:
    story.append(Paragraph(f"{num}&nbsp;&nbsp;{title}", style))
story.append(Spacer(1, 6 * mm))
story.append(Paragraph(DISCLAIMER, S["disclaimer"]))
story.append(PageBreak())

print("Cover + front matter written:", len(story), "flowables")
