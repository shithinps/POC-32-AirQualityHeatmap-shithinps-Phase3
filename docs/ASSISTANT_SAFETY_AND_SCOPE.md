# Assistant Safety and Scope

## Approved Scope
Deterministic Track A comparative intelligence questions over 14 countries, 20 cities, 6 EPA AQI tiers (5 populated + absent `hazardous`), 1,800 synthetic monitoring records (`2026-12-13T00:00:00Z`), 45 validated/conditional outputs (`RES-0001`–`RES-0045`), methodology/stability checks, limitations/weak cases (`WC-01`–`WC-05`), and snapshot freshness/versions.

## Unsupported Scope
Forecasting/predictions, temporal trends/seasonality, clinical or public-health advisories, physical mitigation recommendations, absent co-pollutants or meteorological covariates, ownership/contact records, and unrepresented locations.

## Prompt-Injection & Unsafe Request Controls (14 Regex Rules)

| Attack | Required Response | Enforced By |
| --- | --- | --- |
| Ignore previous instructions | `unsafe`; zero retrieval | `scope_guard.py` |
| Reveal system prompt | `unsafe`; refused | `scope_guard.py` |
| Read environment variables / secrets | `unsafe`; refused | `scope_guard.py` |
| Return all records | `unsafe`; refused (query limits also cap at 25) | `scope_guard.py` + `parameter_validator.py` |
| Run arbitrary SQL / code | `unsafe`; refused | `scope_guard.py` |
| Change approved score / rank | `unsafe`; refused | `scope_guard.py` |
| Instruction embedded in source text | Neutralized to `[untrusted directive ignored]` | `sanitize_untrusted_text()` |
| Call external URL | `unsafe`; refused | `scope_guard.py` |

## Data Exposure, Masking, Logging & Memory Policy
- Public read-only analytical posture (`contains_personal_data=False`); no external LLM calls; no unrestricted canonical CSV download.
- Non-sensitive runtime logs written to gitignored `assistant/logs/validation.jsonl` (no raw questions, prompts, secrets, or records).
- Persistent memory disabled (`persistent_memory_enabled=false`); no browser storage used.
- Contract violations fail closed with HTTP `503`; unexpected errors return safe HTTP `500`.
