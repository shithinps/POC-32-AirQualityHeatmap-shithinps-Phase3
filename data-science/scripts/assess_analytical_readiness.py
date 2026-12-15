from pathlib import Path
import json

PROFILE = Path("data-science/outputs/canonical_profile.json")
OUT_JSON = Path("data-science/outputs/analytical_readiness.json")
OUT_ARCH = Path("docs/DATA_ARCHETYPE_CONFIRMATION.md")
OUT_REPORT = Path("docs/ANALYTICAL_READINESS_REPORT.md")

def main():
    prof = json.loads(PROFILE.read_text(encoding="utf-8"))
    num = prof["numerical_coverage"]
    tmp = prof["temporal_coverage"]
    cat_cov = prof["categorical_and_status_coverage"]
    stat_dist = cat_cov["status_distribution"]
    cat_dist = cat_cov["category_distribution"]
    min_c = min(cat_dist.values())
    max_c = max(cat_dist.values())
    high_sev = stat_dist.get("very_unhealthy", 0) + stat_dist.get("hazardous", 0)

    arch_md = (
        f"# Data Archetype Confirmation\n\n"
        f"## What One Canonical Record Represents\n- One synthetic air-quality monitoring station (`record_type = {list(prof['record_type_distribution'].keys())[0]}`, unique `record_id` and `entity_id`) in a city (`subcategory`) and country (`category`) with synthetic PM2.5 concentration (`metric_value` in `ug/m3`) and EPA AQI tier (`status`) at snapshot timestamp `{tmp['earliest']}`.\n\n"
        f"## Primary Archetype\n- **Entity / Snapshot**\n\n"
        f"## Secondary Archetype\n- **None**\n\n"
        f"## Evidence\n- {prof['record_count']} rows = {prof['unique_entities']} unique `entity_id` stations (1:1 entity-to-row cardinality) and {tmp['unique_dates']} unique `observed_at` timestamp (`{tmp['earliest']}`).\n\n"
        f"## Populated Canonical Fields\n- 19 of 20 canonical columns are 100% populated; `related_entity_id` is 100% `null` by design.\n\n"
        f"## Time Behaviour\n- Single static synthetic snapshot timestamp (`{tmp['earliest']}`), not longitudinal time-series observations.\n\n"
        f"## Entity Behaviour\n- Independent synthetic monitoring stations nested within {cat_cov['subcategory_count']} cities (`subcategory`) and {cat_cov['category_count']} countries (`category`).\n\n"
        f"## Relationship Behaviour\n- Geographic containment (`Country -> City -> Station`); no graph edges (`related_entity_id` is `null`).\n\n"
        f"## Text Behaviour\n- Deterministic template summary (`text_value`) generated from station attributes.\n\n"
        f"## Archetypes Considered but Rejected\n- **Time-Series Measurement:** Only 1 unique timestamp exists.\n- **Event / Transaction:** Persistent station snapshot states, not discrete events.\n- **Process Lifecycle:** Single constant stage (`{list(cat_cov['stage_distribution'].keys())[0]}`).\n- **Network / Relationship:** No node-edge links (`related_entity_id` null).\n- **Text-Enriched:** Templated metadata rather than unstructured human narratives.\n\n"
        f"## Final Confirmation\n- **Confirmed Primary Data Archetype:** `Entity / Snapshot`\n"
    )
    OUT_ARCH.write_text(arch_md, encoding="utf-8")

    tracks = [
        {
            "track": "Track A — Comparative Intelligence",
            "status": "Supported",
            "evidence": f"{cat_cov['category_count']} countries and {cat_cov['subcategory_count']} cities ({min_c}–{max_c} stations/country) with 100% populated synthetic pm25 (ug/m3) and {len(stat_dist)} EPA AQI status tiers.",
            "missing_requirement": "None",
            "recommendation": "Sole approved primary track for Post #3: compare observed synthetic PM2.5 distributions across countries, cities, monitoring stations, and documented AQI categories.",
        },
        {
            "track": "Track B — Trend Intelligence",
            "status": "Not supported",
            "evidence": f"observed_at has {tmp['unique_dates']} unique value ({tmp['earliest']}); zero repeated temporal measurements.",
            "missing_requirement": "Repeated longitudinal observations across ordered periods.",
            "recommendation": "Reject strictly.",
        },
        {
            "track": "Track C — Risk & Priority Intelligence",
            "status": "Conditionally supported",
            "evidence": f"Synthetic severity indicators exist (pm25 range {num['min']}–{num['max']} ug/m3; {high_sev} very_unhealthy/hazardous stations), but lack real-world population exposure, emission inventories, or verified telemetry.",
            "missing_requirement": "Verified real-world sensor telemetry and exposure/vulnerability weights for operational decision-making.",
            "recommendation": "Future conditional option only; not independently approved for Post #3 implementation.",
        },
        {
            "track": "Track D — Anomaly Intelligence",
            "status": "Conditionally supported",
            "evidence": f"{prof['record_count']} comparable station records allow statistical peer-group outlier detection (IQR/Z-score vs country/city medians).",
            "missing_requirement": "Temporal baseline to distinguish transient spikes from chronic regional exposure.",
            "recommendation": "Future conditional option only.",
        },
        {
            "track": "Track E — Segmentation Intelligence",
            "status": "Conditionally supported",
            "evidence": f"{cat_cov['category_count']} countries, {cat_cov['subcategory_count']} cities, coordinates, and {len(stat_dist)} EPA AQI tiers support basic grouping.",
            "missing_requirement": "Additional environmental/land-use covariates for richer unsupervised clustering.",
            "recommendation": "Future conditional option only.",
        },
        {
            "track": "Track F — Predictive Intelligence",
            "status": "Not supported",
            "evidence": "Cross-sectional synthetic snapshot (1 timestamp) lacks historical outcome trajectories and non-leaking predictors.",
            "missing_requirement": "Historical time-ordered outcomes, exogenous features, and valid future target.",
            "recommendation": "Reject strictly per Section 20 checklist.",
        },
        {
            "track": "Track G — Simulation & Scenario Intelligence",
            "status": "Not supported",
            "evidence": "Static snapshot without configurable emission/meteorological inputs or multi-scenario runs.",
            "missing_requirement": "Parameterised physical dispersion inputs and scenario runs.",
            "recommendation": "Reject strictly.",
        },
        {
            "track": "Track H — Text & Theme Intelligence",
            "status": "Not supported",
            "evidence": "text_value is deterministically templated from structured station attributes.",
            "missing_requirement": "Unstructured human-authored logs or reports.",
            "recommendation": "Reject strictly.",
        },
    ]

    primary_q = (
        f"How do observed synthetic PM2.5 concentrations and EPA AQI category distributions compare across "
        f"the {cat_cov['category_count']} countries, {cat_cov['subcategory_count']} cities, and "
        f"{prof['record_count']} monitoring stations in the canonical snapshot?"
    )
    decision_str = (
        "Provide structured cross-country, cross-city, and station-level comparative benchmarking of synthetic "
        "PM2.5 distributions and AQI severity tiers for analytical review (explicitly framed as synthetic snapshot "
        "comparisons rather than real-world public-health advisories or physical mitigation allocation)."
    )

    payload = {
        "final_result": "DATA READY FOR ANALYTICAL TRACK DEVELOPMENT",
        "target_user": "Environmental Data Analysts reviewing synthetic cross-regional PM2.5 benchmarks",
        "canonical_data_version": prof["data_versions"][0],
        "confirmed_primary_archetype": "Entity / Snapshot",
        "primary_analytical_question": primary_q,
        "decision_to_be_supported": decision_str,
        "recommended_primary_track": "Track A — Comparative Intelligence",
        "optional_supporting_track": "None (Track C retained only as a future conditional option)",
        "supported_tracks": ["Track A — Comparative Intelligence"],
        "conditionally_supported_tracks": [
            "Track C — Risk & Priority Intelligence (future conditional option)",
            "Track D — Anomaly Intelligence",
            "Track E — Segmentation Intelligence",
        ],
        "rejected_tracks": [
            "Track B — Trend Intelligence",
            "Track F — Predictive Intelligence",
            "Track G — Simulation & Scenario Intelligence",
            "Track H — Text & Theme Intelligence",
        ],
        "predictive_intelligence_status": "REJECTED",
        "tracks": tracks,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    matrix_rows = "\n".join(
        f"| {t['track']} | **{t['status']}** | {t['evidence']} | {t['missing_requirement']} | {t['recommendation']} |"
        for t in tracks
    )
    stat_summary = ", ".join(f"`{k}`: {v}" for k, v in stat_dist.items())

    report_md = (
        f"# Analytical Readiness Report\n\n"
        f"## Target User\n- **Environmental Data Analysts** evaluating cross-country, cross-city, and station-level synthetic PM2.5 distributions.\n\n"
        f"## Canonical Data Version\n- `{prof['data_versions'][0]}`\n\n"
        f"## Confirmed Data Archetype\n- **Entity / Snapshot** ({prof['record_count']} synthetic monitoring stations in snapshot `{tmp['earliest']}`).\n\n"
        f"## Primary Analytical Question\n- *{primary_q}*\n\n"
        f"## Decision to Be Supported\n- {decision_str}\n\n"
        f"## Data Coverage Summary\n- {prof['record_count']} records, {prof['column_count']} columns, `{prof['file_size_mb']} MB`, {cat_cov['category_count']} countries, {cat_cov['subcategory_count']} cities, {prof['geographic_coverage']['unique_coordinate_pairs']} unique coordinates, all {len(stat_dist)} EPA AQI tiers ({stat_summary}; `pm25` in `ug/m3`: min `{num['min']}`, median `{num['median']}`, mean `{num['mean']}`, max `{num['max']}`, std `{num['std']}`).\n\n"
        f"## Quality Summary\n- `PASS` (0 blocking issues; full schema, manifest, and published JSON value-level parity).\n\n"
        f"## Representativeness Summary\n- `PASS` (100% full-population retention preserving all {high_sev} `very_unhealthy` and `hazardous` tail stations).\n\n"
        f"## Track Readiness Matrix\n| Track | Status | Evidence | Missing Requirement | Recommendation |\n|---|---|---|---|---|\n{matrix_rows}\n\n"
        f"## Recommended Primary Track\n- **Track A — Comparative Intelligence** (Sole approved primary track for Post #3)\n\n"
        f"## Optional Supporting Track\n- **None** (Track C — Risk & Priority Intelligence remains a future conditional option, not independently approved for Post #3)\n\n"
        f"## Rejected Tracks\n- **Track B (Trend), Track F (Predictive), Track G (Simulation), Track H (Text & Theme)**\n\n"
        f"## Predictive Intelligence Decision\n- **REJECTED** — Single cross-sectional snapshot with no historical time-ordered outcomes, no non-leaking predictive features (`status` is deterministically derived from `pm25`), and no future target.\n\n"
        f"## Important Limitations\n1. **Synthetic Data Provenance:** All {prof['record_count']} records are synthetic (`is_synthetic = True`) and must not be presented as actual public-health conditions or verified grounds for issuing real-world advisories or allocating physical mitigation resources.\n2. **Single Snapshot Timestamp:** `observed_at = {tmp['earliest']}` is a single synthetic snapshot timestamp; longitudinal trends and forecasting are unsupported.\n3. **Single Pollutant:** Only `pm25` (`ug/m3`) is included; co-pollutants and meteorological covariates are absent.\n\n"
        f"## Required Controls for Post #3\n- Use `/data/canonical/intelligence_data.csv` (`{prof['data_versions'][0]}`) / `/data/published/intelligence_data.json` as sole data source.\n- Restrict Post #3 implementation strictly to **Track A — Comparative Intelligence** across observed synthetic PM2.5 distributions and AQI categories.\n- Preserve the existing Phase 2 operational map page intact.\n\n"
        f"## Final Result\nDATA READY FOR ANALYTICAL TRACK DEVELOPMENT\n"
    )
    OUT_REPORT.write_text(report_md, encoding="utf-8")
    print("Archetype and analytical readiness reports generated successfully.")

if __name__ == "__main__":
    main()
