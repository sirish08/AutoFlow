"""APScheduler wrapper for managing workflow schedules."""

import logging
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.engine.executor import executor
from app.models.database import Workflow, WorkflowRun
from app.models.db import AsyncSessionLocal

logger = logging.getLogger(__name__)


class WorkflowScheduler:
    """Manages scheduling of workflows using APScheduler."""

    def __init__(self):
        self.scheduler = AsyncIOScheduler(
            timezone=settings.scheduler_timezone,
            job_defaults={"max_instances": 1, "coalesce": True},
        )

    async def start(self) -> None:
        """Start the scheduler and load active workflows."""
        self.scheduler.start()
        await self.load_scheduled_workflows()
        logger.info("Scheduler started and workflows loaded")

    async def stop(self) -> None:
        """Stop the scheduler."""
        self.scheduler.shutdown(wait=True)
        logger.info("Scheduler stopped")

    async def load_scheduled_workflows(self) -> None:
        """Load all active scheduled workflows from database."""
        try:
            async with AsyncSessionLocal() as session:
                # Get all active workflows with schedule
                result = await session.execute(
                    select(Workflow).where(
                        (Workflow.is_active == "1") & (Workflow.schedule_type != "none")
                    )
                )
                workflows = result.scalars().all()

                for workflow in workflows:
                    await self.add_workflow_schedule(workflow, session)

                logger.info(f"Loaded {len(workflows)} scheduled workflows")
        except Exception as e:
            logger.error(f"Failed to load scheduled workflows: {str(e)}")

    async def add_workflow_schedule(self, workflow: Workflow, session: AsyncSession | None = None) -> None:
        """Add or update a workflow's schedule."""
        if workflow.schedule_type == "none" or not workflow.schedule_config:
            return

        try:
            # Remove existing job if present
            job_id = f"workflow_{workflow.id}"
            if self.scheduler.get_job(job_id):
                self.scheduler.remove_job(job_id)

            if workflow.schedule_type == "cron":
                cron_str = workflow.schedule_config.get("cron")
                if cron_str:
                    self.scheduler.add_job(
                        self._execute_workflow_job,
                        trigger="cron",
                        args=[workflow.id],
                        id=job_id,
                        name=f"Workflow: {workflow.name}",
                        **self._parse_cron(cron_str),
                    )
                    logger.info(f"Added cron schedule for workflow {workflow.id}: {cron_str}")

            elif workflow.schedule_type == "interval":
                interval_seconds = workflow.schedule_config.get("interval_seconds")
                if interval_seconds:
                    self.scheduler.add_job(
                        self._execute_workflow_job,
                        trigger="interval",
                        seconds=interval_seconds,
                        args=[workflow.id],
                        id=job_id,
                        name=f"Workflow: {workflow.name}",
                    )
                    logger.info(f"Added interval schedule for workflow {workflow.id}: {interval_seconds}s")

        except Exception as e:
            logger.error(f"Failed to add schedule for workflow {workflow.id}: {str(e)}")

    async def remove_workflow_schedule(self, workflow_id: str) -> None:
        """Remove a workflow's schedule."""
        job_id = f"workflow_{workflow_id}"
        job = self.scheduler.get_job(job_id)
        if job:
            self.scheduler.remove_job(job_id)
            logger.info(f"Removed schedule for workflow {workflow_id}")

    async def _execute_workflow_job(self, workflow_id: str) -> None:
        """Execute a workflow (called by scheduler)."""
        try:
            async with AsyncSessionLocal() as session:
                # Get workflow
                result = await session.execute(select(Workflow).where(Workflow.id == workflow_id))
                workflow = result.scalar_one_or_none()

                if not workflow:
                    logger.warning(f"Workflow {workflow_id} not found")
                    return

                # Create workflow run
                run = WorkflowRun(
                    workflow_id=workflow_id,
                    status="running",
                    started_at=datetime.utcnow(),
                )
                session.add(run)
                await session.flush()

                try:
                    # Execute workflow
                    context = await executor.execute(
                        nodes=workflow.nodes_json,
                        edges=workflow.edges_json,
                    )

                    # Update run with results
                    run.status = context.status
                    run.result_json = context.node_results
                    run.logs_json = {"logs": [{"node_id": log.get("node_id"), "level": log.get("level"),
                                                "message": log.get("message")} for log in context.logs]}
                    run.completed_at = datetime.utcnow()

                except Exception as e:
                    run.status = "failed"
                    run.error_message = str(e)
                    run.completed_at = datetime.utcnow()
                    logger.error(f"Workflow {workflow_id} execution failed: {str(e)}")

                await session.commit()
                logger.info(f"Scheduled workflow {workflow_id} execution completed with status: {run.status}")

        except Exception as e:
            logger.error(f"Error executing scheduled workflow {workflow_id}: {str(e)}")

    @staticmethod
    def _parse_cron(cron_str: str) -> dict:
        """
        Parse cron string into APScheduler kwargs.

        Supports format: minute hour day month day_of_week
        """
        parts = cron_str.split()
        if len(parts) != 5:
            raise ValueError(f"Invalid cron format: {cron_str}")

        minute, hour, day, month, day_of_week = parts

        kwargs = {}
        if minute != "*":
            kwargs["minute"] = minute
        if hour != "*":
            kwargs["hour"] = hour
        if day != "*":
            kwargs["day"] = day
        if month != "*":
            kwargs["month"] = month
        if day_of_week != "*":
            kwargs["day_of_week"] = day_of_week

        return kwargs


# Global scheduler instance
scheduler = WorkflowScheduler()
