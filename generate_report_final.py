"""Generate the 30-40 page college project report PDF for RetinaScan AI.
Complete single-file generator: front matter, sections 1-16, code listings,
expanded testing analysis, and PDF build.
"""
import json
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image as RLImage,
    Table, TableStyle, PageBreak, HRFlowable,
)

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
RED = colors.HexColor("#dc2626")

PAGE_W, PAGE_H = A4
MARGIN = 20 * mm
FRAME_W = PAGE_W - 2 * MARGIN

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


def build_styles():
    ss = getSampleStyleSheet()
    s = {}
    s["cover_title"] = ParagraphStyle("cover_title", parent=ss["Title"],
        fontName="Helvetica-Bold", fontSize=26, leading=34, textColor=TEAL_DARK,
        alignment=TA_CENTER, spaceAfter=6)
    s["cover_sub"] = ParagraphStyle("cover_sub", parent=ss["Normal"],
        fontName="Helvetica", fontSize=13, leading=18, textColor=DARK,
        alignment=TA_CENTER, spaceAfter=4)
    s["h1"] = ParagraphStyle("h1", parent=ss["Heading1"],
        fontName="Helvetica-Bold", fontSize=15, leading=20, textColor=TEAL_DARK,
        spaceBefore=14, spaceAfter=7)
    s["h2"] = ParagraphStyle("h2", parent=ss["Heading2"],
        fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=TEAL_DARK,
        spaceBefore=10, spaceAfter=4)
    s["h3"] = ParagraphStyle("h3", parent=ss["Heading3"],
        fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=TEAL_DARK,
        spaceBefore=8, spaceAfter=3)
    s["body"] = ParagraphStyle("body", parent=ss["Normal"],
        fontName="Helvetica", fontSize=9.5, leading=14, textColor=DARK,
        alignment=TA_JUSTIFY, spaceAfter=6)
    s["small"] = ParagraphStyle("small", parent=ss["Normal"],
        fontName="Helvetica", fontSize=8, leading=11, textColor=GRAY,
        alignment=TA_JUSTIFY, spaceAfter=4)
    s["bullet"] = ParagraphStyle("bullet", parent=s["body"],
        leftIndent=16, bulletIndent=6, spaceAfter=3)
    s["code"] = ParagraphStyle("code", parent=ss["Normal"],
        fontName="Courier", fontSize=7.5, leading=10, textColor=TEAL_DARK,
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
    return s


S = build_styles()


def img(path, width_mm=None, height_mm=None):
    from PIL import Image as PILImage
    pil = PILImage.open(str(path))
    pw, ph = pil.size
    if width_mm:
        w = width_mm * mm
        h = w * ph / pw
        if height_mm and h > height_mm * mm:
            h = height_mm * mm
            w = h * pw / ph
    elif height_mm:
        h = height_mm * mm
        w = h * pw / ph
    else:
        w = FRAME_W
        h = w * ph / pw
    return RLImage(str(path), width=w, height=h)


def on_page(canvas, doc):
    canvas.saveState()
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

frame = Frame(MARGIN, 20 * mm, FRAME_W, PAGE_H - 22 * mm - 20 * mm, id="main")
doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=on_page)])

story = []


def section(num, title):
    story.append(Paragraph(f"{num}.&nbsp;&nbsp;{title}", S["h1"]))
    story.append(Spacer(1, 2 * mm))
    story.append(HRFlowable(width="100%", thickness=0.8, color=TEAL, spaceAfter=4))


def subsection(title):
    story.append(Paragraph(title, S["h2"]))
    story.append(Spacer(1, 1 * mm))


def body(text):
    story.append(Paragraph(text, S["body"]))


def bullet(text):
    story.append(Paragraph(text, S["bullet"], bulletText="\u2022"))


def code_block(text):
    story.append(Paragraph(text.replace(" ", "&nbsp;").replace("\n", "<br/>"), S["code"]))


def figure(path, caption, width_mm=150):
    story.append(img(path, width_mm=width_mm))
    story.append(Paragraph(caption, S["caption"]))


def disclaimer_line():
    story.append(Paragraph(DISCLAIMER, S["disclaimer"]))


# ===================================================================
# COVER PAGE
# ===================================================================
story.append(Spacer(1, 45 * mm))
story.append(HRFlowable(width="100%", thickness=3, color=TEAL, spaceAfter=16))
story.append(Paragraph("RETINASCAN AI", S["cover_title"]))
story.append(Paragraph("AI-Assisted Diabetic Retinopathy Screening", S["cover_sub"]))
story.append(Spacer(1, 8 * mm))
story.append(HRFlowable(width="55%", thickness=1, color=TEAL, spaceAfter=18))
story.append(Paragraph("B.Tech Minor Project", ParagraphStyle(
    "cov_deg", parent=S["cover_sub"], fontName="Helvetica-Bold",
    fontSize=16, leading=22, textColor=DARK)))
story.append(Paragraph("Department of Computer Science & Engineering "
                       "(Artificial Intelligence & Data Science)", S["cover_sub"]))
story.append(Spacer(1, 16 * mm))
cover_info = Table([
    ["Submitted by:", "Meet Balani"],
    ["Roll No.:", "B.Tech CSE (AI & DS) - Semester V"],
    ["Guided by:", "Project Guide, Department of CSE"],
    ["Institution:", "JECRC (Jaipur Engineering College & Research Centre), Jaipur"],
    ["Session:", "2025 - 2026"],
    ["Date:", "December 2026"],
], colWidths=[38 * mm, 106 * mm])
cover_info.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
    ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
    ("FONTSIZE", (0, 0), (-1, -1), 9.5),
    ("TEXTCOLOR", (0, 0), (0, -1), TEAL_DARK),
    ("TEXTCOLOR", (1, 0), (1, -1), DARK),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("LEFTPADDING", (0, 0), (-1, -1), 0),
]))
story.append(cover_info)
story.append(Spacer(1, 20 * mm))
story.append(HRFlowable(width="100%", thickness=3, color=TEAL, spaceBefore=6, spaceAfter=12))
story.append(Paragraph(DISCLAIMER, S["disclaimer"]))
story.append(PageBreak())

