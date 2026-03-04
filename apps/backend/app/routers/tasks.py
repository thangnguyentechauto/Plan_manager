from fastapi import APIRouter, Depends, Query, HTTPException, status
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_db, get_current_user
from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskListResponse,
    TaskMoveRequest,
)
from app.services.task_service import TaskService
from app.models.task import TaskStatus, Priority
from app.utils.exceptions import NotFoundException

router = APIRouter()


@router.get("", response_model=TaskListResponse)
async def list_tasks(
    project_id: str,
    status: Optional[TaskStatus] = None,
    priority: Optional[Priority] = None,
    assignee_id: Optional[str] = None,
    phase_id: Optional[str] = None,
    search: Optional[str] = Query(None, max_length=200),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user),
) -> TaskListResponse:
    service = TaskService(db)
    return await service.list_tasks(
        project_id=project_id,
        status=status,
        priority=priority,
        assignee_id=assignee_id,
        phase_id=phase_id,
        search=search,
        page=page,
        limit=limit,
    )


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    data: TaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user),
) -> TaskResponse:
    service = TaskService(db)
    return await service.create(data, creator_id=current_user.id)


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user),
) -> TaskResponse:
    service = TaskService(db)
    try:
        task = await service._get_or_404(task_id)
        return TaskResponse.model_validate(task)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user),
) -> TaskResponse:
    service = TaskService(db)
    try:
        return await service.update(task_id, data, actor=current_user)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user),
) -> None:
    service = TaskService(db)
    try:
        await service.delete(task_id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.patch("/{task_id}/move", response_model=TaskResponse)
async def move_task(
    task_id: str,
    data: TaskMoveRequest,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user),
) -> TaskResponse:
    service = TaskService(db)
    try:
        return await service.move(task_id, data.phase_id, data.order, actor=current_user)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/overdue", response_model=list[TaskResponse])
async def get_overdue_tasks(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user),
) -> list[TaskResponse]:
    service = TaskService(db)
    return await service.get_overdue(project_id)
