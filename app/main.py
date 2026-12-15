"""Main FastAPI application."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from structlog import get_logger

from app.api.v1 import api_router
from app.core.config import settings
from app.core.rate_limit import add_rate_limiter, rate_limit, rate_limit_lifespan
from app.db.session import check_db_connection, close_db

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan manager."""
    # Startup
    logger.info("Starting up", app_name=settings.APP_NAME, env=settings.APP_ENV)
    await check_db_connection()
    logger.info("Database connection OK")

    # Rate limiter lifespan (if needed)
    async with rate_limit_lifespan(app):
        yield

    # Shutdown
    logger.info("Shutting down")
    await close_db()
    logger.info("Database connections closed")


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    app = FastAPI(
        title=settings.APP_NAME,
        description="Production-ready FastAPI starter with auth, database, tests, and CI/CD",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
    )

    # CORS
    if settings.BACKEND_CORS_ORIGINS:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.BACKEND_CORS_ORIGINS,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    # Rate Limiting
    add_rate_limiter(app)

    # Include API router
    app.include_router(api_router, prefix="/api/v1")

    @app.get("/health", tags=["health"])
    @rate_limit(settings.RATE_LIMIT_HEALTH)
    async def health_check(request: Request) -> dict[str, str]:
        """Health check endpoint."""
        return {"status": "healthy", "app": settings.APP_NAME, "env": settings.APP_ENV}

    return app


app = create_app()
