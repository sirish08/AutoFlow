"""Data transformation node."""

import json
import logging
from typing import Any

from jinja2 import Template

from app.engine.context import ExecutionContext
from app.nodes.base import BaseNode
from app.nodes.registry import register_node

logger = logging.getLogger(__name__)


@register_node("transform")
class TransformNode(BaseNode):
    """Node for transforming data using Jinja2 templates or expressions."""

    node_type = "transform"
    display_name = "Transform"
    description = "Transform data using Jinja2 templates or Python expressions"

    input_schema = {
        "type": "object",
        "properties": {
            "input": {
                "description": "Data to transform",
            }
        },
        "required": ["input"],
    }

    output_schema = {
        "type": "object",
        "properties": {
            "result": {
                "description": "Transformed data",
            }
        },
    }

    config_schema = {
        "type": "object",
        "properties": {
            "mode": {
                "type": "string",
                "enum": ["jinja2", "jsonpath", "python"],
                "default": "jinja2",
                "description": "Transformation mode",
            },
            "template": {
                "type": "string",
                "description": "Jinja2 template string (for jinja2 mode)",
            },
            "expression": {
                "type": "string",
                "description": "Python expression or JSONPath (for python/jsonpath modes)",
            },
        },
        "required": ["template", "expression"],
    }

    async def execute(
        self,
        context: ExecutionContext,
        inputs: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """Execute transform node."""
        mode = config.get("mode", "jinja2")
        input_data = inputs.get("input")

        try:
            if mode == "jinja2":
                template_str = config.get("template", "")
                if not template_str:
                    raise ValueError("template is required for jinja2 mode")
                result = self._transform_jinja2(template_str, input_data)

            elif mode == "python":
                expression = config.get("expression", "")
                if not expression:
                    raise ValueError("expression is required for python mode")
                result = self._transform_python(expression, input_data)

            elif mode == "jsonpath":
                expression = config.get("expression", "")
                if not expression:
                    raise ValueError("expression is required for jsonpath mode")
                result = self._transform_jsonpath(expression, input_data)

            else:
                raise ValueError(f"Unknown mode: {mode}")

            logger.info(f"Transform node applied {mode} mode")
            return {"result": result}

        except Exception as e:
            logger.error(f"Transform node execution failed: {str(e)}")
            raise

    @staticmethod
    def _transform_jinja2(template_str: str, data: Any) -> Any:
        """Transform data using Jinja2."""
        template = Template(template_str)
        return template.render(data=data, **{} if not isinstance(data, dict) else data)

    @staticmethod
    def _transform_python(expression: str, data: Any) -> Any:
        """Transform data using Python expression."""
        # Restricted execution environment
        safe_dict = {
            "data": data,
            "json": json,
            "str": str,
            "int": int,
            "float": float,
            "list": list,
            "dict": dict,
            "len": len,
        }

        try:
            result = eval(expression, {"__builtins__": {}}, safe_dict)
            return result
        except Exception as e:
            raise RuntimeError(f"Python expression evaluation failed: {str(e)}") from e

    @staticmethod
    def _transform_jsonpath(path: str, data: Any) -> Any:
        """
        Simple JSONPath implementation.
        Supports: $.field, $.field.subfield, $.field[0]
        """
        if not isinstance(data, (dict, list)):
            return None

        parts = path.strip("$").strip("/").split("/") if path.startswith("$") or path.startswith("/") else path.split("/")
        current = data

        for part in parts:
            if not part:
                continue

            # Handle array access: field[0]
            if "[" in part and "]" in part:
                field = part[: part.index("[")]
                index = int(part[part.index("[") + 1 : part.index("]")])

                if isinstance(current, dict) and field in current:
                    current = current[field]
                elif isinstance(current, list) and field == "":
                    pass  # Already in list
                else:
                    return None

                if isinstance(current, list) and 0 <= index < len(current):
                    current = current[index]
                else:
                    return None
            else:
                # Regular field access
                if isinstance(current, dict) and part in current:
                    current = current[part]
                else:
                    return None

        return current
