"""
AI News Pipeline — Orchestration Entry Point (AI Signal channel)

Usage:
  python pipeline.py                          # Run full pipeline (fetch+script+audio+video+upload)
  python pipeline.py --fetch-only             # Only fetch and rank stories
  python pipeline.py --script-only            # Generate script from latest stories JSON
  python pipeline.py --script-only --format short        # Daily short (45-90 sec)
  python pipeline.py --script-only --format breaking     # Breaking news (5-8 min) [default]
  python pipeline.py --script-only --format weekly_brief # The Weekly Brief (8-12 min)
  python pipeline.py --script-only --format deep_dive    # Deep Dive (15-20 min)
  python pipeline.py --script-only --format tool_spotlight # Tool Spotlight (3-5 min)
  python pipeline.py --video-only             # Assemble video from latest script JSON
  python pipeline.py --from-stories FILE      # Use existing stories JSON file
  python pipeline.py --from-script FILE       # Use existing script JSON file
  python pipeline.py --no-upload              # Run full pipeline but skip YouTube upload
  python pipeline.py --no-visuals             # Skip DALL-E image generation (use fallback)
"""

import argparse
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

import config
from aggregator.sources import SOURCES
from aggregator.fetcher import fetch_all, save_stories
from aggregator.ranker import select_top
from scriptwriter.generator import generate_script, save_script, script_to_text
from narrator.tts import generate_all_segment_audio
from visualizer.image_gen import generate_all_segment_images
from visualizer.thumbnail import generate_thumbnail
from assembler.video import assemble_video
from publisher.youtube import upload_video

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger("pipeline")


def run_fetch(output_dir: Path) -> Path:
    logger.info("=== Phase 1: News Aggregation ===")
    stories = fetch_all(SOURCES, cutoff_hours=config.CUTOFF_HOURS)
    top = select_top(stories, n=config.TOP_N_STORIES)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
    stories_path = output_dir / f"stories_{timestamp}.json"
    save_stories(top, str(stories_path))

    logger.info(f"Top {len(top)} stories saved to {stories_path}")
    for i, s in enumerate(top[:5], 1):
        logger.info(f"  {i}. [{s['source_name']}] {s['title'][:80]}")
    return stories_path


def run_script(stories_path: Path, output_dir: Path, fmt: str = "breaking") -> Path:
    logger.info(f"=== Phase 2: Script Generation (format={fmt!r}) ===")

    if not config.ANTHROPIC_API_KEY:
        logger.error("ANTHROPIC_API_KEY not set. Cannot generate script.")
        sys.exit(1)

    with open(stories_path) as f:
        data = json.load(f)
    stories = data["stories"]

    script = generate_script(stories, api_key=config.ANTHROPIC_API_KEY, fmt=fmt)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
    script_path = output_dir / f"script_{fmt}_{timestamp}.json"
    save_script(script, str(script_path))

    text_path = output_dir / f"script_{fmt}_{timestamp}.txt"
    text_path.write_text(script_to_text(script))

    title = script.get("title") or script.get("episode_title", "")
    logger.info(f"Script: '{title}'")
    logger.info(f"JSON: {script_path}")
    logger.info(f"Text: {text_path}")
    return script_path


def run_audio(script: dict, episode_dir: Path) -> dict:
    logger.info("=== Phase 3: TTS Audio Generation ===")
    audio_dir = episode_dir / "audio"
    audio_map = generate_all_segment_audio(
        script,
        str(audio_dir),
        elevenlabs_api_key=config.ELEVENLABS_API_KEY,
        openai_api_key=config.OPENAI_API_KEY,
        voice_id=config.ELEVENLABS_VOICE_ID,
    )
    logger.info(f"Generated audio for {len(audio_map)}/{len(script.get('segments', []))} segments")
    return audio_map


def run_visuals(script: dict, episode_dir: Path, skip_dalle: bool = False) -> dict:
    logger.info("=== Phase 4: Visual Generation ===")
    image_dir = episode_dir / "images"

    if skip_dalle:
        logger.info("Skipping DALL-E (--no-visuals flag set), using fallback images")
        from visualizer.image_gen import generate_fallback_image
        image_dir.mkdir(parents=True, exist_ok=True)
        image_map = {}
        for seg in script.get("segments", []):
            seg_id = seg.get("id", "segment")
            path = str(image_dir / f"{seg_id}.png")
            generate_fallback_image(path)
            image_map[seg_id] = path
    else:
        image_map = generate_all_segment_images(
            script,
            str(image_dir),
            api_key=config.OPENAI_API_KEY,
        )

    # Generate thumbnail
    thumb_path = str(episode_dir / "thumbnail.jpg")
    generate_thumbnail(
        script,
        thumb_path,
        api_key=config.OPENAI_API_KEY if not skip_dalle else None,
    )

    logger.info(f"Visuals ready: {len(image_map)} segment images + thumbnail")
    return image_map, thumb_path


