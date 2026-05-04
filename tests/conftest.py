"""Pytest configuration and shared fixtures."""
import pytest


@pytest.fixture
def sample_config():
    """Default test configuration."""
    return {
        "ai": {"ollama_host": "http://localhost:11434", "default_model": "llama3.2:3b"},
        "workflows": {"briefing": {"daily_schedule": "07:30"}},
    }


@pytest.fixture
def sample_email():
    """Sample email for testing mail workflow."""
    return {
        "id": "test_001",
        "sender": "sarah.chen@company.com",
        "subject": "Q2 Revenue Report",
        "body": "Please review the attached Q2 revenue report.",
        "intent": "requires_action",
    }
