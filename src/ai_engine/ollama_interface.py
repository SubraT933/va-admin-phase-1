"""
Ollama Interface
────────────────
Complete implementation for the local LLM runtime.
Handles: health check, model management, inference (generate + chat),
hardware-based model selection, and streaming support.

Owner: ML/AI Engineer
Phase: 3 (Weeks 6-7)
"""

import asyncio
import json
import logging
import platform
import subprocess
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, AsyncIterator

import httpx

logger = logging.getLogger(__name__)


class ModelTier(Enum):
    """Model tiers based on hardware capability."""
    COMPACT = "compact"       # <16GB RAM → phi3:mini
    STANDARD = "standard"     # 16GB+ RAM → llama3.2:3b
    PERFORMANCE = "performance"  # 32GB+ with GPU → llama3.1:8b (future)


@dataclass
class HardwareProfile:
    """Detected hardware capabilities."""
    ram_gb: float
    cpu_cores: int
    has_gpu: bool
    gpu_name: str | None
    os_name: str
    recommended_tier: ModelTier
    recommended_model: str


@dataclass
class ModelInfo:
    """Information about a locally available model."""
    name: str
    size_gb: float
    modified_at: str
    family: str | None = None
    parameter_size: str | None = None
    quantization: str | None = None


class OllamaInterface:
    """
    Manages the local Ollama LLM runtime.

    Lifecycle:
    1. detect_hardware() → determine model tier
    2. ensure_running() → start Ollama if not running
    3. pull_model() → download model on first install
    4. generate() / chat() → run inference
    """

    def __init__(
        self,
        host: str = "http://localhost:11434",
        timeout: float = 120.0,
    ) -> None:
        self._host = host
        self._timeout = timeout
        self._client: httpx.AsyncClient | None = None
        self._current_model: str | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Lazy-init the HTTP client."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self._host,
                timeout=httpx.Timeout(self._timeout, connect=10.0),
            )
        return self._client

    # ── Health & Status ──

    async def health_check(self) -> bool:
        """Check if Ollama is running and responsive."""
        try:
            client = await self._get_client()
            resp = await client.get("/api/tags")
            return resp.status_code == 200
        except (httpx.ConnectError, httpx.TimeoutException):
            return False

    async def ensure_running(self) -> bool:
        """Start Ollama if it's not already running."""
        if await self.health_check():
            logger.info("Ollama is already running")
            return True

        logger.info("Starting Ollama...")
        try:
            if platform.system() == "Windows":
                subprocess.Popen(
                    ["ollama", "serve"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
            else:
                subprocess.Popen(
                    ["ollama", "serve"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )

            # Wait for Ollama to become responsive
            for _ in range(30):
                await asyncio.sleep(1)
                if await self.health_check():
                    logger.info("Ollama started successfully")
                    return True

            logger.error("Ollama failed to start within 30 seconds")
            return False
        except FileNotFoundError:
            logger.error("Ollama binary not found — is it installed?")
            return False

    # ── Model Management ──

    async def list_models(self) -> list[ModelInfo]:
        """List all locally available models."""
        client = await self._get_client()
        resp = await client.get("/api/tags")
        resp.raise_for_status()
        data = resp.json()

        models = []
        for m in data.get("models", []):
            models.append(ModelInfo(
                name=m.get("name", ""),
                size_gb=round(m.get("size", 0) / (1024**3), 2),
                modified_at=m.get("modified_at", ""),
                family=m.get("details", {}).get("family"),
                parameter_size=m.get("details", {}).get("parameter_size"),
                quantization=m.get("details", {}).get("quantization_level"),
            ))
        return models

    async def has_model(self, model_name: str) -> bool:
        """Check if a specific model is available locally."""
        models = await self.list_models()
        return any(m.name == model_name or m.name.startswith(model_name) for m in models)

    async def pull_model(
        self,
        model_name: str,
        on_progress: Any | None = None,
    ) -> bool:
        """
        Pull/download a model from the Ollama registry.
        Supports progress callback for UI progress bars.
        """
        logger.info(f"Pulling model: {model_name}")
        client = await self._get_client()

        try:
            async with client.stream(
                "POST", "/api/pull", json={"name": model_name}
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line.strip():
                        data = json.loads(line)
                        status = data.get("status", "")
                        if on_progress and "completed" in data and "total" in data:
                            pct = (data["completed"] / data["total"]) * 100
                            await on_progress(status, pct)
                        elif on_progress:
                            await on_progress(status, -1)

            logger.info(f"Model {model_name} pulled successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to pull model {model_name}: {e}")
            return False

    async def delete_model(self, model_name: str) -> bool:
        """Delete a locally stored model."""
        client = await self._get_client()
        resp = await client.delete("/api/delete", json={"name": model_name})
        return resp.status_code == 200

    # ── Inference ──

    async def generate(
        self,
        prompt: str,
        model: str | None = None,
        system: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        format: str | None = None,
    ) -> str:
        """
        Run single-shot inference. Returns the full response text.

        Args:
            prompt: The user prompt
            model: Model name (uses current/default if None)
            system: System prompt for role/behavior instruction
            temperature: Creativity (0.0 = deterministic, 1.0 = creative)
            max_tokens: Maximum response tokens
            format: "json" for structured JSON output
        """
        model = model or self._current_model or "llama3.2:3b"
        client = await self._get_client()

        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if system:
            payload["system"] = system
        if max_tokens:
            payload["options"]["num_predict"] = max_tokens
        if format:
            payload["format"] = format

        resp = await client.post("/api/generate", json=payload)
        resp.raise_for_status()
        result = resp.json()

        logger.debug(
            f"Generate: {len(prompt)} chars → {len(result.get('response', ''))} chars "
            f"({result.get('eval_count', 0)} tokens, "
            f"{result.get('eval_duration', 0) / 1e9:.1f}s)"
        )
        return result.get("response", "")

    async def chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
        format: str | None = None,
    ) -> str:
        """
        Chat-style inference with message history.

        messages format: [{"role": "system"|"user"|"assistant", "content": "..."}]
        """
        model = model or self._current_model or "llama3.2:3b"
        client = await self._get_client()

        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if format:
            payload["format"] = format

        resp = await client.post("/api/chat", json=payload)
        resp.raise_for_status()
        result = resp.json()
        return result.get("message", {}).get("content", "")

    async def generate_stream(
        self,
        prompt: str,
        model: str | None = None,
        system: str | None = None,
    ) -> AsyncIterator[str]:
        """Stream inference tokens as they're generated."""
        model = model or self._current_model or "llama3.2:3b"
        client = await self._get_client()

        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "stream": True,
        }
        if system:
            payload["system"] = system

        async with client.stream("POST", "/api/generate", json=payload) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line.strip():
                    data = json.loads(line)
                    token = data.get("response", "")
                    if token:
                        yield token

    # ── Model Selection ──

    def set_model(self, model_name: str) -> None:
        """Set the default model for inference."""
        self._current_model = model_name

    async def close(self) -> None:
        """Clean up HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()


class ModelSelector:
    """
    Selects the optimal Ollama model based on detected hardware.

    Selection logic from SDLC:
    - <16GB RAM → phi3:mini (3.8B, compact)
    - 16GB+ RAM → llama3.2:3b (best quality/speed balance)
    - 32GB+ with GPU → llama3.1:8b (future, best quality)
    """

    @staticmethod
    def detect_hardware() -> HardwareProfile:
        """Detect hardware capabilities of the current machine."""
        import psutil

        ram_gb = psutil.virtual_memory().total / (1024**3)
        cpu_cores = psutil.cpu_count(logical=False) or 1

        # GPU detection
        has_gpu = False
        gpu_name = None

        # Check for Apple Silicon Neural Engine
        if platform.system() == "Darwin" and platform.machine() == "arm64":
            has_gpu = True
            gpu_name = f"Apple {platform.processor()} Neural Engine"

        # Check for NVIDIA GPU
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                capture_output=True, text=True, timeout=5,
            )
            if result.returncode == 0 and result.stdout.strip():
                has_gpu = True
                gpu_name = result.stdout.strip().split("\n")[0]
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        # Determine tier and model
        if ram_gb >= 32 and has_gpu:
            tier = ModelTier.PERFORMANCE
            model = "llama3.1:8b"
        elif ram_gb >= 16:
            tier = ModelTier.STANDARD
            model = "llama3.2:3b"
        else:
            tier = ModelTier.COMPACT
            model = "phi3:mini"

        return HardwareProfile(
            ram_gb=round(ram_gb, 1),
            cpu_cores=cpu_cores,
            has_gpu=has_gpu,
            gpu_name=gpu_name,
            os_name=platform.system(),
            recommended_tier=tier,
            recommended_model=model,
        )

    @staticmethod
    async def auto_setup(ollama: OllamaInterface) -> str:
        """
        Full auto-setup: detect hardware → ensure Ollama running → pull model.
        Returns the model name to use.
        """
        hw = ModelSelector.detect_hardware()
        logger.info(
            f"Hardware: {hw.ram_gb}GB RAM, {hw.cpu_cores} cores, "
            f"GPU: {hw.gpu_name or 'None'} → Model: {hw.recommended_model}"
        )

        if not await ollama.ensure_running():
            raise RuntimeError("Failed to start Ollama")

        if not await ollama.has_model(hw.recommended_model):
            logger.info(f"Model {hw.recommended_model} not found, pulling...")
            success = await ollama.pull_model(hw.recommended_model)
            if not success:
                raise RuntimeError(f"Failed to pull model {hw.recommended_model}")

        ollama.set_model(hw.recommended_model)
        return hw.recommended_model
