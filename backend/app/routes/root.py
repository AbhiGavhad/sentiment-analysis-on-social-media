"""Root / health check route."""

from fastapi import APIRouter

from app.config import get_settings

router = APIRouter()
settings = get_settings()


@router.get("/")
def health_check():
    """
    GET / — Health check and API metadata.

    Returns API status, version, and documentation links.
    """
    return {
        "status": "ok",
        "message": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
    }
