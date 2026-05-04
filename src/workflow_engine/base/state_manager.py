"""
State Manager
─────────────
Persists and recovers workflow execution state.
Enables workflows to resume after crashes or sleep/wake cycles.

Owner: Backend Engineers
Phase: 3-4
"""

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Any
import json


@dataclass
class WorkflowState:
    """Serializable workflow execution state."""
    workflow_id: str
    workflow_name: str
    current_node: str
    status: str
    context_data: dict[str, Any]
    started_at: str
    updated_at: str
    execution_path: list[str]


class StateManager:
    """
    Manages workflow state persistence to SQLite.

    Ensures that if the agent crashes mid-workflow, it can resume
    from the last saved checkpoint rather than starting over.
    """

    def __init__(self, db_path: str) -> None:
        self._db_path = db_path
        # TODO: Initialize SQLite connection

    async def save_state(self, state: WorkflowState) -> None:
        """Persist workflow state to SQLite."""
        state.updated_at = datetime.now().isoformat()
        # TODO: Upsert into workflow_states table
        pass

    async def load_state(self, workflow_id: str) -> WorkflowState | None:
        """Load a previously saved workflow state."""
        # TODO: Query workflow_states table
        return None

    async def clear_state(self, workflow_id: str) -> None:
        """Remove completed workflow state."""
        # TODO: Delete from workflow_states table
        pass

    async def list_active(self) -> list[WorkflowState]:
        """List all workflows that were interrupted and need resuming."""
        # TODO: Query for non-completed states
        return []
