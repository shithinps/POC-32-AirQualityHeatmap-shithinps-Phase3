# Assistant Architecture

## Existing Application
POC-32 Air Quality Heatmap runs a FastAPI backend (`main.py`, Phase 2 endpoints plus Post #4 `/api/intelligence/*`) and a Next.js 15 / React 19 / Tailwind CSS frontend (`frontend/`) with Operational View (`/`) and Data Intelligence (`/data-intelligence`).

## Assistant Mode
**Mode A — Deterministic Guided Assistant** (`llm_enabled=false`). Deterministic retrieval executes first and templated composition produces grounded answers directly from verified evidence packages with no external LLM dependency.

## Pipeline Flow
```text
User Question (<= 500 chars)
  -> Input Length & Safety Check (assistant/core/scope_guard.py)
  -> Scope Guard (PASS | UNSAFE | OUT_OF_SCOPE | UNAVAILABLE | MISSING_PARAMETER)
  -> Approved Intent Classification (assistant/core/intent_classifier.py)
  -> Independent Parameter Validation (assistant/core/parameter_validator.py)
  -> Approved Query Router (assistant/core/query_router.py)
  -> Deterministic Query Function (assistant/queries/*.py)
  -> Evidence Package Builder (assistant/core/evidence_builder.py)
  -> Deterministic Response Composer (assistant/core/response_composer.py)
  -> Grounded Response & Numeric Fidelity Validator (assistant/core/output_validator.py)
  -> Non-Sensitive Telemetry Logger (assistant/core/logger.py)
  -> Answer + Evidence References + Key Values + Versions + Limitation
```

## Integration Route / Component
- **Backend Router:** `backend/assistant/routes.py` mounted on `main.py` at `/api/assistant` (`GET /health`, `GET /suggestions`, `POST /query`).
- **Frontend Route:** Integrated directly inside `frontend/app/data-intelligence/page.tsx` as a collapsible panel immediately below `IntelligenceSummaryCards`.
- **Frontend Components (8):** `AssistantPanel`, `SuggestedQuestions`, `QuestionInput`, `AnswerCard`, `EvidenceReferences`, `LimitationNotice`, `UnsupportedQuestionState`, `AssistantStatus` under `frontend/components/data-assistant/`.
- **Frontend Service & Types:** `frontend/services/assistantService.ts` and `frontend/types/assistant.ts`.

## Scope Guard, Intent Classification & Parameter Validation
- `assistant/core/scope_guard.py` enforces length caps, unsafe/injection checks, out-of-scope rules, unavailable fields/locations, and explicit limitation overrides.
- `assistant/core/intent_classifier.py` uses Unicode folding (`São Paulo -> sao paulo`), alias maps, and deterministic rule ordering (`global average/mean/median/baseline` precedes `explain_method`).
- `assistant/core/parameter_validator.py` validates parameters against `assistant/config/query_catalog.json` and clamps `limit` into `[1, 25]`.

## Deterministic Retrieval & Evidence Builder
Handlers live under `assistant/queries/` (`summary_queries.py`, `result_queries.py`, `comparison_queries.py`, `evidence_queries.py`, `track_specific_queries.py`, disabled stub `trend_queries.py`). `evidence_builder.py` packages evidence before composition and appends `STALE/VERSION WARNING` when stale checks trigger.

## Optional LLM Explanation & Response Validation
- LLM is **disabled in Mode A**; `assistant/prompts/grounded_explanation_prompt.md` is kept as an unused contract artifact.
- `output_validator.py` enforces required keys, statuses, limits, versions, non-empty limitations, and numeric fidelity.

## Authentication, Logging, Error Handling & Deployment
- Public read-only analytical posture (`contains_personal_data=False`).
- Non-sensitive JSONL telemetry logged to gitignored `assistant/logs/validation.jsonl` (no questions, prompts, or secrets).
- Hard contract errors return HTTP `503`; unexpected errors return safe HTTP `500`.
- Runs inside the existing FastAPI + Next.js stack with zero new dependencies.
