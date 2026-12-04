import json
import logging
import re
from openai import OpenAI
from app.core.config import settings

logger = logging.getLogger(__name__)

client = OpenAI(api_key=settings.OPENAI_API_KEY)

EMPTY_BRIEF = {
    "signal": "No content available",
    "why_it_matters_now": "",
    "who_cares": "",
    "campaign_ideas": [],
    "watch_out": "",
}

ERROR_BRIEF = {
    "signal": "Error generating brief.",
    "why_it_matters_now": "",
    "who_cares": "",
    "campaign_ideas": [],
    "watch_out": "Try again later.",
}


def _mock_brief(cluster_items_texts: list, topic: str) -> dict:
    combined = re.sub(r"<[^>]+>", "", " ".join(cluster_items_texts))[:300]
    return {
        "signal": f"'{topic}' is picking up across culture feeds and communities.",
        "why_it_matters_now": f"Multiple sources are covering this right now: {combined[:160]}...",
        "who_cares": "Culturally-engaged early adopters already active in these communities.",
        "campaign_ideas": [
            {
                "idea": f"Spotlight content tying the brand to '{topic}'.",
                "channel": "Instagram / TikTok",
                "why_it_works": "Rides an organic conversation instead of competing with it.",
            },
            {
                "idea": f"Partner with a creator already talking about '{topic}'.",
                "channel": "Creator partnership",
                "why_it_works": "Borrows established credibility within the niche.",
            },
        ],
        "watch_out": "Mock data — enable AI_MODE=live for a real brief.",
    }


def generate_brief(cluster_items_texts: list, topic: str) -> dict:
    """Generate a structured insight brief for a cluster using OpenAI."""
    if not cluster_items_texts:
        return EMPTY_BRIEF

    if settings.AI_MODE == "mock":
        return _mock_brief(cluster_items_texts, topic)

    try:
        prompt = f"""You are a cultural insights analyst for a creative/marketing agency. Below are posts related to the topic "{topic}".

Return a JSON object with exactly these keys:
- "signal": one sentence naming the cultural signal.
- "why_it_matters_now": one or two sentences on why this is rising now.
- "who_cares": one sentence describing the audience paying attention.
- "campaign_ideas": a list of exactly 2 objects, each with "idea", "channel", and "why_it_works".
- "watch_out": one sentence on a risk or caveat for a brand acting on this.

Posts:
{chr(10).join(cluster_items_texts[:5])}
"""
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=600,
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        logger.error(f"OpenAI error: {e}")
        return ERROR_BRIEF
