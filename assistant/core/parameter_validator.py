import re
from typing import Any

from assistant.queries.data_loader import load_policy, load_query_catalog


class ParameterValidationError(ValueError):
    """Raised when intent parameters violate query_catalog.json constraints."""


def validate_parameters(intent: str, raw_params: dict[str, Any] | None) -> tuple[dict[str, Any], list[str]]:
    catalog = load_query_catalog()["intents"]
    if intent not in catalog:
        raise ParameterValidationError(f"Intent '{intent}' is not in the approved query catalog.")

    spec = catalog[intent].get("allowed_parameters", {})
    params = dict(raw_params or {})
    cleaned: dict[str, Any] = {}
    notes: list[str] = []
    max_cap = int(load_policy()["limits"]["max_returned_results"])

    for key in params:
        if key not in spec:
            raise ParameterValidationError(f"Parameter '{key}' is not allowed for intent '{intent}'.")

    for name, rules in spec.items():
        val = params.get(name)
        if val is None or val == "":
            if rules.get("required"):
                raise ParameterValidationError(f"Missing required parameter '{name}'.")
            if "default" in rules:
                cleaned[name] = rules["default"]
            continue

        ptype = rules.get("type")
        if ptype == "integer":
            if isinstance(val, bool) or not isinstance(val, int):
                raise ParameterValidationError(f"Parameter '{name}' must be an integer.")
            lo = int(rules.get("minimum", 1))
            hi = min(int(rules.get("maximum", max_cap)), max_cap)
            if val < lo:
                cleaned[name] = lo
                notes.append(f"Adjusted {name} up to minimum {lo}.")
            elif val > hi:
                cleaned[name] = hi
                notes.append(f"Capped {name} at maximum allowed {hi}.")
            else:
                cleaned[name] = val

        elif ptype == "string":
            if not isinstance(val, str):
                raise ParameterValidationError(f"Parameter '{name}' must be a string.")
            val_s = val.strip()
            allowed = rules.get("allowed_values")
            if allowed and val_s not in allowed:
                raise ParameterValidationError(f"Unsupported value '{val_s}' for '{name}'.")
            pattern = rules.get("pattern")
            if pattern and not re.match(pattern, val_s):
                raise ParameterValidationError(f"Parameter '{name}' does not match required pattern.")
            cleaned[name] = val_s

    if intent == "explain_result" and not cleaned.get("result_id") and not cleaned.get("record_id"):
        raise ParameterValidationError("Provide either result_id (RES-XXXX) or record_id (AQ-XXXXX).")

    return cleaned, notes
