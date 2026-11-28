"""User schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    """Base user schema."""

    email: EmailStr
    full_name: str | None = Field(None, max_length=255)


class UserCreate(UserBase):
    """Schema for creating a user."""

    password: str = Field(..., min_length=8, max_length=100)


class UserUpdate(BaseModel):
    """Schema for updating a user."""

    full_name: str | None = Field(None, max_length=255)
    is_active: bool | None = None


class UserInDBBase(UserBase):
    """Base schema for user in DB."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime


class User(UserInDBBase):
    """User schema for responses."""

    pass


class UserInDB(UserInDBBase):
    """User schema with hashed password (internal use)."""

    hashed_password: str
