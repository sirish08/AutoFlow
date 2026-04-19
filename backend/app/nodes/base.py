"""Base node class for all workflow nodes."""

from abc import ABC, abstractmethod
from typing import Any

from app.engine.context import ExecutionContext


class BaseNode(ABC):
    """Abstract base class for all workflow nodes."""

    node_type: str = "base"
    display_name: str = "Base Node"
    description: str = "Base node class"

    # JSON schemas for documentation and validation
    input_schema: dict[str, Any] = {
        "type": "object",
        "properties": {},
        "required": [],
    }

    output_schema: dict[str, Any] = {
        "type": "object",
        "properties": {
            "result": {
                "type": "string",
                "description": "Result of node execution",
            }
        },
    }

    config_schema: dict[str, Any] = {
        "type": "object",
        "properties": {},
        "required": [],
    }

    async def execute(
        self,
        context: ExecutionContext,
        inputs: dict[str, Any],
        config: dict[str, Any],
    ) -> Any:
        """
        Execute the node.

        Args:
            context: The execution context.
            inputs: Input data for the node.
            config: Node configuration from the workflow.

        Returns:
            The result of the node execution.
        """
        raise NotImplementedError(f"{self.__class__.__name__} must implement execute()")