def run_video(script: dict, audio_map: dict, image_map: dict, episode_dir: Path) -> Path:
    logger.info("=== Phase 5: Video Assembly ===")
    video_path = episode_dir / "episode.mp4"
    work_dir = str(episode_dir / "tmp")

    success = assemble_video(
        script,
        audio_map,
        image_map,
        str(video_path),
        work_dir=work_dir,
    )

    if not success:
        logger.error("Video assembly failed")
        sys.exit(1)

    logger.info(f"Video assembled: {video_path}")
    return video_path


def run_upload(script: dict, video_path: Path, thumb_path: str) -> None:
    logger.info("=== Phase 6: YouTube Upload ===")
    video_id = upload_video(
        str(video_path),
        script,
        thumbnail_path=thumb_path,
    )
    if video_id:
        logger.info(f"Published: https://youtu.be/{video_id}")
    else:
        logger.error("YouTube upload failed")


def _latest_file(output_dir: Path, pattern: str) -> Path:
    files = sorted(output_dir.glob(pattern), reverse=True)
    if not files:
        raise FileNotFoundError(f"No files matching {pattern} in {output_dir}")
    return files[0]


def main():
    parser = argparse.ArgumentParser(description="AI News YouTube Pipeline")
    parser.add_argument("--fetch-only", action="store_true")
    parser.add_argument("--script-only", action="store_true")
    parser.add_argument("--video-only", action="store_true")
    parser.add_argument("--from-stories", type=Path)
    parser.add_argument("--from-script", type=Path)
    parser.add_argument("--no-upload", action="store_true")
    parser.add_argument("--no-visuals", action="store_true", help="Skip DALL-E, use fallback images")
    parser.add_argument(
        "--format",
        dest="script_format",
        default="breaking",
        choices=["short", "breaking", "weekly_brief", "deep_dive", "tool_spotlight"],
        help="Video format for script generation (default: breaking)",
    )
    args = parser.parse_args()

    output_dir = config.OUTPUT_DIR

    # --- Fetch-only ---
    if args.fetch_only:
        run_fetch(output_dir)
        return

    # --- Script-only ---
    if args.script_only:
        sp = args.from_stories or _latest_file(output_dir, "stories_*.json")
        logger.info(f"Using stories: {sp}")
        fmt = args.script_format
        if fmt == "breaking":
            with open(sp) as _f:
                _data = json.load(_f)
            _stories = _data.get("stories", [])
            research_count = sum(1 for s in _stories if s.get("category") == "research")
            if _stories and research_count / len(_stories) > 0.6:
                fmt = "weekly_brief"
                logger.info(
                    f"Auto-selected format 'weekly_brief' ({research_count}/{len(_stories)} stories are research)"
                )
        run_script(sp, output_dir, fmt=fmt)
        return

    # --- Video-only (from existing script) ---
    if args.video_only:
        sp = args.from_script or _latest_file(output_dir, "script_*.json")
        logger.info(f"Using script: {sp}")
        with open(sp) as f:
            script = json.load(f)
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
        episode_dir = output_dir / f"episode_{ts}"
        episode_dir.mkdir(parents=True, exist_ok=True)

        audio_map = run_audio(script, episode_dir)
        image_map, thumb_path = run_visuals(script, episode_dir, skip_dalle=args.no_visuals)
        video_path = run_video(script, audio_map, image_map, episode_dir)

        if not args.no_upload:
            run_upload(script, video_path, thumb_path)
        return

    # --- Full pipeline ---
    stories_path = run_fetch(output_dir)

    if args.from_stories:
        stories_path = args.from_stories

    fmt = args.script_format
    if fmt == "breaking":
        with open(stories_path) as _f:
            _data = json.load(_f)
        _stories = _data.get("stories", [])
        research_count = sum(1 for s in _stories if s.get("category") == "research")
        if _stories and research_count / len(_stories) > 0.6:
            fmt = "weekly_brief"
            logger.info(
                f"Auto-selected format 'weekly_brief' ({research_count}/{len(_stories)} stories are research)"
            )

    script_path = run_script(stories_path, output_dir, fmt=fmt)

    if args.from_script:
        script_path = args.from_script

    with open(script_path) as f:
        script = json.load(f)

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
    episode_dir = output_dir / f"episode_{ts}"
    episode_dir.mkdir(parents=True, exist_ok=True)

    audio_map = run_audio(script, episode_dir)
    image_map, thumb_path = run_visuals(script, episode_dir, skip_dalle=args.no_visuals)
    video_path = run_video(script, audio_map, image_map, episode_dir)

    if not args.no_upload:
        run_upload(script, video_path, thumb_path)


if __name__ == "__main__":
    main()