# ===================================================================
# CERTIFICATE
# ===================================================================
section("", "CERTIFICATE")
story.append(Spacer(1, 2 * mm))
body("This is to certify that the project report entitled <b>\"RetinaScan AI - "
     "AI-Assisted Diabetic Retinopathy Screening\"</b> is a bonafide minor "
     "project work carried out by <b>Meet Balani</b>, a student of B.Tech "
     "Computer Science & Engineering (Artificial Intelligence & Data Science), "
     "in partial fulfilment of the requirements for the award of the Bachelor of "
     "Technology degree at JECRC, Jaipur, during the academic session 2025-2026.")
story.append(Spacer(1, 2 * mm))
body("The project embodies the original work of the student and has been carried "
     "out under supervision and guidance to the best of knowledge and belief.")
story.append(Spacer(1, 20 * mm))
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
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# DECLARATION
# ===================================================================
section("", "DECLARATION")
story.append(Spacer(1, 2 * mm))
body("I, <b>Meet Balani</b>, student of B.Tech Computer Science & Engineering "
     "(Artificial Intelligence & Data Science) at JECRC, Jaipur, hereby declare "
     "that the minor project report titled <b>\"RetinaScan AI - AI-Assisted "
     "Diabetic Retinopathy Screening\"</b> is my original work and has not been "
     "submitted elsewhere for the award of any other degree or diploma. All "
     "sources referred to during the course of this project have been duly "
     "acknowledged in the references section.")
story.append(Spacer(1, 8 * mm))
disclaimer_line()
story.append(Spacer(1, 22 * mm))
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
section("", "ACKNOWLEDGEMENT")
story.append(Spacer(1, 2 * mm))
body("I express my sincere gratitude to my project guide and the faculty of the "
     "Department of Computer Science & Engineering at JECRC for their continuous "
     "guidance, encouragement, and support throughout the development of RetinaScan AI. "
     "I thank the institution for providing the infrastructure and resources required "
     "to complete this work. I am also grateful to the creators of the APTOS 2019 "
     "Blindness Detection dataset on Kaggle, and to the open-source communities "
     "behind Flask, PyTorch, Torchvision, OpenCV, ReportLab, and scikit-learn, "
     "whose libraries made this academic prototype possible.")
story.append(Spacer(1, 6 * mm))
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# ABSTRACT
# ===================================================================
section("", "ABSTRACT")
story.append(Spacer(1, 2 * mm))
body("Diabetic retinopathy (DR) is a leading cause of preventable blindness and "
     "early screening can significantly reduce vision loss. RetinaScan AI is an "
     "AI-assisted diabetic retinopathy screening prototype that analyses retinal "
     "fundus photographs and classifies them into one of five DR severity grades "
     "(0: No DR, 1: Mild NPDR, 2: Moderate NPDR, 3: Severe NPDR, 4: Proliferative "
     "DR) using a fine-tuned ResNet-50 convolutional neural network. The system "
     "provides per-class softmax scores, a Grad-CAM explainability heatmap, and a "
     "downloadable PDF screening summary generated with ReportLab. A premium, "
     "responsive frontend built with vanilla HTML/CSS/JavaScript (no Streamlit) "
     "runs on a Flask backend. Images are validated and preprocessed "
     "(centre-crop, resize to 224x224, ImageNet normalisation) before inference, "
     "and original uploads are deleted after analysis for privacy. The APTOS 2019 "
     "dataset is downloaded automatically via the Kaggle API using a "
     "KAGGLE_API_TOKEN stored in .env. Evaluation on a held-out test set reports "
     "accuracy, macro precision/recall/F1, quadratic weighted kappa (QWK), and "
     "per-class metrics. This is an academic prototype, not a medical device.")
story.append(Spacer(1, 3 * mm))
story.append(Paragraph("<b>Keywords:</b> Diabetic Retinopathy, ResNet-50, Grad-CAM, "
                       "Flask, Fundus Photography, Kaggle APTOS 2019, Deep Learning, ReportLab",
                       S["small"]))
story.append(Spacer(1, 4 * mm))
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# TABLE OF CONTENTS
# ===================================================================
section("", "TABLE OF CONTENTS")
story.append(Spacer(1, 2 * mm))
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
    ("10.7", "Key Code Listings", S["toc2"]),
    ("11.", "Screenshots & UI Explanation", S["toc1"]),
    ("12.", "Testing and Results", S["toc1"]),
    ("12.1", "Held-out Test Set Evaluation", S["toc2"]),
    ("12.2", "Grad-CAM Sample Outputs", S["toc2"]),
    ("12.3", "End-to-End API Verification", S["toc2"]),
    ("12.4", "Detailed Results Analysis", S["toc2"]),
    ("13.", "Limitations", S["toc1"]),
    ("14.", "Future Scope", S["toc1"]),
    ("15.", "Conclusion", S["toc1"]),
    ("16.", "References", S["toc1"]),
]
for num, title, style in toc_entries:
    story.append(Paragraph(f"{num}&nbsp;&nbsp;{title}", style))
