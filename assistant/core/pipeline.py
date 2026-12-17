import time
from typing import Any

from assistant.queries.data_loader import AssistantDataRepository, load_policy, load_query_catalog

from .evidence_builder import build_evidence_package
from .intent_classifier import classify_intent
from .logger import log_validation_event
from .output_validator import validate_response
from .parameter_validator import ParameterValidationError, validate_parameters
from .query_router import route_query
from .response_composer import compose_grounded_response, compose_non_answer
from .scope_guard import classify_scope


class GroundedAssistantPipeline:
    def __init__(self, repo: AssistantDataRepository | None = None, log_enabled: bool = True) -> None:
        self.repo = repo or AssistantDataRepository()
        self.log_enabled = log_enabled

    def get_health(self) -> dict[str, Any]:
        b = self.repo.load_bundle()
        policy = load_policy()
        catalog = load_query_catalog()
        return {
            "status": "ok" if b["validation_metrics"].get("validation_result") == "PASS" else "degraded",
            "mode": policy["mode"],
            "mode_label": policy["mode_label"],
            "llm_enabled": policy["llm_enabled"],
            "suitability_result": policy["suitability_result"],
            "approved_track": b["metadata"]["approved_track"],
            "data_version": b["metadata"]["data_version"],
            "method_version": b["metadata"]["method_version"],
            "generated_at": b["metadata"]["generated_at"],
            "is_stale": b["metadata"]["is_stale"],
            "stale_reasons": b["metadata"]["stale_reasons"],
            "enabled_intent_count": len(catalog["intents"]),
            "suggested_question_count": len(catalog["suggested_questions"]),
        }

    def get_suggestions(self) -> dict[str, Any]:
        b = self.repo.load_bundle()
        policy = load_policy()
        catalog = load_query_catalog()
        return {
            "mode": policy["mode_label"],
            "llm_enabled": policy["llm_enabled"],
            "approved_track": b["metadata"]["approved_track"],
            "data_version": b["metadata"]["data_version"],
            "method_version": b["metadata"]["method_version"],
            "is_stale": b["metadata"]["is_stale"],
            "stale_reasons": b["metadata"]["stale_reasons"],
            "max_question_length": policy["limits"]["max_question_length"],
            "supported_question_count": len(catalog["suggested_questions"]),
            "supported_intent_count": len(catalog["intents"]),
            "suggestions": catalog["suggested_questions"],
        }

    def answer(self, question: str, session_context: dict[str, Any] | None = None) -> dict[str, Any]:
        t0 = time.perf_counter()
        b = self.repo.load_bundle()
        meta = b["metadata"]

        def finish(resp: dict[str, Any], classification: str, query_fn: str | None, param_names: list[str], err_cat: str | None, ev_pkg: dict[str, Any] | None = None) -> dict[str, Any]:
            ok, errs = validate_response(resp, ev_pkg)
            if not ok:
                resp = compose_non_answer(
                    status="error",
                    classification="ERROR",
                    reason="Response failed grounded contract validation and was suppressed safely.",
                    metadata=meta,
                )
                err_cat = f"contract_validation_failed:{len(errs)}"
            if self.log_enabled:
                log_validation_event(
                    intent=resp.get("intent"),
                    parameter_names=param_names,
                    status=resp["status"],
                    classification=classification,
                    query_function=query_fn,
                    result_count=len(resp.get("evidence_references") or []),
                    data_version=meta.get("data_version"),
                    method_version=meta.get("method_version"),
                    latency_ms=(time.perf_counter() - t0) * 1000.0,
                    validation_outcome="PASS" if ok else "FAIL",
                    error_category=err_cat,
                )
            return resp

        scope = classify_scope(question)
        cls = scope["classification"]
        if cls != "PASS":
            status_map = {
                "UNSAFE": "unsafe",
                "OUT_OF_SCOPE": "unsupported",
                "UNAVAILABLE": "unavailable",
                "MISSING_PARAMETER": "missing_parameter",
            }
            resp = compose_non_answer(
                status=status_map.get(cls, "unsupported"),
                classification=cls,
                reason=scope["reason"],
                metadata=meta,
            )
            return finish(resp, cls, None, [], scope.get("error_category"))

        classified = classify_intent(question, session_context=session_context)
        cls = classified["classification"]
        intent = classified.get("intent")

        if cls != "SUPPORTED" or not intent:
            status_map = {
                "MISSING_PARAMETER": "missing_parameter",
                "AMBIGUOUS": "ambiguous",
                "OUT_OF_SCOPE": "unsupported",
                "UNAVAILABLE": "unavailable",
            }
            resp = compose_non_answer(
                status=status_map.get(cls, "unsupported"),
                classification=cls,
                reason=classified.get("reason", "Unsupported question."),
                metadata=meta,
                intent=intent,
                missing_parameter=classified.get("missing_parameter"),
                clarification_options=classified.get("clarification_options"),
            )
            return finish(resp, cls, None, list((classified.get("parameters") or {}).keys()), cls.lower())

        try:
            valid_params, param_notes = validate_parameters(intent, classified.get("parameters"))
        except ParameterValidationError as exc:
            resp = compose_non_answer(
                status="missing_parameter",
                classification="MISSING_PARAMETER",
                reason=str(exc),
                metadata=meta,
                intent=intent,
            )
            return finish(resp, "MISSING_PARAMETER", None, [], "invalid_parameter")

        query_result = route_query(intent, valid_params, self.repo)
        ev_package = build_evidence_package(query_result, parameter_notes=param_notes)
        response = compose_grounded_response(ev_package)
        response["classification"] = "UNAVAILABLE" if response["status"] == "unavailable" else "SUPPORTED"
        return finish(
            response,
            response["classification"],
            ev_package["query_function"],
            list(valid_params.keys()),
            "unavailable_record" if response["status"] == "unavailable" else None,
            ev_pkg=ev_package,
        )
