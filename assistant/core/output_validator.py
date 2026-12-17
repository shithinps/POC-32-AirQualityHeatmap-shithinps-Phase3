import re
from typing import Any

from assistant.queries.data_loader import load_policy

ALLOWED_STATUSES = {
    "answered",
    "missing_parameter",
    "ambiguous",
    "unsupported",
    "unsafe",
    "unavailable",
    "error",
}
REQUIRED_KEYS = {
    "answer_id",
    "status",
    "intent",
    "answer",
    "evidence_references",
    "key_values",
    "metadata",
    "limitation",
    "suggested_follow_ups",
}
STRIP_PATTERNS = [
    re.compile(r"\b(?:RES|AQ|WC|ANS)-[A-Z0-9]+\b", flags=re.IGNORECASE),
    re.compile(r"\b\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}Z)?\b"),
    re.compile(r"\bv?\d+\.\d+\.\d+\b"),
]
NUM_RE = re.compile(r"(?<![A-Za-z_])\d+(?:,\d{3})*(?:\.\d+)?(?![A-Za-z_])")


def _collect_numbers(obj: Any, out: set[float]) -> None:
    if isinstance(obj, bool) or obj is None:
        return
    if isinstance(obj, (int, float)):
        out.add(float(obj))
    elif isinstance(obj, str):
        cleaned = obj
        for pat in STRIP_PATTERNS:
            cleaned = pat.sub(" ", cleaned)
        for m in NUM_RE.findall(cleaned):
            try:
                out.add(float(m.replace(",", "")))
            except ValueError:
                pass
    elif isinstance(obj, list):
        for item in obj:
            _collect_numbers(item, out)
    elif isinstance(obj, dict):
        for v in obj.values():
            _collect_numbers(v, out)


def extract_numbers(text: str) -> list[float]:
    cleaned = text
    for pat in STRIP_PATTERNS:
        cleaned = pat.sub(" ", cleaned)
    return [float(m.replace(",", "")) for m in NUM_RE.findall(cleaned)]


def validate_response(response: dict[str, Any], evidence_package: dict[str, Any] | None = None) -> tuple[bool, list[str]]:
    errors: list[str] = []
    limits = load_policy()["limits"]

    missing = REQUIRED_KEYS - set(response.keys())
    if missing:
        errors.append(f"Missing required response keys: {sorted(missing)}")
    if response.get("status") not in ALLOWED_STATUSES:
        errors.append(f"Unsupported status: {response.get('status')}")
    if not isinstance(response.get("answer"), str) or not response["answer"].strip():
        errors.append("Answer must be a non-empty string")
    if not isinstance(response.get("limitation"), str) or not response["limitation"].strip():
        errors.append("Limitation must be a non-empty string")
    if len(response.get("evidence_references") or []) > int(limits["max_evidence_references"]):
        errors.append("evidence_references exceeds max limit")
    if len(response.get("suggested_follow_ups") or []) > int(limits["max_suggested_follow_ups"]):
        errors.append("suggested_follow_ups exceeds max limit")

    meta = response.get("metadata") or {}
    for field in ("data_version", "method_version"):
        if not meta.get(field):
            errors.append(f"metadata.{field} is required")

    if response.get("status") == "answered" and evidence_package is not None:
        if not response.get("evidence_references"):
            errors.append("Answered response must include at least one evidence reference")
        allowed_nums: set[float] = set()
        _collect_numbers(evidence_package.get("answer_data"), allowed_nums)
        _collect_numbers(evidence_package.get("evidence"), allowed_nums)
        _collect_numbers(evidence_package.get("parameters"), allowed_nums)
        _collect_numbers(evidence_package.get("metadata"), allowed_nums)
        _collect_numbers(evidence_package.get("limitation"), allowed_nums)
        allowed_nums.update({0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 10.0, 14.0, 20.0, 25.0, 1800.0})

        for num in extract_numbers(response["answer"]):
            if not any(abs(num - ref) < 1e-4 for ref in allowed_nums):
                errors.append(f"Numeric fidelity violation: {num} not found in evidence package")

        for kv in response.get("key_values") or []:
            val = kv.get("value")
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                if not any(abs(float(val) - ref) < 1e-4 for ref in allowed_nums):
                    errors.append(f"Key value fidelity violation: {kv.get('name')}={val}")

    return len(errors) == 0, errors
