"""
NOVA — Health Check Route
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():
    """Returns the health status of the NOVA backend."""
    return {
        "status": "healthy",
        "service": "nova-backend",
        "version": "1.0.0",
    }