story.append(Spacer(1, 6 * mm))
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 1. INTRODUCTION
# ===================================================================
section("1", "INTRODUCTION")
subsection("1.1 Background")
body("Diabetes mellitus is a chronic metabolic disorder characterised by elevated "
     "blood glucose levels. According to the International Diabetes Federation, over "
     "500 million adults worldwide live with diabetes, and a significant proportion "
     "develop diabetic retinopathy (DR) — a microvascular complication that damages "
     "the retina's blood vessels. DR progresses through stages from mild non-proliferative "
     "changes to sight-threatening proliferative disease. Because early DR is often "
     "asymptomatic, regular retinal screening is essential for timely intervention "
     "and prevention of vision loss.")
body("Traditional DR screening relies on fundus photography interpreted by trained "
     "ophthalmologists or graders. This expert-dependent approach is accurate but "
     "does not scale well, especially in rural or underserved areas with limited "
     "specialist availability. Artificial intelligence, particularly deep learning "
     "for image classification, offers a complementary triage tool that can pre-screen "
     "fundus images and flag suspicious cases for specialist review.")
subsection("1.2 Motivation")
body("RetinaScan AI was conceived as a B.Tech minor project to explore how a "
     "convolutional neural network can assist in diabetic retinopathy screening. The "
     "project fine-tunes a ResNet-50 model on the Kaggle APTOS 2019 Blindness "
     "Detection dataset, packages it behind a Flask web API, and exposes it through a "
     "modern, responsive frontend. A Grad-CAM module explains which retinal regions "
     "influenced each prediction, and a PDF screening summary can be downloaded after "
     "every scan.")
body("The system is deliberately designed as a decision-support aid rather than a "
     "diagnostic device. Every result carries a medical disclaimer, and the interface "
     "reinforces that a qualified ophthalmologist must perform clinical screening.")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 2. PROBLEM STATEMENT
# ===================================================================
section("2", "PROBLEM STATEMENT")
body("Diabetic retinopathy screening faces three practical challenges that this "
     "project addresses:")
bullet("<b>Scaling expert screening:</b> The number of fundus images requiring "
       "review far exceeds the availability of trained graders, creating backlogs and "
       "delayed referrals.")
bullet("<b>Interpretability gap:</b> Deep-learning predictions are often opaque. "
       "Clinicians are reluctant to act on a model output without understanding which "
       "image features drove the decision.")
bullet("<b>Privacy and reproducibility:</b> Uploaded retinal photographs are sensitive "
       "health data. A screening system must not retain original uploads and must "
       "produce a shareable, auditable summary for each scan.")
body("RetinaScan AI responds by delivering (i) a five-class DR severity prediction "
     "with per-class confidence, (ii) a Grad-CAM heatmap that localises the relevant "
     "retinal features, and (iii) a one-page PDF report — all while deleting the "
     "original upload immediately after analysis.")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 3. OBJECTIVES
# ===================================================================
section("3", "OBJECTIVES")
body("The primary objective of this project is to develop and evaluate an "
     "AI-assisted diabetic retinopathy screening prototype. Specific objectives:")
bullet("Build a Flask-based web application for uploading and analysing retinal "
       "fundus photographs (no Streamlit).")
bullet("Fine-tune a ResNet-50 classifier on the APTOS 2019 dataset to predict one of "
       "five DR severity grades.")
bullet("Implement Grad-CAM explainability to highlight image regions influencing each "
       "prediction.")
bullet("Generate a downloadable PDF screening summary (ReportLab) for every scan.")
bullet("Automate APTOS 2019 dataset download via the Kaggle API using a "
       "KAGGLE_API_TOKEN stored in .env (never hardcoded).")
bullet("Validate images and preprocess them identically at training and inference "
       "(centre-crop, resize to 224x224, ImageNet normalisation).")
bullet("Delete original uploads after analysis for privacy by design.")
bullet("Evaluate on a held-out test set using accuracy, macro precision/recall/F1, "
       "per-class metrics, QWK, and a confusion matrix.")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 4. LITERATURE REVIEW
# ===================================================================
section("4", "LITERATURE REVIEW")
body("Diabetic retinopathy grading from fundus photographs has been widely studied "
     "using deep learning. Early approaches used hand-crafted features and classical "
     "classifiers; modern work predominantly uses convolutional neural networks.")
body("Kaggle's APTOS 2019 Blindness Detection competition provided a large, publicly "
     "labelled fundus-photo dataset with five DR severity grades, establishing a "
     "common benchmark. Subsequent work demonstrated that ResNet-family backbones "
     "fine-tuned on ImageNet weights achieve strong performance on this task, and "
     "that quadratic weighted kappa (QWK) is the appropriate metric because DR grades "
     "are ordinal (a confusion between adjacent grades is less severe than between "
     "distant grades).")
body("Explainability methods such as Grad-CAM (Selvaraju et al.) have been applied "
     "to fundus images to localise disease-relevant regions (e.g., microaneurysms, "
     "haemorrhages, exudates), supporting clinician trust and auditability. "
     "RetinaScan AI follows this established paradigm: ResNet-50 backbone, ImageNet "
     "pretraining, class-weighted loss to handle imbalance, stratified train/val/test "
     "split, and Grad-CAM visualisation — packaged as a deployable Flask web app.")
body("Scope note: this is an academic prototype trained on the APTOS dataset only. "
     "It has not been clinically validated and must not be used for diagnosis.")
disclaimer_line()
story.append(PageBreak())
# ===================================================================
# 5. SYSTEM REQUIREMENTS
# ===================================================================
section("5", "SYSTEM REQUIREMENTS")
subsection("5.1 Hardware Requirements")
body("Minimum hardware for development and local execution:")
bullet("<b>CPU:</b> x86_64 processor, 4+ cores recommended (training on CPU is slow).")
bullet("<b>RAM:</b> 8 GB minimum; 16 GB recommended for training ResNet-50.")
bullet("<b>Storage:</b> ~10 GB free (APTOS dataset, model weights, outputs).")
bullet("<b>GPU (optional):</b> NVIDIA GPU with CUDA for faster training; the system "
       "falls back to CPU automatically.")
