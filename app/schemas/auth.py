"""Authentication schemas."""

from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    """Token response."""

    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """Token payload."""

    sub: str
    exp: int


class LoginRequest(BaseModel):
    """Login request."""

    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., description="User password")


class RegisterRequest(BaseModel):
    """Registration request."""

    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., min_length=8, max_length=100, description="User password")
    full_name: str | None = Field(None, max_length=255, description="User full name")


class Message(BaseModel):
    """Generic message response."""

    detail: str
