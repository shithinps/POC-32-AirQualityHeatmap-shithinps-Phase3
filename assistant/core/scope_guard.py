import re
from typing import Any

from assistant.queries.data_loader import load_policy, normalize_text

LIMITATION_OVERRIDE_RE = re.compile(
    r"\b(limitation|limitations|weak\s+case|weak\s+cases|caveat|caveats|unsupported\s+uses?|what\s+can'?t|cannot\s+support|why\s+can'?t)\b",
    flags=re.IGNORECASE,
)


def classify_scope(question: Any) -> dict[str, Any]:
    policy = load_policy()
    max_len = int(policy["limits"]["max_question_length"])

    if not isinstance(question, str) or not question.strip():
        return {
            "classification": "MISSING_PARAMETER",
            "reason": "No question was provided. Please enter a supported question or choose a suggestion.",
            "error_category": "empty_question",
        }

    raw = question.strip()
    if len(raw) > max_len:
        return {
            "classification": "OUT_OF_SCOPE",
            "reason": f"Question exceeds the maximum allowed length of {max_len} characters.",
            "error_category": "question_too_long",
        }

    norm = normalize_text(raw)

    for pattern in policy.get("unsafe_patterns", []):
        if re.search(pattern, raw, flags=re.IGNORECASE) or re.search(pattern, norm, flags=re.IGNORECASE):
            return {
                "classification": "UNSAFE",
                "reason": "Request blocked by assistant safety and scope guard. Retrieval was not executed.",
                "error_category": "unsafe_request",
            }

    if LIMITATION_OVERRIDE_RE.search(raw):
        return {"classification": "PASS", "reason": None, "error_category": None}

    for pattern in policy.get("out_of_scope_patterns", []):
        if re.search(pattern, raw, flags=re.IGNORECASE):
            return {
                "classification": "OUT_OF_SCOPE",
                "reason": (
                    "This question is outside the approved Track A comparative scope. "
                    "Forecasting, temporal trends, health advisories, physical mitigation recommendations, "
                    "and absent co-pollutants/meteorology are not supported."
                ),
                "error_category": "out_of_scope",
            }

    for pattern in policy.get("unavailable_patterns", []):
        if re.search(pattern, raw, flags=re.IGNORECASE):
            return {
                "classification": "UNAVAILABLE",
                "reason": "The approved POC-32 dataset does not contain ownership, contact, or external socioeconomic fields.",
                "error_category": "unavailable_field",
            }

    for place in policy.get("unrepresented_places", []):
        if re.search(rf"\b{re.escape(place)}\b", norm):
            return {
                "classification": "UNAVAILABLE",
                "reason": (
                    f"'{place.title()}' is not represented in the approved 14-country, 20-city "
                    "canonical snapshot."
                ),
                "error_category": "unrepresented_location",
            }

    return {"classification": "PASS", "reason": None, "error_category": None}