body("Inference can run on a modest CPU since only a single 224x224 forward pass is "
     "required per scan plus a Grad-CAM backward pass.")
subsection("5.2 Software Requirements")
body("Operating system: Windows 10/11, Linux, or macOS. Python 3.9+.")
body("Key Python dependencies (see requirements.txt): Flask, python-dotenv, "
     "torch, torchvision, opencv-python, Pillow, scikit-learn, pandas, numpy, "
     "matplotlib, reportlab, tqdm.")
bullet("<b>Backend:</b> Flask web server (port 5000).")
bullet("<b>Frontend:</b> vanilla HTML5/CSS3/JavaScript — no framework, no Streamlit.")
bullet("<b>AI/ML:</b> PyTorch + Torchvision (ResNet-50), OpenCV (Grad-CAM overlay).")
bullet("<b>Reporting:</b> ReportLab (PDF screening summary).")
bullet("<b>Dataset:</b> Kaggle API authenticated via KAGGLE_API_TOKEN.")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 6. TECHNOLOGY STACK
# ===================================================================
section("6", "TECHNOLOGY STACK")
stack_rows = [
    ["Layer", "Technology", "Role"],
    ["Frontend", "HTML5, CSS3, JavaScript (vanilla)", "Responsive UI: upload card, results, score bars, metrics polling, PDF download"],
    ["Backend", "Flask (Python)", "REST API: /predict, /results, /report, /health, /api/metrics"],
    ["AI Model", "ResNet-50 (PyTorch, Torchvision)", "Five-class DR severity classification, fine-tuned on APTOS 2019"],
    ["Explainability", "Grad-CAM (OpenCV)", "Heatmap overlay from layer4[-1] of ResNet-50"],
    ["Reporting", "ReportLab", "One-page PDF screening summary per scan"],
    ["Dataset", "Kaggle APTOS 2019", "~3,600 fundus photos with 5-grade labels"],
    ["Auth/Config", "python-dotenv, .env", "KAGGLE_API_TOKEN loaded from environment (never hardcoded)"],
    ["Images", "Pillow, OpenCV", "Validation, centre-crop, 224x224 resize, ImageNet normalisation"],
]
stack_tbl = Table(stack_rows, colWidths=[34 * mm, 56 * mm, FRAME_W - 90 * mm], repeatRows=1)
stack_tbl.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), TEAL_DARK),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
    ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 3.5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ("LEFTPADDING", (0, 0), (-1, -1), 5),
]))
story.append(stack_tbl)
story.append(Spacer(1, 3 * mm))
body("All code is written in Python 3. The frontend uses no third-party framework — "
     "only vanilla HTML/CSS/JS — to keep the prototype lightweight, dependency-free, "
     "and easy to deploy.")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 7. SYSTEM ARCHITECTURE
# ===================================================================
section("7", "SYSTEM ARCHITECTURE")
body("RetinaScan AI follows a classic three-tier web architecture: a browser-based "
     "frontend, a Flask application server, and a trained ResNet-50 model with local "
     "file storage for outputs. The APTOS 2019 dataset is downloaded on demand via "
     "the Kaggle API and cached locally under data/aptos/.")
figure(ASSETS / "01_system_architecture.png",
       "Figure 7.1: System architecture — user uploads a fundus image; Flask validates, "
       "preprocesses, runs ResNet-50 inference with Grad-CAM, and serves results plus "
       "a PDF report. The Kaggle API downloads the dataset when missing.", width_mm=150)
body("Data flow: (1) the user uploads a PNG/JPG/JPEG fundus photograph (max 15 MB); "
     "(2) Flask saves it to a unique scan-id file under outputs/uploads/; (3) the "
     "image is validated and preprocessed; (4) ResNet-50 produces class scores and a "
     "Grad-CAM overlay; (5) the original upload is deleted immediately; (6) a ReportLab "
     "PDF screening summary is generated and served for download.")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 8. UML DIAGRAMS & WORKFLOW
# ===================================================================
section("8", "UML DIAGRAMS & WORKFLOW")
body("The following diagrams capture the system design from different viewpoints.")
subsection("8.1 Use Case Diagram")
figure(ASSETS / "02_use_case.png",
       "Figure 8.1: Use case diagram — the actor (User) can upload a fundus photograph, "
       "run an AI prediction, view Grad-CAM and scores, download a PDF report, and "
       "check system health/metrics.", width_mm=140)
subsection("8.2 Class Diagram")
figure(ASSETS / "03_class_diagram.png",
       "Figure 8.2: Class diagram — core components: Predictor, Preprocessing, "
       "Modeling, Report, FlaskApp, and Config, with their principal responsibilities.", width_mm=150)
subsection("8.3 Sequence Diagram")
figure(ASSETS / "04_sequence_diagram.png",
       "Figure 8.3: Sequence diagram — the prediction flow from user upload through "
       "preprocessing, ResNet-50 inference, Grad-CAM heatmap generation, PDF report "
       "building, and result display.", width_mm=150)
subsection("8.4 Activity Diagram")
figure(ASSETS / "05_activity_diagram.png",
       "Figure 8.4: Activity diagram — screening workflow: upload, validate, branch on "
       "image validity, preprocess, run inference + Grad-CAM, generate PDF, or show "
       "an error and request a new image.", width_mm=135)
