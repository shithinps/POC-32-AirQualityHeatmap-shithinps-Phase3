from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from assistant.core.pipeline import GroundedAssistantPipeline
from backend.intelligence.validators import IntelligenceContractError

router = APIRouter(prefix="/api/assistant", tags=["Data Assistant"])
pipeline = GroundedAssistantPipeline()


class AssistantQueryRequest(BaseModel):
    question: str = Field(..., max_length=2000)
    session_context: dict[str, Any] | None = Field(default=None)


@router.get("/health")
def assistant_health():
    try:
        return pipeline.get_health()
    except IntelligenceContractError as exc:
        raise HTTPException(status_code=503, detail={"error": "contract_error", "message": str(exc)})


@router.get("/suggestions")
def assistant_suggestions():
    try:
        return pipeline.get_suggestions()
    except IntelligenceContractError as exc:
        raise HTTPException(status_code=503, detail={"error": "contract_error", "message": str(exc)})


@router.post("/query")
def assistant_query(payload: AssistantQueryRequest):
    safe_ctx = None
    if payload.session_context:
        safe_ctx = {
            k: v
            for k, v in payload.session_context.items()
            if k in {"last_intent", "last_result_id", "last_group_key"}
        }
    try:
        return pipeline.answer(payload.question, session_context=safe_ctx)
    except IntelligenceContractError as exc:
        raise HTTPException(status_code=503, detail={"error": "contract_error", "message": str(exc)})
    except Exception:
        raise HTTPException(
            status_code=500,
            detail={"error": "internal_error", "message": "Assistant failed safely without generating a fallback answer."},
        )
