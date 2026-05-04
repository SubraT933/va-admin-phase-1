"""
Mails Workflow — Functional Implementation
───────────────────────────────────────────
Real LLM-powered email classification, drafting, and routing.
Uses Ollama for all AI decisions.

Owner: Backend Engineers
Phase: 4B (Weeks 10-11)
"""

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

logger = logging.getLogger(__name__)


# ─── Data Models ───

class EmailIntent(Enum):
    REQUIRES_ACTION = "requires_action"
    INFORMATIONAL = "informational"
    AMBIGUOUS = "ambiguous"


class ActionType(Enum):
    FOLLOW_UP = "follow_up"
    TEAM_UPDATE = "team_update"
    MEETING_REQUEST = "meeting_request"
    REPORT = "report"
    FILING = "filing"
    URGENT = "urgent"
    FINANCIAL_APPROVAL = "financial_approval"
    PARTNERSHIP = "partnership"


@dataclass
class ClassifiedEmail:
    """An email after classification."""
    id: str
    sender: str
    sender_name: str
    subject: str
    body: str
    received_at: str
    intent: EmailIntent = EmailIntent.AMBIGUOUS
    action_type: ActionType | None = None
    priority: str = "medium"
    sender_known: bool = False
    sender_context: dict = field(default_factory=dict)
    draft_reply: str = ""
    status: str = "pending"  # pending | drafted | approved | sent | skipped


# ─── Intent Classifier (LLM-powered) ───

class IntentClassifier:
    """Classifies email intent using the local LLM."""

    SYSTEM_PROMPT = """You are an executive email classifier for a CEO.
Classify each email into exactly one category. Respond with ONLY a JSON object, no other text.

Categories:
- "requires_action": CEO needs to respond, approve, decide, or act
- "informational": FYI only, newsletters, updates that need no response
- "ambiguous": Unclear if action needed

Also determine the action_type if requires_action:
- "urgent": Production issues, crises, time-sensitive problems
- "financial_approval": Budget approvals, expense requests
- "meeting_request": Scheduling requests
- "report": Reports requiring review/feedback
- "follow_up": Follow-up on prior conversations
- "team_update": Team status updates
- "partnership": External partnership/business proposals
- "filing": Just needs to be filed/archived

And set priority: "critical", "high", "medium", or "low"

Response format: {"intent": "...", "action_type": "...", "priority": "..."}"""

    def __init__(self, ollama: Any) -> None:
        self._ollama = ollama

    async def classify(self, email: dict) -> dict:
        """Classify a single email using the LLM."""
        prompt = f"""Classify this email:

From: {email.get('sender_name', email['sender'])} <{email['sender']}>
Subject: {email['subject']}
Body:
{email['body'][:500]}

Respond with ONLY the JSON object."""

        try:
            response = await self._ollama.generate(
                prompt=prompt,
                system=self.SYSTEM_PROMPT,
                temperature=0.1,  # Low temp for consistent classification
            )

            # Parse JSON from response
            result = self._parse_response(response)
            logger.info(f"Classified '{email['subject'][:40]}...' → {result.get('intent')} [{result.get('priority')}]")
            return result

        except Exception as e:
            logger.error(f"Classification failed for '{email['subject']}': {e}")
            return {"intent": "ambiguous", "action_type": None, "priority": "medium"}

    def _parse_response(self, response: str) -> dict:
        """Extract JSON from LLM response."""
        response = response.strip()
        # Try to find JSON in the response
        start = response.find("{")
        end = response.rfind("}") + 1
        if start >= 0 and end > start:
            try:
                return json.loads(response[start:end])
            except json.JSONDecodeError:
                pass
        return {"intent": "ambiguous", "action_type": None, "priority": "medium"}


# ─── Sender Recognizer ───

class SenderRecognizer:
    """Identifies known vs unknown senders from the CEO's contact database."""

    def __init__(self, known_contacts: dict[str, dict]) -> None:
        self._contacts = known_contacts

    def recognize(self, sender_email: str) -> tuple[bool, dict]:
        """Check if sender is known. Returns (is_known, context_dict)."""
        contact = self._contacts.get(sender_email)
        if contact:
            return True, contact
        return False, {}


# ─── Draft Engine (LLM-powered) ───

class DraftEngine:
    """Drafts context-aware replies matching the CEO's tone using LLM."""

    def __init__(self, ollama: Any, tone_profile: dict) -> None:
        self._ollama = ollama
        self._tone = tone_profile

    def _build_system_prompt(self) -> str:
        """Build system prompt from CEO tone profile."""
        traits = "\n".join(f"- {t}" for t in self._tone.get("traits", []))
        examples = "\n---\n".join(self._tone.get("examples", []))

        return f"""You are drafting email replies AS the CEO. Match this exact style:

Style: {self._tone.get('style', 'professional')}
Greeting: {self._tone.get('greeting', 'use first name')}
Sign-off: {self._tone.get('sign_off', 'Best')}
Length: {self._tone.get('length', 'concise')}

Personality traits:
{traits}

Example replies from this CEO:
{examples}

Write ONLY the reply body. No subject line. No "Subject:" prefix. Start directly with the greeting."""

    async def draft(self, email: dict, classification: dict, sender_context: dict) -> str:
        """Draft a reply to an email matching CEO's tone."""
        context_str = ""
        if sender_context:
            context_str = f"\nSender context: {sender_context.get('name', '')} is {sender_context.get('role', '')} ({sender_context.get('relationship', '')}). Notes: {sender_context.get('notes', '')}"

        prompt = f"""Draft a reply to this email:

From: {email.get('sender_name', email['sender'])}
Subject: {email['subject']}
Body:
{email['body'][:800]}

Classification: {classification.get('intent', 'unknown')} / {classification.get('action_type', 'none')}
Priority: {classification.get('priority', 'medium')}
{context_str}

Write a concise, CEO-style reply:"""

        try:
            draft = await self._ollama.generate(
                prompt=prompt,
                system=self._build_system_prompt(),
                temperature=0.7,
            )
            logger.info(f"Draft generated for '{email['subject'][:40]}...' ({len(draft)} chars)")
            return draft.strip()
        except Exception as e:
            logger.error(f"Draft generation failed: {e}")
            return "[Draft generation failed — please compose manually]"


