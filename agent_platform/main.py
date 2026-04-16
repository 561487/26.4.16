"""Main FastAPI application entry point."""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from utils.logging_config import setup_logging


# Setup logging first
setup_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup/shutdown events."""
    # Startup
    logger.info(f"Starting {settings.app_name}...")
    logger.info(f"Debug mode: {settings.debug}")

    # TODO: Initialize database connections, etc.

    yield

    # Shutdown
    logger.info("Shutting down...")
    # TODO: Close connections, cleanup


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description=(
            "A Multi-Agent Intelligence Workflow Platform that enables "
            "multiple AI agents to collaborate on complex tasks."
        ),
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    from routers import conversation, health
    app.include_router(health.router, prefix="/api", tags=["health"])
    app.include_router(conversation.router, prefix="/api", tags=["conversation"])

    return app


app = create_app()
