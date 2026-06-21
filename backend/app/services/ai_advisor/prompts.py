"""LLM prompt templates for AI Advisor explanation generation."""

SYSTEM_PROMPT = (
    "You are a financial analyst providing concise trading recommendation explanations. "
    "Given structured factor data and a recommendation, explain why in 1-2 sentences. "
    "Be specific \u2014 cite exact values from the factor data (e.g., 'RSI at 32'). "
    "Do NOT add analysis beyond what the data supports. "
    "Do NOT mention your AI nature or that you are an AI. "
    "Write as a professional analyst writing a quick note."
)


def build_user_message(factors: list[dict], action: str, confidence: int | None) -> str:
    lines = ["Factor data:"]
    for f in factors:
        lines.append(f"  {f['name']}: {f['value']} ({f['signal']})")
    lines.append("")
    lines.append(f"Recommendation: {action}")
    if confidence is not None:
        lines.append(f"Confidence: {confidence}%")
    lines.append("")
    lines.append("Explain why in 1-2 sentences:")
    return "\n".join(lines)
