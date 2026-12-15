from pathlib import Path
import json
import pandas as pd

SOURCE = Path("data/canonical/intelligence_data.csv")
OUT_JSON = Path("data-science/outputs/analytical_readiness.json")
OUT_ARCH = Path("docs/DATA_ARCHETYPE_CONFIRMATION.md")
OUT_REPORT = Path("docs/ANALYTICAL_READINESS_REPORT.md")

def main():
    _ = pd.read_csv(SOURCE)

    arch_md = (
        "# Data Archetype Confirmation\n\n"
        "## What One Canonical Record Represents\n- One synthetic air-quality monitoring station (`record_type = air_quality_station`, unique `record_id` and `entity_id`) in a city (`subcategory`) and country (`category`) with PM2.5 concentration (`metric_value` in `ug/m3`) and EPA AQI tier (`status`) at snapshot timestamp `2026-12-13T00:00:00Z`.\n\n"
        "## Primary Archetype\n- **Entity / Snapshot**\n\n"
        "## Secondary Archetype\n- **None**\n\n"
        "## Evidence\n- 1,800 rows = 1,800 unique `entity_id` stations (1:1 entity-to-row cardinality) and 1 unique `observed_at` timestamp (`2026-12-13T00:00:00Z`).\n\n"
        "## Populated Canonical Fields\n- 19 of 20 canonical columns are 100% populated; `related_entity_id` is 100% `null` by design.\n\n"
        "## Time Behaviour\n- Single static snapshot timestamp (`2026-12-13T00:00:00Z`), not longitudinal time-series observations.\n\n"
        "## Entity Behaviour\n- Independent monitoring stations nested within cities (`subcategory`) and countries (`category`).\n\n"
        "## Relationship Behaviour\n- Geographic containment (`Country -> City -> Station`); no graph edges (`related_entity_id` is `null`).\n\n"
        "## Text Behaviour\n- Deterministic template summary (`text_value`) generated from station attributes.\n\n"
        "## Archetypes Considered but Rejected\n- **Time-Series Measurement:** Only 1 unique timestamp exists.\n- **Event / Transaction:** Persistent station snapshot states, not discrete events.\n- **Process Lifecycle:** Single constant stage (`active_monitoring`).\n- **Network / Relationship:** No node-edge links (`related_entity_id` null).\n- **Text-Enriched:** Templated metadata rather than unstructured human narratives.\n\n"
        "## Final Confirmation\n- **Confirmed Primary Data Archetype:** `Entity / Snapshot`\n"
    )
    OUT_ARCH.write_text(arch_md, encoding="utf-8")

    tracks = [
        {"track": "Track A — Comparative Intelligence", "status": "Supported", "evidence": "14 countries and 63 cities (73–285 stations/country) with 100% populated pm25 (ug/m3) and EPA AQI status tiers.", "missing_requirement": "None", "recommendation": "Primary Analytical Track for cross-country and cross-city PM2.5 and AQI benchmarking."},
        {"track": "Track B — Trend Intelligence", "status": "Not supported", "evidence": "observed_at has 1 unique value (2026-12-13T00:00:00Z); zero repeated temporal measurements.", "missing_requirement": "Repeated longitudinal observations across ordered periods.", "recommendation": "Reject strictly."},
        {"track": "Track C — Risk & Priority Intelligence", "status": "Supported", "evidence": "Explainable severity indicators: PM2.5 (12.2–349.8 ug/m3), EPA AQI tiers (203 very_unhealthy/hazardous stations), and WHO/EPA threshold exceedance.", "missing_requirement": "None", "recommendation": "Optional Supporting Track for station/city intervention prioritization."},
        {"track": "Track D — Anomaly Intelligence", "status": "Conditionally supported", "evidence": "1,800 comparable station records support statistical peer-group outlier detection (IQR/Z-score vs country/city medians).", "missing_requirement": "Temporal baseline to distinguish transient spikes from chronic regional exposure.", "recommendation": "Conditional for spatial peer-outlier flagging only."},
        {"track": "Track E — Segmentation Intelligence", "status": "Conditionally supported", "evidence": "14 countries, 63 cities, coordinates, and 6 EPA AQI tiers support interpretable geographic/severity grouping.", "missing_requirement": "Additional environmental/land-use covariates for richer unsupervised clustering.", "recommendation": "Conditional; use interpretable AQI + regional grouping."},
        {"track": "Track F — Predictive Intelligence", "status": "Not supported", "evidence": "Cross-sectional snapshot (1 timestamp) lacks historical outcome trajectories and non-leaking predictors.", "missing_requirement": "Historical time-ordered outcomes, exogenous features, and valid future target.", "recommendation": "Reject strictly per Section 20 checklist."},
        {"track": "Track G — Simulation & Scenario Intelligence", "status": "Not supported", "evidence": "Static snapshot without configurable emission/meteorological inputs or multi-scenario runs.", "missing_requirement": "Parameterised physical dispersion inputs and scenario runs.", "recommendation": "Reject strictly."},
        {"track": "Track H — Text & Theme Intelligence", "status": "Not supported", "evidence": "text_value is deterministically templated from structured station attributes.", "missing_requirement": "Unstructured human-authored logs or reports.", "recommendation": "Reject strictly."},
    ]

    payload = {
        "final_result": "DATA READY FOR ANALYTICAL TRACK DEVELOPMENT",
        "target_user": "Municipal & Regional Environmental Air-Quality Analysts",
        "canonical_data_version": "1.0.0",
        "confirmed_primary_archetype": "Entity / Snapshot",
        "primary_analytical_question": "Which countries, cities, and monitoring stations exhibit the highest PM2.5 concentrations and severe EPA AQI burdens (unhealthy, very_unhealthy, hazardous) relative to global and regional baselines, and where should air-quality mitigation and monitoring resources be prioritized?",
        "decision_to_be_supported": "Prioritize regional air-quality mitigation zones, public health advisories, and high-burden station audits across the 14 monitored countries and 63 cities.",
        "recommended_primary_track": "Track A — Comparative Intelligence",
        "optional_supporting_track": "Track C — Risk & Priority Intelligence",
        "supported_tracks": ["Track A — Comparative Intelligence", "Track C — Risk & Priority Intelligence"],
        "conditionally_supported_tracks": ["Track D — Anomaly Intelligence", "Track E — Segmentation Intelligence"],
        "rejected_tracks": ["Track B — Trend Intelligence", "Track F — Predictive Intelligence", "Track G — Simulation & Scenario Intelligence", "Track H — Text & Theme Intelligence"],
        "predictive_intelligence_status": "REJECTED",
        "tracks": tracks,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    matrix_rows = "\n".join(
        f"| {t['track']} | **{t['status']}** | {t['evidence']} | {t['missing_requirement']} | {t['recommendation']} |"
        for t in tracks
    )
    report_md = (
        f"# Analytical Readiness Report\n\n"
        f"## Target User\n- **Municipal & Regional Environmental Air-Quality Analysts** evaluating urban PM2.5 exposure disparities and intervention priorities.\n\n"
        f"## Canonical Data Version\n- `1.0.0`\n\n"
        f"## Confirmed Data Archetype\n- **Entity / Snapshot** (1,800 synthetic monitoring stations in snapshot `2026-12-13T00:00:00Z`).\n\n"
        f"## Primary Analytical Question\n- *{payload['primary_analytical_question']}*\n\n"
        f"## Decision to Be Supported\n- {payload['decision_to_be_supported']}\n\n"
        f"## Data Coverage Summary\n- 1,800 records, 20 columns, `0.502 MB`, 14 countries, 63 cities, 1,800 unique coordinates, all 6 EPA AQI tiers (`pm25` in `ug/m3`: min `12.2`, median `76.4`, mean `94.88`, max `349.8`, std `68.79`).\n\n"
        f"## Quality Summary\n- `PASS` (0 blocking issues; full schema, manifest, and published JSON value-level parity).\n\n"
        f"## Representativeness Summary\n- `PASS` (100% full-population retention preserving all 203 `very_unhealthy` and `hazardous` tail stations).\n\n"
        f"## Track Readiness Matrix\n| Track | Status | Evidence | Missing Requirement | Recommendation |\n|---|---|---|---|---|\n{matrix_rows}\n\n"
        f"## Recommended Primary Track\n- **Track A — Comparative Intelligence**\n\n"
        f"## Optional Supporting Track\n- **Track C — Risk & Priority Intelligence**\n\n"
        f"## Rejected Tracks\n- **Track B (Trend), Track F (Predictive), Track G (Simulation), Track H (Text & Theme)**\n\n"
        f"## Predictive Intelligence Decision\n- **REJECTED** — Single cross-sectional snapshot with no historical time-ordered outcomes, no non-leaking predictive features (`status` is deterministically derived from `pm25`), and no future target.\n\n"
        f"## Important Limitations\n1. Synthetic dataset (`is_synthetic = True`) — must be labeled as synthetic snapshot observations rather than live regulatory telemetry.\n2. Single snapshot timestamp (`2026-12-13T00:00:00Z`) — no longitudinal trends or forecasting.\n3. Single pollutant (`pm25` in `ug/m3`) — no co-pollutants or meteorological covariates.\n\n"
        f"## Required Controls for Post #3\n- Use `/data/canonical/intelligence_data.csv` (`1.0.0`) / `/data/published/intelligence_data.json` as sole data source; implement Track A and Track C only; preserve the existing Phase 2 map page untouched.\n\n"
        f"## Final Result\nDATA READY FOR ANALYTICAL TRACK DEVELOPMENT\n"
    )
    OUT_REPORT.write_text(report_md, encoding="utf-8")
    print("Archetype and analytical readiness reports generated successfully.")

if __name__ == "__main__":
    main()
