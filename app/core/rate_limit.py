"""Rate limiting configuration using slowapi."""

from collections.abc import AsyncGenerator, Callable
from contextlib import asynccontextmanager
from typing import Any

from app.core.config import settings
from fastapi import FastAPI, Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address


def get_user_identifier(request: Request) -> str:
    """
    Identify user by API key or JWT token, fallback to IP.
    This allows per-user rate limits instead of per-IP.
    """
    # Check for Authorization header (JWT)
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        return f"user:{auth_header[7:20]}"  # Use first part of token as identifier

    # Check for API key header
    api_key = request.headers.get("X-API-Key")
    if api_key:
        return f"apikey:{api_key[:20]}"

    # Fallback to IP address
    return get_remote_address(request)


# Create limiter instance
limiter = Limiter(
    key_func=get_user_identifier,
    default_limits=[settings.RATE_LIMIT_API] if settings.RATE_LIMIT_ENABLED else [],
    storage_uri=settings.REDIS_URL if settings.REDIS_URL else "memory://",
    strategy="fixed-window",
)


def rate_limit(limit_string: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """
    Conditional rate limit decorator.
    Only applies rate limiting if RATE_LIMIT_ENABLED is True.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        if not settings.RATE_LIMIT_ENABLED:
            return func
        return limiter.limit(limit_string)(func)  # type: ignore[no-any-return]

    return decorator


def add_rate_limiter(app: FastAPI) -> None:
    """Add rate limiter middleware and exception handler to FastAPI app."""
    if not settings.RATE_LIMIT_ENABLED:
        return

    # Add SlowAPI middleware
    app.add_middleware(SlowAPIMiddleware)

    # Store limiter on app state for access in routes
    app.state.limiter = limiter

    # Add exception handler for rate limit exceeded
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore[arg-type]


@asynccontextmanager
async def rate_limit_lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan context for rate limiter (if needed for startup/shutdown)."""
    yield
