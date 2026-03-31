"""
Script generation using Claude API.
Produces CMO-spec JSON output for AI Signal channel.
"""

import json
import logging
import os
from datetime import datetime, timezone
from typing import Dict, List, Optional

from .prompts import FORMAT_SYSTEM_PROMPTS, FORMAT_DURATION, build_user_prompt

logger = logging.getLogger(__name__)

MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 4096


def _make_video_id(fmt: str, dt: Optional[datetime] = None) -> str:
    """Generate a deterministic video ID from format + date."""
    dt = dt or datetime.now(timezone.utc)
    return f"{fmt}_{dt.strftime('%Y%m%d')}"


def generate_script(
    stories: List[Dict],
    api_key: Optional[str] = None,
    fmt: str = "breaking",
) -> Dict:
    """
    Generate a CMO-spec video script for the given top stories.

    Args:
        stories: List of story dicts (from aggregator).
        api_key: Anthropic API key. Falls back to ANTHROPIC_API_KEY env var.
        fmt: Video format — 'short', 'breaking', 'weekly_brief', 'deep_dive',
             'tool_spotlight'. Defaults to 'breaking'.

    Returns:
        CMO-spec script dict with title, format, segments, metadata, etc.
    """
    if not stories:
        raise ValueError("No stories provided for script generation")

    import anthropic
    client = anthropic.Anthropic(api_key=api_key or os.environ["ANTHROPIC_API_KEY"])

    # Pick story count by format
    story_counts = {
        "short": 1,
        "breaking": 1,
        "weekly_brief": 5,
        "deep_dive": 1,
        "tool_spotlight": 1,
    }
    n_stories = story_counts.get(fmt, 3)
    selected = stories[:n_stories]

    video_id = _make_video_id(fmt)
    system_prompt = FORMAT_SYSTEM_PROMPTS.get(fmt, FORMAT_SYSTEM_PROMPTS["breaking"])
    user_prompt = build_user_prompt(selected, fmt=fmt, video_id=video_id)

    logger.info(f"Generating {fmt!r} script for {len(selected)} stories using {MODEL}")

    message = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw_text = message.content[0].text.strip()

    # Strip optional markdown code fence
    if "```json" in raw_text:
        raw_text = raw_text.split("```json")[1].split("```")[0].strip()
    elif "```" in raw_text:
        raw_text = raw_text.split("```")[1].split("```")[0].strip()

    script = json.loads(raw_text)

    # Ensure required top-level fields
    script.setdefault("video_id", video_id)
    script.setdefault("format", fmt)
    script.setdefault("duration_target_sec", FORMAT_DURATION.get(fmt, 360))

    script["generated_at"] = datetime.now(timezone.utc).isoformat()
    script["model"] = MODEL
    script["source_stories"] = [
        {"title": s["title"], "url": s["url"], "source_name": s["source_name"]}
        for s in selected
    ]

    logger.info(f"Script generated: '{script.get('title')}'")
    return script


def save_script(script: Dict, path: str) -> None:
    with open(path, "w") as f:
        json.dump(script, f, indent=2, ensure_ascii=False)
    logger.info(f"Script saved to {path}")


def script_to_text(script: Dict) -> str:
    """Flatten script segments into a single narration text string."""
    title = script.get("title") or script.get("episode_title", "AI Signal")
    lines = [f"# {title}", ""]
    for seg in script.get("segments", []):
        label = seg.get("label", "")
        # Support both old 'text' field and new 'script' field
        text = seg.get("script") or seg.get("text", "")
        lines.append(f"## {label}")
        lines.append(text)
        if seg.get("b_roll_notes"):
            lines.append(f"[B-ROLL: {seg['b_roll_notes']}]")
        lines.append("")
    return "\n".join(lines)
