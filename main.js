/* ═══════════════════════════════════════════════════════════
   Lend Logic — main.js
   3D tilt cards, ring animations, live risk preview
   ═══════════════════════════════════════════════════════════ */

"use strict";

/* ── 3D Tilt Effect ──────────────────────────────────────── */
function initTilt() {
  document.querySelectorAll(".tilt-card").forEach(card => {
    const inner = card.querySelector(".card-inner") || card;
    const MAX   = 12;   // max degrees

    card.addEventListener("mousemove", e => {
      const rect   = card.getBoundingClientRect();
      const cx     = rect.left + rect.width  / 2;
      const cy     = rect.top  + rect.height / 2;
      const dx     = (e.clientX - cx) / (rect.width  / 2);
      const dy     = (e.clientY - cy) / (rect.height / 2);
      const rotX   = -dy * MAX;
      const rotY   =  dx * MAX;
      const transZ = 20;
      inner.style.transform =
        `perspective(900px) rotateX(${rotX}deg) rotateY(${rotY}deg) translateZ(${transZ}px)`;
    });

    card.addEventListener("mouseleave", () => {
      inner.style.transform = "perspective(900px) rotateX(0) rotateY(0) translateZ(0)";
    });
  });
}

/* ── Progress Ring ───────────────────────────────────────── */
function animateRing(selector, value) {
  const wrap = document.querySelector(selector);
  if (!wrap) return;
  const ring = wrap.querySelector(".ring-val");
  if (!ring) return;
  const circumference = 314;
  const offset = circumference - (value / 100) * circumference;
  setTimeout(() => { ring.style.strokeDashoffset = offset; }, 100);
}

/* ── Number Counter ─────────────────────────────────────── */
function countUp(el, target, duration = 1200) {
  let start = 0;
  const step = target / (duration / 16);
  const tick = () => {
    start = Math.min(start + step, target);
    el.textContent = Math.round(start).toLocaleString();
    if (start < target) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

function initCounters() {
  document.querySelectorAll("[data-count]").forEach(el => {
    const target = parseFloat(el.dataset.count);
    const io = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          countUp(el, target);
          io.disconnect();
        }
      });
    }, { threshold: 0.3 });
    io.observe(el);
  });
}

/* ── Flash Auto-dismiss ──────────────────────────────────── */
function initFlash() {
  document.querySelectorAll(".alert").forEach(alert => {
    setTimeout(() => {
      alert.style.transition = "opacity .4s, transform .4s";
      alert.style.opacity    = "0";
      alert.style.transform  = "translateY(-8px)";
      setTimeout(() => alert.remove(), 400);
    }, 4000);
  });
}

/* ── Live Risk Preview (Apply page) ─────────────────────── */
function initRiskPreview() {
  const form    = document.getElementById("loanForm");
  if (!form) return;

  const previewBox  = document.getElementById("riskPreview");
  const scoreEl     = document.getElementById("prevScore");
  const categoryEl  = document.getElementById("prevCategory");
  const probEl      = document.getElementById("prevProb");
  const meterFill   = document.getElementById("meterFill");

  const fields = ["income","employment_status","existing_loans","age","credit_score","loan_amount"];

  async function update() {
    const data = {};
    let complete = true;
    fields.forEach(f => {
      const el = form.querySelector(`[name="${f}"]`);
      data[f]  = el ? el.value : "";
      if (!el || !el.value) complete = false;
    });
    if (!complete) return;

    try {
      const res  = await fetch("/api/risk-preview", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      const json = await res.json();
      if (json.error) return;

      scoreEl.textContent    = json.risk_score;
      categoryEl.textContent = json.risk_category;
      probEl.textContent     = json.approval_probability + "%";

      // meter
      const pct = json.risk_score;
      meterFill.style.width = pct + "%";
      meterFill.className   = "risk-meter-fill risk-" + json.risk_category.toLowerCase();

      // ring
      animateRing("#previewRing", json.approval_probability);

      previewBox.style.opacity = "1";
      previewBox.style.transform = "translateY(0)";
    } catch (_) {}
  }

  let debounce;
  fields.forEach(f => {
    const el = form.querySelector(`[name="${f}"]`);
    if (el) el.addEventListener("input", () => { clearTimeout(debounce); debounce = setTimeout(update, 500); });
  });
}

/* ── Smooth Scroll reveal ────────────────────────────────── */
function initReveal() {
  const io = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.classList.add("animate-fadeup");
        io.unobserve(e.target);
      }
    });
  }, { threshold: 0.1 });
  document.querySelectorAll(".reveal").forEach(el => io.observe(el));
}

/* ── Init ────────────────────────────────────────────────── */
document.addEventListener("DOMContentLoaded", () => {
  initTilt();
  initCounters();
  initFlash();
  initRiskPreview();
  initReveal();
});
