"""File I/O nodes for reading and writing files."""

import json
import logging
from pathlib import Path
from typing import Any

import aiofiles

from app.engine.context import ExecutionContext
from app.nodes.base import BaseNode
from app.nodes.registry import register_node

logger = logging.getLogger(__name__)


@register_node("file_read")
class FileReadNode(BaseNode):
    """Node for reading files."""

    node_type = "file_read"
    display_name = "Read File"
    description = "Read content from a file"

    input_schema = {
        "type": "object",
        "properties": {},
        "required": [],
    }

    output_schema = {
        "type": "object",
        "properties": {
            "content": {
                "description": "File content (string or object if JSON)",
            }
        },
    }

    config_schema = {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path to file to read",
            },
            "encoding": {
                "type": "string",
                "default": "utf-8",
                "description": "File encoding",
            },
            "parse_json": {
                "type": "boolean",
                "default": False,
                "description": "Parse JSON files",
            },
        },
        "required": ["file_path"],
    }

    async def execute(
        self,
        context: ExecutionContext,
        inputs: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """Execute file read node."""
        file_path = config.get("file_path")
        encoding = config.get("encoding", "utf-8")
        parse_json = config.get("parse_json", False)

        if not file_path:
            raise ValueError("file_path is required in config")

        try:
            file_path = Path(file_path).expanduser()

            async with aiofiles.open(file_path, "r", encoding=encoding) as f:
                content = await f.read()

            if parse_json or file_path.suffix == ".json":
                try:
                    content = json.loads(content)
                except json.JSONDecodeError as e:
                    logger.warning(f"Failed to parse JSON: {str(e)}")

            logger.info(f"Read file: {file_path}")
            return {"content": content}

        except FileNotFoundError as e:
            logger.error(f"File not found: {file_path}")
            raise RuntimeError(f"File not found: {file_path}") from e
        except Exception as e:
            logger.error(f"Failed to read file {file_path}: {str(e)}")
            raise


@register_node("file_write")
class FileWriteNode(BaseNode):
    """Node for writing files."""

    node_type = "file_write"
    display_name = "Write File"
    description = "Write content to a file"

    input_schema = {
        "type": "object",
        "properties": {
            "input": {
                "description": "Content to write",
            }
        },
        "required": ["input"],
    }

    output_schema = {
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "Path where file was written",
            },
            "bytes_written": {
                "type": "integer",
                "description": "Number of bytes written",
            },
        },
    }

    config_schema = {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path where to write file",
            },
            "encoding": {
                "type": "string",
                "default": "utf-8",
                "description": "File encoding",
            },
            "create_dirs": {
                "type": "boolean",
                "default": True,
                "description": "Create parent directories if needed",
            },
        },
        "required": ["file_path"],
    }

    async def execute(
        self,
        context: ExecutionContext,
        inputs: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """Execute file write node."""
        file_path = config.get("file_path")
        encoding = config.get("encoding", "utf-8")
        create_dirs = config.get("create_dirs", True)
        content = inputs.get("input", "")

        if not file_path:
            raise ValueError("file_path is required in config")

        try:
            file_path = Path(file_path).expanduser()

            # Create parent directories if needed
            if create_dirs:
                file_path.parent.mkdir(parents=True, exist_ok=True)

            # Convert content to string if needed
            if isinstance(content, dict) or isinstance(content, list):
                content = json.dumps(content, indent=2)
            elif not isinstance(content, str):
                content = str(content)

            async with aiofiles.open(file_path, "w", encoding=encoding) as f:
                await f.write(content)

            logger.info(f"Wrote file: {file_path}")
            return {
                "path": str(file_path),
                "bytes_written": len(content.encode(encoding)),
            }

        except Exception as e:
            logger.error(f"Failed to write file {file_path}: {str(e)}")
            raise
