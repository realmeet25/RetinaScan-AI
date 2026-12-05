"""RetinaScan AI - Flask web application."""
import logging
import re
import uuid
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request, send_file
from PIL import Image

import config
from utils.predictor import ModelNotFoundError, Predictor
from utils.preprocessing import ImageValidationError, load_and_validate
from utils.report import build_report

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("retinascan")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = config.MAX_CONTENT_LENGTH

for folder in (config.UPLOAD_DIR, config.RESULTS_DIR, config.REPORTS_DIR):
    folder.mkdir(parents=True, exist_ok=True)

predictor = Predictor()
SCAN_ID = re.compile(r"^[0-9a-f]{32}$")


@app.get("/")
def index():
    return render_template(
        "index.html",
        model_ready=predictor.ready,
        disclaimer=config.DISCLAIMER,
        app_name=config.APP_NAME,
        tagline=config.APP_TAGLINE,
    )


@app.get("/health")
def health():
    return jsonify(
        status="ok",
        model_ready=predictor.ready,
        device=str(predictor.device),
        classes=config.DEFAULT_CLASS_NAMES,
    )


@app.get("/api/metrics")
def metrics():
    """Expose held-out test metrics for the dashboard (if training ran)."""
    path = config.OUTPUTS_DIR / "metrics.json"
    if not path.exists():
        return jsonify(error="No evaluation metrics available yet."), 404
    import json
    return jsonify(json.loads(path.read_text(encoding="utf-8")))


@app.post("/predict")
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
    original_png = None
    try:
        loaded = load_and_validate(upload_path)
        result = predictor.analyse(loaded.image)
        # Keep a copy of the original upload for the PDF report; the upload
        # itself is deleted in the finally block below (privacy by design).
        original_png = config.RESULTS_DIR / f"{scan_id}_original.png"
        # Downsample the original for the PDF report to keep file size manageable.
        with Image.open(upload_path) as im:
            im = im.convert("RGB")
            im.thumbnail((900, 900), Image.LANCZOS)
            im.save(original_png, format="PNG", optimize=True)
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
        config.REPORTS_DIR / f"{scan_id}.pdf", result, input_png, overlay_png, original_png,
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


@app.get("/results/<name>")
def result_image(name):
    if not re.fullmatch(r"[0-9a-f]{32}_(input|gradcam)\.png", name):
        abort(404)
    path = config.RESULTS_DIR / name
    if not path.exists():
        abort(404)
    return send_file(path, mimetype="image/png")


@app.get("/report/<scan_id>")
def report(scan_id):
    if not SCAN_ID.fullmatch(scan_id):
        abort(404)
    path = config.REPORTS_DIR / f"{scan_id}.pdf"
    if not path.exists():
        abort(404)
    return send_file(path, as_attachment=True, download_name="retinascan_report.pdf")


@app.errorhandler(413)
def too_large(_):
    return jsonify(error="File is too large (limit 15 MB)."), 413


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    print(f"RetinaScan AI running at http://0.0.0.0:{port}  (Ctrl+C to stop)")
    app.run(host="0.0.0.0", port=port, debug=False)
