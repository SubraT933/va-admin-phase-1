"""
Trigger Manager
───────────────
Manages all workflow triggers: scheduled (cron-like), event-based, and manual.
Routes triggers to the correct workflow orchestrator.

Owner: Backend Engineers
Phase: 4A (Week 8)
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Callable


class TriggerType(Enum):
    """Types of workflow triggers."""
    SCHEDULED = "scheduled"         # Daily briefing at 7:30am
    EVENT = "event"                 # New email arrived, meeting in 30min
    MANUAL = "manual"               # CEO explicitly requests


@dataclass
class TriggerRule:
    """A registered trigger rule."""
    trigger_id: str
    trigger_type: TriggerType
    workflow_name: str
    schedule: str | None = None      # Cron expression for scheduled triggers
    event_pattern: str | None = None  # Event name pattern for event triggers
    enabled: bool = True
    last_fired: datetime | None = None


class TriggerManager:
    """
    Central trigger manager for all workflows.

    Responsibilities:
    - Register/unregister trigger rules
    - Evaluate scheduled triggers on a timer loop
    - Accept event-based triggers from connectors (mail, calendar, etc.)
    - Accept manual triggers from the UI
    - Route to the correct workflow orchestrator
    """

    def __init__(self) -> None:
        self._rules: dict[str, TriggerRule] = {}
        self._handlers: dict[str, Callable] = {}

    def register(self, rule: TriggerRule, handler: Callable) -> None:
        """Register a new trigger rule with its handler."""
        self._rules[rule.trigger_id] = rule
        self._handlers[rule.trigger_id] = handler

    def unregister(self, trigger_id: str) -> None:
        """Remove a trigger rule."""
        self._rules.pop(trigger_id, None)
        self._handlers.pop(trigger_id, None)

    async def fire(self, trigger_id: str, payload: dict[str, Any] | None = None) -> Any:
        """Fire a specific trigger with optional payload."""
        rule = self._rules.get(trigger_id)
        if rule and rule.enabled:
            rule.last_fired = datetime.now()
            handler = self._handlers[trigger_id]
            return await handler(payload or {})
        return None

    async def check_scheduled_triggers(self) -> None:
        """Called on a timer loop. Checks if any scheduled triggers should fire."""
        # TODO: Implement cron expression evaluation
        # Compare current time against each scheduled rule
        pass

    async def emit_event(self, event_name: str, payload: dict[str, Any]) -> None:
        """Called by connectors when an event occurs (new mail, calendar update, etc.)."""
        for rule_id, rule in self._rules.items():
            if (
                rule.trigger_type == TriggerType.EVENT
                and rule.event_pattern == event_name
                and rule.enabled
            ):
                await self.fire(rule_id, payload)
