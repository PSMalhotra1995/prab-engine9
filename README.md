
# PRAB — CUH Registrar-Grade Triage (Streamlit + LLM)

This repository contains a **production-ready starter** for PRAB with your **August 2025 locked rules**, two-phase workflow, infection prompts, CUH MDT mapping, and LLM integration.

## Features
- **Two-phase triage flow**
  - Phase 1: Summary + **Plan = missing data requests only**
  - Phase 2: Updated Summary + **definitive Plan** (single MDT pathway)
- **Locked behaviour rules** (no ward advice/escalation/speculation; one MDT only; VTE line appended)
- **Infection-aware prompts** (cranial vs spinal) hard-wired
- **CUH MDT map** (incl. Skull Base & Pituitary) and **Bedford → L&D** routing
- **LLM toggle** in UI (rule-based demo vs. model-backed)
- **CI** via GitHub Actions (lint/tests)
- **Dockerfile** for reproducible runs

## Quick Start (Local)
```bash
pip install -r requirements.txt
# Optionally set your API key (LLM mode)
export OPENAI_API_KEY="sk-..."
streamlit run streamlit_app.py
```

## Using the LLM
In the app, toggle **"Use language model (LLM)"**. Without a key, the demo uses the deterministic rule-based engine.

### Configure key
- Env var: `OPENAI_API_KEY`
- Or create `~/.streamlit/secrets.toml`:
```toml
OPENAI_API_KEY="sk-..."
```

## Run with Docker
```bash
docker build -t prab-app .
docker run -p 8501:8501 -e OPENAI_API_KEY="sk-..." prab-app
# open http://localhost:8501
```

## Deploy to Streamlit Community Cloud
1. Push this repo to GitHub (public or private).
2. On share.streamlit.io, create a new app pointing to your repo.
3. In **Advanced settings**, add `OPENAI_API_KEY` as a secret if you want LLM mode.

## Repository Layout
- `streamlit_app.py` — UI with LLM toggle and two-phase flow
- `prab/engine/generate.py` — deterministic rule-based engine
- `prab/engine/llm.py` — OpenAI integration with **locked system prompt**
- `prab/engine/prompts.py` — keyword routing + VTE line
- `prab/config/` — rules and MDT mapping
- `prab/tests/` — runtime tests

## Tests
```bash
pytest -q
```

## Notes
- The app is **stateless** — it does **not** store referrals.
- Worked examples should be de-identified and are **gitignored** by default.

MIT License — see `LICENSE`.
