import uuid
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import String, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models import Base, TimestampMixin


class ProjectStatus(str, PyEnum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class Project(Base, TimestampMixin):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[ProjectStatus] = mapped_column(Enum(ProjectStatus), default=ProjectStatus.ACTIVE)
    start_date: Mapped[datetime]
    end_date: Mapped[datetime | None] = mapped_column(nullable=True)

    members: Mapped[list["ProjectMember"]] = relationship("ProjectMember", back_populates="project")
    tasks: Mapped[list["Task"]] = relationship("Task", back_populates="project")
    phases: Mapped[list["Phase"]] = relationship(
        "Phase", back_populates="project", order_by="Phase.order"
    )


class Phase(Base):
    __tablename__ = "phases"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(100))
    order: Mapped[int] = mapped_column(default=0)
    color: Mapped[str] = mapped_column(String(20), default="#3d5a73")
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))

    project: Mapped["Project"] = relationship("Project", back_populates="phases")
    tasks: Mapped[list["Task"]] = relationship("Task", back_populates="phase")


class ProjectMember(Base):
    __tablename__ = "project_members"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    project: Mapped["Project"] = relationship("Project")
    user: Mapped["User"] = relationship("User", back_populates="project_members")
