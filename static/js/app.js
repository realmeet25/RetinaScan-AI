// RetinaScan AI — frontend interactivity
(() => {
  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  // ---------- Theme (light / dark) with persistence ----------
  const THEME_KEY = "retinascan-theme";
  const themeToggle = $("#theme-toggle");
  const sunIcon = themeToggle.querySelector(".sun");
  const moonIcon = themeToggle.querySelector(".moon");

  function setTheme(theme) {
    if (theme === "dark") {
      document.documentElement.classList.add("dark");
      themeToggle.setAttribute("data-theme", "dark");
      sunIcon.style.display = "none";
      moonIcon.style.display = "inline-block";
    } else {
      document.documentElement.classList.remove("dark");
      themeToggle.setAttribute("data-theme", "light");
      sunIcon.style.display = "inline-block";
      moonIcon.style.display = "none";
    }
    localStorage.setItem(THEME_KEY, theme);
  }

  function initTheme() {
    const saved = localStorage.getItem(THEME_KEY);
    const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    setTheme(saved || (prefersDark ? "dark" : "light"));
  }

  themeToggle.addEventListener("click", () => {
    const isDark = document.documentElement.classList.contains("dark");
    setTheme(isDark ? "light" : "dark");
  });

  initTheme();

  // ---------- Mobile nav ----------
  const navToggle = $("#nav-toggle");
  const navLinks = $("#nav-links");

  navToggle.addEventListener("click", () => {
    const open = navLinks.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", open);
  });

  // Close mobile nav when a link is clicked
  $$(".nav-link").forEach((link) => {
    link.addEventListener("click", () => {
      navLinks.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
    });
  });

  // ---------- Smooth scroll for anchor links ----------
  $$('a[href^="#"]').forEach((link) => {
    link.addEventListener("click", (e) => {
      const id = link.getAttribute("href").slice(1);
      if (!id) return;
      const target = document.getElementById(id);
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: "smooth", block: "start" });
        setActiveNavLink(id);
      }
    });
  });

  // ---------- Nav active state on scroll ----------
  const navLinkEls = $$(".nav-link");

  function setActiveNavLink(id) {
    navLinkEls.forEach((link) => {
      link.classList.toggle("active", link.getAttribute("data-scroll-id") === id);
    });
  }

  function setInitialActiveLink() {
    const hash = location.hash.replace(/^#/, "");
    if (hash && document.getElementById(hash)) {
      setActiveNavLink(hash);
    } else {
      // Default: highlight Home on first load at / or /#home.
      setActiveNavLink("home");
    }
  }

  // Among all intersecting sections, pick the one whose top edge is closest to
  // the top of the viewport — that is the section the user is actually reading.
  // This guarantees only ONE nav link is highlighted at a time.
  const sectionObserver = new IntersectionObserver((entries) => {
    let bestEntry = null;
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      if (!bestEntry || entry.boundingClientRect.top < bestEntry.boundingClientRect.top) {
        bestEntry = entry;
      }
    }
    if (bestEntry) {
      setActiveNavLink(bestEntry.target.getAttribute("id"));
    }
  }, { threshold: 0, rootMargin: "-15% 0% -40% 0%" });

  $$("section[id]").forEach((section) => sectionObserver.observe(section));

  setInitialActiveLink();

  window.addEventListener("hashchange", () => {
    const hash = location.hash.replace(/^#/, "");
    if (hash && document.getElementById(hash)) {
      setActiveNavLink(hash);
    }
  });

  // ---------- Reveal on scroll ----------
  const revealEls = $$(".reveal");
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("visible");
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12, rootMargin: "0px 0px -80px 0px" }
  );
  revealEls.forEach((el) => observer.observe(el));

  // ---------- DOM refs (screening interface) ----------
  const dropZone = $("#drop-zone");
  const fileInput = $("#file-input");
  const fileNameEl = $("#file-name");
  const dropTitle = $("#drop-title");
  const analyseBtn = $("#analyse-btn");
  const errorMsg = $("#error-msg");
  const analysingOverlay = $("#analysing-overlay");
  const analysingSteps = $$(".analysing-step");
  const stepDots = $$(".step-dot");
  const resultsCard = $("#results-card");
  const gradeEl = $("#grade-badge");
  const confidenceEl = $("#confidence-text");
  const scoresList = $("#scores-list");
  const imgInput = $("#img-input");
  const imgGradcam = $("#img-gradcam");
  const downloadPdf = $("#download-pdf");
  const warningsBox = $("#warnings-box");
  const modelStatusText = $("#model-status-text");
  const restartBtn = $("#restart-screening");
  const newScanLink = $("#new-scan-link");
  const riskAlert = $("#risk-alert");
  const riskAlertContent = $("#risk-alert-content");

  let selectedFile = null;
  let analysing = false;
  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------- Drag & drop ----------
  ["dragenter", "dragover"].forEach((evt) => {
    dropZone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropZone.classList.add("drag-over");
    });
  });
  ["dragleave", "drop"].forEach((evt) => {
    dropZone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropZone.classList.remove("drag-over");
    });
  });
  dropZone.addEventListener("drop", (e) => {
    const files = e.dataTransfer.files;
    if (files.length) handleFile(files[0]);
  });

  dropZone.addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", (e) => {
    if (e.target.files.length) handleFile(e.target.files[0]);
  });

  function handleFile(file) {
    const ok =
      /^image\/(png|jpeg|jpg)$/.test(file.type) || /\.(png|jpe?g)$/i.test(file.name);
    if (!ok) {
      showError("Please upload a PNG, JPG or JPEG image.");
      return;
    }
    if (file.size > 15 * 1024 * 1024) {
      showError("File is too large (limit 15 MB).");
      return;
    }
    selectedFile = file;
    fileNameEl.textContent = file.name;
    fileNameEl.style.display = "block";
    dropTitle.textContent = "Selected: " + file.name;
    dropZone.style.borderStyle = "solid";
    analyseBtn.disabled = false;
    errorMsg.style.display = "none";
    resultsCard.style.display = "none";
    warningsBox.style.display = "none";
  }

  function showError(msg) {
    errorMsg.textContent = msg;
    errorMsg.style.display = "block";
  }

  // ---------- Analyse ----------
  function setAnalysingStep(index, done) {
    const step = analysingSteps[index];
    const dot = stepDots[index];
    if (!step) return;
    if (done) {
      step.classList.add("done");
      dot.classList.add("done");
    } else {
      step.classList.remove("done");
      dot.classList.remove("done");
    }
  }

  function resetAnalysingSteps() {
    analysingSteps.forEach((s) => s.classList.remove("done"));
    stepDots.forEach((d) => d.classList.remove("done"));
  }

  async function analyse() {
    if (!selectedFile || analysing) return;
    analysing = true;

    const formData = new FormData();
    formData.append("image", selectedFile);

    // UI: show analysing overlay, hide results
    analysingOverlay.style.display = "flex";
    resultsCard.style.display = "none";
    riskAlert.style.display = "none";
    riskAlert.className = "risk-alert";
    errorMsg.style.display = "none";
    resetAnalysingSteps();
    analyseBtn.disabled = true;

    try {
      const res = await fetch("/predict", { method: "POST", body: formData });
      const data = await res.json();
      if (!res.ok) {
        showError(data.error || "Analysis failed. Please try again.");
        analysing = false;
        analysingOverlay.style.display = "none";
        analyseBtn.disabled = false;
        return;
      }
      renderResults(data);
    } catch (err) {
      showError("Could not reach the server. Make sure the app is running.");
      console.error(err);
      analysing = false;
      analysingOverlay.style.display = "none";
      analyseBtn.disabled = false;
    } finally {
      analysingOverlay.style.display = "none";
      analysing = false;
      analyseBtn.disabled = false;
    }
  }

  analyseBtn.addEventListener("click", analyse);

  // ---------- Render results ----------
  const gradeColors = {
    "No DR": "var(--grade-0)",
    "Mild NPDR": "var(--grade-1)",
    "Moderate NPDR": "var(--grade-2)",
    "Severe NPDR": "var(--grade-3)",
    "Proliferative DR": "var(--grade-4)",
  };

  function renderResults(data) {
    // Grade badge with colour
    const color = gradeColors[data.class_name] || "var(--brand)";
    gradeEl.style.setProperty("--grade-color", color);
    gradeEl.style.color = color;
    gradeEl.textContent = data.class_name;
    confidenceEl.innerHTML =
      (data.confidence * 100).toFixed(1) + '% <span class="score-emph">confidence</span>';

    // ---------- Risk-based result alert ----------
    const highConcern = ["Severe NPDR", "Proliferative DR"];
    const moderateConcern = ["Mild NPDR", "Moderate NPDR"];
    let alertType = "low";
    let alertTitle, alertMsg;

    if (highConcern.includes(data.class_name)) {
      alertType = "high";
      alertTitle = "High concern — prompt ophthalmologist evaluation recommended";
      alertMsg = `The model predicted <strong>${escapeHtml(data.class_name)}</strong> with ${(data.confidence * 100).toFixed(1)}% confidence. This grade warrants prompt review by an eye care specialist. Please consult an ophthalmologist as soon as possible.`;
    } else if (moderateConcern.includes(data.class_name)) {
      alertType = "moderate";
      alertTitle = "Moderate concern — professional eye examination advised";
      alertMsg = `The model predicted <strong>${escapeHtml(data.class_name)}</strong> with ${(data.confidence * 100).toFixed(1)}% confidence. We recommend scheduling a professional eye examination and follow-up with your eye care provider.`;
    } else {
      alertType = "low";
      alertTitle = "Lower concern — no DR detected by the model";
      alertMsg = `The model predicted <strong>${escapeHtml(data.class_name)}</strong> with ${(data.confidence * 100).toFixed(1)}% confidence. This is a positive screening signal. Continue routine eye care as advised by your clinician — this result does not replace a clinical examination.`;
    }

    riskAlert.className = `risk-alert ${alertType}`;
    if (!prefersReducedMotion && alertType === "high") {
      riskAlert.classList.add("alert-pulse");
    }
    riskAlertContent.innerHTML = `
      <div class="risk-alert-icon"></div>
      <div class="risk-alert-body">
        <p class="risk-alert-title">${alertTitle}</p>
        <p>${alertMsg}</p>
      </div>
    `;
    riskAlert.style.display = "block";

    // Per-class scores
    scoresList.innerHTML = "";
    const entries = Object.entries(data.probabilities).sort((a, b) => b[1] - a[1]);
    entries.forEach(([name, score]) => {
      const pct = (score * 100).toFixed(1);
      const isTop = score === entries[0][1];
      const row = document.createElement("div");
      row.className = "score-row";
      row.innerHTML = `
        <div class="label">${escapeHtml(name)}</div>
        <div class="score-bar"><div class="score-fill" style="width:0%; background:${isTop ? color : "var(--brand)"}"></div></div>
        <div class="score-value">${pct}%</div>
      `;
      scoresList.appendChild(row);
      // Animate bar
      setTimeout(() => {
        row.querySelector(".score-fill").style.width = pct + "%";
      }, 60);
    });

    // Images (cache-bust so a new scan always refreshes)
    const ts = Date.now();
    imgInput.src = data.input_url + "?v=" + ts;
    imgGradcam.src = data.gradcam_url + "?v=" + ts;

    // PDF download
    downloadPdf.href = data.report_url;

    // Warnings
    if (data.warnings && data.warnings.length) {
      warningsBox.innerHTML =
        "<strong>Image-quality notes:</strong> " + data.warnings.join("; ") + ". Result may be unreliable.";
      warningsBox.style.display = "block";
    } else {
      warningsBox.style.display = "none";
    }

    resultsCard.style.display = "block";
    resultsCard.classList.add("fade-in");
    setTimeout(() => resultsCard.classList.remove("fade-in"), 500);
    resultsCard.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  function escapeHtml(text) {
    const d = document.createElement("div");
    d.textContent = text;
    return d.innerHTML;
  }

  // ---------- New scan / restart ----------
  function resetScreening() {
    selectedFile = null;
    fileInput.value = "";
    fileNameEl.style.display = "none";
    dropTitle.textContent = "Drag & drop an image here, or click to browse";
    dropZone.style.borderStyle = "dashed";
    analyseBtn.disabled = true;
    errorMsg.style.display = "none";
    resultsCard.style.display = "none";
    warningsBox.style.display = "none";
    riskAlert.style.display = "none";
    riskAlert.className = "risk-alert";
    riskAlert.classList.remove("alert-pulse");
    resetAnalysingSteps();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  restartBtn.addEventListener("click", (e) => {
    e.preventDefault();
    resetScreening();
  });
  newScanLink.addEventListener("click", (e) => {
    e.preventDefault();
    resetScreening();
  });

  // ---------- Health / metrics ----------
  async function refreshStatus() {
    try {
      const h = await fetch("/health");
      if (h.ok) {
        const j = await h.json();
        modelStatusText.textContent = j.model_ready ? "Model ready" : "Model not trained";
      } else {
        modelStatusText.textContent = "Server unreachable";
      }
    } catch (e) {
      modelStatusText.textContent = "Server unreachable";
    }
    try {
      const m = await fetch("/api/metrics");
      if (m.ok) {
        const j = await m.json();
        setMetric("Accuracy", j.accuracy);
        setMetric("Quadratic kappa", j.quadratic_weighted_kappa);
        setMetric("Macro F1-score", j.macro_f1);
        setMetric("Test images", j.test_samples);
      }
    } catch (e) {
      // metrics endpoint may not exist yet — silent
    }
  }

  function setMetric(label, value) {
    const cards = $$(".metric-card");
    let target = null;
    for (const card of cards) {
      if (card.querySelector(".metric-label").textContent === label) {
        target = card;
        break;
      }
    }
    if (!target) return;
    const valEl = target.querySelector(".metric-value");
    target.classList.remove("loading");
    if (value === null || value === undefined || (typeof value === "number" && Number.isNaN(value))) {
      valEl.textContent = "n/a";
      return;
    }
    if (label === "Test images") valEl.textContent = value;
    else if (label === "Quadratic kappa") valEl.textContent = value.toFixed(3);
    else valEl.textContent = (value * 100).toFixed(1) + "%";
  }

  refreshStatus();
  setInterval(refreshStatus, 30000);
})();
