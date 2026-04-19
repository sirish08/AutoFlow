import asyncio
import logging
from collections import defaultdict, deque
from typing import Any

from app.engine.context import ExecutionContext
from app.nodes.registry import get_node_class
from app.schemas.workflow import EdgeData, NodeData

logger = logging.getLogger(__name__)


class WorkflowExecutor:
    """Executes workflows by building and traversing a DAG of nodes."""

    def __init__(self, timeout_seconds: float = 3600.0):
        """
        Initialize the executor.

        Args:
            timeout_seconds: Maximum time to allow for workflow execution.
        """
        self.timeout_seconds = timeout_seconds

    async def execute(
        self,
        nodes: list[NodeData],
        edges: list[EdgeData],
        initial_variables: dict[str, Any] | None = None,
    ) -> ExecutionContext:
        """
        Execute a workflow.

        Args:
            nodes: List of node definitions.
            edges: List of edge definitions connecting nodes.
            initial_variables: Initial variables to set in the context.

        Returns:
            ExecutionContext with results and logs.
        """
        context = ExecutionContext(status="running")
        if initial_variables:
            context.global_variables.update(initial_variables)

        try:
            # Build DAG and get execution order
            execution_order = self._build_dag(nodes, edges)
            logger.info(f"Execution order: {execution_order}")

            # Execute nodes in topological order
            for node_id in execution_order:
                node_def = next((n for n in nodes if n.id == node_id), None)
                if not node_def:
                    raise ValueError(f"Node {node_id} not found")

                try:
                    # Get node inputs from previous node outputs
                    node_inputs = self._resolve_inputs(node_def, edges, context)

                    # Get node class and execute
                    node_class = get_node_class(node_def.type)
                    if not node_class:
                        raise ValueError(f"Unknown node type: {node_def.type}")

                    node_instance = node_class()
                    result = await asyncio.wait_for(
                        node_instance.execute(context, node_inputs, node_def.config),
                        timeout=self.timeout_seconds,
                    )

                    context.set_node_result(node_id, result)
                    context.add_log(node_id, "INFO", f"Node executed successfully", {"result": result})
                    logger.info(f"Node {node_id} completed with result: {result}")

                except asyncio.TimeoutError:
                    error_msg = f"Node {node_id} execution timed out after {self.timeout_seconds} seconds"
                    context.add_log(node_id, "ERROR", error_msg)
                    raise RuntimeError(error_msg)
                except Exception as e:
                    error_msg = f"Node {node_id} execution failed: {str(e)}"
                    context.add_log(node_id, "ERROR", error_msg)
                    raise RuntimeError(error_msg) from e

            context.status = "completed"
            logger.info("Workflow execution completed successfully")

        except Exception as e:
            context.status = "failed"
            context.error = str(e)
            logger.error(f"Workflow execution failed: {str(e)}", exc_info=True)

        return context

    def _build_dag(self, nodes: list[NodeData], edges: list[EdgeData]) -> list[str]:
        """
        Build DAG and return nodes in topological order.

        Args:
            nodes: List of nodes.
            edges: List of edges.

        Returns:
            List of node IDs in execution order.

        Raises:
            ValueError: If the DAG contains cycles.
        """
        # Build adjacency list
        graph: dict[str, list[str]] = defaultdict(list)
        in_degree: dict[str, int] = {node.id: 0 for node in nodes}

        for edge in edges:
            graph[edge.source].append(edge.target)
            in_degree[edge.target] = in_degree.get(edge.target, 0) + 1

        # Kahn's algorithm for topological sort
        queue = deque([node_id for node_id in in_degree if in_degree[node_id] == 0])
        result = []

        while queue:
            node_id = queue.popleft()
            result.append(node_id)

            for neighbor in graph[node_id]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(result) != len(nodes):
            raise ValueError("Workflow contains cycles")

        return result

    def _resolve_inputs(self, node_def: NodeData, edges: list[EdgeData], context: ExecutionContext) -> dict[str, Any]:
        """
        Resolve inputs for a node from previous node outputs.

        Args:
            node_def: The node definition.
            edges: List of edges in the workflow.
            context: Current execution context.

        Returns:
            Dictionary of resolved inputs.
        """
        inputs = {}

        # Find all incoming edges to this node
        incoming_edges = [e for e in edges if e.target == node_def.id]

        for edge in incoming_edges:
            source_output = context.get_node_output(edge.source)
            target_handle = edge.target_handle or "input"

            if target_handle not in inputs:
                inputs[target_handle] = source_output
            else:
                # If multiple edges to same handle, create a list
                if not isinstance(inputs[target_handle], list):
                    inputs[target_handle] = [inputs[target_handle]]
                inputs[target_handle].append(source_output)

        return inputs


# Global executor instance
executor = WorkflowExecutor()
