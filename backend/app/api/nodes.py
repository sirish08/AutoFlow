"""Node registry API routes."""

import logging
from typing import Any

from fastapi import APIRouter

from app.nodes.registry import get_all_nodes

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/nodes", tags=["nodes"])


@router.get("", response_model=dict[str, Any])
async def list_nodes() -> dict[str, Any]:
    """Get all available node types and their schemas."""
    try:
        nodes = get_all_nodes()
        logger.info(f"Listed {len(nodes)} node types")
        return {"nodes": nodes}
    except Exception as e:
        logger.error(f"Error listing nodes: {str(e)}")
        raise


@router.get("/registry", response_model=dict[str, Any])
async def get_registry() -> dict[str, Any]:
    """Get the node registry (alias for list_nodes)."""
    try:
        nodes = get_all_nodes()
        logger.info(f"Registry: {len(nodes)} node types")
        return nodes
    except Exception as e:
        logger.error(f"Error getting registry: {str(e)}")
        raise
