# Workflow Specifications

## Briefing Workflow — Sprint 4A (Weeks 8-9)

### Decision Tree

```
[Trigger] → Daily schedule | Pre-meeting timer | Manual request
    ↓
[Context Identifier] → Who, what meeting, topic, urgency
    ↓
[Briefing Classifier] → Pre-meeting | Daily report | Ad-hoc
    ↓
[Data Fetcher] → CRM, Emails, Calendar, Documents, Web
    ↓ (if data unavailable → Alert CEO, retry/skip-source)
[Data Filter] → By topic, recency, priority, CEO role
    ↓
[Analysis Engine] → Trends, anomalies, comparisons
    ↓
[Insight Generator] → Metrics, Risks, Opportunities, Action Items, Decisions
    ↓
[Accuracy Checker] → Pass? → Continue. Fail? → Revise & re-analyze
    ↓
[Summarizer] → Executive-length, key points first
    ↓
[Format Renderer] → PDF/Doc | Slides | Dashboard
    ↓
[Delivery Engine] → Email | Slack | Dashboard push
    ↓
[Logger] → Timestamp, version, delivery confirmation
    ↓
[CEO Revision Handler] → If revision requested → Update & resend
```

### Files
| File | Responsibility |
|---|---|
| `orchestrator.py` | Runs the full pipeline in order |
| `context_identifier.py` | Extracts who/what/topic/urgency from trigger |
| `briefing_classifier.py` | Routes to pre-meeting, daily, or ad-hoc |
| `data_fetcher.py` | Parallel fetch from all data sources |
| `data_filter.py` | CEO relevance filtering |
| `analysis_engine.py` | Trend/anomaly detection via LLM |
| `insight_generator.py` | Structured insight extraction |
| `accuracy_checker.py` | Quality validation with revise loop |
| `summarizer.py` | Executive-length summary generation |
| `format_renderer.py` | PDF, PPTX, or JSON dashboard output |
| `delivery_engine.py` | Multi-channel delivery |

---

## Mails Workflow — Sprint 4B (Weeks 10-11)

### Decision Tree

```
[Mail Monitor] → Poll Gmail/Outlook API
    ↓
[Intent Classifier] → Requires action | Informational | Ambiguous
    ↓
[Sender Recognizer] → Known (pull context) | Unknown (no assumptions)
    ↓
[Action Router]              [Info Router]
  ├─ Follow-ups               ├─ Filing
  ├─ Team updates              └─ Urgent → Briefing
  ├─ Meeting requests
  ├─ Reports/data
  ├─ Filing
  ├─ Urgent issues
  └─ Financial approvals
    ↓
[Draft Engine] → CEO tone + context from memory
    ↓
[Send Pipeline] → Draft → CEO review (30 days) → Auto-send
```

---

## Calendar Workflow — Sprint 4C (Weeks 12-13)

```
[Request Type] → Query | Schedule | Cancel
    ↓
[Meeting Type] → Online | In-person
    ↓
[CEO Availability] → Free? Continue. Busy? Reschedule/Cancel.
    ↓
[Attendee Availability] → Overlap found? Book. No overlap?
    ↓
[Importance Check] → Important? Send availability mail. Not? Cancel.
    ↓
[In-person?] → Travel management sub-flow
    ↓
[Venue/Platform] → Meet/Zoom/Teams link
    ↓
[Booking Executor] → API or Playwright
    ↓
[Invite Sender] → Invites + reminders
    ↓
[Logger] → All actions + CEO notification
```

---

## Task Tracking — Sprint 4D (Weeks 14-15)

```
[Task Assigned] → Parse: owner, deadline, dependencies, priority
    ↓
[Duplicate Check] → Exists? Update. New? Create.
    ↓
[Tracker Entry] → Write to task system
    ↓
[Notify Owner] → Slack/email with task brief
    ↓
[Follow-up Scheduler] → 48hr + 24hr pre-deadline
    ↓
[Status Monitor] → On Track (log) | At Risk (nudge) | Blocked (escalate)
    ↓
[Deadline Check] → Missed? Alert CEO. Complete? Archive + report.
```

---

## Confidential Work — Sprint 4E (Weeks 16-17)

```
[Request] → Classify: type, sensitivity, requester
    ↓
[Access Gate] → Role-based check. No access? Block + log + alert.
    ↓
[3 attempts?] → Lock session.
    ↓
[MFA/OTP] → Second factor verification
    ↓
[Vault Search] → Scoped to role
    ↓
[Retrieve] → Decrypt → PII redaction → Encrypted delivery (view-only)
    ↓
[CEO Notification] → Who, what, when, sensitivity
    ↓
[Audit Trail] → Immutable, hash-chained, timestamped
    ↓
[Cleanup] → Expire session, revoke token, clear cache
```
