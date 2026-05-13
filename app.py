import streamlit as st
from utils import analyze_emergency
from PIL import Image
import tempfile, os

st.set_page_config(page_title="SafeSteps", page_icon="🚨", layout="centered")

# ── Global styles ─────────────────────────────────────────────
st.markdown("""
<style>
    .main { max-width: 680px; }
    .block-container { padding-top: 2rem; }
    .stButton>button { border-radius: 10px; font-weight: 600; font-size: 1rem; }
    .card { border-radius: 14px; padding: 1.25rem 1.5rem; margin: 0.5rem 0; }
    .step-item { padding: 0.4rem 0; border-bottom: 1px solid rgba(0,0,0,0.06); font-size: 0.95rem; }
    .footer { text-align:center; color: #999; font-size: 0.78rem; margin-top: 2rem; }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding: 1rem 0 0.5rem 0;">
    <span style="font-size: 2.5rem;">🚨</span>
    <h1 style="margin: 0; font-size: 2rem; font-weight: 700;">SafeSteps</h1>
    <p style="color: #666; margin: 0.25rem 0 0 0; font-size: 1rem;">
        AI-powered emergency safety assistant · Powered by Gemma
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ── Demo presets ──────────────────────────────────────────────
st.markdown("#### 📂 Quick Demo Scenarios")
st.caption("Click to auto-fill a scenario — or upload your own below")

PRESETS = {
    "🔥 Gas Leak":        ("demo_images/gas.jpg",      "strong gas smell near kitchen stove"),
    "🩸 Bleeding":        ("demo_images/bleeding.jpg",  "child cut hand on broken glass"),
    "⚡ Electrical":      ("demo_images/electric.jpg",  "outlet sparking and making noise"),
    "💨 Smoke":           ("demo_images/smoke.jpg",     "smoke filling the living room"),
    "🔪 Kitchen Injury":  ("demo_images/knife.jpg",     "deep cut from kitchen knife on finger"),
}

cols = st.columns(5)
for i, (label, (img_path, desc)) in enumerate(PRESETS.items()):
    with cols[i]:
        if st.button(label, use_container_width=True):
            st.session_state["preset_image"] = img_path
            st.session_state["preset_desc"]  = desc

st.divider()

# ── Input ─────────────────────────────────────────────────────
st.markdown("#### 📸 Upload Your Situation")

uploaded_file = st.file_uploader(
    "Upload a photo (JPG or PNG)",
    type=["jpg", "jpeg", "png"],
    label_visibility="collapsed"
)

default_desc = st.session_state.get("preset_desc", "")
description  = st.text_input(
    "Describe the situation in one line",
    value=default_desc,
    placeholder="e.g. smell gas near kitchen stove"
)

analyze_btn = st.button("🔍 Analyze Situation", use_container_width=True, type="primary")

# ── Resolve image source ───────────────────────────────────────
def get_image_path(uploaded_file):
    if uploaded_file:
        suffix = "." + uploaded_file.name.split(".")[-1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded_file.getvalue())
            return tmp.name, True       # (path, is_temp)
    preset = st.session_state.get("preset_image")
    if preset and os.path.exists(preset):
        return preset, False
    return None, False

# ── Analysis ──────────────────────────────────────────────────
if analyze_btn:
    img_path, is_temp = get_image_path(uploaded_file)

    if not img_path:
        st.warning("Please upload a photo or select a quick demo scenario above.")
    elif not description.strip():
        st.warning("Please describe the situation in one line.")
    else:
        with st.spinner("🔍 Gemma is analyzing the situation..."):
            try:
                result = analyze_emergency(img_path, description)
            except Exception as e:
                st.error(f"Analysis failed: {e}")
                st.stop()
            finally:
                if is_temp and os.path.exists(img_path):
                    os.unlink(img_path)

        # ── Risk config ───────────────────────────────────────
        risk = result.get("risk_level", "unknown").lower()
        RISK = {
            "high":   ("#FCEBEB", "#A32D2D", "#E24B4A", "🔴 HIGH RISK"),
            "medium": ("#FFF8E6", "#854F0B", "#EF9F27", "🟡 MEDIUM RISK"),
            "low":    ("#EAF3DE", "#3B6D11", "#639922", "🟢 LOW RISK"),
        }
        bg, fg, border, label = RISK.get(risk, ("#f5f5f5","#333","#ccc","⚪ UNKNOWN"))
        confidence = int(result.get("confidence", 0) * 100)

        # ── Risk banner ───────────────────────────────────────
        st.markdown(f"""
        <div class="card" style="background:{bg}; border: 2px solid {border};">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <h2 style="color:{fg}; margin:0; font-size:1.5rem;">{label}</h2>
                <span style="color:{fg}; font-size:0.85rem; font-weight:600;">
                    AI Confidence: {confidence}%
                </span>
            </div>
            <p style="color:{fg}; margin: 0.5rem 0 0 0; font-size:1rem;">
                {result.get('summary', '')}
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # ── Two column card ───────────────────────────────────
        col1, col2 = st.columns(2, gap="medium")

        with col1:
            st.markdown("### ✅ Do This Now")
            steps = result.get("immediate_steps", [])
            for i, step in enumerate(steps, 1):
                st.markdown(f"""
                <div class="step-item">
                    <strong style="color:#185FA5;">{i}.</strong> {step}
                </div>
                """, unsafe_allow_html=True)

        with col2:
            st.markdown("### ⛔ Do NOT Do This")
            warnings = result.get("avoid_these_actions", [])
            for w in warnings:
                st.markdown(f"""
                <div class="step-item" style="color:#A32D2D;">
                    ⚠ {w}
                </div>
                """, unsafe_allow_html=True)

        st.markdown("---")

        # ── Escalation ────────────────────────────────────────
        escalation = result.get("escalation", "")
        if escalation:
            st.markdown(f"""
            <div class="card" style="background:#FCEBEB; border:2px solid #E24B4A; text-align:center;">
                <p style="color:#A32D2D; font-size:1.1rem; font-weight:700; margin:0;">
                    📞 {escalation}
                </p>
            </div>
            """, unsafe_allow_html=True)

        # ── Uploaded photo ────────────────────────────────────
        with st.expander("📷 View uploaded photo"):
            display_path = uploaded_file if uploaded_file else img_path
            st.image(display_path, use_container_width=True)

        # ── Footer ────────────────────────────────────────────
        st.markdown("""
        <div class="footer">
            SafeSteps · Built for Gemma 4 Good Hackathon · Not a substitute for emergency services
        </div>
        """, unsafe_allow_html=True)