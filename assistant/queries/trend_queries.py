"""Trend queries are intentionally disabled for POC-32 Track A.

The canonical dataset is a single cross-sectional synthetic snapshot
(observed_at=2026-12-13T00:00:00Z). Longitudinal trend and forecasting
requests are blocked by the scope guard rather than fabricated.
"""


def get_trend_unavailable_reason() -> str:
    return (
        "Temporal trend analysis and forecasting are not supported because POC-32 "
        "contains a single cross-sectional synthetic snapshot (2026-12-13T00:00:00Z) "
        "with no longitudinal time series."
    )
