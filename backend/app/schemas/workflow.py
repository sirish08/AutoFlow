from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class NodeData(BaseModel):
    """Schema for workflow node data."""

    id: str = Field(..., description="Unique node ID")
    type: str = Field(..., description="Node type (e.g., 'llm', 'http', 'file_read')")
    display_name: str = Field(..., description="Display name for the node")
    position: dict[str, float] = Field(default_factory=dict, description="Position in the editor {x, y}")
    config: dict[str, Any] = Field(default_factory=dict, description="Node-specific configuration")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "node-1",
                "type": "llm",
                "display_name": "Ask Claude",
                "position": {"x": 100, "y": 100},
                "config": {"model": "claude-3-sonnet", "temperature": 0.7},
            }
        }


class EdgeData(BaseModel):
    """Schema for workflow edge (connection) data."""

    id: str = Field(..., description="Unique edge ID")
    source: str = Field(..., description="Source node ID")
    target: str = Field(..., description="Target node ID")
    source_handle: str = Field(default="output", description="Output handle of source node")
    target_handle: str = Field(default="input", description="Input handle of target node")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "edge-1",
                "source": "node-1",
                "target": "node-2",
                "source_handle": "output",
                "target_handle": "input",
            }
        }


class WorkflowCreate(BaseModel):
    """Schema for creating a new workflow."""

    name: str = Field(..., min_length=1, max_length=255, description="Workflow name")
    description: Optional[str] = Field(default=None, description="Workflow description")
    nodes_json: list[NodeData] = Field(default_factory=list, description="List of nodes")
    edges_json: list[EdgeData] = Field(default_factory=list, description="List of edges")
    schedule_type: str = Field(default="none", description="Schedule type: none, cron, or interval")
    schedule_config: Optional[dict[str, Any]] = Field(default=None, description="Schedule configuration")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Daily Report",
                "description": "Generate and send daily reports",
                "nodes_json": [],
                "edges_json": [],
                "schedule_type": "cron",
                "schedule_config": {"cron": "0 9 * * *"},
            }
        }


class WorkflowUpdate(BaseModel):
    """Schema for updating a workflow."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None)
    nodes_json: Optional[list[NodeData]] = Field(default=None)
    edges_json: Optional[list[EdgeData]] = Field(default=None)
    schedule_type: Optional[str] = Field(default=None)
    schedule_config: Optional[dict[str, Any]] = Field(default=None)
    is_active: Optional[bool] = Field(default=None)


class WorkflowResponse(BaseModel):
    """Schema for workflow response."""

    id: str
    name: str
    description: Optional[str]
    nodes_json: list[NodeData]
    edges_json: list[EdgeData]
    schedule_type: str
    schedule_config: Optional[dict[str, Any]]
    is_active: bool
    created_at: Optional[str]
    updated_at: Optional[str]

    class Config:
        from_attributes = True


class WorkflowRunResponse(BaseModel):
    """Schema for workflow run response."""

    id: str
    workflow_id: str
    status: str
    started_at: Optional[str]
    completed_at: Optional[str]
    result_json: Optional[dict[str, Any]]
    error_message: Optional[str]
    logs_json: Optional[dict[str, Any]]

    class Config:
        from_attributes = True


class ExecuteRequest(BaseModel):
    """Schema for executing a workflow."""

    nodes_json: list[NodeData] = Field(..., description="Nodes to execute")
    edges_json: list[EdgeData] = Field(..., description="Edges defining node connections")
    variables: Optional[dict[str, Any]] = Field(default=None, description="Initial variables for execution")

    class Config:
        json_schema_extra = {
            "example": {
                "nodes_json": [
                    {
                        "id": "node-1",
                        "type": "llm",
                        "display_name": "Ask Claude",
                        "position": {"x": 0, "y": 0},
                        "config": {"model": "claude-3-sonnet"},
                    }
                ],
                "edges_json": [],
                "variables": {"user_input": "Hello"},
            }
        }
