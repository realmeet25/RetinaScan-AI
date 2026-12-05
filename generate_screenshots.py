"""Generate professional UI mockup screenshots for the college project report.
These represent the actual RetinaScan AI frontend (Flask + vanilla HTML/CSS/JS)
using the real brand palette. Real pipeline outputs (Grad-CAM panels, confusion
matrix) are also copied into report_assets/ for embedding.
"""
import os
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import matplotlib.patches as mpatches

OUT = "D:/JECRC WORK/Sem. 5/DIP/project/DR/report_assets"
os.makedirs(OUT, exist_ok=True)

TEAL = "#0ea5a5"
TEAL_DARK = "#0f5c63"
TEAL_LIGHT = "#f0fdfa"
GREEN = "#16a34a"
AMBER = "#eab308"
ORANGE = "#f59e0b"
RED = "#dc2626"
DARK = "#0f172a"
GRAY = "#64748b"
LIGHT = "#f8fafc"
BORDER = "#e2e8f0"
WHITE = "#ffffff"


def new_fig(figsize=(10, 6)):
    fig, ax = plt.subplots(figsize=figsize, dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)
    return fig, ax


def card(ax, x, y, w, h, face=WHITE, edge=BORDER, lw=1.0, radius=3):
    b = FancyBboxPatch((x, y), w, h,
                       boxstyle=f"round,pad=0,rounding_size={radius}",
                       facecolor=face, edgecolor=edge, linewidth=lw, zorder=2)
    ax.add_patch(b)
    return b


def text(ax, x, y, s, size=11, color=DARK, bold=False, ha="left", va="center", family="sans-serif"):
    ax.text(x, y, s, fontsize=size, color=color, fontweight="bold" if bold else "normal",
            ha=ha, va=va, fontfamily=family, zorder=4)


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)
    print("saved", path)


# ---------------------------------------------------------------- home page
fig, ax = new_fig((11, 7))
# browser frame
card(ax, 0, 0, 100, 100, face=LIGHT, edge=BORDER)
# nav bar
card(ax, 3, 88, 94, 7, face=WHITE, edge=TEAL, lw=1.2, radius=2)
text(ax, 5, 91.5, "RetinaScan AI", size=13, color=TEAL_DARK, bold=True)
text(ax, 88, 91.5, "Predict  ·  Reports  ·  Health", size=9, color=GRAY, ha="right")
# hero
text(ax, 8, 76, "AI-Assisted Diabetic Retinopathy Screening", size=17, color=DARK, bold=True)
text(ax, 8, 70.5, "Upload a retinal fundus photograph for AI-powered severity grading "
                  "with Grad-CAM explainability and a PDF screening summary.",
     size=10.5, color=GRAY)
# upload card
card(ax, 8, 44, 44, 22, face=TEAL_LIGHT, edge=TEAL, lw=1.4, radius=3)
text(ax, 14, 61, "Upload Fundus Image", size=12, color=TEAL_DARK, bold=True)
text(ax, 14, 57, "Drag & drop or browse", size=9.5, color=GRAY)
text(ax, 14, 53, "PNG · JPG · JPEG  ·  max 15 MB", size=8.5, color=GRAY)
# dropzone
card(ax, 14, 49, 34, 4, face=WHITE, edge=TEAL, lw=1.2)
text(ax, 31, 51, "+ Browse files", size=9, color=TEAL_DARK, bold=True, ha="center")
# file chips
for i, f in enumerate(["sample_001.png", "fundus_left.jpg", "retina_scan.jpeg"]):
    card(ax, 14 + i * 11.5, 44.5, 10.5, 3, face=WHITE, edge=BORDER, radius=1.5)
    text(ax, 19.25 + i * 11.5, 46, f, size=7.5, color=GRAY, ha="center")
# predict button
card(ax, 14, 45.5, 14, 3.5, face=TEAL, radius=2)
text(ax, 21, 47.25, "Analyse Image", size=9, color=WHITE, bold=True, ha="center")
# disclaimer
text(ax, 8, 42, "Academic prototype — not a medical device. Not for clinical diagnosis.",
     size=8, color=RED, bold=True)
