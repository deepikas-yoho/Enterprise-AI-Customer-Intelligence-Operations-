# Enterprise AI Customer Intelligence & Operations Platform
## Setup (Windows PowerShell)
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    python scripts/make_data.py
    python scripts/run_eda.py
    python -m pytest -q

Data is synthetic. Outputs are written to reports/.

## Git
    git init -b main
    git add . ; git commit -m "Initial structure"
    git checkout -b feature/ingestion

## Plan
1. Ingestion and EDA (done)
2. Churn, revenue, segmentation; ticket classifiers
3. Document analyser, document corpus, hybrid RAG, /chat and /search
4. Agent, guardrails, approvals, UI
5. API tests, RAGAS evaluation, notebook export, demo
