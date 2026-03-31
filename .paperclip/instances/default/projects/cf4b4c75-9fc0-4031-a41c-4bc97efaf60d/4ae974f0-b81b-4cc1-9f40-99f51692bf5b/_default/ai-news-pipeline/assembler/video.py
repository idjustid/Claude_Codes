"""
Video assembly using moviepy + FFmpeg.
Combines per-segment audio + images into a final 1080p MP4.
"""

import logging
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

OUTPUT_WIDTH = 1920
OUTPUT_HEIGHT = 1080
OUTPUT_FPS = 30
AUDIO_FADE_DURATION = 0.5  # seconds


def get_audio_duration(audio_path: str) -> float:
    """Get duration of an audio file using ffprobe."""
    try:
        result = subprocess.run(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                audio_path,
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return float(result.stdout.strip())
    except Exception as e:
        logger.warning(f"Could not get duration for {audio_path}: {e}. Using 30s default.")
        return 30.0


def assemble_segment_clip(
    image_path: str,
    audio_path: str,
    output_path: str,
) -> bool:
    """
    Create a video clip from a still image + audio using FFmpeg.
    Image is looped for the duration of the audio.
    """
    try:
        duration = get_audio_duration(audio_path)

        cmd = [
            "ffmpeg", "-y",
            "-loop", "1",
            "-i", image_path,
            "-i", audio_path,
            "-c:v", "libx264",
            "-tune", "stillimage",
            "-c:a", "aac",
            "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-vf", f"scale={OUTPUT_WIDTH}:{OUTPUT_HEIGHT}:force_original_aspect_ratio=decrease,pad={OUTPUT_WIDTH}:{OUTPUT_HEIGHT}:(ow-iw)/2:(oh-ih)/2",
            "-t", str(duration),
            "-r", str(OUTPUT_FPS),
            output_path,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode != 0:
            logger.error(f"FFmpeg error: {result.stderr[-500:]}")
            return False

        logger.info(f"Segment clip assembled: {output_path} ({duration:.1f}s)")
        return True

    except Exception as e:
        logger.error(f"Failed to assemble segment clip: {e}")
        return False


def add_subtitle_overlay(
    video_path: str,
    output_path: str,
    subtitle_text: str,
    font_size: int = 36,
) -> bool:
    """Burn subtitle text onto a video clip using FFmpeg drawtext filter."""
    try:
        # Escape special chars for FFmpeg drawtext
        safe_text = subtitle_text.replace("'", "\\'").replace(":", "\\:").replace("\\", "\\\\")
        # Wrap at ~60 chars for subtitle display
        import textwrap
        wrapped = "\\n".join(textwrap.wrap(safe_text, width=60))

        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-vf", (
                f"drawtext=text='{wrapped}'"
                f":fontsize={font_size}"
                ":fontcolor=white"
                ":box=1:boxcolor=black@0.5:boxborderw=10"
                f":x=(w-text_w)/2:y=h-th-40"
            ),
            "-c:a", "copy",
            output_path,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if result.returncode != 0:
            logger.error(f"FFmpeg subtitle error: {result.stderr[-500:]}")
            return False

        logger.info(f"Subtitles added: {output_path}")
        return True

    except Exception as e:
        logger.error(f"Failed to add subtitles: {e}")
        return False


def concatenate_clips(clip_paths: List[str], output_path: str) -> bool:
    """Concatenate multiple video clips into one using FFmpeg concat demuxer."""
    if not clip_paths:
        logger.error("No clips to concatenate")
        return False

    try:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            for cp in clip_paths:
                f.write(f"file '{os.path.abspath(cp)}'\n")
            concat_file = f.name

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_file,
            "-c:v", "libx264",
            "-c:a", "aac",
            "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            output_path,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        os.unlink(concat_file)

        if result.returncode != 0:
            logger.error(f"FFmpeg concat error: {result.stderr[-500:]}")
            return False

        logger.info(f"Final video assembled: {output_path}")
        return True

    except Exception as e:
        logger.error(f"Failed to concatenate clips: {e}")
        return False


def assemble_video(
    script: Dict,
    audio_map: Dict[str, str],
    image_map: Dict[str, str],
    output_path: str,
    work_dir: Optional[str] = None,
    add_subtitles: bool = True,
) -> bool:
    """
    Full video assembly pipeline.

    Args:
        script: Script dict with segments.
        audio_map: segment_id -> audio file path.
        image_map: segment_id -> image file path.
        output_path: Final MP4 output path.
        work_dir: Temp working directory for intermediate files.
        add_subtitles: Whether to burn subtitles onto each clip.

    Returns:
        True on success.
    """
    if work_dir is None:
        work_dir = str(Path(output_path).parent / "tmp")
    Path(work_dir).mkdir(parents=True, exist_ok=True)

    fallback_image = str(Path(work_dir) / "fallback.png")
    _ensure_fallback_image(fallback_image)

    segment_clips = []

    for segment in script.get("segments", []):
        seg_id = segment.get("id", "segment")

        audio_path = audio_map.get(seg_id)
        image_path = image_map.get(seg_id, fallback_image)

        if not audio_path or not Path(audio_path).exists():
            logger.warning(f"No audio for segment {seg_id}, skipping")
            continue

        if not Path(image_path).exists():
            image_path = fallback_image

        # Step 1: assemble raw clip
        raw_clip = str(Path(work_dir) / f"{seg_id}_raw.mp4")
        if not assemble_segment_clip(image_path, audio_path, raw_clip):
            logger.warning(f"Failed to assemble clip for {seg_id}")
            continue

        # Step 2: optionally add subtitle
        final_clip = raw_clip
        if add_subtitles:
            subtitle_text = segment.get("text", "")[:120]
            sub_clip = str(Path(work_dir) / f"{seg_id}_sub.mp4")
            if add_subtitle_overlay(raw_clip, sub_clip, subtitle_text):
                final_clip = sub_clip

        segment_clips.append(final_clip)

    if not segment_clips:
        logger.error("No segment clips were assembled")
        return False

    logger.info(f"Concatenating {len(segment_clips)} clips...")
    return concatenate_clips(segment_clips, output_path)


def _ensure_fallback_image(path: str) -> None:
    """Create a dark fallback image if it doesn't exist."""
    if Path(path).exists():
        return
    try:
        from PIL import Image
        img = Image.new("RGB", (OUTPUT_WIDTH, OUTPUT_HEIGHT), (10, 10, 30))
        img.save(path, "PNG")
    except Exception:
        pass
