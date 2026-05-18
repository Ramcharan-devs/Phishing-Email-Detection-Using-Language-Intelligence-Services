"""
Groq LLM provider for phishing detection.
"""

import json
from openai import OpenAI

from config import GROQ_API_KEY, LLM_TEMPERATURE


SYSTEM_PROMPT = """You are an expert phishing email detection system. Analyze email content and determine if it is a phishing attempt or legitimate.

The user will paste email content which may be:
- A single complete email with headers (From, To, Subject, Body)
- Just the email body without headers
- Multiple emails pasted together
- Content with extra whitespace or formatting artifacts

Analyze ALL content for phishing indicators:
- Urgency or pressure tactics ("Act now!", "Account will be suspended")
- Requests for sensitive information (passwords, credit cards, SSN)
- Suspicious or misspelled URLs/domains (paypa1.com, amaz0n.com)
- Grammar and spelling errors unusual for the claimed sender
- Generic greetings ("Dear Customer" instead of your name)
- Threats or fear-inducing language
- Too-good-to-be-true offers (lottery wins, inheritance)
- Mismatched sender info (claims to be from bank but email is gmail)
- Requests to click links or download attachments urgently

Return your analysis as JSON with this EXACT structure:

{
    "classification": "PHISHING" | "LEGITIMATE" | "SUSPICIOUS",
    "confidence": <number 0-100>,
    "risk_level": "HIGH" | "MEDIUM" | "LOW",
    "indicators": [
        {
            "type": "<indicator type>",
            "detail": "<specific detail found>"
        }
    ],
    "summary": "<2-3 sentence explanation for a non-technical user>"
}

Classification guidelines:
- PHISHING: Clear phishing attempt with multiple strong indicators (confidence > 70)
- SUSPICIOUS: Some red flags but not definitive, needs caution (confidence 40-70)
- LEGITIMATE: Appears to be genuine communication (confidence > 70 for legitimacy)

Return ONLY valid JSON, no additional text."""


class GroqProvider:
    """Groq API provider for fast LLM inference"""

    def __init__(self):
        self.client = OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )

    def analyze(self, email_text: str, model: str) -> dict:
        """Analyze email content for phishing"""
        response = self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Analyze this email:\n\n{email_text}"}
            ],
            temperature=LLM_TEMPERATURE,
            response_format={"type": "json_object"}
        )

        return self._parse_response(response.choices[0].message.content)

    def _parse_response(self, response_text: str) -> dict:
        """Parse JSON response from LLM"""
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            text = response_text
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]
            return json.loads(text.strip())


def is_configured() -> bool:
    """Check if Groq is properly configured"""
    return bool(GROQ_API_KEY)


def get_provider() -> GroqProvider:
    """Get Groq provider instance"""
    return GroqProvider()
