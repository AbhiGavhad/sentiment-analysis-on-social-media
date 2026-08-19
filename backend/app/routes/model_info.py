"""Model info route."""

from fastapi import APIRouter

from app.schemas.model_info import ModelInfoResponse
from app.services.model_info_service import ModelInfoService

router = APIRouter()


@router.get("", response_model=ModelInfoResponse)
def get_model_info():
    """
    GET /model-info — ML model metadata for the About page.
    """
    return ModelInfoService.get_model_info()
