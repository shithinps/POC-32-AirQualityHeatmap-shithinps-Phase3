# Assistant Suitability Assessment

- **Project:** POC-32 — Air Quality Heatmap
- **Approved Track:** Track A — Comparative Intelligence
- **Data Version:** `1.0.0` | **Method Version:** `1.0.0`
- **Snapshot Generated At:** `2026-12-17T02:23:38Z` (synthetic cross-sectional snapshot `2026-12-13T00:00:00Z`)

## Target User
Data analysts, reviewers, and project stakeholders evaluating cross-country, cross-city, and extreme-station comparative benchmarks on the `/data-intelligence` page.

## Existing Operational and Intelligence Experience
- Operational view (`/`) provides the interactive MapLibre GL air-quality heatmap, country filter, CSV export, and station dossier.
- Data Intelligence view (`/data-intelligence`) surfaces validated Post #3 Track A outputs via 6 summary KPI cards, 4 comparative tabs (countries, cities, AQI tiers including absent `hazardous`, station extremes), key findings, filterable/paginated results table (`RES-0001`–`RES-0045`), evidence drawer, methodology traceability, and weak-case limitations.

## User Questions Not Solved Conveniently Today
While tabs and filters isolate single tables, stakeholders frequently ask direct cross-cutting comparative questions (e.g., comparing two arbitrary countries/cities such as Egypt vs Australia or São Paulo vs Tokyo, explaining India's mass-share paradox across both count and mean rank, or inspecting evidence for a specific `RES-XXXX` / `AQ-XXXXX` identifier) without manually cross-referencing multiple tables and footnotes.

## Suitability Gate Review

| Question | Assessment | Approval Evidence |
| --- | --- | --- |
| Is there a real user who benefits from natural-language interaction? | Yes | Reviewers and analysts comparing pairs, rankings, AQI tiers, mass share, and record evidence |
| Are there at least five meaningful supported questions? | Yes (8 cataloged) | `docs/SUPPORTED_QUESTION_CATALOG.md` |
| Can each answer be grounded in deterministic data or intelligence outputs? | Yes | 9 deterministic query handlers over approved Post #3 JSONs and bounded `AQ-XXXXX` lookup |
| Can evidence be shown to the user? | Yes | Structured `evidence_references` with clickable `RES-XXXX` deep-links into `EvidencePanel` |
| Can unsupported questions be refused safely? | Yes | 6-outcome `scope_guard.py` + policy regexes blocking forecasts, health advice, mitigation, co-pollutants, injections |
| Does the assistant add value beyond filters and tables? | Yes | Synthesizes cross-table comparisons, paradox explanations, and direct ID lookups with inline limitations |
| Can the assistant be deployed without exposing restricted data? | Yes | Synthetic dataset (`contains_personal_data=False`), no unrestricted CSV dump, read-only bounded limits |
| Is an LLM genuinely required? | No | Questions map reliably to a bounded 9-intent catalog; templated composition guarantees exact numeric fidelity |

## Proposed Supported Questions
1. **Highest country PM2.5 mean** — `Which country has the highest synthetic average PM2.5 concentration?` (`get_ranking`)
2. **Highest & lowest cities** — `Which represented cities have the highest and lowest comparative averages?` (`get_ranking`)
3. **AQI category distribution** — `How are the five populated AQI categories distributed?` (`get_aqi_distribution`)
4. **India mass-share paradox** — `Why does India contribute a larger share of total PM2.5 mass despite not having the highest country mean?` (`explain_sample_weight`)
5. **Evidence for RES-0001** — `What evidence supports RES-0001?` (`explain_result`)
6. **Dataset limitations** — `What are the limitations of this synthetic dataset?` (`explain_limitation`)
7. **Compare Egypt vs Australia** — `Compare Egypt and Australia` (`compare_groups`)
8. **Data versions & freshness** — `What are the current data and method versions and freshness status?` (`get_data_freshness`)

## Deterministic Retrieval Mapping
Every supported question maps through `assistant/config/query_catalog.json` to one registered handler in `assistant/core/query_router.py` reading validated Post #3 outputs (`intelligence_summary.json`, `intelligence_results.json`, `validation_metrics.json`, `track_a_detailed_analysis.json`, `weak_case_review.json`), `data/manifest.json`, and bounded single-record lookup on `data/canonical/intelligence_data.csv` for `AQ-XXXXX` queries.

## Evidence Availability
All 45 validated results (`RES-0001`–`RES-0045`) expose `group_key`, `record_id`/`entity_id`, supporting factors, `data_version`, `method_version`, `quality_status`, and `limitation`. Every assistant answer attaches up to 10 evidence references before rendering.

## Security and Privacy
- Dataset is fully synthetic (`contains_synthetic_data=True`, `contains_personal_data=False`).
- No API keys, secrets, environment variables, or arbitrary SQL/file paths are exposed.
- Browser storage is unused (stateless default; session context restricted to in-memory `last_intent`, `last_result_id`, `last_group_key`).
- Runtime validation logs (`assistant/logs/validation.jsonl`) are gitignored and exclude raw user questions and evidence records.

## Deployment Feasibility
Reuses the existing FastAPI (`main.py`) and Next.js 15 (`frontend/`) stack with zero new Python or npm dependencies and zero external LLM API latency, cost, or outage risk.

## Value Beyond Filters and Tables
- One-click pairwise comparisons with pre-validated absolute spread calculations.
- Plain-language explanation of WC-01 (India mass share 32.93% vs mean rank #3).
- Instant `RES-XXXX` drawer deep-linking and explicit absent-tier (`hazardous`, conditional) surfacing.
- Automated refusal of unsafe and out-of-scope asks with supported alternatives.

## Deterministic Versus LLM Decision
**Decision: Deterministic (Mode A) — LLM Disabled.**
All approved Track A questions fit a stable 9-intent catalog, require exact numeric precision (100.0% achieved), and carry zero need for open-ended prose generation. `assistant/prompts/grounded_explanation_prompt.md` is retained strictly as an unused contract artifact for future auditability.

## Approved Assistant Mode
**Mode A — Deterministic Guided Assistant** (`llm_enabled=false`)

## Skip Rationale, If Applicable
Not applicable — assistant meets all suitability criteria with 8 cataloged suggested questions across 9 approved deterministic intents.

## Result
DETERMINISTIC ASSISTANT SUITABLE — LLM NOT REQUIRED
