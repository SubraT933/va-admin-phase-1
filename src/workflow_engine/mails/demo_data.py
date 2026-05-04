"""
Demo Email Dataset
──────────────────
Realistic sample emails for testing the Mails workflow without Gmail OAuth.
These represent the kinds of emails a CEO actually receives.
"""

DEMO_EMAILS = [
    {
        "id": "demo_001",
        "thread_id": "t_001",
        "sender": "sarah.chen@acmecorp.com",
        "sender_name": "Sarah Chen",
        "to": "ceo@company.com",
        "subject": "Q2 Revenue Report — Review Required",
        "body": (
            "Hi,\n\n"
            "Please find attached the Q2 revenue report. We exceeded targets by 12% "
            "in the enterprise segment but fell short by 3% in SMB.\n\n"
            "Key highlights:\n"
            "- Enterprise ARR: $4.2M (target: $3.75M)\n"
            "- SMB ARR: $1.1M (target: $1.13M)\n"
            "- Churn rate: 2.1% (down from 3.4% in Q1)\n\n"
            "I'd like to discuss the SMB strategy in our next 1:1. "
            "Could you review and let me know your thoughts?\n\n"
            "Best,\nSarah Chen\nVP Revenue"
        ),
        "received_at": "2026-05-04T08:15:00",
        "is_read": False,
        "labels": ["inbox", "important"],
    },
    {
        "id": "demo_002",
        "thread_id": "t_002",
        "sender": "james.martinez@acmecorp.com",
        "sender_name": "James Martinez",
        "to": "ceo@company.com",
        "subject": "Urgent: Production outage affecting 200+ customers",
        "body": (
            "CEO,\n\n"
            "We're experiencing a major production outage that started at 7:45 AM. "
            "Approximately 200 enterprise customers are affected. The engineering team "
            "is working on a fix — ETA 2 hours.\n\n"
            "Impact:\n"
            "- API response times > 30 seconds\n"
            "- Dashboard loading failures for EU region\n"
            "- 47 support tickets opened in last 30 minutes\n\n"
            "I've already notified the customer success team to begin proactive outreach. "
            "Do you want me to send an executive communication to affected accounts?\n\n"
            "James Martinez\nVP Engineering"
        ),
        "received_at": "2026-05-04T07:50:00",
        "is_read": False,
        "labels": ["inbox", "urgent"],
    },
    {
        "id": "demo_003",
        "thread_id": "t_003",
        "sender": "newsletter@techcrunch.com",
        "sender_name": "TechCrunch Daily",
        "to": "ceo@company.com",
        "subject": "TC Daily: AI startup raises $50M, new EU regulations",
        "body": (
            "Good morning,\n\n"
            "Today's top stories:\n"
            "1. AI workflow startup raises $50M Series B\n"
            "2. EU passes new AI transparency regulations\n"
            "3. Google announces Gemini 3.0 at I/O\n"
            "4. Remote work tools see 40% adoption increase\n\n"
            "Read more at techcrunch.com\n\n"
            "Unsubscribe | Manage preferences"
        ),
        "received_at": "2026-05-04T06:00:00",
        "is_read": False,
        "labels": ["inbox", "newsletter"],
    },
    {
        "id": "demo_004",
        "thread_id": "t_004",
        "sender": "priya.sharma@acmecorp.com",
        "sender_name": "Priya Sharma",
        "to": "ceo@company.com",
        "subject": "Request: Approve $85K marketing budget for Q3 campaign",
        "body": (
            "Hi,\n\n"
            "I'm requesting approval for the Q3 brand awareness campaign budget of $85,000.\n\n"
            "Breakdown:\n"
            "- LinkedIn ads: $35,000\n"
            "- Conference sponsorship (SaaStr): $25,000\n"
            "- Content production: $15,000\n"
            "- Influencer partnerships: $10,000\n\n"
            "Expected ROI: 3.2x based on Q2 campaign performance.\n"
            "This needs approval by May 10 to lock in the SaaStr sponsorship rate.\n\n"
            "Thanks,\nPriya Sharma\nHead of Marketing"
        ),
        "received_at": "2026-05-04T09:30:00",
        "is_read": False,
        "labels": ["inbox"],
    },
    {
        "id": "demo_005",
        "thread_id": "t_005",
        "sender": "michael.ross@partnerco.com",
        "sender_name": "Michael Ross",
        "to": "ceo@company.com",
        "subject": "Partnership proposal — integration with PartnerCo platform",
        "body": (
            "Dear CEO,\n\n"
            "I'm Michael Ross, VP of Business Development at PartnerCo. "
            "We've been following your product closely and believe there's a strong "
            "opportunity for a technical integration between our platforms.\n\n"
            "Our 15,000+ enterprise customers frequently ask about workflow automation "
            "capabilities that your product excels at. A partnership could drive "
            "significant mutual value.\n\n"
            "Would you be open to a 30-minute call next week to explore this? "
            "I'm available Tuesday or Thursday afternoon.\n\n"
            "Best regards,\nMichael Ross\nVP Business Development, PartnerCo"
        ),
        "received_at": "2026-05-04T10:15:00",
        "is_read": False,
        "labels": ["inbox"],
    },
    {
        "id": "demo_006",
        "thread_id": "t_006",
        "sender": "hr@acmecorp.com",
        "sender_name": "HR Team",
        "to": "all-hands@acmecorp.com",
        "subject": "Reminder: Company Town Hall — Friday 3 PM",
        "body": (
            "Hi everyone,\n\n"
            "This is a reminder that our monthly Town Hall is scheduled for "
            "this Friday at 3:00 PM IST.\n\n"
            "Agenda:\n"
            "- Q2 results overview (CEO)\n"
            "- Product roadmap update (VP Product)\n"
            "- New hire introductions\n"
            "- Open Q&A\n\n"
            "Zoom link: https://zoom.us/j/123456789\n\n"
            "See you there!\nHR Team"
        ),
        "received_at": "2026-05-04T11:00:00",
        "is_read": False,
        "labels": ["inbox"],
    },
    {
        "id": "demo_007",
        "thread_id": "t_007",
        "sender": "david.lee@acmecorp.com",
        "sender_name": "David Lee",
        "to": "ceo@company.com",
        "subject": "Re: Board deck — final slides attached",
        "body": (
            "Hi,\n\n"
            "Attached are the final board deck slides incorporating your feedback "
            "from yesterday. Changes made:\n\n"
            "- Updated TAM slide with latest market data\n"
            "- Added competitive landscape comparison\n"
            "- Revised financial projections per your notes\n"
            "- Included new customer logos on traction slide\n\n"
            "The board meeting is Thursday at 10 AM. Let me know if you need "
            "any further revisions.\n\n"
            "David Lee\nChief of Staff"
        ),
        "received_at": "2026-05-04T14:00:00",
        "is_read": False,
        "labels": ["inbox", "important"],
    },
]

