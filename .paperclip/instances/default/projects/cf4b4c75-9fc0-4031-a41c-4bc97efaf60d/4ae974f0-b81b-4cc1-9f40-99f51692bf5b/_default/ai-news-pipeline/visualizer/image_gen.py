"""
DALL-E 3 image generation for video segment visuals.
Falls back to a plain colored frame if generation fails.
"""

import logging
import os
import time
from io import BytesIO
from pathlib import Path
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Default image size for 16:9 video
IMAGE_SIZE = "1792x1024"
IMAGE_QUALITY = "standard"
IMAGE_STYLE = "vivid"


def _build_visual_prompt(segment: Dict) -> str:
    """
    Build a DALL-E prompt for a script segment.
    Keeps it visual, cinematic, and avoids text-in-image issues.
    Brand: AI Signal — dark navy/black base, electric blue accents.
    """
    label = segment.get("label", "")
    # Support both old 'text' field and new 'script' field
    text = (segment.get("script") or segment.get("text", ""))[:300]

    # Use b_roll_notes from CMO-spec script if available
    b_roll = segment.get("b_roll_notes", "").strip()
    if b_roll:
        return (
            "Cinematic wide-angle digital art, AI Signal brand aesthetic: "
            "deep navy/black background, electric blue glowing accents, no text or UI. "
            f"{b_roll}. Photorealistic, high detail."
        )

    base = (
        "Cinematic wide-angle digital art, AI Signal brand aesthetic: "
        "deep navy/black background, electric blue glowing accents, no text or UI elements. "
    )

    if "hook" in label.lower() or "intro" in label.lower():
        return base + "Abstract representation of artificial intelligence: neural network patterns, glowing nodes, data streams flowing through space."
    elif "outro" in label.lower():
        return base + "A bright horizon over a digital cityscape, representing the future of AI technology."
    else:
        # Extract keywords from segment text for more relevant visuals
        keywords = _extract_visual_keywords(text)
        return base + f"Visualization of: {keywords}. Photorealistic, high detail."


def _extract_visual_keywords(text: str) -> str:
    """Simple keyword extraction for visual prompts."""
    ai_concepts = {
        "language model": "large language model neural network architecture",
        "llm": "large language model neural network",
        "robot": "humanoid robot with glowing circuits",
        "agent": "autonomous AI agent navigating a digital environment",
        "vision": "computer vision camera eye scanning environment",
        "diffusion": "image generation diffusion process abstract art",
        "research": "scientist in futuristic lab with holographic displays",
        "benchmark": "performance metrics chart on holographic display",
        "multimodal": "multiple data streams converging: text images audio video",
        "reasoning": "abstract thought process represented as interconnected nodes",
        "autonomous": "self-driving autonomous system navigating complex environment",
    }

    text_lower = text.lower()
    for kw, visual in ai_concepts.items():
        if kw in text_lower:
            return visual

    return "artificial intelligence technology concept with abstract neural network patterns"


def generate_segment_image(
    segment: Dict,
    output_path: str,
    api_key: Optional[str] = None,
    retry: int = 2,
) -> bool:
    """
    Generate a visual image for a single script segment using DALL-E 3.

    Returns True on success, False on failure (caller should use fallback).
    """
    try:
        from openai import OpenAI
    except ImportError:
        logger.warning("openai package not installed, skipping image generation")
        return False

    key = api_key or os.environ.get("OPENAI_API_KEY", "")
    if not key:
        logger.warning("OPENAI_API_KEY not set, skipping image generation")
        return False

    client = OpenAI(api_key=key)
    prompt = _build_visual_prompt(segment)

    for attempt in range(retry):
        try:
            logger.info(f"Generating image for segment '{segment.get('id')}' (attempt {attempt+1})")
            response = client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size=IMAGE_SIZE,
                quality=IMAGE_QUALITY,
                style=IMAGE_STYLE,
                n=1,
            )
            image_url = response.data[0].url

            import httpx
            img_data = httpx.get(image_url, timeout=30).content
            Path(output_path).write_bytes(img_data)
            logger.info(f"Saved image to {output_path}")
            return True

        except Exception as e:
            logger.warning(f"Image generation attempt {attempt+1} failed: {e}")
            if attempt < retry - 1:
                time.sleep(2)

    return False


def generate_fallback_image(
    output_path: str,
    width: int = 1792,
    height: int = 1024,
    color: Tuple[int, int, int] = (10, 10, 30),
) -> bool:
    """Generate a plain colored fallback image using PIL."""
    try:
        from PIL import Image, ImageDraw

        img = Image.new("RGB", (width, height), color)
        # Add subtle gradient-like effect
        draw = ImageDraw.Draw(img)
        for i in range(0, width, 4):
            alpha = int(20 * (i / width))
            draw.line([(i, 0), (i, height)], fill=(alpha, alpha, alpha + 20))

        img.save(output_path, "PNG")
        logger.info(f"Saved fallback image to {output_path}")
        return True
    except Exception as e:
        logger.error(f"Failed to generate fallback image: {e}")
        return False


def generate_all_segment_images(
    script: Dict,
    output_dir: str,
    api_key: Optional[str] = None,
) -> Dict[str, str]:
    """
    Generate images for all script segments.

    Returns dict mapping segment_id -> image_path.
    Falls back to solid-color image if DALL-E fails.
    """
    output_dir_path = Path(output_dir)
    output_dir_path.mkdir(parents=True, exist_ok=True)

    image_map: Dict[str, str] = {}

    for i, segment in enumerate(script.get("segments", [])):
        # CMO-spec scripts use 'label' as identifier; old scripts had 'id'
        raw_id = segment.get("id") or segment.get("label", f"segment_{i}")
        seg_id = raw_id.lower().replace(" ", "_").replace(":", "")[:40]
        img_path = str(output_dir_path / f"{seg_id}.png")

        success = generate_segment_image(segment, img_path, api_key=api_key)
        if not success:
            generate_fallback_image(img_path)

        image_map[seg_id] = img_path
        time.sleep(1)  # Rate limit buffer

    return image_map