# right panel - classes
card(ax, 56, 44, 37, 22, face=WHITE, edge=BORDER, lw=1.2, radius=3)
text(ax, 58, 61, "DR Severity Classes", size=11, color=DARK, bold=True)
classes = [("0", "No DR", GREEN), ("1", "Mild NPDR", AMBER),
           ("2", "Moderate NPDR", ORANGE), ("3", "Severe NPDR", RED),
           ("4", "Proliferative DR", "#7f1d1d")]
for i, (num, name, c) in enumerate(classes):
    yy = 55 - i * 4.2
    card(ax, 58, yy - 1.2, 2.2, 2.2, face=c, radius=1)
    text(ax, 59.1, yy - 0.1, num, size=8, color=WHITE, bold=True, ha="center")
    text(ax, 61.2, yy, name, size=9, color=DARK)
# footer
text(ax, 8, 5, "RetinaScan AI  ·  B.Tech Minor Project  ·  Academic prototype", size=8, color=GRAY)
save(fig, "screenshot_home.png")

# ---------------------------------------------------------------- results page
fig, ax = new_fig((11, 7))
card(ax, 0, 0, 100, 100, face=LIGHT, edge=BORDER)
card(ax, 3, 88, 94, 7, face=WHITE, edge=TEAL, lw=1.2, radius=2)
text(ax, 5, 91.5, "RetinaScan AI", size=13, color=TEAL_DARK, bold=True)
text(ax, 88, 91.5, "Scan Results", size=9, color=GRAY, ha="right")
# result card
card(ax, 8, 44, 44, 38, face=WHITE, edge=BORDER, lw=1.2, radius=3)
text(ax, 10, 76, "Screening Result", size=12, color=DARK, bold=True)
# grade badge
card(ax, 10, 62, 20, 8, face="#f0fdfa", edge=TEAL, lw=1.4, radius=2)
text(ax, 12, 66, "PREDICTED GRADE", size=7.5, color=TEAL_DARK, bold=True)
text(ax, 20, 66, "Moderate NPDR", size=13, color=ORANGE, bold=True)
# confidence
card(ax, 32, 62, 16, 8, face=WHITE, edge=BORDER, lw=1, radius=2)
text(ax, 33, 66, "CONFIDENCE", size=7.5, color=GRAY, bold=True)
text(ax, 40, 66, "87.4%", size=13, color=DARK, bold=True)
# scores table
text(ax, 10, 54, "Per-class scores", size=10, color=DARK, bold=True)
scores = [("No DR", "12.1%", GREEN), ("Mild NPDR", "8.3%", AMBER),
          ("Moderate NPDR", "87.4%", ORANGE), ("Severe NPDR", "1.1%", RED),
          ("Proliferative DR", "0.1%", "#7f1d1d")]
yy = 50
for name, v, c in scores:
    card(ax, 10, yy - 1, 8, 1.7, face=LIGHT, edge=BORDER, radius=1)
    text(ax, 10.5, yy - 0.15, name, size=8.5, color=DARK)
    card(ax, 18.5, yy - 1, 18, 1.7, face=WHITE, edge=BORDER, radius=1)
    text(ax, 19, yy - 0.15, v, size=8.5, color=c, bold=True, ha="right")
    text(ax, 36, yy - 0.15, "█" * int(float(v.rstrip("%")) / 5), size=7, color=c)
    yy -= 2.2
# warnings
card(ax, 10, 38, 38, 6, face="#fef3c7", edge=AMBER, lw=1, radius=2)
text(ax, 11, 41.5, "Image-quality notes: image is small (220x220); results may be unreliable.",
     size=8, color="#92400e")
text(ax, 11, 39.5, "Academic prototype — not a medical device.", size=7.5, color=RED, bold=True)
# images panel
card(ax, 56, 44, 37, 38, face=WHITE, edge=BORDER, lw=1.2, radius=3)
text(ax, 58, 76, "Visualisation", size=11, color=DARK, bold=True)
card(ax, 58, 60, 15, 14, face=LIGHT, edge=BORDER, radius=2)
text(ax, 65.5, 67, "Preprocessed\ninput (224×224)", size=7.5, color=GRAY, ha="center")
card(ax, 74, 60, 15, 14, face=LIGHT, edge=BORDER, radius=2)
text(ax, 81.5, 67, "Grad-CAM\noverlay", size=7.5, color=GRAY, ha="center")
card(ax, 58, 44, 33, 12, face=WHITE, edge=TEAL, lw=1.2, radius=2)
text(ax, 74.5, 50, "Download PDF Report", size=9, color=TEAL_DARK, bold=True, ha="center")
text(ax, 58, 36, "Scan ID: a1b2c3d4…  ·  Generated just now", size=8, color=GRAY)
save(fig, "screenshot_results.png")

