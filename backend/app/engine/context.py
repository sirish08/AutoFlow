from dataclasses import dataclass, field
from typing import Any


@dataclass
class ExecutionContext:
    """Context object passed through workflow execution."""

    node_results: dict[str, Any] = field(default_factory=dict)
    """Results from executed nodes, keyed by node ID."""

    global_variables: dict[str, Any] = field(default_factory=dict)
    """Global variables available throughout the workflow."""

    logs: list[dict[str, Any]] = field(default_factory=list)
    """Execution logs."""

    status: str = "pending"
    """Current execution status: pending, running, completed, failed."""

    error: str | None = None
    """Error message if execution failed."""

    def get_node_output(self, node_id: str) -> Any:
        """Get the output of a previously executed node."""
        return self.node_results.get(node_id)

    def set_node_result(self, node_id: str, result: Any) -> None:
        """Set the result of a node execution."""
        self.node_results[node_id] = result

    def add_log(self, node_id: str, level: str, message: str, data: Any = None) -> None:
        """Add a log entry."""
        log_entry = {
            "node_id": node_id,
            "level": level,
            "message": message,
            "data": data,
        }
        self.logs.append(log_entry)

    def get_variable(self, name: str, default: Any = None) -> Any:
        """Get a global variable."""
        return self.global_variables.get(name, default)

    def set_variable(self, name: str, value: Any) -> None:
        """Set a global variable."""
        self.global_variables[name] = value

    def to_dict(self) -> dict[str, Any]:
        """Convert context to dictionary for serialization."""
        return {
            "node_results": self.node_results,
            "global_variables": self.global_variables,
            "logs": self.logs,
            "status": self.status,
            "error": self.error,
        }