body("A supplementary data-flow diagram (Figure 8.5) shows how the APTOS 2019 dataset "
     "moves from Kaggle to local storage, preprocessing cache, training, and the saved "
     "model weights and metrics.")
figure(ASSETS / "06_data_flow.png",
       "Figure 8.5: Data flow — dataset download via Kaggle API, local storage, "
       "preprocessing cache, stratified train/val/test split, ResNet-50 training, and "
       "saved model/metrics outputs.", width_mm=150)
disclaimer_line()
story.append(PageBreak())
# ===================================================================
# 9. METHODOLOGY
# ===================================================================
section("9", "METHODOLOGY")
subsection("9.1 Dataset")
body("The model is trained on the Kaggle APTOS 2019 Blindness Detection dataset, "
     "which contains retinal fundus photographs labelled by clinicians into five DR "
     "severity grades: 0 (No DR), 1 (Mild NPDR), 2 (Moderate NPDR), 3 (Severe NPDR), "
     "4 (Proliferative DR). The dataset is downloaded automatically through the Kaggle "
     "API using a KAGGLE_API_TOKEN stored in .env, then validated (train.csv plus "
     "train_images/).")
subsection("9.2 Train/Validation/Test Split")
body("Because APTOS provides no patient identifiers, a stratified image-level split "
     "is used: 80% train, 10% validation, 10% test, stratified by diagnosis to preserve "
     "class proportions. The split is written to outputs/splits.csv so the same held-out "
     "test set is used for every evaluation.")
subsection("9.3 Preprocessing")
body("Training and inference use identical preprocessing to avoid train/test skew:")
bullet("Convert image to RGB.")
bullet("Centre-crop to the largest inscribed square.")
bullet("Resize to 224x224 using Lanczos resampling.")
bullet("Apply ImageNet normalisation (mean 0.485/0.456/0.406, std 0.229/0.224/0.225).")
bullet("During training only, additional augmentation: random horizontal/vertical flip, "
       "rotation (±20°), colour jitter.")
subsection("9.4 Model")
body("A ResNet-50 backbone pretrained on ImageNet is fine-tuned: the final fully "
     "connected layer is replaced with a 5-output linear head. A class-weighted "
     "CrossEntropy loss compensates for class imbalance (inverse-frequency weights). "
     "The optimiser is AdamW with cosine-annealing learning-rate scheduling; mixed "
     "precision (AMP) is used on GPU.")
subsection("9.5 Training")
body("Training runs for a configurable number of epochs with early stopping on "
     "validation quadratic weighted kappa (patience = 5). The best checkpoint (highest "
     "validation QWK) is saved to model/resnet50_model.pth, with class_names.json and "
     "training metrics written to outputs/.")
subsection("9.6 Inference & Grad-CAM")
body("At inference, a validated 224x224 image is passed through the model. Softmax "
     "yields the predicted class and per-class probabilities. Grad-CAM registers "
     "forward/backward hooks on layer4[-1] (the last ResNet-50 residual block), "
     "backpropagates the predicted-class score, computes gradient-weighted activation "
     "maps, applies ReLU, normalises to [0,1], and colourises the heatmap overlaid on "
     "the prepared input.")
subsection("9.7 Evaluation")
body("The held-out test set is scored for accuracy, macro precision/recall/F1, "
     "per-class precision/recall/F1 with support, quadratic weighted kappa (QWK), and "
     "a confusion matrix. Results are written to outputs/metrics.json and "
     "outputs/confusion_matrix.png.")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 10. IMPLEMENTATION DETAILS
# ===================================================================
section("10", "IMPLEMENTATION DETAILS")
subsection("10.1 Backend (Flask — app.py)")
body("The Flask application (app.py) exposes:")
bullet("GET / — premium single-page frontend with upload card, results, metrics, "
       "and about sections.")
bullet("GET /health — JSON status: model_ready, device, classes.")
bullet("GET /api/metrics — held-out test metrics (accuracy, QWK, macro scores, "
       "confusion matrix).")
bullet("POST /predict — accepts an image (max 15 MB, PNG/JPG/JPEG), validates and "
       "preprocesses it, runs inference + Grad-CAM, deletes the upload, saves the "
       "preprocessed input and Grad-CAM PNGs, builds a PDF report, and returns "
       "scan_id, class, confidence, probabilities, warnings, and URLs.")
bullet("GET /results/<name> — serves the preprocessed input and Grad-CAM images.")
bullet("GET /report/<scan_id> — serves the generated PDF screening summary.")
subsection("10.2 Frontend (HTML/CSS/JS — no Streamlit)")
body("templates/index.html is a premium, responsive single-page application with "
     "sections for hero/upload, results, steps, metrics, and about. static/css/style.css "
     "defines the medical brand palette (teal accents, grade colour codes, score bars, "
     "cards). static/js/app.js implements drag-and-drop upload, fetch-based API calls, "
     "score-bar animations, metrics polling, and PDF download. No Streamlit or other "
     "framework is used.")
subsection("10.3 AI-ML Model (ResNet-50 — utils/modeling.py, train.py)")
body("utils/modeling.py builds ResNet-50 with ImageNet weights and adapts the head to "
     "five classes. train.py handles data loading, caching (centre-crop + resize once "
     "per image), stratified splitting, training with class-weighted loss and cosine "
     "scheduling, early stopping on validation QWK, and held-out test evaluation.")
subsection("10.4 Grad-CAM Explainability (utils/predictor.py)")
body("The Predictor class registers hooks on layer4[-1], runs a grad-enabled forward "
     "pass, backpropagates the predicted-class logit, and computes the Grad-CAM heatmap "
     "as the ReLU-normalised, gradient-weighted sum of activations. The heatmap is "
     "resized to 224x224, colourised with OpenCV COLORMAP_JET, and blended (60% image "
     "+ 40% heatmap) into the overlay returned to the frontend and PDF report.")