# ─── Mail Pipeline (orchestrates the full flow) ───

class MailPipeline:
    """
    Full mail processing pipeline:
    1. Load emails (from Gmail API or demo data)
    2. Classify each email's intent via LLM
    3. Recognize known senders
    4. Draft replies for action-required emails
    5. Present to CEO for review
    """

    def __init__(
        self,
        ollama: Any,
        known_contacts: dict,
        tone_profile: dict,
    ) -> None:
        self._classifier = IntentClassifier(ollama)
        self._recognizer = SenderRecognizer(known_contacts)
        self._drafter = DraftEngine(ollama, tone_profile)
        self._processed: list[ClassifiedEmail] = []

    async def process_emails(self, raw_emails: list[dict]) -> list[ClassifiedEmail]:
        """Process a batch of raw emails through the full pipeline."""
        self._processed = []

        for email in raw_emails:
            logger.info(f"Processing: '{email['subject']}'")

            # 1. Classify intent
            classification = await self._classifier.classify(email)

            # 2. Recognize sender
            is_known, sender_ctx = self._recognizer.recognize(email["sender"])

            # 3. Build classified email — safely parse LLM output
            raw_intent = classification.get("intent", "ambiguous")
            try:
                intent = EmailIntent(raw_intent)
            except ValueError:
                # LLM returned unexpected value — fallback
                if any(kw in raw_intent.lower() for kw in ["action", "approv", "urgent", "reply", "respond"]):
                    intent = EmailIntent.REQUIRES_ACTION
                elif any(kw in raw_intent.lower() for kw in ["info", "newsletter", "fyi", "update"]):
                    intent = EmailIntent.INFORMATIONAL
                else:
                    intent = EmailIntent.AMBIGUOUS

            raw_action = classification.get("action_type")
            action_type = None
            if raw_action:
                try:
                    action_type = ActionType(raw_action)
                except ValueError:
                    action_type = None

            classified = ClassifiedEmail(
                id=email["id"],
                sender=email["sender"],
                sender_name=email.get("sender_name", email["sender"]),
                subject=email["subject"],
                body=email["body"],
                received_at=email.get("received_at", datetime.now().isoformat()),
                intent=intent,
                action_type=action_type,
                priority=classification.get("priority", "medium"),
                sender_known=is_known,
                sender_context=sender_ctx,
            )

            # 4. Draft reply if action required
            if classified.intent == EmailIntent.REQUIRES_ACTION:
                classified.draft_reply = await self._drafter.draft(
                    email, classification, sender_ctx
                )
                classified.status = "drafted"
            elif classified.intent == EmailIntent.INFORMATIONAL:
                classified.status = "skipped"
            else:
                classified.status = "pending"  # Ambiguous → CEO review

            self._processed.append(classified)

        logger.info(f"Processed {len(self._processed)} emails: "
                    f"{sum(1 for e in self._processed if e.intent == EmailIntent.REQUIRES_ACTION)} action, "
                    f"{sum(1 for e in self._processed if e.intent == EmailIntent.INFORMATIONAL)} info, "
                    f"{sum(1 for e in self._processed if e.intent == EmailIntent.AMBIGUOUS)} ambiguous")

        return self._processed

    def get_processed(self) -> list[ClassifiedEmail]:
        """Get all processed emails."""
        return self._processed

    def get_action_required(self) -> list[ClassifiedEmail]:
        """Get only emails that need CEO action."""
        return [e for e in self._processed if e.intent == EmailIntent.REQUIRES_ACTION]

    def get_drafts(self) -> list[ClassifiedEmail]:
        """Get emails with AI-generated draft replies."""
        return [e for e in self._processed if e.draft_reply]

    def approve_draft(self, email_id: str) -> bool:
        """CEO approves a draft — mark as ready to send."""
        for e in self._processed:
            if e.id == email_id:
                e.status = "approved"
                return True
        return False

    def edit_draft(self, email_id: str, new_draft: str) -> bool:
        """CEO edits a draft reply."""
        for e in self._processed:
            if e.id == email_id:
                e.draft_reply = new_draft
                e.status = "drafted"
                return True
        return False

    def skip_email(self, email_id: str) -> bool:
        """CEO skips an email — no reply needed."""
        for e in self._processed:
            if e.id == email_id:
                e.status = "skipped"
                return True
        return False

    def to_json(self) -> list[dict]:
        """Serialize all processed emails to JSON-friendly dicts."""
        result = []
        for e in self._processed:
            result.append({
                "id": e.id,
                "sender": e.sender,
                "sender_name": e.sender_name,
                "subject": e.subject,
                "body": e.body,
                "received_at": e.received_at,
                "intent": e.intent.value,
                "action_type": e.action_type.value if e.action_type else None,
                "priority": e.priority,
                "sender_known": e.sender_known,
                "sender_context": e.sender_context,
                "draft_reply": e.draft_reply,
                "status": e.status,
            })
        return result
