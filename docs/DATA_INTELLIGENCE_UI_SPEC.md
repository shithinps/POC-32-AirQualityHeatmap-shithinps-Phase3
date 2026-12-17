# Data Intelligence UI Specification
- **Routes & Nav:** Operational view preserved at `/`; new route at `/data-intelligence`; `Topbar.tsx` provides active-state links for both.
- **Component Hierarchy:** `Topbar` -> `IntelligenceHeader` + `DataFreshnessBadge` -> `IntelligenceSummaryCards` (6 cards; top country `egypt` `154.55`, top city `new_delhi` `185.65`) -> `PrimaryIntelligenceView` (4 tabs) -> `KeyFindingsPanel` -> `IntelligenceFilters` + `PriorityOrExceptionTable` -> `EvidencePanel` (dialog drawer, Escape/backdrop close) -> `MethodologyPanel` -> `LimitationsPanel`.
- **States:** Loading skeletons (`page-loading`, `results-loading`), safe error + retry (`page-error`, `results-error`), empty + Clear Filters (`results-empty`), stale banner (`stale-banner`).
- **Responsive & A11y:** Responsive Tailwind grids (`390x844` to `1440x900`), `overflow-x-auto` tables, semantic landmarks, `tablist`/`tab`/`tabpanel`/`dialog`/`alert` roles, labeled controls, focus-visible rings.
- **Screenshots:**
  - `docs/screenshots/operational_desktop.png` (PRESENT)
  - `docs/screenshots/data_intelligence_desktop.png` (PRESENT)
  - `docs/screenshots/evidence_panel_desktop.png` (PRESENT)
  - `docs/screenshots/data_intelligence_mobile.png` (PRESENT)
