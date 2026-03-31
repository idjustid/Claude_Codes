"""
AI News Pipeline — Orchestration Entry Point

Usage:
  python pipeline.py                    # Run full pipeline
  python pipeline.py --fetch-only       # Only fetch and rank stories
  python pipeline.py --script-only      # Generate script from latest stories JSON
  python pipeline.py --from-stories FILE # Use existing stories JSON file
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


def run_script(stories_path: Path, output_dir: Path) -> Path:
    logger.info("=== Phase 2: Script Generation ===")

    if not config.ANTHROPIC_API_KEY:
        logger.error("ANTHROPIC_API_KEY not set. Cannot generate script.")
        sys.exit(1)

    with open(stories_path) as f:
        data = json.load(f)
    stories = data["stories"]

    script = generate_script(stories, api_key=config.ANTHROPIC_API_KEY)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
    script_path = output_dir / f"script_{timestamp}.json"
    save_script(script, str(script_path))

    # Also save human-readable text version
    text_path = output_dir / f"script_{timestamp}.txt"
    text_path.write_text(script_to_text(script))

    logger.info(f"Script: '{script.get('episode_title')}'")
    logger.info(f"JSON: {script_path}")
    logger.info(f"Text: {text_path}")
    return script_path


def main():
    parser = argparse.ArgumentParser(description="AI News YouTube Pipeline")
    parser.add_argument("--fetch-only", action="store_true", help="Only fetch stories")
    parser.add_argument("--script-only", action="store_true", help="Only generate script from latest stories")
    parser.add_argument("--from-stories", type=Path, help="Use existing stories JSON file")
    args = parser.parse_args()

    output_dir = config.OUTPUT_DIR

    if args.script_only or args.from_stories:
        if args.from_stories:
            stories_path = args.from_stories
        else:
            # Find the latest stories file
            files = sorted(output_dir.glob("stories_*.json"), reverse=True)
            if not files:
                logger.error("No stories files found. Run without --script-only first.")
                sys.exit(1)
            stories_path = files[0]
            logger.info(f"Using latest stories file: {stories_path}")
        run_script(stories_path, output_dir)
        return

    # Full pipeline (or fetch-only)
    stories_path = run_fetch(output_dir)

    if not args.fetch_only:
        run_script(stories_path, output_dir)


if __name__ == "__main__":
    main()
