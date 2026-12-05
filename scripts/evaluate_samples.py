"""Run the REAL inference pipeline on real APTOS images from the held-out TEST split.

    python scripts\\evaluate_samples.py --per-class 4

Writes outputs/sample_test/: report.html, results.csv, confusion_matrix_sample.png, images/
Images come from outputs/splits.csv (split == "test"), i.e. images the model never trained on.
"""
import argparse
import html
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.metrics import accuracy_score, cohen_kappa_score, confusion_matrix, precision_recall_fscore_support

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config  # noqa: E402
from utils.predictor import ModelNotFoundError, Predictor  # noqa: E402
from utils.preprocessing import ImageValidationError, load_and_validate  # noqa: E402

NAMES = config.DEFAULT_CLASS_NAMES
LABELS = list(range(len(NAMES)))


def parse_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--per-class", type=int, default=4, help="images per DR class (4 -> 20 total)")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--low-conf", type=float, default=0.5, help="flag softmax score below this")
    p.add_argument("--data-dir", type=Path, default=config.DATA_DIR)
    p.add_argument("--out-dir", type=Path, default=config.OUTPUTS_DIR / "sample_test")
    return p.parse_args(argv)


def select_samples(test_df, per_class, seed):
    parts = []
    for label in LABELS:
        sub = test_df[test_df["diagnosis"] == label]
        parts.append(sub.sample(min(per_class, len(sub)), random_state=seed))
    return pd.concat(parts).reset_index(drop=True)


def find_image(data_dir, sample_id):
    for folder in (data_dir / "train_images", data_dir / "train_images" / "train_images", data_dir):
        if (folder / f"{sample_id}.png").exists():
            return folder / f"{sample_id}.png"
    raise FileNotFoundError(f"{sample_id}.png not found under {data_dir}")


def gradcam_flags(cam, prepared):
    """Heuristic checks on the heatmap (not a clinical validation of it)."""
    cam = cv2.resize(cam.astype(np.float32), prepared.size)
    if cam.sum() <= 1e-6:
        return ["empty heatmap"], 0.0, 0.0
    gray = np.asarray(prepared.convert("L"))
    mask = cv2.morphologyEx((gray > 10).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)) > 0
    outside = float(cam[~mask].sum() / cam.sum())
    coverage = float((cam > 0.5).mean())
    flags = []
    if outside > 0.25:
        flags.append(f"{outside:.0%} of heat lies outside the retina")
    if coverage > 0.6:
        flags.append(f"diffuse heatmap ({coverage:.0%} of image is hot)")
    return flags, outside, coverage


def make_panel(original, prepared, overlay, height=300):
    tiles = []
    for im in (original, prepared, Image.fromarray(overlay)):
        im = im.convert("RGB")
        tiles.append(im.resize((max(1, int(im.width * height / im.height)), height), Image.LANCZOS))
    canvas = Image.new("RGB", (sum(t.width for t in tiles) + 20, height), (255, 255, 255))
    x = 0
    for t in tiles:
        canvas.paste(t, (x, 0))
        x += t.width + 10
    return canvas


def compute_metrics(y_true, y_pred):
    prec, rec, f1, sup = precision_recall_fscore_support(y_true, y_pred, labels=LABELS, zero_division=0)
    ref_t, ref_p = y_true >= 2, y_pred >= 2
    tp, fn = int((ref_t & ref_p).sum()), int((ref_t & ~ref_p).sum())
    tn, fp = int((~ref_t & ~ref_p).sum()), int((~ref_t & ref_p).sum())
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "qwk": float(cohen_kappa_score(y_true, y_pred, weights="quadratic")) if len(set(y_true)) > 1 else float("nan"),
        "macro_precision": float(prec.mean()), "macro_recall": float(rec.mean()), "macro_f1": float(f1.mean()),
        "per_class": [dict(name=NAMES[i], support=int(sup[i]), precision=float(prec[i]),
                           recall=float(rec[i]), f1=float(f1[i])) for i in LABELS],
        "referable_sensitivity": tp / (tp + fn) if tp + fn else float("nan"),
        "referable_specificity": tn / (tn + fp) if tn + fp else float("nan"),
        "confusion": confusion_matrix(y_true, y_pred, labels=LABELS),
    }


