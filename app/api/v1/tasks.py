"""Tasks API routes."""

from app.core.config import settings
from app.core.rate_limit import rate_limit
from app.core.security import get_current_user_email
from app.db.session import get_db
from app.schemas.auth import Message
from app.schemas.task import Task, TaskCreate, TaskList, TaskUpdate
from app.services.task_service import TaskService
from app.services.user_service import UserService
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/tasks", tags=["tasks"])

# Rate limit for API endpoints
api_rate_limit = settings.RATE_LIMIT_API


async def get_current_user_id(
    email: str = Depends(get_current_user_email),
    db: AsyncSession = Depends(get_db),
) -> int:
    """Get current user ID from email."""
    user_service = UserService(db)
    user = await user_service.get_by_email(email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.id


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
@rate_limit(api_rate_limit)
async def create_task(
    request: Request,
    task_in: TaskCreate,
    owner_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> Task:
    """Create a new task."""
    service = TaskService(db)
    return await service.create(task_in, owner_id)


@router.get("", response_model=TaskList)
@rate_limit(api_rate_limit)
async def list_tasks(
    request: Request,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    completed: bool | None = Query(None, description="Filter by completion status"),
    owner_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> TaskList:
    """List tasks with pagination and filtering."""
    service = TaskService(db)
    return await service.get_list(owner_id, page, page_size, completed)


@router.get("/{task_id}", response_model=Task)
@rate_limit(api_rate_limit)
async def get_task(
    request: Request,
    task_id: int,
    owner_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> Task:
    """Get a specific task."""
    service = TaskService(db)
    task = await service.get_by_id(task_id, owner_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return service.to_schema(task)


@router.patch("/{task_id}", response_model=Task)
@rate_limit(api_rate_limit)
async def update_task(
    request: Request,
    task_id: int,
    task_in: TaskUpdate,
    owner_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> Task:
    """Update a task."""
    service = TaskService(db)
    task = await service.get_by_id(task_id, owner_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return await service.update(task, task_in)


@router.delete("/{task_id}", response_model=Message)
@rate_limit(api_rate_limit)
async def delete_task(
    request: Request,
    task_id: int,
    owner_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> Message:
    """Delete a task."""
    service = TaskService(db)
    task = await service.get_by_id(task_id, owner_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    await service.delete(task)
    return Message(detail="Task deleted successfully")
