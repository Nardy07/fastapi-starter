"""Task service layer."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task
from app.schemas.task import Task as TaskSchema
from app.schemas.task import TaskCreate, TaskList, TaskUpdate


class TaskService:
    """Service for task operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, task_id: int, owner_id: int) -> Task | None:
        """Get task by ID and owner."""
        result = await self.db.execute(
            select(Task).where(Task.id == task_id, Task.owner_id == owner_id)
        )
        return result.scalar_one_or_none()

    async def get_list(
        self,
        owner_id: int,
        page: int = 1,
        page_size: int = 20,
        completed: bool | None = None,
    ) -> TaskList:
        """Get paginated list of tasks for a user."""
        query = select(Task).where(Task.owner_id == owner_id)
        count_query = select(func.count(Task.id)).where(Task.owner_id == owner_id)

        if completed is not None:
            query = query.where(Task.completed == completed)
            count_query = count_query.where(Task.completed == completed)

        total = (await self.db.execute(count_query)).scalar_one()
        total_pages = (total + page_size - 1) // page_size

        query = query.order_by(Task.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)

        result = await self.db.execute(query)
        tasks = result.scalars().all()

        return TaskList(
            items=[self.to_schema(t) for t in tasks],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    async def create(self, task_in: TaskCreate, owner_id: int) -> TaskSchema:
        """Create a new task."""
        task = Task(**task_in.model_dump(), owner_id=owner_id)
        self.db.add(task)
        await self.db.flush()
        await self.db.refresh(task)
        return self.to_schema(task)

    async def update(self, task: Task, task_in: TaskUpdate) -> TaskSchema:
        """Update a task."""
        update_data = task_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)
        await self.db.flush()
        await self.db.refresh(task)
        return self.to_schema(task)

    async def delete(self, task: Task) -> None:
        """Delete a task."""
        await self.db.delete(task)
        await self.db.flush()

    @staticmethod
    def to_schema(task: Task) -> TaskSchema:
        """Convert Task model to Task schema."""
        return TaskSchema.model_validate(task)