def pct(v):
    return "n/a" if v != v else f"{v * 100:.1f}%"


def build_html(df, m, args, out_dir):
    e = html.escape
    wrong = df[~df["correct"]]
    low = df[df["confidence"] < args.low_conf]
    sure_wrong = df[(~df["correct"]) & (df["confidence"] >= 0.7)]
    cam_bad = df[df["cam_flags"] != ""]
    warn = df[df["input_warnings"] != ""]

    def ids(frame):
        return "<br>".join(f"{e(r.id_code)}: true {NAMES[r.true]}, predicted {NAMES[r.pred]} ({r.confidence:.0%})"
                           for r in frame.itertuples()) or "none"

    cls_rows = "".join(
        f"<tr><td>{e(c['name'])}</td><td>{c['support']}</td><td>{pct(c['precision'])}</td>"
        f"<td>{pct(c['recall'])}</td><td>{pct(c['f1'])}</td></tr>" for c in m["per_class"])
    rows = ""
    for r in df.itertuples():
        flags = []
        if not r.correct:
            flags.append("INCORRECT")
        if r.confidence < args.low_conf:
            flags.append("LOW CONFIDENCE")
        if r.cam_flags:
            flags.append("CAM: " + r.cam_flags)
        if r.input_warnings:
            flags.append("INPUT: " + r.input_warnings)
        rows += (f"<tr class='{'ok' if r.correct else 'bad'}'><td><img src='images/{e(r.panel)}'></td>"
                 f"<td>{e(r.id_code)}</td><td>{NAMES[r.true]}</td><td>{NAMES[r.pred]}</td>"
                 f"<td>{r.confidence:.1%}</td><td>{abs(r.pred - r.true)}</td><td>{e('; '.join(flags)) or '-'}</td></tr>")
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>RetinaScan sample test</title>
<style>body{{font-family:system-ui,sans-serif;max-width:1100px;margin:1.5rem auto;padding:0 1rem}}
table{{border-collapse:collapse;margin:.6rem 0}}td,th{{border:1px solid #cbd5e1;padding:.35rem .6rem;text-align:left;vertical-align:top}}
th{{background:#1e3a5f;color:#fff}}tr.bad td{{background:#fef2f2}}tr.ok td{{background:#f0fdf4}}
img{{max-width:100%}}.box{{background:#fffbeb;border:1px solid #d97706;padding:.7rem 1rem;border-radius:6px}}
.red{{background:#fef2f2;border-color:#b91c1c}}</style></head><body>
<h1>RetinaScan AI - sample test report</h1>
<div class="box red"><b>Academic prototype - not a medical device.</b> Results do not show clinical performance.</div>
<div class="box"><b>Read with care:</b> {len(df)} images is a smoke test, so every number below is noisy.
The sample is class-balanced, so accuracy here differs from accuracy on the natural class mix.
Use <code>outputs/metrics.json</code> (full held-out test split) for the numbers you report.
Images come from the held-out test split (never used for training or model selection).</div>
<h2>Summary ({len(df)} images)</h2>
<table><tr><th>Accuracy</th><th>Macro precision</th><th>Macro recall</th><th>Macro F1</th><th>Quadratic kappa</th>
<th>Referable DR (class 2+) sensitivity</th><th>specificity</th></tr>
<tr><td>{pct(m['accuracy'])}</td><td>{pct(m['macro_precision'])}</td><td>{pct(m['macro_recall'])}</td>
<td>{pct(m['macro_f1'])}</td><td>{m['qwk']:.3f}</td><td>{pct(m['referable_sensitivity'])}</td>
<td>{pct(m['referable_specificity'])}</td></tr></table>
<h2>Per class</h2><table><tr><th>Class</th><th>Images</th><th>Precision</th><th>Recall</th><th>F1</th></tr>{cls_rows}</table>
<h2>Confusion matrix (rows = true, columns = predicted)</h2><img src="confusion_matrix_sample.png" width="460">
<h2>Findings</h2>
<p><b>Incorrect ({len(wrong)}):</b><br>{ids(wrong)}</p>
<p><b>Confident but wrong, score 70%+ ({len(sure_wrong)}):</b><br>{ids(sure_wrong)}</p>
<p><b>Low confidence, below {args.low_conf:.0%} ({len(low)}):</b><br>{ids(low)}</p>
<p><b>Grad-CAM heuristic flags ({len(cam_bad)}):</b><br>{'<br>'.join(e(r.id_code) + ': ' + e(r.cam_flags) for r in cam_bad.itertuples()) or 'none'}</p>
<p><b>Input-validation warnings on real dataset images ({len(warn)}):</b> (a warning on a real APTOS image suggests a too-strict check)<br>
{'<br>'.join(e(r.id_code) + ': ' + e(r.input_warnings) for r in warn.itertuples()) or 'none'}</p>
<h2>Every image: original | preprocessed input | Grad-CAM</h2>
<table><tr><th>Images</th><th>ID</th><th>True label</th><th>Predicted</th><th>Score</th><th>Grade error</th><th>Flags</th></tr>{rows}</table>
</body></html>"""


def main(args, predictor=None):
    splits_path = config.OUTPUTS_DIR / "splits.csv"
    if not splits_path.exists():
        print("outputs/splits.csv not found. It is written by train.py - retrain (even a quick run) with the updated train.py.")
        return 2
    metrics_path = config.OUTPUTS_DIR / "metrics.json"
    if metrics_path.exists() and json.loads(metrics_path.read_text()).get("test_samples", 1e9) < 100:
        print("NOTE: the current model comes from a tiny test run; these results only check that the script works.\n")

    splits = pd.read_csv(splits_path)
    sample = select_samples(splits[splits["split"] == "test"], args.per_class, args.seed)
    predictor = predictor or Predictor()
    img_dir = args.out_dir / "images"
    img_dir.mkdir(parents=True, exist_ok=True)

    records = []
    for i, row in enumerate(sample.itertuples(), 1):
        try:
            original, warnings = load_and_validate(find_image(args.data_dir, row.id_code))
            res = predictor.analyse(original)
        except ModelNotFoundError as exc:
            print(exc)
            return 2
        except (ImageValidationError, FileNotFoundError) as exc:
            print(f"SKIPPED {row.id_code}: {exc}")
            continue
        flags, outside, coverage = gradcam_flags(res.cam, res.prepared)
        panel = f"{i:02d}_{row.id_code}.jpg"
        make_panel(original, res.prepared, res.overlay).save(img_dir / panel, quality=88)
        rec = dict(id_code=row.id_code, true=int(row.diagnosis), pred=int(res.label),
                   correct=int(row.diagnosis) == int(res.label), confidence=res.confidence,
                   cam_flags="; ".join(flags), cam_outside=outside, cam_coverage=coverage,
                   input_warnings="; ".join(warnings), panel=panel)
        rec.update({f"p_{n}": v for n, v in res.probabilities.items()})
        records.append(rec)
        print(f"[{i:02d}/{len(sample)}] {row.id_code}  true={NAMES[rec['true']]:<17} pred={NAMES[rec['pred']]:<17} "
              f"{rec['confidence']:.0%} {'OK' if rec['correct'] else 'WRONG'}")

    if not records:
        print("No image could be processed.")
        return 1
    df = pd.DataFrame(records)
    df.drop(columns=["panel"]).to_csv(args.out_dir / "results.csv", index=False)
    m = compute_metrics(df["true"].to_numpy(), df["pred"].to_numpy())

    from train import save_confusion_matrix  # reuse the plotting helper
    save_confusion_matrix(m["confusion"], NAMES, args.out_dir / "confusion_matrix_sample.png")
    (args.out_dir / "report.html").write_text(build_html(df, m, args, args.out_dir), encoding="utf-8")
    print(f"\nAccuracy {pct(m['accuracy'])} | macro F1 {pct(m['macro_f1'])} | QWK {m['qwk']:.3f}")
    print(f"Incorrect: {int((~df['correct']).sum())} | low confidence: {int((df['confidence'] < args.low_conf).sum())} "
          f"| Grad-CAM flags: {int((df['cam_flags'] != '').sum())}")
    print("Report:", args.out_dir / "report.html")
    return 0


if __name__ == "__main__":
    sys.exit(main(parse_args()))
