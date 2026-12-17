from fastapi import APIRouter, HTTPException, Query

from .service import IntelligenceService, InvalidParameterError, ResultNotFoundError
from .validators import IntelligenceContractError

router = APIRouter(prefix="/api/intelligence", tags=["Data Intelligence"])
service = IntelligenceService()


@router.get("/health")
def intelligence_health():
    try:
        return service.get_health()
    except IntelligenceContractError as exc:
        raise HTTPException(status_code=503, detail={"error": "contract_error", "message": str(exc)})


@router.get("/metadata")
def intelligence_metadata():
    try:
        return service.get_metadata()
    except IntelligenceContractError as exc:
        raise HTTPException(status_code=503, detail={"error": "contract_error", "message": str(exc)})


@router.get("/summary")
def intelligence_summary():
    try:
        return service.get_summary()
    except IntelligenceContractError as exc:
        raise HTTPException(status_code=503, detail={"error": "contract_error", "message": str(exc)})


@router.get("/breakdowns")
def intelligence_breakdowns():
    try:
        return service.get_breakdowns()
    except IntelligenceContractError as exc:
        raise HTTPException(status_code=503, detail={"error": "contract_error", "message": str(exc)})


@router.get("/results")
def intelligence_results(
    result_type: str | None = Query(default=None),
    result_category: str | None = Query(default=None),
    group_key: str | None = Query(default=None),
    metric_name: str | None = Query(default=None),
    entity_id: str | None = Query(default=None),
    period_start: str | None = Query(default=None),
    period_end: str | None = Query(default=None),
    quality_status: str | None = Query(default=None),
    search: str | None = Query(default=None),
    page: int = Query(default=1),
    page_size: int = Query(default=25),
    sort_by: str = Query(default="priority_rank"),
    sort_order: str = Query(default="asc"),
):
    try:
        return service.get_results(
            result_type=result_type,
            result_category=result_category,
            group_key=group_key,
            metric_name=metric_name,
            entity_id=entity_id,
            period_start=period_start,
            period_end=period_end,
            quality_status=quality_status,
            search=search,
            page=page,
            page_size=page_size,
            sort_by=sort_by,
            sort_order=sort_order,
        )
    except InvalidParameterError as exc:
        raise HTTPException(status_code=400, detail={"error": "invalid_parameter", "message": str(exc)})
    except IntelligenceContractError as exc:
        raise HTTPException(status_code=503, detail={"error": "contract_error", "message": str(exc)})


@router.get("/results/{result_id}")
def intelligence_result_detail(result_id: str):
    try:
        return service.get_result_by_id(result_id)
    except ResultNotFoundError as exc:
        raise HTTPException(status_code=404, detail={"error": "not_found", "message": str(exc)})
    except IntelligenceContractError as exc:
        raise HTTPException(status_code=503, detail={"error": "contract_error", "message": str(exc)})