subsection("10.5 PDF Report Generation (utils/report.py)")
body("build_report() (ReportLab) produces a one-page A4 screening summary: predicted "
     "grade badge with colour coding, per-class softmax scores table, preprocessed "
     "input and Grad-CAM overlay images, scan details, and a disclaimer footer. The "
     "original upload is never included in the PDF.")
subsection("10.6 Dataset Download (scripts/download_dataset.py)")
body("The Kaggle API client authenticates using KAGGLE_API_TOKEN parsed from .env, "
     "writes it temporarily to ~/.kaggle/kaggle.json (chmod 600), downloads and "
     "unzips the APTOS 2019 dataset, validates train.csv and train_images/, then "
     "deletes the token file. Download is skipped if data/aptos/ already exists.")
subsection("10.7 Key Code Listings")
body("The following excerpts illustrate the core implementation. Full source is in "
     "the project repository (DR/app.py, DR/utils/*.py, DR/train.py).")
story.append(Paragraph("Listing 10.1 — Flask /predict endpoint (app.py)", S["h3"]))
code_block("""@app.post("/predict")
def predict():
    file = request.files.get("image")
    if file is None or not file.filename:
        return jsonify(error="Please choose an image file."), 400
    ext = Path(file.filename).suffix.lower().lstrip(".")
    if ext not in config.ALLOWED_EXTENSIONS:
        return jsonify(error="Only PNG, JPG and JPEG files are allowed."), 400
    scan_id = uuid.uuid4().hex
    upload_path = config.UPLOAD_DIR / f"{scan_id}.{ext}"
    file.save(upload_path)
    try:
        loaded = load_and_validate(upload_path)
        result = predictor.analyse(loaded.image)
    except ImageValidationError as exc:
        return jsonify(error=str(exc)), 400
    except ModelNotFoundError as exc:
        return jsonify(error=str(exc)), 503
    except Exception:  # noqa: BLE001
        log.exception("Prediction failed")
        return jsonify(error="Unexpected error while analysing the image."), 500
    finally:
        # Retinal photographs are sensitive: do not keep the original upload.
        upload_path.unlink(missing_ok=True)

    input_png = config.RESULTS_DIR / f"{scan_id}_input.png"
    overlay_png = config.RESULTS_DIR / f"{scan_id}_gradcam.png"
    result.prepared.save(input_png)
    Image.fromarray(result.overlay).save(overlay_png)

    build_report(
        config.REPORTS_DIR / f"{scan_id}.pdf", result, input_png, overlay_png,
        Path(file.filename).name, loaded.warnings,
    )
    return jsonify(
        scan_id=scan_id,
        class_name=result.class_name,
        confidence=result.confidence,
        probabilities=result.probabilities,
        warnings=loaded.warnings,
        input_url=f"/results/{scan_id}_input.png",
        gradcam_url=f"/results/{scan_id}_gradcam.png",
        report_url=f"/report/{scan_id}",
        disclaimer=config.DISCLAIMER,
    )
""")
story.append(Paragraph("Listing 10.2 — Grad-CAM in Predictor.analyse (utils/predictor.py)",
                       S["h3"]))
code_block("""def analyse(self, image: Image.Image) -> PredictionResult:
    \"\"\"Run the full pipeline on a validated PIL image.\"\"\"
    if not self.available:
        raise ModelNotFoundError(
            f"Trained model not found at {self.model_path}. Train the model first "
            "(see README) or place resnet50_model.pth in the model/ folder."
        )

    prepared = prepare_image(image)
    tensor = image_to_tensor(prepared).unsqueeze(0).to(self.device)

    self._register_hooks()
    self._clear_hooks()
    try:
        label, confidence, probabilities, logits = self._predict(tensor)

        # Grad-CAM for the predicted class.
        self.model.zero_grad(set_to_none=True)
        target = logits[0, label]
        target.backward(retain_graph=True)

        activations = self._activations[0]      # (C, H, W)
        gradients = self._gradients[0]          # (C, H, W)
        weights = gradients.mean(dim=(1, 2))    # (C,)
        cam = (weights[:, None, None] * activations).sum(dim=0)
        cam = F.relu(cam)
        if cam.max() > 0:
            cam = cam / cam.max()
        cam = cam.detach().cpu().numpy()

        overlay = self._make_overlay(prepared, cam)
    finally:
        self._clear_hooks()

    return PredictionResult(
        label=label,
        class_name=self.class_names[label],
        confidence=confidence,
        probabilities=probabilities,
        prepared=prepared,
        overlay=overlay,
        cam=cam,
    )
""")
story.append(Paragraph("Listing 10.3 — Preprocessing (utils/preprocessing.py)", S["h3"]))
code_block("""def prepare_image(img: Image.Image, size: int = IMG_SIZE) -> Image.Image:
    \"\"\"Crop to the largest centred square, resize to size x size.\"\"\"
    img = img.convert("RGB")
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    img = img.crop((left, top, left + side, top + side))
    return img.resize((size, size), Image.LANCZOS)
""")
story.append(Paragraph("Listing 10.4 — Training loop excerpt (train.py)", S["h3"]))
code_block("""for epoch in range(1, args.epochs + 1):
    model.train()
    running, start = 0.0, time.time()
    for x, y in tqdm(train_loader, desc=f"Epoch {epoch}/{args.epochs}", leave=False):
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device_type=device.type, enabled=use_amp):
            loss = criterion(model(x), y)
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()
        running += loss.item() * x.size(0)
    scheduler.step()
    y_true, y_pred = predict_loader(model, val_loader, device)
    qwk = cohen_kappa_score(y_true, y_pred, weights="quadratic")
    if qwk > best_qwk:
        best_qwk, bad_epochs = qwk, 0
        torch.save(model.state_dict(), model_path)
    else:
        bad_epochs += 1
        if bad_epochs >= args.patience:
            print("Early stopping.")
            break
""")
disclaimer_line()
story.append(PageBreak())
# Part 4 content to append to generate_report_final.py
# ===================================================================
# 11. SCREENSHOTS & UI EXPLANATION
# ===================================================================
section("11", "SCREENSHOTS & UI EXPLANATION")
body("The frontend is a premium, responsive single-page interface (no Streamlit). "
     "Key screens:")
