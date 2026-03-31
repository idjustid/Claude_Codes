"""
Script generation using Claude API.
"""

import json
import logging
import os
from datetime import datetime, timezone

from typing import Dict, List, Optional

from .prompts import SYSTEM_PROMPT, build_user_prompt

logger = logging.getLogger(__name__)

MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 4096


def generate_script(stories: List[Dict], api_key: Optional[str] = None) -> Dict:
    """
    Generate a video script for the given top stories.

    Args:
        stories: List of story dicts (from aggregator).
        api_key: Anthropic API key. Falls back to ANTHROPIC_API_KEY env var.

    Returns:
        Script dict with episode_title, episode_summary, tags, segments.
    """
    if not stories:
        raise ValueError("No stories provided for script generation")

    import anthropic
    client = anthropic.Anthropic(api_key=api_key or os.environ["ANTHROPIC_API_KEY"])

    user_prompt = build_user_prompt(stories[:3])  # Top 3 stories per episode

    logger.info(f"Generating script for {len(stories[:3])} stories using {MODEL}")

    message = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw_text = message.content[0].text.strip()

    # Extract JSON block (Claude may wrap in ```json ... ```)
    if "```json" in raw_text:
        raw_text = raw_text.split("```json")[1].split("```")[0].strip()
    elif "```" in raw_text:
        raw_text = raw_text.split("```")[1].split("```")[0].strip()

    script = json.loads(raw_text)
    script["generated_at"] = datetime.now(timezone.utc).isoformat()
    script["model"] = MODEL
    script["source_stories"] = [
        {"title": s["title"], "url": s["url"], "source_name": s["source_name"]}
        for s in stories[:3]
    ]

    logger.info(f"Script generated: '{script.get('episode_title')}'")
    return script


def save_script(script: Dict, path: str) -> None:
    with open(path, "w") as f:
        json.dump(script, f, indent=2)
    logger.info(f"Script saved to {path}")


def script_to_text(script: Dict) -> str:
    """Flatten script segments into a single narration text string."""
    lines = [f"# {script.get('episode_title', 'AI Daily Digest')}", ""]
    for seg in script.get("segments", []):
        lines.append(f"## {seg['label']}")
        lines.append(seg["text"])
        lines.append("")
    return "\n".join(lines)
