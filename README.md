# Multi-Model Eval & Guardrail Engine

Automated AI security guardrails, prompt-injection detection, and multi-model evaluation framework built with Python and `pytest`.

## Project 1A: Input Guardrail & PII Scanner
- **Prompt Injection Detection:** Regex-based adversarial pattern matching (`guardrail_test.py`).
- **PII Data Loss Prevention:** Automated detection of UK National Insurance numbers and email addresses before prompts reach external LLMs.
- **Automated CI/CD Testing:** Parametrized `pytest` regression suite (`test_guardrail.py`) executed automatically via GitHub Actions on every push.

## Quickstart
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest -v
```