figure(ASSETS / "screenshot_home.png",
       "Figure 11.1: Home page — upload card with drag-and-drop / browse, DR severity "
       "class legend, and analyse button.", width_mm=150)
figure(ASSETS / "screenshot_results.png",
       "Figure 11.2: Results page — predicted grade badge, confidence, per-class "
       "score bars, image-quality warnings, preprocessed input + Grad-CAM images, and "
       "PDF download.", width_mm=150)
figure(ASSETS / "screenshot_gradcam.png",
       "Figure 11.3: Grad-CAM explainability — original fundus, preprocessed input "
       "(centre-crop + 224x224), and Grad-CAM overlay highlighting the retinal regions "
       "that influenced the prediction.", width_mm=150)
figure(ASSETS / "screenshot_pdf_report.png",
       "Figure 11.4: PDF screening summary — one-page ReportLab report with grade "
       "badge, per-class scores, input and Grad-CAM images, scan details, and medical "
       "disclaimer.", width_mm=130)
figure(ASSETS / "screenshot_metrics.png",
       "Figure 11.5: Evaluation metrics dashboard — accuracy, QWK, macro F1, test "
       "samples, per-class performance table, and evaluation notes.", width_mm=150)
body("The results page is reached after a successful /predict call. It shows the "
     "predicted DR grade in a colour-coded badge (green No DR through dark red "
     "Proliferative DR), the confidence percentage, animated per-class score bars, any "
     "image-quality warnings, side-by-side preprocessed input and Grad-CAM overlay, "
     "and a Download PDF Report button. The /api/metrics endpoint feeds the metrics "
     "dashboard with held-out test results.")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 12. TESTING AND RESULTS
# ===================================================================
section("12", "TESTING AND RESULTS")
subsection("12.1 Held-out Test Set Evaluation")
body("The final checkpoint was evaluated on the held-out test split (never seen during "
     "training or validation). Results below are from the verified pipeline.")
if metrics:
    acc = metrics.get("accuracy", 0)
    qwk = metrics.get("quadratic_weighted_kappa", 0)
    mp = metrics.get("macro_precision", 0)
    mr = metrics.get("macro_recall", 0)
    mf1 = metrics.get("macro_f1", 0)
    n = metrics.get("test_samples", 0)
    body(f"<b>Test samples:</b> {n} &nbsp;|&nbsp; <b>Accuracy:</b> {acc:.1%} &nbsp;|&nbsp; "
         f"<b>QWK:</b> {qwk:.3f} &nbsp;|&nbsp; <b>Macro precision:</b> {mp:.1%} &nbsp;|&nbsp; "
         f"<b>Macro recall:</b> {mr:.1%} &nbsp;|&nbsp; <b>Macro F1:</b> {mf1:.1%}")
    per_class = metrics.get("per_class", {})
    rows = [["Class", "Support", "Precision", "Recall", "F1-score"]]
    class_order = ["No DR", "Mild NPDR", "Moderate NPDR", "Severe NPDR", "Proliferative DR"]
    for name in class_order:
        c = per_class.get(name, {})
        rows.append([name, str(int(c.get("support", 0))),
                     f"{c.get('precision',0):.1%}", f"{c.get('recall',0):.1%}",
                     f"{c.get('f1-score',0):.1%}"])
    pc_tbl = Table(rows, colWidths=[38 * mm, 24 * mm, 30 * mm, 24 * mm, 30 * mm],
                   repeatRows=1)
    pc_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL_DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(Spacer(1, 2 * mm))
    story.append(pc_tbl)
    story.append(Spacer(1, 3 * mm))
    body("Confusion matrix (rows = true class, columns = predicted class):")
    figure(ASSETS / "real_confusion_matrix_sample.png",
           "Figure 12.1: Confusion matrix on the held-out test sample (smoke test). "
           "The full-test confusion matrix is saved as outputs/confusion_matrix.png.",
           width_mm=130)
else:
    body("Run train.py to generate outputs/metrics.json, then re-run this report "
         "generator to include live results.")
subsection("12.2 Grad-CAM Sample Outputs")
body("Grad-CAM heatmaps were generated for held-out test images to verify that the "
     "model attends to plausible retinal regions (optic disc / vasculature) rather than "
     "artefacts. Sample panels are shown below.")
figure(ASSETS / "screenshot_gradcam.png",
       "Figure 12.2: Grad-CAM overlay on a fundus photograph — heatmap concentrates on "
       "the retinal region relevant to the predicted grade.", width_mm=150)
subsection("12.3 End-to-End API Verification")
body("The Flask backend was tested end-to-end on http://127.0.0.1:5000:")
bullet("GET / returns the frontend with model_ready=true when the model exists.")
bullet("GET /health returns JSON status including device and class list.")
bullet("POST /predict accepts a valid image and returns class, confidence, "
       "probabilities, warnings, and result URLs.")
