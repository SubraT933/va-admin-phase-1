"""
Decision Router
────────────────
Routes workflow actions to the correct execution method:
  1. API Client (preferred — fast, reliable)
  2. Playwright Browser Agent (fallback for web UIs)
  3. Desktop Automation (last resort for native apps)

Uses the Execution Decision Logic table from Section 3.4 of the SDLC.

Owner: Automation Engineer
Phase: 5 (Week 20)
"""

from enum import Enum
from typing import Any


class ExecutionMethod(Enum):
    API = "api"
    PLAYWRIGHT = "playwright"
    DESKTOP = "desktop"
    MANUAL = "manual"  # Notify CEO to act manually


# Decision logic from SDLC Section 3.4
EXECUTION_TABLE: dict[str, list[ExecutionMethod]] = {
    "book_google_calendar":   [ExecutionMethod.API, ExecutionMethod.PLAYWRIGHT, ExecutionMethod.MANUAL],
    "book_outlook_meeting":   [ExecutionMethod.API, ExecutionMethod.DESKTOP, ExecutionMethod.MANUAL],
    "send_gmail_reply":       [ExecutionMethod.API, ExecutionMethod.PLAYWRIGHT, ExecutionMethod.MANUAL],
    "book_via_calendly":      [ExecutionMethod.PLAYWRIGHT, ExecutionMethod.MANUAL],
    "create_asana_task":      [ExecutionMethod.API, ExecutionMethod.PLAYWRIGHT],
    "book_travel":            [ExecutionMethod.PLAYWRIGHT, ExecutionMethod.MANUAL],
    "retrieve_confidential":  [ExecutionMethod.API, ExecutionMethod.PLAYWRIGHT, ExecutionMethod.MANUAL],
    "fetch_briefing_web":     [ExecutionMethod.PLAYWRIGHT, ExecutionMethod.API],
}


class DecisionRouter:
    """
    Selects the best execution method for a workflow action.
    Tries methods in priority order, falling back on failure.
    """

    def __init__(self, api_client: Any, playwright_agent: Any, desktop_agent: Any) -> None:
        self._api = api_client
        self._playwright = playwright_agent
        self._desktop = desktop_agent

    async def execute(self, action_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Execute action using the best available method with fallback."""
        methods = EXECUTION_TABLE.get(action_name, [ExecutionMethod.MANUAL])

        for method in methods:
            try:
                result = await self._execute_with(method, action_name, payload)
                return {"success": True, "method": method.value, "result": result}
            except Exception as e:
                continue  # Try next fallback

        return {"success": False, "method": "manual", "error": "All methods failed"}

    async def _execute_with(
        self, method: ExecutionMethod, action: str, payload: dict
    ) -> Any:
        """Dispatch to the correct execution sub-module."""
        if method == ExecutionMethod.API:
            return await self._api.execute(action, payload)
        elif method == ExecutionMethod.PLAYWRIGHT:
            return await self._playwright.execute(action, payload)
        elif method == ExecutionMethod.DESKTOP:
            return await self._desktop.execute(action, payload)
        else:
            raise NotImplementedError("Manual action required")
