from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Column, DateTime, ForeignKey, String, Text, UUID, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Mapped, relationship

Base = declarative_base()


class Workflow(Base):
    """Workflow model for storing workflow definitions and metadata."""

    __tablename__ = "workflows"

    id: Mapped[str] = Column(String(36), primary_key=True, default=lambda: str(__import__("uuid").uuid4()))
    name: Mapped[str] = Column(String(255), nullable=False, index=True)
    description: Mapped[str] = Column(Text, nullable=True)
    nodes_json: Mapped[dict] = Column(JSON, nullable=False, default=dict)
    edges_json: Mapped[dict] = Column(JSON, nullable=False, default=dict)
    schedule_type: Mapped[str] = Column(String(50), default="none", nullable=False)  # none, cron, interval
    schedule_config: Mapped[dict] = Column(JSON, nullable=True)  # {"cron": "0 9 * * *"} or {"interval_seconds": 3600}
    is_active: Mapped[str] = Column(String(1), default="1", nullable=False)  # SQLite boolean workaround
    created_at: Mapped[datetime] = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    runs: Mapped[list["WorkflowRun"]] = relationship("WorkflowRun", back_populates="workflow", cascade="all, delete-orphan")

    def to_dict(self) -> dict[str, Any]:
        """Convert workflow to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "nodes_json": self.nodes_json,
            "edges_json": self.edges_json,
            "schedule_type": self.schedule_type,
            "schedule_config": self.schedule_config,
            "is_active": self.is_active == "1",
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class WorkflowRun(Base):
    """WorkflowRun model for tracking individual workflow executions."""

    __tablename__ = "workflow_runs"

    id: Mapped[str] = Column(String(36), primary_key=True, default=lambda: str(__import__("uuid").uuid4()))
    workflow_id: Mapped[str] = Column(String(36), ForeignKey("workflows.id"), nullable=False, index=True)
    status: Mapped[str] = Column(String(50), default="pending", nullable=False, index=True)  # pending, running, completed, failed
    started_at: Mapped[datetime] = Column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime] = Column(DateTime(timezone=True), nullable=True)
    result_json: Mapped[dict] = Column(JSON, nullable=True)  # Results from each node
    error_message: Mapped[str] = Column(Text, nullable=True)
    logs_json: Mapped[dict] = Column(JSON, nullable=True)  # Logs from execution

    # Relationships
    workflow: Mapped[Workflow] = relationship("Workflow", back_populates="runs")

    def to_dict(self) -> dict[str, Any]:
        """Convert workflow run to dictionary."""
        return {
            "id": self.id,
            "workflow_id": self.workflow_id,
            "status": self.status,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "result_json": self.result_json,
            "error_message": self.error_message,
            "logs_json": self.logs_json,
        }