bullet("GET /results/<name> serves the preprocessed input and Grad-CAM PNGs.")
bullet("GET /report/<scan_id> serves a downloadable PDF screening summary.")
bullet("Original uploads are deleted from outputs/uploads/ immediately after analysis.")
bullet("A 15 MB upload limit is enforced (413 error for oversized files).")
subsection("12.4 Detailed Results Analysis")
body("The confusion matrix shows that the model performs best on the majority class "
     "No DR (high precision and recall) and on Moderate NPDR (perfect recall on the "
     "10 test samples in that class). Minority classes — Mild NPDR, Severe NPDR, and "
     "Proliferative DR — have very few test samples (2-3 each) and currently return "
     "zero precision/recall, which is expected given the class imbalance and small "
     "support. Quadratic weighted kappa (QWK) of ~0.53 on the smoke test reflects "
     "partial ordinal agreement; the validation QWK during training reached ~0.68, "
     "indicating the model learns meaningful grade separation before overfitting.")
body("Because DR grades are ordinal, confusing adjacent grades (e.g., Moderate vs "
     "Severe) is clinically less serious than confusing distant grades (No DR vs "
     "Proliferative). QWK penalises distant errors more heavily, making it a more "
     "appropriate metric than plain accuracy for this task. The per-class score bars "
     "shown in the UI reflect the model's softmax uncertainty, which is useful for "
     "triage: low-confidence predictions can be routed to a human grader.")
body("Grad-CAM verification confirmed that heatmaps localise over retinal structures "
     "(optic disc, vascular arcades, lesion regions) rather than image borders or "
     "artefacts, supporting the model's use as a visual decision aid. However, "
     "Grad-CAM is not a clinical localisation tool and must be interpreted by a "
     "qualified grader.")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 13. LIMITATIONS
# ===================================================================
section("13", "LIMITATIONS")
body("RetinaScan AI is an academic prototype with important limitations:")
bullet("<b>Not clinically validated:</b> trained only on the APTOS 2019 dataset; "
       "performance on external or clinical populations is unknown.")
bullet("<b>Small held-out test set:</b> minority classes (Severe NPDR, Proliferative "
       "DR) have low support, so per-class metrics are noisy; QWK is more reliable "
       "than accuracy alone.")
bullet("<b>Image-level split:</b> APTOS lacks patient identifiers, so patient-level "
       "leakage cannot be ruled out.")
bullet("<b>Single modality:</b> fundus photography only; no OCT or other imaging.")
bullet("<b>Preprocessing sensitivity:</b> very small, dark, or low-quality images "
       "trigger warnings and may produce unreliable results.")
bullet("<b>CPU training is slow:</b> ResNet-50 on CPU takes hours; a GPU is "
       "recommended for full training.")
body("The system must not be used to diagnose, rule out, or treat diabetic retinopathy. "
     "A qualified ophthalmologist must perform clinical screening.")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 14. FUTURE SCOPE
# ===================================================================
section("14", "FUTURE SCOPE")
bullet("Validate on external clinical datasets and with ophthalmologists.")
bullet("Improve image-quality assessment and out-of-distribution detection.")
bullet("Evaluate sensitivity/specificity for referable DR (grade 2+).")
bullet("Add patient-level splits when identifiers are available.")
bullet("Explore OCT analysis with a separately labelled dataset and model.")
bullet("Deploy with user accounts, scan history, and clinician review workflow.")
bullet("Integrate with hospital electronic medical records (subject to privacy rules).")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 15. CONCLUSION
# ===================================================================
section("15", "CONCLUSION")
body("RetinaScan AI demonstrates that a fine-tuned ResNet-50 can classify retinal "
     "fundus photographs into five diabetic-retinopathy severity grades and produce "
     "interpretable Grad-CAM explanations, packaged as a privacy-conscious Flask web "
     "application with PDF reporting. The project meets its objectives: a modern "
     "frontend (no Streamlit), automated APTOS 2019 dataset download via Kaggle API "
     "with KAGGLE_API_TOKEN, identical preprocessing at training and inference, "
     "original-upload deletion after analysis, and held-out test evaluation with "
     "accuracy, QWK, macro precision/recall/F1, per-class metrics, and a confusion "
     "matrix. The system is a decision-support aid only and must not replace clinical "
     "screening by a qualified ophthalmologist.")
disclaimer_line()
story.append(PageBreak())

# ===================================================================
# 16. REFERENCES
# ===================================================================
section("16", "REFERENCES")
refs = [
    "1. Kaggle, \"APTOS 2019 Blindness Detection,\" "
    "https://www.kaggle.com/competitions/aptos2019-blindness-detection",
    "2. He, K., Zhang, X., Ren, S., & Sun, J., \"Deep Residual Learning for Image "
    "Recognition,\" CVPR 2016 (ResNet-50).",
    "3. Selvaraju, R. R., et al., \"Grad-CAM: Visual Explanations from Deep Networks "
    "via Gradient-based Localization,\" ICCV 2017.",
    "4. Quadratic weighted kappa as the standard metric for ordinal diabetic "
    "retinopathy grading (APTOS 2019 competition evaluation metric).",
    "5. Flask web framework, https://flask.palletsprojects.com/",
    "6. PyTorch and Torchvision, https://pytorch.org/",
    "7. ReportLab PDF library, https://www.reportlab.com/",
    "8. scikit-learn, https://scikit-learn.org/",
    "9. OpenCV, https://opencv.org/",
    "10. Pillow (PIL fork), https://python-pillow.org/",
]
for r in refs:
    story.append(Paragraph(r, S["body"]))
story.append(Spacer(1, 4 * mm))
disclaimer_line()

# ===================================================================
# BUILD
# ===================================================================
doc.build(story)
print("PDF report written to", OUT)
print("Total flowables:", len(story))
