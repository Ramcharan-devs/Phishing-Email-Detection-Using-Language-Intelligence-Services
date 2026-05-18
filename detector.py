"""
Phishing email detector using Groq with optional semantic caching.
"""

from config import DEFAULT_MODEL, ENABLE_CACHE
from llm_providers import get_provider, is_configured


class PhishingDetector:
    """Phishing email detector with Groq LLM and optional semantic caching."""

    def __init__(self, model: str = None):
        self.model = model or DEFAULT_MODEL
        self.cache = None

        # Only initialize cache if enabled
        if ENABLE_CACHE:
            from cache import SemanticCache
            self.cache = SemanticCache()

    def analyze(self, email_text: str) -> dict:
        """Analyze email content for phishing."""
        if not email_text or not email_text.strip():
            return self._error_response("No email content provided.")

        if not is_configured():
            return self._error_response("Groq API key not configured. Add GROQ_API_KEY to .env file.")

        # Check cache first (if enabled)
        if self.cache:
            cached = self.cache.get(email_text)
            if cached:
                return cached

        # Call LLM
        try:
            provider = get_provider()
            result = provider.analyze(email_text, self.model)

            # Validate required fields
            for field in ["classification", "confidence", "risk_level", "indicators", "summary"]:
                if field not in result:
                    result[field] = None if field != "indicators" else []

            # Store in cache (if enabled)
            if self.cache:
                self.cache.set(email_text, result)

            return result

        except Exception as e:
            return self._error_response(str(e))

    def _error_response(self, message: str) -> dict:
        """Create error response"""
        return {
            "error": message,
            "classification": None,
            "confidence": 0,
            "risk_level": None,
            "indicators": [],
            "summary": message
        }

    def clear_cache(self):
        """Clear the cache"""
        if self.cache:
            self.cache.clear()
