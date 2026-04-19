"""Workflow API routes."""

import logging
import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.scheduler import scheduler
from app.engine.executor import executor
from app.models.database import Workflow, WorkflowRun
from app.models.db import get_db
from app.schemas.workflow import (
    ExecuteRequest,
    WorkflowCreate,
    WorkflowResponse,
    WorkflowRunResponse,
    WorkflowUpdate,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.get("", response_model=list[WorkflowResponse])
async def list_workflows(db: AsyncSession = Depends(get_db)) -> list[WorkflowResponse]:
    """List all workflows."""
    try:
        result = await db.execute(select(Workflow).order_by(Workflow.created_at.desc()))
        workflows = result.scalars().all()
        return [WorkflowResponse(**w.to_dict()) for w in workflows]
    except Exception as e:
        logger.error(f"Error listing workflows: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list workflows",
        )


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(workflow_id: str, db: AsyncSession = Depends(get_db)) -> WorkflowResponse:
    """Get a specific workflow."""
    try:
        result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
        workflow = result.scalar_one_or_none()

        if not workflow:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")

        return WorkflowResponse(**workflow.to_dict())
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get workflow",
        )


@router.post("", response_model=WorkflowResponse, status_code=status.HTTP_201_CREATED)
async def create_workflow(
    workflow: WorkflowCreate,
    db: AsyncSession = Depends(get_db),
) -> WorkflowResponse:
    """Create a new workflow."""
    try:
        new_workflow = Workflow(
            id=str(uuid.uuid4()),
            name=workflow.name,
            description=workflow.description,
            nodes_json=[n.model_dump() for n in workflow.nodes_json],
            edges_json=[e.model_dump() for e in workflow.edges_json],
            schedule_type=workflow.schedule_type,
            schedule_config=workflow.schedule_config,
            is_active="1",
        )

        db.add(new_workflow)
        await db.commit()
        await db.refresh(new_workflow)

        # Set up schedule if needed
        if workflow.schedule_type != "none":
            await scheduler.add_workflow_schedule(new_workflow, db)

        logger.info(f"Created workflow {new_workflow.id}: {new_workflow.name}")
        return WorkflowResponse(**new_workflow.to_dict())
    except Exception as e:
        await db.rollback()
        logger.error(f"Error creating workflow: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create workflow",
        )


@router.put("/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(
    workflow_id: str,
    workflow_update: WorkflowUpdate,
    db: AsyncSession = Depends(get_db),
) -> WorkflowResponse:
    """Update a workflow."""
    try:
        result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
        workflow = result.scalar_one_or_none()

        if not workflow:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")

        # Update fields
        if workflow_update.name is not None:
            workflow.name = workflow_update.name
        if workflow_update.description is not None:
            workflow.description = workflow_update.description
        if workflow_update.nodes_json is not None:
            workflow.nodes_json = [n.model_dump() for n in workflow_update.nodes_json]
        if workflow_update.edges_json is not None:
            workflow.edges_json = [e.model_dump() for e in workflow_update.edges_json]
        if workflow_update.schedule_type is not None:
            workflow.schedule_type = workflow_update.schedule_type
        if workflow_update.schedule_config is not None:
            workflow.schedule_config = workflow_update.schedule_config
        if workflow_update.is_active is not None:
            workflow.is_active = "1" if workflow_update.is_active else "0"

        workflow.updated_at = datetime.utcnow()

        await db.commit()
        await db.refresh(workflow)

        # Update schedule
        if workflow_update.schedule_type is not None:
            await scheduler.remove_workflow_schedule(workflow_id)
            if workflow_update.schedule_type != "none":
                await scheduler.add_workflow_schedule(workflow, db)

        logger.info(f"Updated workflow {workflow_id}")
        return WorkflowResponse(**workflow.to_dict())
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error updating workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update workflow",
        )


@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workflow(workflow_id: str, db: AsyncSession = Depends(get_db)) -> None:
    """Delete a workflow."""
    try:
        result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
        workflow = result.scalar_one_or_none()

        if not workflow:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")

        # Remove schedule
        await scheduler.remove_workflow_schedule(workflow_id)

        await db.delete(workflow)
        await db.commit()

        logger.info(f"Deleted workflow {workflow_id}")
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error deleting workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete workflow",
        )


@router.post("/{workflow_id}/execute", response_model=WorkflowRunResponse)
async def execute_workflow(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
) -> WorkflowRunResponse:
    """Execute a workflow immediately."""
    try:
        result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
        workflow = result.scalar_one_or_none()

        if not workflow:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")

        # Create workflow run
        run = WorkflowRun(
            id=str(uuid.uuid4()),
            workflow_id=workflow_id,
            status="running",
            started_at=datetime.utcnow(),
        )

        db.add(run)
        await db.flush()

        try:
            # Execute workflow
            context = await executor.execute(
                nodes=workflow.nodes_json,
                edges=workflow.edges_json,
            )

            run.status = context.status
            run.result_json = context.node_results
            run.logs_json = {
                "logs": [
                    {
                        "node_id": log.get("node_id"),
                        "level": log.get("level"),
                        "message": log.get("message"),
                    }
                    for log in context.logs
                ]
            }
            run.error_message = context.error

        except Exception as e:
            run.status = "failed"
            run.error_message = str(e)
            logger.error(f"Workflow execution failed: {str(e)}")

        run.completed_at = datetime.utcnow()
        await db.commit()
        await db.refresh(run)

        logger.info(f"Executed workflow {workflow_id}, run {run.id}: {run.status}")
        return WorkflowRunResponse(**run.to_dict())

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error executing workflow {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to execute workflow",
        )


@router.post("/execute", response_model=dict[str, Any])
async def execute_inline(request: ExecuteRequest) -> dict[str, Any]:
    """Execute a workflow inline without saving it."""
    try:
        context = await executor.execute(
            nodes=request.nodes_json,
            edges=request.edges_json,
            initial_variables=request.variables,
        )

        return {
            "status": context.status,
            "results": context.node_results,
            "error": context.error,
            "logs": context.logs,
        }
    except Exception as e:
        logger.error(f"Error executing inline workflow: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Workflow execution failed: {str(e)}",
        )


@router.get("/{workflow_id}/runs", response_model=list[WorkflowRunResponse])
async def get_workflow_runs(workflow_id: str, db: AsyncSession = Depends(get_db)) -> list[WorkflowRunResponse]:
    """Get all runs for a workflow."""
    try:
        result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
        workflow = result.scalar_one_or_none()

        if not workflow:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")

        run_result = await db.execute(
            select(WorkflowRun)
            .where(WorkflowRun.workflow_id == workflow_id)
            .order_by(WorkflowRun.created_at.desc())
        )
        runs = run_result.scalars().all()

        return [WorkflowRunResponse(**r.to_dict()) for r in runs]
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting workflow runs for {workflow_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get workflow runs",
        )


@router.get("/{workflow_id}/runs/{run_id}", response_model=WorkflowRunResponse)
async def get_workflow_run(
    workflow_id: str,
    run_id: str,
    db: AsyncSession = Depends(get_db),
) -> WorkflowRunResponse:
    """Get a specific workflow run."""
    try:
        result = await db.execute(
            select(WorkflowRun).where(
                (WorkflowRun.id == run_id) & (WorkflowRun.workflow_id == workflow_id)
            )
        )
        run = result.scalar_one_or_none()

        if not run:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow run not found")

        return WorkflowRunResponse(**run.to_dict())
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting workflow run {run_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get workflow run",
        )
