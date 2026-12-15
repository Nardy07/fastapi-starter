"""Rate limiting configuration using slowapi."""

from collections.abc import AsyncGenerator, Callable
from contextlib import asynccontextmanager
from typing import Any

from app.core.config import settings
from fastapi import FastAPI, Request
from jose import JWTError, jwt
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address


def get_user_identifier(request: Request) -> str:
    """
    Identify the caller for rate limiting.

    A request with a valid JWT is limited per user (the token's subject), so users
    behind one IP don't share a bucket. Anything else, including a missing, forged
    or expired token, is limited per IP, so changing headers can't buy a new bucket.
    """
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        try:
            payload = jwt.decode(auth_header[7:], settings.SECRET_KEY, algorithms=["HS256"])
        except JWTError:
            pass
        else:
            subject = payload.get("sub")
            if isinstance(subject, str) and subject:
                return f"user:{subject}"

    return get_remote_address(request)


# Create limiter instance. If the storage (Redis) is unreachable, limits are kept
# in process memory instead of failing the request.
limiter = Limiter(
    key_func=get_user_identifier,
    default_limits=[settings.RATE_LIMIT_API],
    storage_uri=settings.rate_limit_storage_uri,
    strategy="fixed-window",
    in_memory_fallback_enabled=True,
    enabled=settings.RATE_LIMIT_ENABLED,
)


def rate_limit(limit_string: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """
    Rate limit decorator for a route.

    It is always applied; `limiter.enabled` (from RATE_LIMIT_ENABLED) decides at
    request time whether limits are enforced.
    """
    return limiter.limit(limit_string)  # type: ignore[no-any-return]


def add_rate_limiter(app: FastAPI) -> None:
    """Add rate limiter middleware and exception handler to FastAPI app."""
    # Store limiter on app state for access in routes
    app.state.limiter = limiter

    # Add SlowAPI middleware (applies default limits to undecorated routes)
    app.add_middleware(SlowAPIMiddleware)

    # Add exception handler for rate limit exceeded
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore[arg-type]


@asynccontextmanager
async def rate_limit_lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan context for rate limiter (if needed for startup/shutdown)."""
    yield
