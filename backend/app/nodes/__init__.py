"""Node registry and auto-discovery."""

import importlib
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Import all node types to register them
from app.nodes.base import BaseNode  # noqa: F401
from app.nodes.conditional_node import ConditionalNode  # noqa: F401
from app.nodes.delay_node import DelayNode  # noqa: F401
from app.nodes.file_nodes import FileReadNode, FileWriteNode  # noqa: F401
from app.nodes.http_node import HttpNode  # noqa: F401
from app.nodes.llm_node import LLMNode  # noqa: F401
from app.nodes.script_node import ScriptNode  # noqa: F401
from app.nodes.transform_node import TransformNode  # noqa: F401

logger.info("Node modules loaded and registered")
