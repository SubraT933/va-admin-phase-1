"""
API Server — Real Gmail + Login Flow
─────────────────────────────────────
CEO connects their actual Gmail, agent fetches real emails,
classifies with Ollama, drafts replies.

Run: python src/api/server.py
"""

import asyncio
import json
import logging
import sys
import threading
from datetime import datetime
from pathlib import Path

_root = str(Path(__file__).resolve().parent.parent.parent)
if _root not in sys.path:
    sys.path.insert(0, _root)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.ai_engine.ollama_interface import OllamaInterface, ModelSelector
from src.connectors.gmail_service import GmailService
from src.workflow_engine.mails.modules import MailPipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(name)-30s │ %(levelname)-7s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("api")

app = FastAPI(title="Personal AI Agent API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:1420", "http://127.0.0.1:1420"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Global State ───
ollama: OllamaInterface | None = None
gmail: GmailService | None = None
mail_pipeline: MailPipeline | None = None
ceo_profile: dict = {}
last_fetched_at: str | None = None
mail_fetch_task: asyncio.Task | None = None

MAIL_FETCH_INTERVAL = 5 * 60 * 60  # 5 hours in seconds

PROFILE_PATH = Path.home() / ".personal-ai-agent" / "ceo_profile.json"
TONE_DEFAULT = {
    "style": "professional but warm",
    "greeting": "uses first name",
    "sign_off": "Best",
    "length": "concise — 2-4 sentences for simple replies",
    "traits": [
        "direct and decisive",
        "acknowledges good work",
        "asks clarifying questions when needed",
        "delegates with clear ownership",
    ],
    "examples": [],
}


def load_profile() -> dict:
    if PROFILE_PATH.exists():
        return json.loads(PROFILE_PATH.read_text())
    return {}


def save_profile(profile: dict) -> None:
    PROFILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    PROFILE_PATH.write_text(json.dumps(profile, indent=2))


# ─── Startup ───

@app.on_event("startup")
async def startup():
    global ollama, gmail, ceo_profile
    logger.info("Starting API server...")

    # 1. Ollama
    ollama = OllamaInterface()
    if await ollama.health_check():
        hw = ModelSelector.detect_hardware()
        ollama.set_model(hw.recommended_model)
        logger.info(f"Ollama ready — model: {hw.recommended_model}")
    else:
        logger.warning("Ollama not available — AI features disabled")

    # 2. Gmail
    gmail = GmailService()
    if gmail.has_saved_token():
        connected = await gmail.try_auto_login()
        if connected:
            logger.info(f"Gmail auto-connected: {gmail.user_email}")

    # 3. CEO Profile
    ceo_profile = load_profile()
    if ceo_profile:
        logger.info(f"CEO profile loaded: {ceo_profile.get('name', 'Unknown')}")

    # 4. Start background mail fetcher
    global mail_fetch_task
    mail_fetch_task = asyncio.create_task(_background_mail_fetcher())

    logger.info("API server ready")


# ─── Request Models ───

class SetupRequest(BaseModel):
    name: str
    company: str = ""

class EditDraftRequest(BaseModel):
    email_id: str
    new_draft: str

class ActionRequest(BaseModel):
    email_id: str


# ─── Auth & Setup Endpoints ───

@app.get("/api/auth/status")
async def auth_status():
    """Check if CEO is logged in and Gmail is connected."""
    gmail_connected = gmail is not None and gmail.is_connected
    ollama_ok = ollama is not None and await ollama.health_check()
    has_profile = bool(ceo_profile)

    return {
        "is_setup": has_profile,  # Allow entry even if Gmail is skipped
        "has_profile": has_profile,
        "gmail_connected": gmail_connected,
        "gmail_email": gmail.user_email if gmail_connected else None,
        "gmail_name": gmail.user_name if gmail_connected else None,
        "ollama_connected": ollama_ok,
        "ceo_name": ceo_profile.get("name", ""),
        "ceo_company": ceo_profile.get("company", ""),
        "has_credentials_file": gmail.has_credentials_file() if gmail else False,
    }


@app.post("/api/auth/setup")
async def setup_ceo(req: SetupRequest):
    """Step 1: CEO provides their name and company."""
    global ceo_profile
    ceo_profile = {
        "name": req.name,
        "company": req.company,
        "tone": TONE_DEFAULT,
    }
    save_profile(ceo_profile)
    logger.info(f"CEO profile saved: {req.name} @ {req.company}")
    return {"status": "ok", "name": req.name}


@app.post("/api/auth/connect-gmail")
async def connect_gmail():
    """Step 2: Start Gmail OAuth2 flow — opens browser for CEO to sign in."""
    global gmail
    if gmail is None:
        gmail = GmailService()

    if not gmail.has_credentials_file():
        creds_path = str(Path.home() / ".personal-ai-agent" / "credentials.json")
        return {
            "status": "error",
            "error": "credentials_missing",
            "message": (
                "Google OAuth credentials file not found. To connect Gmail:\n\n"
                "1. Go to https://console.cloud.google.com\n"
                "2. Create a project (or select existing)\n"
                "3. Enable 'Gmail API' in APIs & Services\n"
                "4. Go to Credentials → Create OAuth 2.0 Client ID → Desktop App\n"
                "5. Download the JSON file\n"
                f"6. Save it as: {creds_path}"
            ),
            "credentials_path": creds_path,
        }

    # Run OAuth flow in a thread (it opens a browser and blocks)
    try:
        email = await asyncio.get_event_loop().run_in_executor(
            None, gmail.start_oauth_flow
        )
        return {
            "status": "ok",
            "email": email,
            "name": gmail.user_name,
        }
    except Exception as e:
        logger.error(f"Gmail OAuth failed: {e}")
        return {"status": "error", "error": str(e)}


@app.post("/api/auth/disconnect-gmail")
async def disconnect_gmail():
    """Disconnect Gmail account."""
    if gmail:
        gmail.disconnect()
    return {"status": "disconnected"}


@app.post("/api/auth/logout")
async def logout():
    """Full logout — clear profile and Gmail."""
    global ceo_profile
    if gmail:
        gmail.disconnect()
    ceo_profile = {}
    if PROFILE_PATH.exists():
        PROFILE_PATH.unlink()
    return {"status": "logged_out"}


# ─── Background Mail Fetcher ───

async def _background_mail_fetcher():
    """Periodically fetch and process mails every 5 hours."""
    global mail_pipeline, last_fetched_at
    while True:
        await asyncio.sleep(60)  # Wait 1 min after startup before first auto-fetch
        try:
            if gmail and gmail.is_connected and ollama and await ollama.health_check():
                logger.info("[Auto-Fetch] Starting scheduled mail fetch...")
                raw_emails = gmail.fetch_inbox(max_results=15)
                if raw_emails:
                    tone = ceo_profile.get("tone", TONE_DEFAULT)
                    mail_pipeline = MailPipeline(
                        ollama=ollama,
                        known_contacts={},
                        tone_profile=tone,
                    )
                    await mail_pipeline.process_emails(raw_emails)
                    last_fetched_at = datetime.now().isoformat()
                    logger.info(f"[Auto-Fetch] Processed {len(raw_emails)} emails at {last_fetched_at}")
                else:
                    last_fetched_at = datetime.now().isoformat()
                    logger.info("[Auto-Fetch] No new emails")
            else:
                logger.debug("[Auto-Fetch] Skipped — Gmail or Ollama not ready")
        except Exception as e:
            logger.error(f"[Auto-Fetch] Failed: {e}")
        
        # Sleep for 5 hours before next fetch
        await asyncio.sleep(MAIL_FETCH_INTERVAL)


# ─── Mail Endpoints ───

@app.get("/api/mails/status")
async def mail_status():
    """Get mail fetch status including last fetched timestamp."""
    return {
        "last_fetched_at": last_fetched_at,
        "email_count": len(mail_pipeline.to_json()) if mail_pipeline else 0,
        "gmail_connected": gmail is not None and gmail.is_connected,
    }


@app.get("/api/mails/inbox")
async def fetch_inbox(max_results: int = 15):
    """Fetch real emails from CEO's Gmail inbox."""
    if not gmail or not gmail.is_connected:
        raise HTTPException(401, "Gmail not connected")
    emails = gmail.fetch_inbox(max_results=max_results)
    return {"emails": emails, "count": len(emails)}


@app.post("/api/mails/process")
async def process_emails(max_results: int = 10):
    """Fetch real emails + classify with AI + draft replies."""
    global mail_pipeline
    if not gmail or not gmail.is_connected:
        raise HTTPException(401, "Gmail not connected")
    if not ollama or not await ollama.health_check():
        raise HTTPException(503, "Ollama not available")

    # 1. Fetch real emails
    raw_emails = gmail.fetch_inbox(max_results=max_results)
    if not raw_emails:
        return {"processed": 0, "message": "No emails in inbox"}

    # 2. Set up pipeline
    tone = ceo_profile.get("tone", TONE_DEFAULT)
    mail_pipeline = MailPipeline(
        ollama=ollama,
        known_contacts={},  # Will be learned over time
        tone_profile=tone,
    )

    # 3. Process through AI
    logger.info(f"Processing {len(raw_emails)} real emails from {gmail.user_email}...")
    results = await mail_pipeline.process_emails(raw_emails)

    # Update last fetched timestamp
    last_fetched_at = datetime.now().isoformat()

    return {
        "processed": len(results),
        "action_required": sum(1 for e in results if e.intent.value == "requires_action"),
        "informational": sum(1 for e in results if e.intent.value == "informational"),
        "ambiguous": sum(1 for e in results if e.intent.value == "ambiguous"),
        "drafts_generated": sum(1 for e in results if e.draft_reply),
        "last_fetched_at": last_fetched_at,
    }


@app.get("/api/mails")
async def get_emails():
    """Get all processed emails with classifications and drafts."""
    if mail_pipeline is None:
        return {"emails": []}
    return {"emails": mail_pipeline.to_json()}


@app.post("/api/mails/approve")
async def approve_draft(req: ActionRequest):
    if mail_pipeline is None:
        raise HTTPException(500, "No emails processed yet")
    if mail_pipeline.approve_draft(req.email_id):
        return {"status": "approved", "email_id": req.email_id}
    raise HTTPException(404, "Email not found")


@app.post("/api/mails/edit")
async def edit_draft(req: EditDraftRequest):
    if mail_pipeline is None:
        raise HTTPException(500, "No emails processed yet")
    if mail_pipeline.edit_draft(req.email_id, req.new_draft):
        return {"status": "updated", "email_id": req.email_id}
    raise HTTPException(404, "Email not found")


@app.post("/api/mails/skip")
async def skip_email(req: ActionRequest):
    if mail_pipeline is None:
        raise HTTPException(500, "No emails processed yet")
    if mail_pipeline.skip_email(req.email_id):
        return {"status": "skipped", "email_id": req.email_id}
    raise HTTPException(404, "Email not found")


# ─── Status ───

@app.get("/api/status")
async def get_status():
    ollama_ok = ollama is not None and await ollama.health_check()
    return {
        "status": "active" if ollama_ok else "limited",
        "ollama": ollama_ok,
        "gmail": gmail.is_connected if gmail else False,
        "gmail_email": gmail.user_email if gmail and gmail.is_connected else None,
        "ceo": ceo_profile.get("name", ""),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8100, log_level="info")
