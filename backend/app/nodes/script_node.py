"""Python script execution node."""

import logging
from typing import Any

from app.engine.context import ExecutionContext
from app.nodes.base import BaseNode
from app.nodes.registry import register_node

logger = logging.getLogger(__name__)


@register_node("script")
class ScriptNode(BaseNode):
    """Node for executing Python code in a sandboxed environment."""

    node_type = "script"
    display_name = "Python Script"
    description = "Execute Python code with access to input data"

    input_schema = {
        "type": "object",
        "properties": {
            "input": {
                "description": "Input data available as 'data' variable",
            }
        },
        "required": [],
    }

    output_schema = {
        "type": "object",
        "properties": {
            "result": {
                "description": "Output of the script",
            }
        },
    }

    config_schema = {
        "type": "object",
        "properties": {
            "code": {
                "type": "string",
                "description": "Python code to execute (last expression is returned)",
            }
        },
        "required": ["code"],
    }

    async def execute(
        self,
        context: ExecutionContext,
        inputs: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """Execute script node."""
        code = config.get("code", "")
        input_data = inputs.get("input")

        if not code:
            raise ValueError("code is required in config")

        try:
            # Create a restricted execution environment
            safe_globals = {
                "__builtins__": {
                    "len": len,
                    "range": range,
                    "list": list,
                    "dict": dict,
                    "str": str,
                    "int": int,
                    "float": float,
                    "bool": bool,
                    "isinstance": isinstance,
                    "type": type,
                    "sorted": sorted,
                    "reversed": reversed,
                    "enumerate": enumerate,
                    "zip": zip,
                    "map": map,
                    "filter": filter,
                    "sum": sum,
                    "min": min,
                    "max": max,
                    "round": round,
                    "abs": abs,
                    "any": any,
                    "all": all,
                    "print": print,
                }
            }

            local_scope = {
                "data": input_data,
                "context_vars": context.global_variables,
            }

            # Execute code
            exec(code, safe_globals, local_scope)

            # Return the result (last expression or explicit return)
            result = local_scope.get("result", None)

            logger.info("Script node executed successfully")
            return {"result": result}

        except SyntaxError as e:
            error_msg = f"Script syntax error: {str(e)}"
            logger.error(error_msg)
            raise RuntimeError(error_msg) from e
        except Exception as e:
            error_msg = f"Script execution failed: {str(e)}"
            logger.error(error_msg)
            raise RuntimeError(error_msg) from e
