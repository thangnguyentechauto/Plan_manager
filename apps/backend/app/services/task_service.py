from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import selectinload
from datetime import datetime, timezone
from app.models.task import Task, TaskStatus, Priority
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate, TaskListResponse, TaskResponse
from app.utils.exceptions import NotFoundException


class TaskService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_tasks(
        self,
        project_id: str,
        *,
        page: int = 1,
        limit: int = 20,
        status: TaskStatus | None = None,
        priority: Priority | None = None,
        assignee_id: str | None = None,
        phase_id: str | None = None,
        search: str | None = None,
    ) -> TaskListResponse:
        query = (
            select(Task)
            .options(selectinload(Task.assignee), selectinload(Task.tags))
            .where(Task.project_id == project_id)
            .order_by(Task.order)
        )
        if status:
            query = query.where(Task.status == status)
        if priority:
            query = query.where(Task.priority == priority)
        if assignee_id:
            query = query.where(Task.assignee_id == assignee_id)
        if phase_id:
            query = query.where(Task.phase_id == phase_id)
        if search:
            query = query.where(
                or_(Task.title.ilike(f"%{search}%"), Task.description.ilike(f"%{search}%"))
            )

        total_result = await self.db.execute(select(func.count()).select_from(query.subquery()))
        total = total_result.scalar_one()

        paged = await self.db.execute(query.offset((page - 1) * limit).limit(limit))
        tasks = paged.scalars().all()

        return TaskListResponse(
            items=tasks,
            total=total,
            page=page,
            limit=limit,
            pages=-(-total // limit),
        )

    async def create(self, data: TaskCreate, creator_id: str) -> Task:
        result = await self.db.execute(
            select(func.count(Task.id)).where(
                and_(Task.project_id == data.project_id, Task.phase_id == data.phase_id)
            )
        )
        order = result.scalar_one()

        task = Task(**data.model_dump(), creator_id=creator_id, order=order)
        self.db.add(task)
        await self.db.commit()
        await self.db.refresh(task, ["assignee"])
        return task

    async def update(self, task_id: str, data: TaskUpdate, actor: User) -> Task:
        task = await self._get_or_404(task_id)
        updates = data.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(task, field, value)
        await self.db.commit()
        await self.db.refresh(task, ["assignee"])
        return task

    async def move(self, task_id: str, to_phase_id: str, order: int, actor: User) -> Task:
        task = await self._get_or_404(task_id)
        task.phase_id = to_phase_id
        task.order = order
        await self.db.commit()
        await self.db.refresh(task, ["assignee"])
        return task

    async def delete(self, task_id: str) -> None:
        task = await self._get_or_404(task_id)
        await self.db.delete(task)
        await self.db.commit()

    async def get_overdue(self, project_id: str) -> list[Task]:
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            select(Task)
            .where(
                and_(
                    Task.project_id == project_id,
                    Task.due_date < now,
                    Task.status != TaskStatus.DONE,
                )
            )
            .options(selectinload(Task.assignee))
        )
        return result.scalars().all()

    async def get_completion_rate(self, project_id: str) -> float:
        total_result = await self.db.execute(
            select(func.count(Task.id)).where(Task.project_id == project_id)
        )
        done_result = await self.db.execute(
            select(func.count(Task.id)).where(
                and_(Task.project_id == project_id, Task.status == TaskStatus.DONE)
            )
        )
        total = total_result.scalar_one()
        done = done_result.scalar_one()
        return round((done / total * 100) if total > 0 else 0, 1)

    async def _get_or_404(self, task_id: str) -> Task:
        result = await self.db.execute(
            select(Task)
            .options(selectinload(Task.assignee))
            .where(Task.id == task_id)
        )
        task = result.scalar_one_or_none()
        if not task:
            raise NotFoundException(f"Task {task_id} not found")
        return task
