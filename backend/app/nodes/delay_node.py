"""Delay/wait node."""

import asyncio
import logging
from typing import Any

from app.engine.context import ExecutionContext
from app.nodes.base import BaseNode
from app.nodes.registry import register_node

logger = logging.getLogger(__name__)


@register_node("delay")
class DelayNode(BaseNode):
    """Node for pausing workflow execution."""

    node_type = "delay"
    display_name = "Delay"
    description = "Pause execution for a specified duration"

    input_schema = {
        "type": "object",
        "properties": {
            "input": {
                "description": "Pass-through input",
            }
        },
        "required": [],
    }

    output_schema = {
        "type": "object",
        "properties": {
            "waited": {
                "type": "boolean",
                "description": "Whether the delay completed",
            },
            "seconds": {
                "type": "number",
                "description": "Seconds waited",
            },
        },
    }

    config_schema = {
        "type": "object",
        "properties": {
            "seconds": {
                "type": "number",
                "minimum": 0,
                "description": "Number of seconds to wait",
            }
        },
        "required": ["seconds"],
    }

    async def execute(
        self,
        context: ExecutionContext,
        inputs: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """Execute delay node."""
        seconds = config.get("seconds", 0)

        if seconds < 0:
            raise ValueError("seconds must be >= 0")

        try:
            logger.info(f"Delaying execution for {seconds} seconds")
            await asyncio.sleep(seconds)
            logger.info(f"Delay completed")
            return {
                "waited": True,
                "seconds": seconds,
            }
        except asyncio.CancelledError:
            logger.warning("Delay was cancelled")
            raise
        except Exception as e:
            logger.error(f"Delay node execution failed: {str(e)}")
            raise
