import uuid
from sqlalchemy import String, ForeignKey, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models import Base, TimestampMixin


# Association table for many-to-many relationship
task_tags = Table(
    "task_tags",
    Base.metadata,
    __table_args__ = ({"sqlite_autoincrement": True},),
)


class Comment(Base, TimestampMixin):
    __tablename__ = "comments"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    content: Mapped[str] = mapped_column(String)
    task_id: Mapped[str] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"))
    author_id: Mapped[str] = mapped_column(ForeignKey("users.id"))

    task: Mapped["Task"] = relationship("Task", back_populates="comments")
    author: Mapped["User"] = relationship("User", back_populates="comments")


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    color: Mapped[str] = mapped_column(String(20), default="#gray")

    tasks: Mapped[list["Task"]] = relationship("Task", secondary="task_tags", back_populates="tags")
