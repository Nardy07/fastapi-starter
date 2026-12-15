"""Rate limiting tests (run against the real app with limits enforced)."""

from datetime import timedelta

import pytest
from app.core.config import settings
from app.core.rate_limit import get_user_identifier
from app.core.security import create_access_token, get_password_hash
from app.models.user import User
from httpx import AsyncClient
from jose import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

pytestmark = pytest.mark.usefixtures("rate_limiting")

AUTH_LIMIT = int(settings.RATE_LIMIT_AUTH.split("/")[0])


def make_request(headers: dict[str, str]) -> Request:
    """Build a bare request from 10.0.0.1 with the given headers."""
    return Request(
        {
            "type": "http",
            "method": "GET",
            "path": "/",
            "headers": [(k.lower().encode(), v.encode()) for k, v in headers.items()],
            "client": ("10.0.0.1", 1234),
        }
    )


class TestUserIdentifier:
    """Which bucket a request is counted in."""

    def test_valid_token_is_keyed_by_user(self):
        token = create_access_token({"sub": "alice@example.com"})
        request = make_request({"Authorization": f"Bearer {token}"})
        assert get_user_identifier(request) == "user:alice@example.com"

    def test_no_token_is_keyed_by_ip(self):
        assert get_user_identifier(make_request({})) == "10.0.0.1"

    def test_forged_token_is_keyed_by_ip(self):
        forged = jwt.encode({"sub": "anyone@example.com"}, "x" * 40, algorithm="HS256")
        request = make_request({"Authorization": f"Bearer {forged}"})
        assert get_user_identifier(request) == "10.0.0.1"

    def test_expired_token_is_keyed_by_ip(self):
        token = create_access_token({"sub": "alice@example.com"}, timedelta(minutes=-1))
        request = make_request({"Authorization": f"Bearer {token}"})
        assert get_user_identifier(request) == "10.0.0.1"

    def test_api_key_header_is_ignored(self):
        assert get_user_identifier(make_request({"X-API-Key": "whatever"})) == "10.0.0.1"


class TestRateLimits:
    """Limits enforced through the HTTP API."""

    async def test_users_have_separate_buckets(self, client: AsyncClient, db_session: AsyncSession):
        tokens = {}
        for email in ("alice@example.com", "bob@example.com"):
            db_session.add(User(email=email, hashed_password=get_password_hash("password123")))
            tokens[email] = create_access_token({"sub": email})
        await db_session.flush()

        alice = {"Authorization": f"Bearer {tokens['alice@example.com']}"}
        bob = {"Authorization": f"Bearer {tokens['bob@example.com']}"}

        for _ in range(AUTH_LIMIT):
            assert (await client.get("/api/v1/auth/me", headers=alice)).status_code == 200
        assert (await client.get("/api/v1/auth/me", headers=alice)).status_code == 429

        # Alice using up her limit must not affect Bob.
        assert (await client.get("/api/v1/auth/me", headers=bob)).status_code == 200

    @pytest.mark.parametrize("bypass", ["api_key", "forged_token"])
    async def test_login_limit_cannot_be_bypassed_with_headers(
        self, client: AsyncClient, bypass: str
    ):
        """A new header value on every attempt must not reset the login limit."""
        body = {"email": "nobody@example.com", "password": "wrongpassword"}

        def headers(i: int) -> dict[str, str]:
            if bypass == "api_key":
                return {"X-API-Key": f"key-{i}"}
            forged = jwt.encode({"sub": f"user{i}@example.com"}, "y" * 40, algorithm="HS256")
            return {"Authorization": f"Bearer {forged}"}

        statuses = [
            (await client.post("/api/v1/auth/login", json=body, headers=headers(i))).status_code
            for i in range(AUTH_LIMIT + 1)
        ]
        assert statuses[:AUTH_LIMIT] == [401] * AUTH_LIMIT
        assert statuses[AUTH_LIMIT] == 429

    async def test_health(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