# Known contacts for sender recognition
KNOWN_CONTACTS = {
    "sarah.chen@acmecorp.com": {
        "name": "Sarah Chen",
        "role": "VP Revenue",
        "relationship": "direct_report",
        "priority": "high",
        "notes": "Reports directly. Weekly 1:1 on Tuesdays.",
    },
    "james.martinez@acmecorp.com": {
        "name": "James Martinez",
        "role": "VP Engineering",
        "relationship": "direct_report",
        "priority": "high",
        "notes": "Reports directly. Escalates production issues.",
    },
    "priya.sharma@acmecorp.com": {
        "name": "Priya Sharma",
        "role": "Head of Marketing",
        "relationship": "direct_report",
        "priority": "medium",
        "notes": "Reports to CMO. Handles campaign budgets.",
    },
    "david.lee@acmecorp.com": {
        "name": "David Lee",
        "role": "Chief of Staff",
        "relationship": "direct_report",
        "priority": "high",
        "notes": "Manages board prep, investor relations.",
    },
}

# CEO tone profile for draft generation
CEO_TONE_PROFILE = {
    "style": "professional but warm",
    "greeting": "uses first name",
    "sign_off": "Best, [CEO Name]",
    "length": "concise — 2-4 sentences for simple replies, 1-2 paragraphs for detailed",
    "traits": [
        "direct and decisive",
        "acknowledges good work",
        "asks clarifying questions when needed",
        "delegates with clear ownership",
        "uses data in responses",
    ],
    "examples": [
        "Great work on exceeding the enterprise target. Let's discuss the SMB gap in our Tuesday 1:1 — come prepared with 2-3 recommendations.",
        "Yes, send the executive communication immediately. Include our SLA commitment and the ETA. Keep me posted every 30 minutes until resolved.",
        "Approved. Make sure we track ROI weekly, not just at campaign end.",
    ],
}
