"""
YouTube thumbnail generation.
Produces a 1280x720 thumbnail with DALL-E 3 background + PIL text overlay.
"""

import logging
import os
import textwrap
from pathlib import Path
from typing import Dict, Optional, Tuple

logger = logging.getLogger(__name__)

THUMB_WIDTH = 1280
THUMB_HEIGHT = 720


def _thumbnail_dalle_prompt(episode_title: str) -> str:
    return (
        f"YouTube video thumbnail background, futuristic AI theme, "
        f"dark blue/purple gradient with glowing neon circuit patterns, "
        f"cinematic and professional, no text. "
        f"Theme: {episode_title[:80]}"
    )


def generate_thumbnail(
    script: Dict,
    output_path: str,
    api_key: Optional[str] = None,
) -> bool:
    """
    Generate a YouTube thumbnail for the episode.
    Uses DALL-E 3 for background, then adds title text overlay via PIL.

    Returns True on success.
    """
    title = script.get("episode_title", "AI Daily Digest")
    bg_path = str(Path(output_path).with_suffix(".bg.png"))

    # Generate background with DALL-E 3
    bg_generated = _generate_background(title, bg_path, api_key=api_key)

    # Compose final thumbnail
    return _compose_thumbnail(title, bg_path if bg_generated else None, output_path)


def _generate_background(
    episode_title: str,
    output_path: str,
    api_key: Optional[str] = None,
) -> bool:
    try:
        from openai import OpenAI
        import httpx
    except ImportError:
        return False

    key = api_key or os.environ.get("OPENAI_API_KEY", "")
    if not key:
        return False

    try:
        client = OpenAI(api_key=key)
        response = client.images.generate(
            model="dall-e-3",
            prompt=_thumbnail_dalle_prompt(episode_title),
            size="1792x1024",
            quality="standard",
            n=1,
        )
        img_data = httpx.get(response.data[0].url, timeout=30).content
        Path(output_path).write_bytes(img_data)
        logger.info(f"Thumbnail background saved: {output_path}")
        return True
    except Exception as e:
        logger.warning(f"DALL-E thumbnail background failed: {e}")
        return False


def _compose_thumbnail(
    title: str,
    bg_path: Optional[str],
    output_path: str,
) -> bool:
    """Compose the thumbnail with text overlay using PIL."""
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageFilter

        # Load or create background
        if bg_path and Path(bg_path).exists():
            bg = Image.open(bg_path).convert("RGB")
            bg = bg.resize((THUMB_WIDTH, THUMB_HEIGHT), Image.LANCZOS)
        else:
            bg = _create_gradient_background()

        draw = ImageDraw.Draw(bg)

        # Semi-transparent dark band at bottom for text legibility
        overlay = Image.new("RGBA", bg.size, (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        overlay_draw.rectangle(
            [(0, THUMB_HEIGHT // 2), (THUMB_WIDTH, THUMB_HEIGHT)],
            fill=(0, 0, 0, 160),
        )
        bg = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")
        draw = ImageDraw.Draw(bg)

        # Channel badge (top left)
        badge_text = "AI DAILY DIGEST"
        try:
            font_badge = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
        except Exception:
            font_badge = ImageFont.load_default()

        draw.text((30, 30), badge_text, fill=(0, 200, 255), font=font_badge)

        # Episode title (centered, bottom half)
        wrapped = textwrap.fill(title, width=28)
        try:
            font_title = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 64)
        except Exception:
            font_title = ImageFont.load_default()

        # Draw shadow then white text
        lines = wrapped.split("\n")
        y = THUMB_HEIGHT // 2 + 40
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font_title)
            w = bbox[2] - bbox[0]
            x = (THUMB_WIDTH - w) // 2
            # Shadow
            draw.text((x + 3, y + 3), line, fill=(0, 0, 0), font=font_title)
            # Main text
            draw.text((x, y), line, fill=(255, 255, 255), font=font_title)
            y += bbox[3] - bbox[1] + 10

        bg.save(output_path, "JPEG", quality=95)
        logger.info(f"Thumbnail saved: {output_path}")
        return True

    except Exception as e:
        logger.error(f"Thumbnail composition failed: {e}")
        return False


def _create_gradient_background() -> "Image.Image":
    """Create a dark gradient background as fallback."""
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (THUMB_WIDTH, THUMB_HEIGHT), (5, 5, 20))
    draw = ImageDraw.Draw(img)

    # Simple diagonal gradient effect
    for i in range(THUMB_WIDTH):
        ratio = i / THUMB_WIDTH
        r = int(5 + ratio * 15)
        g = int(5 + ratio * 10)
        b = int(20 + ratio * 60)
        draw.line([(i, 0), (i, THUMB_HEIGHT)], fill=(r, g, b))

    return img