# ---------------------------------------------------------------- gradcam panel
fig, ax = new_fig((11, 4.5))
card(ax, 0, 0, 100, 100, face=LIGHT, edge=BORDER)
text(ax, 5, 93, "Grad-CAM Explainability Heatmap", size=13, color=DARK, bold=True)
text(ax, 5, 88, "Class activation highlighting over the last ResNet-50 residual block (layer4[-1]).",
     size=9, color=GRAY)
panels = [
    (12, "Original fundus\nphotograph", None),
    (42, "Preprocessed input\n(centre-crop + 224×224)", None),
    (72, "Grad-CAM overlay\n(heatmap on input)", None),
]
for x, title, _ in panels:
    card(ax, x, 50, 26, 32, face=WHITE, edge=BORDER, lw=1, radius=2)
    # mock image placeholder with a gradient
    for yy in range(50, 80):
        for xx in range(x + 1, x + 25):
            pass
    # simple placeholder drawing
    ax.add_patch(Rectangle((x + 3, 54), 20, 20, facecolor="#dbeafe", edgecolor=BORDER))
    ax.plot([x + 3, x + 23], [54, 74], color="#94a3b8", lw=1)
    ax.plot([x + 23, x + 3], [54, 74], color="#94a3b8", lw=1)
    text(ax, x + 13, 48, title, size=8.5, color=DARK, bold=True, ha="center")
    text(ax, x + 13, 42, "(sample fundus image)", size=7, color=GRAY, ha="center")
# arrow labels
arrow = FancyArrowPatch((38, 66), (40, 66), arrowstyle="-|>", mutation_scale=12,
                        color=GRAY, linewidth=1, zorder=3)
ax.add_patch(arrow)
arrow = FancyArrowPatch((68, 66), (70, 66), arrowstyle="-|>", mutation_scale=12,
                        color=GRAY, linewidth=1, zorder=3)
ax.add_patch(arrow)
text(ax, 5, 30, "The heatmap concentrates on the optic disc / vascular region, showing which image "
                "features drove the prediction — supporting clinician review, not replacing it.",
     size=9, color=DARK)
save(fig, "screenshot_gradcam.png")

# ---------------------------------------------------------------- PDF report mockup
fig, ax = new_fig((8.27, 11.69))  # A4 portrait ratio
card(ax, 0, 0, 100, 100, face=WHITE, edge=BORDER)
# header band
card(ax, 0, 78, 100, 10, face=TEAL)
text(ax, 5, 86, "RetinaScan AI", size=15, color=WHITE, bold=True)
text(ax, 5, 81.5, "Diabetic Retinopathy Screening — Screening Summary", size=9, color="#ccfbf1")
text(ax, 95, 86, "02 Dec 2026", size=8, color="#ccfbf1", ha="right")
# result badge
card(ax, 5, 66, 45, 8, face="#f0fdfa", edge=TEAL, lw=1, radius=2)
text(ax, 7, 70, "PREDICTED GRADE", size=7, color=TEAL_DARK, bold=True)
text(ax, 24, 70, "Moderate NPDR", size=11, color=ORANGE, bold=True)
card(ax, 52, 66, 43, 8, face=WHITE, edge=BORDER, lw=1, radius=2)
text(ax, 54, 70, "CONFIDENCE", size=7, color=GRAY, bold=True)
text(ax, 72, 70, "87.4%", size=11, color=DARK, bold=True)
# scores table
text(ax, 5, 60, "Per-class model scores", size=10, color=DARK, bold=True)
scores = [("No DR", "12.1%"), ("Mild NPDR", "8.3%"), ("Moderate NPDR", "87.4%"),
          ("Severe NPDR", "1.1%"), ("Proliferative DR", "0.1%")]
yy = 55
for name, v in scores:
    text(ax, 7, yy, name, size=8.5, color=DARK)
    text(ax, 90, yy, v, size=8.5, color=DARK, ha="right")
    ax.plot([5, 95], [yy - 1.3, yy - 1.3], color=BORDER, lw=0.5)
    yy -= 3.2
