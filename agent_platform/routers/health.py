"""Health check endpoint."""

from fastapi import APIRouter

from core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": "0.1.0",
    }


@router.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.app_name,
        "description": "Multi-Agent Intelligence Workflow Platform",
        "docs": "/docs",
        "health": "/api/health",
    }
