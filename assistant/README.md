# POC-32 Deterministic Grounded Data Assistant (`/assistant`)

- **Approved Mode:** Mode A — Deterministic Guided Assistant (`DETERMINISTIC ASSISTANT SUITABLE — LLM NOT REQUIRED`)
- **Approved Track:** Track A — Comparative Intelligence
- **Data / Method Version:** `1.0.0` / `1.0.0`
- **Pipeline:** Question -> Input Safety & Length Check -> Scope Guard -> Intent Classifier -> Parameter Validator -> Query Router -> Deterministic Query Function -> Evidence Package Builder -> Response Composer -> Grounded Response Validator -> Non-Sensitive Logger

## Directory Layout
- `config/` — `assistant_policy.json`, `supported_intents.json`, `query_catalog.json`
- `core/` — `scope_guard.py`, `intent_classifier.py`, `parameter_validator.py`, `query_router.py`, `evidence_builder.py`, `response_composer.py`, `output_validator.py`, `logger.py`, `pipeline.py`
- `queries/` — `data_loader.py`, `summary_queries.py`, `result_queries.py`, `comparison_queries.py`, `trend_queries.py`, `evidence_queries.py`, `track_specific_queries.py`
- `prompts/` — `grounded_explanation_prompt.md` (contract artifact only; not invoked in Mode A)
- `logs/` — runtime-only non-sensitive validation logs (`*.jsonl` gitignored)
