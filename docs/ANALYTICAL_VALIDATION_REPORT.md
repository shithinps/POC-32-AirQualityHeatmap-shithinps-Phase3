# Analytical Validation Report

## Approved Track
- **Track A — Comparative Intelligence** (`data_version = 1.0.0`, `method_version = 1.0.0`)

## Baseline & Validation Approach
- Benchmarked against global record-weighted mean (`78.7 ug_m3`), global median (`72.75 ug_m3`), and equal-weighted 14-country mean (`69.49 ug_m3`). Validated on all 1,800 canonical records via independent recalculation, minimum group size (`>= 5`), ranking stability, and weak-case review.

## Metrics & Results
- **Independent Recalculation Mismatches:** `0` (100% match across all 14 countries and 20 cities).
- **Minimum Group Size (`>= 5`):** `PASS` (min country `n = 79`, min city `n = 79`).
- **Spearman Rank Correlation (Mean vs Median):** `1.0` (max rank shift = `0`).
- **Spearman Rank Correlation (Mean vs 10% Trimmed Mean):** `0.9956`.
- **Output Contract Schema Errors:** `0` across `45` results.
- **Weak Cases Reviewed:** `5` documented in `/docs/WEAK_CASE_AND_LIMITATION_REVIEW.md`.

## Final Validation Result
PASS
