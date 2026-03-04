from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from app.models.task import TaskStatus, Priority


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None
    priority: Priority = Priority.NORMAL
    due_date: Optional[datetime] = None
    start_date: Optional[datetime] = None
    estimated_hours: Optional[float] = Field(None, ge=0, le=1000)
    phase_id: Optional[str] = None
    assignee_id: Optional[str] = None
    parent_id: Optional[str] = None


class TaskCreate(TaskBase):
    project_id: str


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[Priority] = None
    due_date: Optional[datetime] = None
    start_date: Optional[datetime] = None
    estimated_hours: Optional[float] = None
    actual_hours: Optional[float] = None
    phase_id: Optional[str] = None
    assignee_id: Optional[str] = None


class TaskMoveRequest(BaseModel):
    phase_id: str
    order: int = Field(ge=0)


class UserBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    avatar: Optional[str] = None


class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    status: TaskStatus
    order: int
    project_id: str
    creator_id: str
    created_at: datetime
    updated_at: datetime
    assignee: Optional[UserBrief] = None


class TaskListResponse(BaseModel):
    items: list[TaskResponse]
    total: int
    page: int
    limit: int
    pages: int