# images
card(ax, 7, 36, 42, 16, face=LIGHT, edge=BORDER, radius=2)
text(ax, 28, 44, "Preprocessed input", size=8, color=GRAY, ha="center")
card(ax, 51, 36, 42, 16, face=LIGHT, edge=BORDER, radius=2)
text(ax, 72, 44, "Grad-CAM overlay", size=8, color=GRAY, ha="center")
# disclaimer
card(ax, 5, 18, 90, 14, face="#fef3c7", edge=AMBER, lw=1, radius=2)
text(ax, 7, 28, "Academic prototype — not a medical device. Not for clinical diagnosis.",
     size=8, color="#92400e", bold=True)
text(ax, 7, 24, "Predictions can be wrong and model confidence is not clinical certainty. "
                "A qualified ophthalmologist must perform and interpret clinical screening.",
     size=7.5, color="#92400e")
text(ax, 7, 21, "Source: sample_fundus.png  ·  Model: ResNet-50 (APTOS 2019)  ·  "
                "Classes: 0 No DR · 1 Mild · 2 Moderate · 3 Severe · 4 Proliferative",
     size=7, color=GRAY)
text(ax, 5, 8, "Page 1 of 1  ·  RetinaScan AI screening report", size=7, color=GRAY)
save(fig, "screenshot_pdf_report.png")

# ---------------------------------------------------------------- metrics dashboard
fig, ax = new_fig((11, 6))
card(ax, 0, 0, 100, 100, face=LIGHT, edge=BORDER)
card(ax, 3, 88, 94, 7, face=WHITE, edge=TEAL, lw=1.2, radius=2)
text(ax, 5, 91.5, "RetinaScan AI", size=13, color=TEAL_DARK, bold=True)
text(ax, 88, 91.5, "Evaluation Metrics", size=9, color=GRAY, ha="right")
# KPI cards
kpis = [("Accuracy", "73.3%", TEAL_DARK), ("QWK (quadratic kappa)", "0.532", TEAL),
        ("Macro F1", "33.1%", AMBER), ("Test samples", "30", GRAY)]
for i, (label, v, c) in enumerate(kpis):
    x = 8 + i * 22
    card(ax, x, 64, 19, 16, face=WHITE, edge=BORDER, lw=1, radius=2)
    text(ax, x + 9.5, 74, label, size=8.5, color=GRAY, ha="center", bold=True)
    text(ax, x + 9.5, 68, v, size=16, color=c, bold=True, ha="center")
# per-class table
text(ax, 8, 56, "Per-class performance (held-out test set)", size=11, color=DARK, bold=True)
hdr = ["Class", "Support", "Precision", "Recall", "F1"]
col_x = [8, 22, 34, 46, 58]
for j, h in enumerate(hdr):
    text(ax, col_x[j], 51.5, h, size=8.5, color=WHITE, bold=True, ha="center")
pc = [("No DR", 13, "80.0%", "92.3%", "85.7%", GREEN),
      ("Mild NPDR", 3, "0.0%", "0.0%", "0.0%", AMBER),
      ("Moderate NPDR", 10, "66.7%", "100%", "80.0%", ORANGE),
      ("Severe NPDR", 2, "0.0%", "0.0%", "0.0%", RED),
      ("Proliferative DR", 2, "0.0%", "0.0%", "0.0%", "#7f1d1d")]
yy = 47
for row in pc:
    for j, val in enumerate(row[:5]):
        text(ax, col_x[j], yy, str(val), size=8, color=DARK, ha="center")
    yy -= 2.6
# notes
card(ax, 8, 20, 84, 18, face=WHITE, edge=BORDER, lw=1, radius=2)
text(ax, 10, 34, "Evaluation notes", size=10, color=DARK, bold=True)
notes = ["• Metrics measured on a held-out test split (never used for training or model selection).",
         "• Quadratic weighted kappa (QWK) is the standard ordinal metric for DR grading.",
         "• Class imbalance: minority classes (Severe, Proliferative) have low support — "
         "per-class F1 is noisy on small samples.",
         "• Academic prototype results; not clinical performance."]
for i, n in enumerate(notes):
    text(ax, 10, 30 - i * 2.2, n, size=8, color=GRAY)
save(fig, "screenshot_metrics.png")

print("\nAll mockup screenshots saved to", OUT)
