from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from app.models.project import ProjectStatus


class PhaseBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    order: int = Field(default=0)
    color: str = Field(default="#3d5a73")


class PhaseCreate(PhaseBase):
    project_id: str


class PhaseUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    order: Optional[int] = None
    color: Optional[str] = None


class PhaseResponse(PhaseBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str


class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    start_date: datetime
    end_date: Optional[datetime] = None
    status: ProjectStatus = ProjectStatus.ACTIVE


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: Optional[ProjectStatus] = None


class ProjectResponse(ProjectBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    created_at: datetime
    updated_at: datetime


class ProjectDetailResponse(ProjectResponse):
    phases: list[PhaseResponse] = []
