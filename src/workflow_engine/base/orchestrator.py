"""
Base Workflow Orchestrator
─────────────────────────
Abstract base class for all 5 workflow orchestrators.
Each workflow (Briefing, Mails, Calendar, Task Tracking, Confidential)
extends this class and implements its specific decision tree.

Owner: Backend Engineers
Phase: 4 (Weeks 8-17)
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class WorkflowStatus(Enum):
    """Current state of a workflow execution."""
    IDLE = "idle"
    TRIGGERED = "triggered"
    RUNNING = "running"
    AWAITING_CEO = "awaiting_ceo"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class WorkflowContext:
    """Context passed through the workflow pipeline."""
    workflow_id: str
    trigger_source: str              # "schedule" | "event" | "manual"
    trigger_time: datetime = field(default_factory=datetime.now)
    status: WorkflowStatus = WorkflowStatus.IDLE
    data: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    ceo_approval_required: bool = False


class BaseOrchestrator(ABC):
    """
    Base orchestrator that all 5 workflow modules extend.

    Lifecycle:
        1. trigger()    — Initiates the workflow
        2. validate()   — Checks preconditions
        3. execute()    — Runs the workflow decision tree
        4. finalize()   — Logs, notifies, cleans up
    """

    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        self._status = WorkflowStatus.IDLE

    async def run(self, context: WorkflowContext) -> WorkflowContext:
        """Execute the full workflow lifecycle."""
        try:
            context.status = WorkflowStatus.TRIGGERED
            context = await self.validate(context)

            context.status = WorkflowStatus.RUNNING
            context = await self.execute(context)

            context.status = WorkflowStatus.COMPLETED
            context = await self.finalize(context)

        except Exception as e:
            context.status = WorkflowStatus.FAILED
            context.errors.append(str(e))
            await self.on_error(context, e)

        return context

    @abstractmethod
    async def validate(self, context: WorkflowContext) -> WorkflowContext:
        """Validate preconditions before execution."""
        ...

    @abstractmethod
    async def execute(self, context: WorkflowContext) -> WorkflowContext:
        """Execute the main workflow decision tree."""
        ...

    @abstractmethod
    async def finalize(self, context: WorkflowContext) -> WorkflowContext:
        """Log results, send notifications, clean up."""
        ...

    async def on_error(self, context: WorkflowContext, error: Exception) -> None:
        """Handle workflow errors. Override for custom error handling."""
        # TODO: Log to event logger, notify CEO if critical
        pass
