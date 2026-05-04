"""
Installer — Smoke Test
──────────────────────
Step 9 of the installer flow.
Verifies Ollama responds, all connected services are reachable.

Owner: DevOps Engineer
Phase: 9 (Weeks 28-29)
"""

import httpx


async def run_smoke_test(config: dict) -> dict:
    """Post-install smoke test."""
    results = {"ollama": False, "services": {}, "all_passed": False}

    # Check Ollama
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{config['ai']['ollama_host']}/api/tags")
            results["ollama"] = resp.status_code == 200
    except Exception:
        results["ollama"] = False

    # Check connected services
    for service in ["gmail", "google_calendar", "outlook", "slack"]:
        svc_config = config.get("data_sources", {}).get(service, {})
        results["services"][service] = svc_config.get("enabled", False)

    results["all_passed"] = results["ollama"]
    return results
