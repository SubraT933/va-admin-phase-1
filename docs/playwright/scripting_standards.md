# Playwright Scripting Standards

## Owner: Automation Engineer
## Phase: 5 (Weeks 18-20)

### Selector Strategy (Priority Order)

1. **`data-testid`** attributes — most resilient, never change with CSS updates
2. **`aria-label`** — semantic, accessibility-friendly
3. **Structural selectors** — `role`, `type`, `name` attributes
4. **Text content** — `text="Submit"` — readable but fragile
5. **CSS class selectors** — LAST RESORT ONLY — break frequently

```python
# ✅ Good — resilient selectors
page.locator('[data-testid="book-button"]')
page.locator('[aria-label="Select time slot"]')
page.get_by_role("button", name="Confirm")

# ❌ Bad — fragile selectors
page.locator('.btn-primary-xl-2024')
page.locator('#react-root > div > div:nth-child(3)')
```

### Script Structure

```python
class CalendlyBooking(BasePlaywrightAgent):
    """
    Book a meeting via Calendly.
    Target: calendly.com booking pages
    Last verified: YYYY-MM-DD
    """

    SELECTORS = {
        "time_slot": '[data-testid="time-slot"]',
        "next_button": 'button:has-text("Next")',
        "name_field": 'input[name="full_name"]',
        "email_field": 'input[name="email"]',
        "confirm": '[data-testid="confirm-button"]',
        "confirmation": '[data-testid="confirmation-number"]',
    }

    async def book(self, url, slot_pref, details):
        await self.launch()
        try:
            await self.navigate(url)
            # ... interaction steps ...
            return {"confirmation": conf_number, "booked": True}
        except Exception as e:
            await self.screenshot_on_fail("calendly_error")
            raise
        finally:
            await self.close()
```

### Retry Logic

- 3 attempts with exponential backoff (2s, 4s, 8s)
- Screenshot on every failure for debugging
- Fall back to next execution method on final failure
- Never silently fail — always notify

### Selector Health Monitor

- Smoke tests run every 24 hours against all active scripts
- Tests only verify selector existence, not full booking flow
- Alert fired within minutes of detection
- CEO + Automation Engineer notified
- 48-hour fix SLA on broken scripts

### File Naming

```
scripts/
├── calendly_booking.py      # One file per target site
├── calcom_booking.py
├── generic_booking.py
├── travel_search.py
├── internal_portal.py
├── web_scraper.py
└── task_portal.py
```
