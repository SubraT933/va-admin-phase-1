"""
Personal AI Agent — Main Application Entry Point
─────────────────────────────────────────────────
Initializes all layers, starts background services,
and runs the agent loop.

Usage:
    python -m src.main
"""

import asyncio
import logging
import sys
from pathlib import Path

# Ensure project root is on sys.path for imports
_project_root = str(Path(__file__).resolve().parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

import yaml

from src.ai_engine.ollama_interface import OllamaInterface, ModelSelector
from src.memory.stores import SQLiteStore, ChromaDBStore, EventLogger, PreferencesStore
from src.reliability.reliability import Watchdog, HealthMonitor, StorageManager
from src.security.security import Encryption, AuditLogger, AccessMatrix
from src.connectors.connectors import OAuthManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(name)-25s │ %(levelname)-7s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("agent")


def load_config(path: str = "config/default_config.yaml") -> dict:
    """Load configuration from YAML file."""
    config_path = Path(path)
    if config_path.exists():
        with open(config_path) as f:
            return yaml.safe_load(f)
    logger.warning(f"Config not found at {path}, using defaults")
    return {}


class PersonalAIAgent:
    """
    Main agent coordinator. Initializes all layers and runs the agent loop.

    Startup sequence:
    1. Load configuration
    2. Initialize SQLite + ChromaDB
    3. Initialize encryption + security
    4. Start Ollama + auto-select model
    5. Start Watchdog + Health Monitor
    6. Connect data sources (OAuth)
    7. Initialize workflow engines
    8. Enter main event loop
    """

    def __init__(self, config: dict | None = None) -> None:
        self.config = config or load_config()
        self._running = False

        # Core stores
        self.db: SQLiteStore | None = None
        self.vector_store: ChromaDBStore | None = None
        self.event_logger: EventLogger | None = None
        self.preferences: PreferencesStore | None = None

        # Services
        self.ollama: OllamaInterface | None = None
        self.encryption: Encryption | None = None
        self.audit: AuditLogger | None = None
        self.oauth: OAuthManager | None = None
        self.watchdog: Watchdog | None = None
        self.health_monitor: HealthMonitor | None = None
        self.storage_manager: StorageManager | None = None

    async def initialize(self) -> None:
        """Initialize all layers in correct dependency order."""
        logger.info("═══ Personal AI Agent — Starting ═══")

        # 1. Database
        logger.info("Initializing databases...")
        self.db = SQLiteStore()
        await self.db.initialize()

        self.vector_store = ChromaDBStore()
        await self.vector_store.initialize()

        self.event_logger = EventLogger(self.db)
        self.preferences = PreferencesStore(self.db)

        # 2. Security
        logger.info("Initializing security layer...")
        self.encryption = Encryption()
        self.audit = AuditLogger(self.db)
        await self.audit.log("system", "agent", "Agent starting")

        # 3. OAuth
        self.oauth = OAuthManager(self.db, self.encryption)

        # 4. AI Engine
        logger.info("Initializing Ollama...")
        ollama_host = self.config.get("ai", {}).get("ollama_host", "http://localhost:11434")
        self.ollama = OllamaInterface(host=ollama_host)

        try:
            model = await ModelSelector.auto_setup(self.ollama)
            logger.info(f"AI Engine ready — model: {model}")
            await self.event_logger.log("model_loaded", "system", {"model": model})
        except RuntimeError as e:
            logger.error(f"AI Engine setup failed: {e}")
            logger.info("Agent will run in limited mode without LLM")

        # 5. Reliability
        logger.info("Starting reliability services...")
        self.watchdog = Watchdog(check_interval=60)
        self.health_monitor = HealthMonitor(ollama_host=ollama_host)
        self.storage_manager = StorageManager()

        # 6. Log startup complete
        await self.event_logger.log("startup", "system", {"status": "initialized"})
        logger.info("═══ All systems initialized ═══")

    async def run(self) -> None:
        """Main agent loop — runs until stopped."""
        await self.initialize()
        self._running = True

        # Start background tasks
        tasks = [
            asyncio.create_task(self.watchdog.run_loop()),
            asyncio.create_task(self.health_monitor.run_loop()),
            asyncio.create_task(self._main_loop()),
        ]

        logger.info("Agent is running. Press Ctrl+C to stop.")

        try:
            await asyncio.gather(*tasks)
        except asyncio.CancelledError:
            pass
        finally:
            await self.shutdown()

    async def _main_loop(self) -> None:
        """Core event processing loop."""
        while self._running:
            # TODO: Process trigger manager queue
            # TODO: Check for incoming events from connectors
            # TODO: Run scheduled workflows
            await asyncio.sleep(1)

    async def shutdown(self) -> None:
        """Graceful shutdown."""
        logger.info("Shutting down...")
        self._running = False

        if self.watchdog:
            self.watchdog.stop()
        if self.health_monitor:
            self.health_monitor.stop()
        if self.event_logger:
            await self.event_logger.log("shutdown", "system", {"status": "clean"})
        if self.ollama:
            await self.ollama.close()
        if self.db:
            await self.db.close()

        logger.info("═══ Agent stopped ═══")


async def main() -> None:
    """Entry point."""
    agent = PersonalAIAgent()
    try:
        await agent.run()
    except KeyboardInterrupt:
        await agent.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
