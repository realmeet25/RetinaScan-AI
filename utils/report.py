"""Professional PDF screening report generation with ReportLab.

Produces a multi-section, clinician-friendly screening summary that:
* States the AI-predicted DR grade, confidence and all five class probabilities
* Shows the original, preprocessed and Grad-CAM images with explanation
* Explains what the prediction means (and does not mean)
* Lists model and scan metadata
* Includes interpretation, limitations, conclusion and next steps
* Clearly separates AI predictions from verified medical findings
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image as RLImage,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
    HRFlowable,
    SimpleDocTemplate,
)

import config


# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
BRAND = colors.HexColor("#0ea5a5")
BRAND_DARK = colors.HexColor("#0f7b8f")
INK = colors.HexColor("#0f172a")
MUTED = colors.HexColor("#64748b")
BORDER = colors.HexColor("#e2e8f0")
LIGHT = colors.HexColor("#f8fafc")
GRADE_COLORS = {
    "No DR": colors.HexColor("#16a34a"),
    "Mild NPDR": colors.HexColor("#eab308"),
    "Moderate NPDR": colors.HexColor("#f59e0b"),
    "Severe NPDR": colors.HexColor("#dc2626"),
    "Proliferative DR": colors.HexColor("#7f1d1d"),
}

RISK_LABELS = {
    "No DR": "Lower concern",
    "Mild NPDR": "Moderate concern",
    "Moderate NPDR": "Moderate concern",
    "Severe NPDR": "High concern",
    "Proliferative DR": "High concern",
}

RISK_COLORS = {
    "No DR": colors.HexColor("#16a34a"),
    "Mild NPDR": colors.HexColor("#2563eb"),
    "Moderate NPDR": colors.HexColor("#2563eb"),
    "Severe NPDR": colors.HexColor("#dc2626"),
    "Proliferative DR": colors.HexColor("#7f1d1d"),
}


# ---------------------------------------------------------------------------
# Page furniture
# ---------------------------------------------------------------------------
def _header_footer(canvas, doc):
    canvas.saveState()
    # Header band
    canvas.setFillColor(BRAND)
    canvas.rect(0, A4[1] - 20 * mm, A4[0], 20 * mm, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 13)
    canvas.drawString(18 * mm, A4[1] - 12.5 * mm, "RetinaScan AI")
    canvas.setFont("Helvetica", 8.5)
    canvas.drawString(
        18 * mm,
        A4[1] - 18.5 * mm,
        "AI-Assisted Diabetic Retinopathy Screening — Screening Summary",
    )
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(
        A4[0] - 18 * mm, A4[1] - 12.5 * mm, datetime.now().strftime("%d %b %Y, %H:%M")
    )
    # Footer
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(
        18 * mm, 14 * mm,
        "Academic prototype — not a medical device. Not for clinical diagnosis.",
    )
    canvas.drawRightString(A4[0] - 18 * mm, 14 * mm, f"Page {doc.page}")
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, 20 * mm, A4[0] - 18 * mm, 20 * mm)
    canvas.restoreState()


# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
def _styles():
    s = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title", parent=s["Heading1"], fontName="Helvetica-Bold", fontSize=21,
            textColor=INK, spaceAfter=2, leading=25,
        ),
        "subtitle": ParagraphStyle(
            "subtitle", parent=s["Normal"], fontName="Helvetica", fontSize=10.5,
            textColor=MUTED, spaceAfter=0, leading=14,
        ),
        "section": ParagraphStyle(
            "section", parent=s["Heading2"], fontName="Helvetica-Bold", fontSize=12,
            textColor=BRAND_DARK, spaceBefore=14, spaceAfter=5, leading=15,
        ),
        "section2": ParagraphStyle(
            "section2", parent=s["Heading3"], fontName="Helvetica-Bold", fontSize=10.5,
            textColor=INK, spaceBefore=8, spaceAfter=3, leading=13,
        ),
        "body": ParagraphStyle(
            "body", parent=s["Normal"], fontName="Helvetica", fontSize=9.3,
            leading=13.5, textColor=INK, spaceAfter=4,
        ),
        "small": ParagraphStyle(
            "small", parent=s["Normal"], fontName="Helvetica", fontSize=8,
            leading=11, textColor=MUTED, spaceAfter=3,
        ),
        "label": ParagraphStyle(
            "label", parent=s["Normal"], fontName="Helvetica-Bold", fontSize=8.5,
            textColor=MUTED, spaceAfter=1,
        ),
        "badge": ParagraphStyle(
            "badge", parent=s["Normal"], fontName="Helvetica-Bold", fontSize=15,
            leading=18, alignment=1,  # center
        ),
        "note": ParagraphStyle(
            "note", parent=s["Normal"], fontName="Helvetica-Oblique", fontSize=8.3,
            leading=11.5, textColor=MUTED, spaceAfter=2,
        ),
    }


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _grade_badge_table(styles, class_name: str, confidence: float):
    color = GRADE_COLORS.get(class_name, colors.HexColor("#64748b"))
    risk = RISK_LABELS.get(class_name, "")
    risk_color = RISK_COLORS.get(class_name, colors.HexColor("#64748b"))
    badge = Table(
        [
            [
                Paragraph("PREDICTED DR GRADE", styles["label"]),
                Paragraph("MODEL CONFIDENCE", styles["label"]),
                Paragraph("CONCERN LEVEL", styles["label"]),
            ],
            [
                Paragraph(
                    f'<font color="{color.hexval() if hasattr(color, "hexval") else "#0ea5a5"}">'
                    f"<b>{class_name}</b></font>",
                    styles["badge"],
                ),
                Paragraph(f"{confidence:.1%}", styles["badge"]),
                Paragraph(
                    f'<font color="{risk_color.hexval() if hasattr(risk_color, "hexval") else "#64748b"}">'
                    f"<b>{risk}</b></font>",
                    styles["badge"],
                ),
            ],
        ],
        colWidths=[56 * mm, 52 * mm, 52 * mm],
    )
    badge.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f0fdfa")),
                ("BOX", (0, 0), (-1, -1), 0.8, BRAND),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccfbf1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return badge


def _scores_table(styles, probabilities: dict, class_name: str):
    rows = [
        [Paragraph("DR grade", styles["section2"]), Paragraph("Softmax probability", styles["section2"])]
    ]
    for name, score in sorted(probabilities.items(), key=lambda kv: -kv[1]):
        is_top = name == class_name
        name_style = styles["body"]
        score_style = styles["body"]
        if is_top:
            name_style = ParagraphStyle(
                "top", parent=styles["body"], textColor=GRADE_COLORS.get(name, INK),
                fontName="Helvetica-Bold",
            )
            score_style = ParagraphStyle(
                "topv", parent=styles["body"], textColor=GRADE_COLORS.get(name, INK),
                fontName="Helvetica-Bold",
            )
        rows.append(
            [
                Paragraph(name, name_style),
                Paragraph(f"{score:.2%}", score_style),
            ]
        )
    tbl = Table(rows, colWidths=[78 * mm, 82 * mm])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), BRAND),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return tbl


def _images_table(styles, original_png: Path, input_png: Path, overlay_png: Path):
    img_w = 42 * mm
    original_img = RLImage(str(original_png), width=img_w, height=img_w) if original_png and original_png.exists() else None
    input_img = RLImage(str(input_png), width=img_w, height=img_w)
    overlay_img = RLImage(str(overlay_png), width=img_w, height=img_w)

    headers = [Paragraph("Original upload", styles["label"]), Paragraph("Preprocessed input", styles["label"]), Paragraph("Grad-CAM overlay", styles["label"])]
    row_images = [original_img if original_img else Paragraph("Original not retained", styles["small"]), input_img, overlay_img]

    tbl = Table([headers, row_images], colWidths=[46 * mm, 46 * mm, 46 * mm])
    tbl.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, 0), 3),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 3),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return tbl


def _kv_table(styles, rows):
    data = [[Paragraph(k, styles["label"]), Paragraph(v, styles["body"])] for k, v in rows]
    tbl = Table(data, colWidths=[42 * mm, 118 * mm])
    tbl.setStyle(
        TableStyle(
            [
                ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, LIGHT]),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return tbl


# ---------------------------------------------------------------------------
# Main builder
# ---------------------------------------------------------------------------
def build_report(
    output_path: Path, result, input_png: Path, overlay_png: Path, original_png: Path,
    filename: str, warnings: list,
) -> None:
    """Build a professional multi-section PDF screening summary."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    styles = _styles()

    grade_color = GRADE_COLORS.get(result.class_name, colors.HexColor("#64748b"))
    grade_hex = getattr(grade_color, "hexval", lambda: "#0ea5a5")()

    # ---- Classification explanation text -----------------------------------
    explanations = {
        "No DR": (
            "No signs of diabetic retinopathy were detected by the model in this image. "
            "The retinal appearance is consistent with the absence of DR lesions."
        ),
        "Mild NPDR": (
            "Mild non-proliferative diabetic retinopathy was detected. This typically "
            "refers to the presence of microaneurysms, which are small bulges in retinal "
            "blood vessels."
        ),
        "Moderate NPDR": (
            "Moderate non-proliferative diabetic retinopathy was detected. This stage "
            "typically includes more widespread microaneurysms, retinal hemorrhages, or "
            "soft exudates (cotton-wool spots)."
        ),
        "Severe NPDR": (
            "Severe non-proliferative diabetic retinopathy was detected. This stage "
            "involves extensive hemorrhages, venous beading, or intraretinal "
            "microvascular abnormalities across multiple retinal quadrants."
        ),
        "Proliferative DR": (
            "Proliferative diabetic retinopathy was detected. This is the most advanced "
            "stage, characterized by the growth of new, fragile blood vessels "
            "(neovascularization) on the retina or optic disc, which can bleed and cause "
            "vision loss."
        ),
    }
    explanation = explanations.get(
        result.class_name,
        "The model classified this image into the indicated DR severity grade.",
    )

    # ---- Risk-based recommendation -----------------------------------------
    if result.class_name in ("Severe NPDR", "Proliferative DR"):
        recommendation = (
            "<strong>Prompt ophthalmologist evaluation is recommended.</strong> "
            "This grade warrants timely review by an eye care specialist."
        )
    elif result.class_name in ("Mild NPDR", "Moderate NPDR"):
        recommendation = (
            "<strong>Professional eye examination and follow-up are advised.</strong> "
            "Please discuss this result with your eye care provider."
        )
    else:
        recommendation = (
            "Continue routine eye care as advised by your clinician. "
            "This AI result does not replace a clinical examination."
        )

    # ---- Build story --------------------------------------------------------
    story = []

    # Title block
    story.append(Paragraph("RetinaScan AI", styles["title"]))
    story.append(Paragraph("Diabetic Retinopathy Screening Report", styles["subtitle"]))
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1, color=BRAND, spaceAfter=8))

    # Result badge
    story.append(_grade_badge_table(styles, result.class_name, result.confidence))
    story.append(Spacer(1, 10))

    # Screening summary section
    story.append(Paragraph("1. Screening summary", styles["section"]))
    story.append(Paragraph(
        f"<b>Predicted grade:</b> "
        f'<font color="{grade_hex}"><b>{result.class_name}</b></font> '
        f"(concern level: <b>{RISK_LABELS.get(result.class_name, '')}</b>)<br/>"
        f"<b>Model confidence:</b> {result.confidence:.1%}<br/>"
        f"<b>Interpretation:</b> {explanation}<br/>"
        f"<b>Recommendation:</b> {recommendation}",
        styles["body"],
    ))
    story.append(Spacer(1, 6))

    # Per-class scores
    story.append(Paragraph("2. Class-wise model probabilities", styles["section"]))
    story.append(Paragraph(
        "The table below shows the model's softmax probability for each of the five "
        "diabetic retinopathy severity grades. The highest probability determines the "
        "predicted grade shown above. These are raw model outputs, not clinical "
        "diagnoses.",
        styles["body"],
    ))
    story.append(_scores_table(styles, result.probabilities, result.class_name))
    story.append(Spacer(1, 8))

    # Images
    story.append(Paragraph("3. Retinal image review", styles["section"]))
    story.append(Paragraph(
        "The original fundus photograph, the preprocessed image as seen by the model, "
        "and the Grad-CAM explainability heatmap are shown side by side. Grad-CAM "
        "highlights the retinal regions that most influenced the model's prediction; "
        "warmer colours indicate greater influence. This is an explanation aid, not a "
        "diagnostic overlay.",
        styles["body"],
    ))
    story.append(_images_table(styles, original_png, input_png, overlay_png))
    story.append(Spacer(1, 8))

    # Model & scan details
    story.append(Paragraph("4. Model and scan details", styles["section"]))
    story.append(
        _kv_table(
            styles,
            [
                ("Source image", filename),
                ("Model", "ResNet-50 (fine-tuned on APTOS 2019)"),
                (
                    "Classes",
                    "0: No DR · 1: Mild NPDR · 2: Moderate NPDR · 3: Severe NPDR · "
                    "4: Proliferative DR",
                ),
                ("Preprocessing", "Centre-crop, resize to 224×224, ImageNet normalisation"),
                ("Explainability", "Grad-CAM heatmap (layer4[-1])"),
                ("Generated", datetime.now().strftime("%d %b %Y, %H:%M")),
                ("Privacy", "Original upload deleted after analysis"),
            ],
        )
    )
    story.append(Spacer(1, 8))

    # Interpretation & limitations
    story.append(Paragraph("5. Interpretation and limitations", styles["section"]))
    story.append(Paragraph(
        "<b>What this report shows:</b> This is an AI-assisted screening output from a "
        "convolutional neural network trained on the APTOS 2019 dataset. The grade and "
        "probabilities reflect the model's assessment of the uploaded fundus photograph "
        "only, at the time of scanning.",
        styles["body"],
    ))
    story.append(Paragraph(
        "<b>What this report does not show:</b> This report does not constitute a "
        "clinical diagnosis, does not assess disease progression, and does not replace "
        "a dilated fundus examination by a qualified ophthalmologist. No clinical "
        "findings, visual acuity measurements, or other medical test results are "
        "included or inferred here.",
        styles["body"],
    ))
    story.append(Paragraph(
        "<b>Limitations:</b> Model performance depends on image quality, camera type, "
        "and disease prevalence in the population. Errors are possible, including both "
        "false-negative and false-positive results. Probabilities should be interpreted "
        "as relative model confidence, not as clinical certainty.",
        styles["body"],
    ))
    story.append(Spacer(1, 8))

    # Conclusion & next steps
    story.append(Paragraph("6. Conclusion and suggested next steps", styles["section"]))
    story.append(Paragraph(
        f"The model classified this fundus photograph as <b>{result.class_name}</b> "
        f"(confidence {result.confidence:.1%}). {recommendation} Regular diabetic "
        "retinopathy screening is an important part of diabetes care; please follow the "
        "screening interval advised by your diabetes care team or ophthalmologist.",
        styles["body"],
    ))

    # Warnings / disclaimer block
    warn_bits = []
    if warnings:
        warn_bits.append("<b>Image-quality notes:</b> " + "; ".join(warnings))
    warn_bits.append(
        "This academic prototype is not a medical device and must not be used to "
        "diagnose, rule out, or treat diabetic retinopathy. Predictions can be wrong "
        "and model confidence is not clinical certainty. A qualified ophthalmologist "
        "must perform and interpret clinical screening."
    )
    warning_block = Table(
        [[Paragraph("<br/>".join(warn_bits), styles["note"])]],
        colWidths=[160 * mm],
    )
    warning_block.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fef3c7")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#d97706")),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )
    story.append(Spacer(1, 10))
    story.append(warning_block)

    doc = SimpleDocTemplate(
        str(output_path), pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=30 * mm, bottomMargin=22 * mm,
        title="RetinaScan AI - Screening Report",
        author="RetinaScan AI (academic prototype)",
    )
    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
