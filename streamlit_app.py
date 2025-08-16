
import streamlit as st
import yaml
from prab.engine.generate import initial_phase, final_phase

st.set_page_config(page_title="PRAB — Streamlit Starter", layout="wide")

st.title("PRAB — Predictive Referral Analysis for Brain & Spine")
st.caption("August 2025 rule-locked registrar-style triage (demo)")

st.sidebar.header("Configuration")
with open("prab/config/mdt_map.yaml", "r") as f:
    mdt_cfg = yaml.safe_load(f)
st.sidebar.write("**MDT pathways loaded:**")
st.sidebar.json(mdt_cfg, expanded=False)

st.header("1) Initial referral")
ref_text = st.text_area("Paste the Orion-style referral text here", height=220, placeholder="e.g., 45-year-old female with 3 months headaches...")

if st.button("Generate Summary + Missing Data Plan"):
    if not ref_text.strip():
        st.warning("Please paste the referral text first.")
    else:
        out = initial_phase(ref_text)
        st.subheader("Registrar-style summary")
        st.markdown(out.summary)
        st.subheader("🔶 Triage")
        st.markdown(out.triage)
        st.subheader("Plan (missing data request)")
        st.markdown("\n".join(out.plan))

st.header("2) Referrer update → Finalise")
updates = st.text_area("Paste the referrer's update (answers to missing prompts)", height=180, placeholder="e.g., PMH: HTN; MH: none; Exam: ...")

if st.button("Generate Updated Summary + Final Plan"):
    if not ref_text.strip():
        st.warning("Please paste the original referral first (section 1).")
    else:
        out2 = final_phase(ref_text, updates)
        st.subheader("Updated summary")
        st.markdown(out2.summary)
        st.subheader("🔶 Triage")
        st.markdown(out2.triage)
        st.subheader("Plan (definitive)")
        st.markdown("\n".join(f"- {p}" for p in out2.plan))

st.markdown("---")
st.caption("This demo is deterministic and rule-based. Replace `prab/engine/generate.py` with an LLM-backed engine when ready.")
