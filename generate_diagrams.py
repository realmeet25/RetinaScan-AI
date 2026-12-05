"""Generate UML and architecture diagrams for the college project report.
Outputs go to DR/report_assets/ as PNG files.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Ellipse
import matplotlib.patches as mpatches

OUT = "D:/JECRC WORK/Sem. 5/DIP/project/DR/report_assets"
os.makedirs(OUT, exist_ok=True)

BRAND = "#0ea5a5"
BRAND_DARK = "#0f5c63"
ACCENT = "#f59e0b"
TEXT = "#0f172a"
MUTED = "#64748b"
LIGHT = "#f0fdfa"


def new_fig(figsize=(10, 7)):
    fig, ax = plt.subplots(figsize=figsize, dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, face="white", edge=BRAND, fs=10, tc=TEXT, bold=True, radius=2.0):
    b = FancyBboxPatch((x, y), w, h,
                       boxstyle=f"round,pad=0.6,rounding_size={radius}",
                       facecolor=face, edgecolor=edge, linewidth=1.4, zorder=2)
    ax.add_patch(b)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=tc, fontweight="bold" if bold else "normal",
            zorder=3, wrap=True)
    return b


def arrow(ax, x1, y1, x2, y2, label=None, color=BRAND_DARK, lw=1.6, ls="-",
          fs=8.5, label_pos=None):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14,
                        color=color, linewidth=lw, linestyle=ls, zorder=1,
                        shrinkA=4, shrinkB=4)
    ax.add_patch(a)
    if label:
        lx = label_pos if label_pos else ((x1 + x2) / 2, (y1 + y2) / 2 + 2)
        ax.text(lx[0], lx[1], label, ha="center", va="center", fontsize=fs,
                color=color, fontweight="bold", zorder=3,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=color, lw=0.6))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", path)


# ---------------------------------------------------------------------------
# 1. System Architecture
# ---------------------------------------------------------------------------
fig, ax = new_fig((11, 7.5))
box(ax, 5, 78, 24, 14, "User\n(Browser)", face=LIGHT)
box(ax, 36, 78, 28, 14, "Flask Web App\n(app.py)", face=LIGHT)
box(ax, 70, 78, 25, 14, "ResNet-50 Model\n(model/)", face=LIGHT)

box(ax, 36, 52, 28, 14, "Image Validation &\nPreprocessing", face=LIGHT)
box(ax, 36, 26, 28, 14, "Grad-CAM\nExplainability", face=LIGHT)
box(ax, 70, 52, 25, 14, "PDF Report\n(ReportLab)", face=LIGHT)
box(ax, 70, 26, 25, 14, "Kaggle API\nDataset Download", face=LIGHT)

arrow(ax, 29, 85, 35, 85, "upload image")
arrow(ax, 64, 85, 69, 85, "predict")
arrow(ax, 50, 72, 50, 66, "validate +\npreprocess")
arrow(ax, 50, 60, 50, 40, "inference +\nGrad-CAM")
arrow(ax, 69, 72, 80, 72, "scores +\noverlay")
arrow(ax, 50, 32, 80, 32, "report data")
arrow(ax, 80, 62, 80, 38, "download\nif missing", color=ACCENT)
ax.text(50, 94, "System Architecture — RetinaScan AI", ha="center", fontsize=13, fontweight="bold", color=TEXT)
save(fig, "01_system_architecture.png")

# ---------------------------------------------------------------------------
# 2. Use Case Diagram
# ---------------------------------------------------------------------------
fig, ax = new_fig((10, 6.5))
# actor
ell = Ellipse((15, 50), 8, 5, facecolor="white", edgecolor=TEXT, lw=1.4)
ax.add_patch(ell)
ax.text(15, 50, "User", ha="center", va="center", fontsize=10, fontweight="bold")
# system boundary
rect = Rectangle((28, 8), 56, 82, linewidth=1.4, edgecolor=BRAND_DARK, facecolor="none", linestyle="--")
ax.add_patch(rect)
ax.text(56, 88, "RetinaScan AI System", fontsize=11, fontweight="bold", color=BRAND_DARK, ha="center")

# use cases
uc = [
    (44, 72, "Upload fundus\nphotograph"),
    (44, 50, "Run AI prediction\n(ResNet-50)"),
    (44, 28, "View Grad-CAM\n& scores"),
    (68, 50, "Download PDF\nscreening report"),
    (20, 50, "Check system\nhealth / metrics"),
]
for x, y, t in uc:
    ell = Ellipse((x, y), 17, 9, facecolor="white", edgecolor=BRAND, lw=1.4)
    ax.add_patch(ell)
    ax.text(x, y, t, ha="center", va="center", fontsize=8.5, color=TEXT)

arrow(ax, 19, 50, 27, 72, "", color=TEXT)
arrow(ax, 19, 50, 27, 50, "", color=TEXT)
arrow(ax, 19, 50, 27, 28, "", color=TEXT)
arrow(ax, 19, 50, 27, 50, "", color=TEXT)
arrow(ax, 53, 72, 61, 50, "", color=TEXT)
arrow(ax, 53, 28, 61, 50, "", color=TEXT)
save(fig, "02_use_case.png")

# ---------------------------------------------------------------------------
# 3. Class Diagram
# ---------------------------------------------------------------------------
fig, ax = new_fig((11, 7))
classes = [
    ("Predictor", ["- model: ResNet-50", "- device: torch.device", "- class_names: list",
                   "+ __init__()", "+ analyse(image): PredictionResult", "+ _predict(tensor)"]),
    ("Preprocessing", ["+ IMG_SIZE: int", "+ load_and_validate(path): LoadedImage",
                       "+ prepare_image(img): Image", "+ image_to_tensor(img): Tensor"]),
    ("Modeling", ["+ build_model(num_classes, pretrained): nn.Module",
                  "+ load_model(path, device, num_classes): nn.Module",
                  "+ load_class_names(path): list"]),
    ("Report", ["+ build_report(path, result, input_png, overlay_png,\n               filename, warnings): None"]),
    ("FlaskApp (app.py)", ["+ app: Flask", "+ predictor: Predictor",
                           "+ / GET index", "+ /predict POST", "+ /report/<id> GET"]),
    ("Config", ["+ KAGGLE_API_TOKEN: str", "+ MODEL_PATH: Path",
                "+ DEFAULT_CLASS_NAMES: list", "+ DISCLAIMER: str"]),
]
positions = [(12, 62), (12, 32), (12, 4), (52, 62), (52, 32), (80, 32)]
for (name, members), (x, y) in zip(classes, positions):
    w, h = 26, 22
    box(ax, x, y, w, h, name, face=LIGHT, fs=10)
    # members
    for i, m in enumerate(members):
        ax.text(x + 2, y + h - 4 - i * 3.4, m, fontsize=6.8, color=TEXT,
                fontfamily="monospace", va="top", zorder=3)

# relationships
arrow(ax, 38, 73, 48, 73, "uses", color=MUTED, lw=1.2)
arrow(ax, 38, 57, 48, 57, "uses", color=MUTED, lw=1.2)
arrow(ax, 38, 15, 48, 15, "uses", color=MUTED, lw=1.2)
arrow(ax, 64, 62, 74, 44, "loads", color=MUTED, lw=1.2)
arrow(ax, 78, 40, 86, 40, "reads", color=MUTED, lw=1.2)
ax.text(50, 92, "Class Diagram — Core Components", ha="center", fontsize=13, fontweight="bold", color=TEXT)
save(fig, "03_class_diagram.png")

# ---------------------------------------------------------------------------
# 4. Sequence Diagram (Prediction Flow)
# ---------------------------------------------------------------------------
fig, ax = new_fig((11, 7.5))
actors = ["User", "Flask App", "Preprocessing", "Predictor\n(ResNet-50)", "Report\nGenerator"]
xs = [12, 30, 48, 66, 88]
for name, x in zip(actors, xs):
    ax.text(x, 92, name, ha="center", fontsize=9, fontweight="bold", color=TEXT)
    ax.plot([x, x], [88, 12], color="#cbd5e1", lw=1, zorder=1)

steps = [
    (0, 1, 82, "select image + upload"),
    (1, 2, 72, "validate + preprocess\n(224x224)"),
    (2, 3, 62, "tensor + inference"),
    (3, 3, 52, "Grad-CAM heatmap\n(self-loop)"),
    (3, 1, 42, "return class,\nscores, overlay"),
    (1, 4, 32, "build PDF report"),
    (4, 1, 22, "return PDF path"),
    (1, 0, 12, "display result +\nPDF download"),
]
for i, (a, b, y, label) in enumerate(steps):
    x1, x2 = xs[a], xs[b]
    arrow(ax, x1, y, x2, y, label, color=BRAND_DARK if a != b else ACCENT,
          ls="-" if a != b else "--", fs=7.5)
    # activation bar on receiver
    if a != b:
        ax.plot([x2 - 2, x2 + 2], [y + 4, y - 8], color=BRAND, lw=3, zorder=2, alpha=0.6)
ax.text(50, 95, "Sequence Diagram — Image Prediction Flow", ha="center", fontsize=13, fontweight="bold", color=TEXT)
save(fig, "04_sequence_diagram.png")

# ---------------------------------------------------------------------------
# 5. Activity Diagram (Workflow)
# ---------------------------------------------------------------------------
fig, ax = new_fig((10, 7.5))
# start
ax.add_patch(Ellipse((50, 92), 6, 6, facecolor=TEXT, edgecolor=TEXT))
box(ax, 40, 78, 20, 8, "Start", face=TEXT, fs=9, tc="white")
box(ax, 35, 64, 30, 9, "User uploads fundus\nphotograph (PNG/JPG)", face=LIGHT)
box(ax, 35, 50, 30, 9, "Validate image\n(size, brightness, clarity)", face=LIGHT)
box(ax, 20, 36, 30, 9, "Valid?", face="#fef3c7", fs=10)
box(ax, 35, 22, 30, 9, "Preprocess:\ncentre-crop + resize", face=LIGHT)
box(ax, 35, 8, 30, 9, "Run ResNet-50\ninference + Grad-CAM", face=LIGHT)
box(ax, 60, 36, 30, 9, "Show error,\nask for new image", face="#fef2f2", fs=9)
box(ax, 65, 8, 25, 9, "Generate PDF\nreport", face=LIGHT, fs=9)

arrow(ax, 50, 84, 50, 73)
arrow(ax, 50, 60, 50, 55)
arrow(ax, 50, 41, 35, 41)   # to decision
arrow(ax, 35, 31.5, 25, 31.5, "no", color=MUTED, fs=8)
arrow(ax, 20, 31.5, 20, 27, "", color=MUTED)
arrow(ax, 20, 27, 35, 27, "yes (resubmit)", color=MUTED, fs=8)
arrow(ax, 50, 41, 50, 31.5, "yes", color=BRAND_DARK, fs=8)
arrow(ax, 50, 36, 50, 31)
arrow(ax, 50, 18, 50, 13)
arrow(ax, 65, 13, 77, 13)
ax.text(50, 96, "Activity Diagram — Screening Workflow", ha="center", fontsize=13, fontweight="bold", color=TEXT)
save(fig, "05_activity_diagram.png")

# ---------------------------------------------------------------------------
# 6. Data Flow (Dataset to Model)
# ---------------------------------------------------------------------------
fig, ax = new_fig((11, 6.5))
box(ax, 5, 50, 24, 14, "APTOS 2019 Dataset\ntrain.csv + train_images/", face=LIGHT)
box(ax, 36, 50, 28, 14, "Kaggle API Download\n(KAGGLE_API_TOKEN)", face=LIGHT)
box(ax, 70, 50, 25, 14, "data/aptos/ (local)", face=LIGHT)
box(ax, 36, 22, 28, 14, "Preprocess + Cache\n(centre-crop 224x224)", face=LIGHT)
box(ax, 70, 22, 25, 14, "Train / Validate\nResNet-50 (fine-tune)", face=LIGHT)
box(ax, 50, 2, 30, 10, "model/resnet50_model.pth\n+ metrics.json", face=LIGHT, fs=9)

arrow(ax, 29, 57, 35, 57, "download if missing", color=ACCENT, fs=8)
arrow(ax, 64, 57, 69, 57, "sync", color=BRAND_DARK, fs=8)
arrow(ax, 50, 44, 50, 36, "load + stratify\nsplit", color=BRAND_DARK, fs=8)
arrow(ax, 64, 28, 69, 28, "train on", color=BRAND_DARK, fs=8)
arrow(ax, 80, 28, 80, 14, "", color=BRAND_DARK)
arrow(ax, 79, 14, 65, 12, "save weights +\nmetrics", color=BRAND_DARK, fs=8)
ax.text(50, 94, "Data Flow — Dataset Preparation & Training", ha="center", fontsize=13, fontweight="bold", color=TEXT)
save(fig, "06_data_flow.png")

print("\nAll diagrams saved to", OUT)
