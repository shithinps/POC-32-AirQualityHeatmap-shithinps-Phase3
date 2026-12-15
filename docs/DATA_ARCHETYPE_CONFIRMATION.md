# Data Archetype Confirmation

## What One Canonical Record Represents
- One synthetic air-quality monitoring station (`record_type = measurement`, unique `record_id` and `entity_id`) in a city (`subcategory`) and country (`category`) with synthetic PM2.5 concentration (`metric_value` in `ug/m3`) and EPA AQI tier (`status`) at snapshot timestamp `2026-12-13T00:00:00+00:00`.

## Primary Archetype
- **Entity / Snapshot**

## Secondary Archetype
- **None**

## Evidence
- 1800 rows = 1800 unique `entity_id` stations (1:1 entity-to-row cardinality) and 1 unique `observed_at` timestamp (`2026-12-13T00:00:00+00:00`).

## Populated Canonical Fields
- 19 of 20 canonical columns are 100% populated; `related_entity_id` is 100% `null` by design.

## Time Behaviour
- Single static synthetic snapshot timestamp (`2026-12-13T00:00:00+00:00`), not longitudinal time-series observations.

## Entity Behaviour
- Independent synthetic monitoring stations nested within 20 cities (`subcategory`) and 14 countries (`category`).

## Relationship Behaviour
- Geographic containment (`Country -> City -> Station`); no graph edges (`related_entity_id` is `null`).

## Text Behaviour
- Deterministic template summary (`text_value`) generated from station attributes.

## Archetypes Considered but Rejected
- **Time-Series Measurement:** Only 1 unique timestamp exists.
- **Event / Transaction:** Persistent station snapshot states, not discrete events.
- **Process Lifecycle:** Single constant stage (`active_monitoring`).
- **Network / Relationship:** No node-edge links (`related_entity_id` null).
- **Text-Enriched:** Templated metadata rather than unstructured human narratives.

## Final Confirmation
- **Confirmed Primary Data Archetype:** `Entity / Snapshot`
