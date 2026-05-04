"""
Decision Tree Executor
──────────────────────
Executes workflow decision trees defined from the SDLC flowcharts.
Each node is a decision point with branches based on conditions.

Owner: Backend Engineers
Phase: 4 (Weeks 8-17)
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Awaitable


class NodeType(Enum):
    """Types of decision tree nodes."""
    DECISION = "decision"       # Branch based on condition
    ACTION = "action"           # Execute an action
    ESCALATE = "escalate"       # Escalate to CEO
    TERMINAL = "terminal"       # End of branch


@dataclass
class DecisionNode:
    """A single node in the workflow decision tree."""
    node_id: str
    node_type: NodeType
    description: str
    handler: Callable[..., Awaitable[str]] | None = None  # Returns next node ID
    branches: dict[str, str] = field(default_factory=dict)  # condition -> next node ID
    metadata: dict[str, Any] = field(default_factory=dict)


class DecisionTreeExecutor:
    """
    Executes a workflow decision tree step by step.

    The tree is built from the SDLC flowcharts. Each workflow module
    constructs its tree at init time and passes it here for execution.
    """

    def __init__(self) -> None:
        self._nodes: dict[str, DecisionNode] = {}
        self._start_node: str | None = None

    def add_node(self, node: DecisionNode) -> None:
        """Register a decision node."""
        self._nodes[node.node_id] = node
        if self._start_node is None:
            self._start_node = node.node_id

    def set_start(self, node_id: str) -> None:
        """Set the starting node of the tree."""
        self._start_node = node_id

    async def execute(self, context: dict[str, Any]) -> list[str]:
        """
        Walk the decision tree from start to terminal.
        Returns the list of node IDs visited (execution path).
        """
        path: list[str] = []
        current_id = self._start_node

        while current_id and current_id in self._nodes:
            node = self._nodes[current_id]
            path.append(current_id)

            if node.node_type == NodeType.TERMINAL:
                break

            if node.handler:
                result = await node.handler(context)
                current_id = node.branches.get(result)
            else:
                # No handler — take the default branch
                current_id = node.branches.get("default")

        return path
