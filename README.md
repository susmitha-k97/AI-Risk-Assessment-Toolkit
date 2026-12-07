# AI Risk Assessment Toolkit

A beginner-friendly, checklist-based prototype for assessing security risks in AI chatbot applications.

## Scope
This project implements internship problem statement **P12: AI Risk Assessment Toolkit (OWASP LLM / NIST AI RMF)**. It provides a transparent checklist, a normalized risk score, category-level summaries, recommendations, and downloadable JSON/CSV reports.

## Important limitation
This is an educational screening aid. It is **not** an official OWASP/NIST assessment, legal compliance check, security audit, or prediction of breach probability. Framework mappings are indicative. Responses are self-reported and should be supported by evidence in a real assessment.

## Scoring method
- Yes = 0 risk points
- Partially = 1 risk point
- No = 2 risk points
- Not applicable = excluded from the denominator

`Risk score = (sum of risk points / (2 × applicable controls)) × 100`

Bands: Low (0–33.3), Medium (>33.3–66.7), High (>66.7–100).

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Run in Google Colab
1. Upload/extract this project folder into the Colab runtime, or clone your approved repository.
2. Run `!pip install -r requirements.txt`.
3. Run `!streamlit run app.py --server.port 8501 &`.
4. Use a permitted Colab-to-localhost tunnel method only if allowed by your institution. Do not expose private assessment data publicly.
5. Alternatively run the scoring engine and tests directly in Colab:
```python
!python -m unittest tests_test_risk_engine.py
!python experiments/run_baseline.py
```

## Repository layout
- `app.py` — Streamlit interface
- `src/risk_engine.py` — transparent scoring logic
- `experiments/run_baseline.py` — reproducible synthetic-profile experiment
- `tests_test_risk_engine.py` — unit tests
- `results/` — generated experiment output
- `docs/` — project documentation

## Reproducibility
The baseline experiment uses fixed, explicitly defined synthetic response profiles. It does not use real organizational data. Run from the repository root.

## Ethics and AI-use disclosure
Use only authorized, non-sensitive example information. Do not enter real personal data, credentials, confidential prompts, or internal company data into the prototype. Disclose AI assistance in accordance with internship rules and rewrite explanations in your own understanding.
