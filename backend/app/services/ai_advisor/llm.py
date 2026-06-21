"""LLM explanation generator — delegates to multi-provider chain."""
from app.services.ai_advisor.providers import generate_explanation

__all__ = ["generate_explanation"]
