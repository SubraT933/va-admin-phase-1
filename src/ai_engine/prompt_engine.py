"""
Prompt Engine + Context Builder + Response Parser
─────────────────────────────────────────────────
Owner: ML/AI Engineer | Phase: 3, 6
"""


class PromptEngine:
    """Manages prompt templates for each workflow."""

    TEMPLATES = {
        "briefing_summary": "You are an executive assistant. Summarize the following data for a CEO briefing:\n{data}",
        "mail_draft": "Draft a reply to this email matching the CEO's tone:\nOriginal: {email}\nTone profile: {tone}\nContext: {context}",
        "mail_classify": "Classify this email intent as one of: requires_action, informational, ambiguous.\nEmail: {email}",
        "task_parse": "Extract task details (owner, deadline, priority, dependencies) from:\n{text}",
        "calendar_suggest": "Suggest the best meeting time given these constraints:\n{constraints}",
    }

    def render(self, template_name: str, **kwargs) -> str:
        """Render a prompt template with context variables."""
        template = self.TEMPLATES.get(template_name, "")
        return template.format(**kwargs)


class ContextBuilder:
    """Assembles context from ChromaDB memory + SQLite profile for prompts."""

    async def build(self, workflow: str, query: str) -> dict:
        """Retrieve relevant context from vector memory and profile."""
        # TODO: Query ChromaDB for semantically similar past decisions
        # TODO: Pull structured preferences from SQLite
        return {"memory_context": [], "preferences": {}}


class ResponseParser:
    """Parses structured output from LLM responses."""

    @staticmethod
    def parse_json(response: str) -> dict:
        """Extract JSON from LLM response."""
        import json
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"raw": response}

    @staticmethod
    def parse_classification(response: str, categories: list[str]) -> str:
        """Extract classification label from response."""
        response_lower = response.lower().strip()
        for cat in categories:
            if cat.lower() in response_lower:
                return cat
        return categories[-1]  # Default to last category (usually "unknown")
