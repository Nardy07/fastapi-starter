"""Task schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TaskBase(BaseModel):
    """Base task schema."""

    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None


class TaskCreate(TaskBase):
    """Schema for creating a task."""

    pass


class TaskUpdate(BaseModel):
    """Schema for updating a task."""

    title: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    completed: bool | None = None


class TaskInDBBase(TaskBase):
    """Base schema for task in DB."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    completed: bool
    owner_id: int
    created_at: datetime
    updated_at: datetime


class Task(TaskInDBBase):
    """Task schema for responses."""

    pass


class TaskList(BaseModel):
    """Paginated task list response."""

    items: list[Task]
    total: int
    page: int
    page_size: int
    total_pages: int
