"""Settings validation tests."""

import pytest
from app.core.config import INSECURE_SECRET_KEYS, Settings
from pydantic import ValidationError

STRONG_KEY = "a-unique-production-secret-that-is-long-enough-1234567890"


def make_settings(**overrides: object) -> Settings:
    """Build settings from the given values only, ignoring any .env file."""
    return Settings(_env_file=None, **overrides)  # type: ignore[call-arg]


@pytest.mark.parametrize("key", sorted(INSECURE_SECRET_KEYS))
def test_production_rejects_placeholder_secret(key: str):
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        make_settings(APP_ENV="production", DEBUG=False, SECRET_KEY=key)


def test_production_rejects_debug():
    with pytest.raises(ValidationError, match="DEBUG"):
        make_settings(APP_ENV="production", DEBUG=True, SECRET_KEY=STRONG_KEY)


def test_production_accepts_safe_settings():
    settings = make_settings(APP_ENV="production", DEBUG=False, SECRET_KEY=STRONG_KEY)
    assert settings.APP_ENV == "production"


def test_development_allows_defaults():
    settings = make_settings(APP_ENV="development")
    assert settings.DEBUG is True
