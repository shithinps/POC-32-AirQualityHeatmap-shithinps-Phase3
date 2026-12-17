from typing import Any, Callable

from assistant.queries.comparison_queries import compare_groups
from assistant.queries.data_loader import AssistantDataRepository, load_query_catalog
from assistant.queries.evidence_queries import explain_result
from assistant.queries.result_queries import get_ranking
from assistant.queries.summary_queries import (
    explain_limitation,
    explain_method,
    get_data_freshness,
    get_summary,
)
from assistant.queries.track_specific_queries import (
    explain_sample_weight,
    get_aqi_distribution,
)

QUERY_HANDLERS: dict[str, Callable[[AssistantDataRepository, dict[str, Any]], dict[str, Any]]] = {
    "get_summary": get_summary,
    "get_ranking": get_ranking,
    "compare_groups": compare_groups,
    "get_aqi_distribution": get_aqi_distribution,
    "explain_sample_weight": explain_sample_weight,
    "explain_result": explain_result,
    "explain_method": explain_method,
    "explain_limitation": explain_limitation,
    "get_data_freshness": get_data_freshness,
}


def route_query(intent: str, parameters: dict[str, Any], repo: AssistantDataRepository) -> dict[str, Any]:
    catalog = load_query_catalog()["intents"]
    if intent not in catalog:
        raise ValueError(f"Unapproved intent '{intent}'")
    fn_name = catalog[intent]["query_function"]
    handler = QUERY_HANDLERS.get(fn_name)
    if handler is None:
        raise ValueError(f"No registered deterministic handler for '{fn_name}'")
    return handler(repo, parameters)
