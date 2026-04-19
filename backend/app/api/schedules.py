"""Schedule management API routes."""

import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.scheduler import scheduler
from app.models.database import Workflow
from app.models.db import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/schedules", tags=["schedules"])


class ScheduleUpdate(BaseModel):
    """Request body for updating a schedule."""

    schedule_type: str
    schedule_config: dict[str, Any] | None = None


@router.put("/{workflow_id}", response_model=dict[str, Any])
async def update_schedule(
    workflow_id: str,
    schedule_update: ScheduleUpdate,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Update a workflow's schedule."""
    try:
        result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
        workflow = result.scalar_one_or_none()

        if not workflow:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")

        # Remove existing schedule
        await scheduler.remove_workflow_schedule(workflow_id)

        # Update workflow
        workflow.schedule_type = schedule_update.schedule_type
        workflow.schedule_config = schedule_update.schedule_config

        await db.commit()

        # Add new schedule if needed
        if schedule_update.schedule_type != "none":
            await scheduler.add_workflow_schedule(workflow, db)

        logger.info(f"Updated schedule for workflow {workflow_id}: {schedule_update.schedule_type}")
        return {
            "workflow_id": workflow_id,
            "schedule_type": schedule_update.schedule_type,
            "schedule_config": schedule_update.schedule_config,
        }

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error updating schedule for workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update schedule",
        )


@router.post("/{workflow_id}/enable", response_model=dict[str, Any])
async def enable_schedule(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Enable a workflow's schedule."""
    try:
        result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
        workflow = result.scalar_one_or_none()

        if not workflow:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")

        if workflow.schedule_type == "none":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Workflow has no schedule configured",
            )

        # Add schedule
        await scheduler.add_workflow_schedule(workflow, db)

        logger.info(f"Enabled schedule for workflow {workflow_id}")
        return {
            "workflow_id": workflow_id,
            "status": "enabled",
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error enabling schedule for workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to enable schedule",
        )


@router.post("/{workflow_id}/disable", response_model=dict[str, Any])
async def disable_schedule(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Disable a workflow's schedule."""
    try:
        result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
        workflow = result.scalar_one_or_none()

        if not workflow:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")

        # Remove schedule
        await scheduler.remove_workflow_schedule(workflow_id)

        logger.info(f"Disabled schedule for workflow {workflow_id}")
        return {
            "workflow_id": workflow_id,
            "status": "disabled",
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error disabling schedule for workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to disable schedule",
        )
