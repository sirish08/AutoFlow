"""Conditional/branching node."""

import logging
from typing import Any

from app.engine.context import ExecutionContext
from app.nodes.base import BaseNode
from app.nodes.registry import register_node

logger = logging.getLogger(__name__)


@register_node("conditional")
class ConditionalNode(BaseNode):
    """Node for conditional branching in workflows."""

    node_type = "conditional"
    display_name = "Conditional"
    description = "Route execution based on a condition"

    input_schema = {
        "type": "object",
        "properties": {
            "input": {
                "description": "Value to evaluate",
            }
        },
        "required": ["input"],
    }

    output_schema = {
        "type": "object",
        "properties": {
            "branch": {
                "type": "string",
                "enum": ["true", "false"],
                "description": "Which branch to take",
            }
        },
    }

    config_schema = {
        "type": "object",
        "properties": {
            "condition_type": {
                "type": "string",
                "enum": ["equals", "not_equals", "greater_than", "less_than", "contains", "truthy"],
                "default": "truthy",
                "description": "Type of condition to evaluate",
            },
            "compare_value": {
                "description": "Value to compare against (if applicable)",
            },
        },
        "required": ["condition_type"],
    }

    async def execute(
        self,
        context: ExecutionContext,
        inputs: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, str]:
        """Execute conditional node."""
        input_value = inputs.get("input")
        condition_type = config.get("condition_type", "truthy")
        compare_value = config.get("compare_value")

        try:
            result = self._evaluate_condition(condition_type, input_value, compare_value)
            branch = "true" if result else "false"

            logger.info(f"Conditional evaluated to {branch}")
            return {"branch": branch}

        except Exception as e:
            logger.error(f"Conditional node execution failed: {str(e)}")
            raise

    @staticmethod
    def _evaluate_condition(condition_type: str, value: Any, compare_value: Any = None) -> bool:
        """Evaluate a condition."""
        if condition_type == "truthy":
            return bool(value)
        elif condition_type == "equals":
            return value == compare_value
        elif condition_type == "not_equals":
            return value != compare_value
        elif condition_type == "greater_than":
            try:
                return float(value) > float(compare_value)
            except (ValueError, TypeError):
                return False
        elif condition_type == "less_than":
            try:
                return float(value) < float(compare_value)
            except (ValueError, TypeError):
                return False
        elif condition_type == "contains":
            if isinstance(value, str) and isinstance(compare_value, str):
                return compare_value in value
            elif isinstance(value, (list, dict)):
                return compare_value in value
            return False
        else:
            raise ValueError(f"Unknown condition type: {condition_type}")
