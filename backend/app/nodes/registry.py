"""Node type registry."""

import logging
from typing import Any, Type

logger = logging.getLogger(__name__)

# Global registry mapping node type names to classes
_NODE_REGISTRY: dict[str, Type["BaseNode"]] = {}  # noqa: F821


def register_node(node_type: str) -> callable:
    """
    Decorator to register a node class.

    Args:
        node_type: The node type identifier.

    Returns:
        Decorator function.
    """

    def decorator(cls: Type["BaseNode"]) -> Type["BaseNode"]:  # noqa: F821
        if node_type in _NODE_REGISTRY:
            logger.warning(f"Node type '{node_type}' already registered, overwriting")
        _NODE_REGISTRY[node_type] = cls
        logger.debug(f"Registered node type: {node_type} -> {cls.__name__}")
        return cls

    return decorator


def get_node_class(node_type: str) -> Type["BaseNode"] | None:  # noqa: F821
    """
    Get a node class by type.

    Args:
        node_type: The node type identifier.

    Returns:
        The node class, or None if not found.
    """
    return _NODE_REGISTRY.get(node_type)


def get_all_nodes() -> dict[str, dict[str, Any]]:
    """
    Get all registered nodes with their metadata.

    Returns:
        Dictionary mapping node type to node metadata.
    """
    result = {}
    for node_type, node_class in _NODE_REGISTRY.items():
        result[node_type] = {
            "type": node_type,
            "display_name": node_class.display_name,
            "description": node_class.description,
            "input_schema": node_class.input_schema,
            "output_schema": node_class.output_schema,
            "config_schema": node_class.config_schema,
        }
    return result
