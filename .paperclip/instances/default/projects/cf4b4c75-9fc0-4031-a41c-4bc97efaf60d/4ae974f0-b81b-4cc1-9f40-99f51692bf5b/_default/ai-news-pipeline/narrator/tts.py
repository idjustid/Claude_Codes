"""
Text-to-Speech narration using ElevenLabs API.
Falls back to OpenAI TTS (tts-1-hd) if ElevenLabs is unavailable.
"""

import logging
import os
import re
import time
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

ELEVENLABS_MODEL = "eleven_multilingual_v2"
OPENAI_TTS_MODEL = "tts-1-hd"
OPENAI_TTS_VOICE = "onyx"


def _clean_for_tts(text: str) -> str:
    """Remove script markup that shouldn't be spoken."""
    text = re.sub(r"\[PAUSE\]", " ... ", text)
    text = re.sub(r"\[EMPHASIS:\s*([^\]]+)\]", r"\1", text)
    text = re.sub(r"\[.*?\]", "", text)  # Remove any remaining tags
    text = re.sub(r"\s+", " ", text).strip()
    return text


def generate_audio_elevenlabs(
    text: str,
    output_path: str,
    voice_id: str,
    api_key: str,
) -> bool:
    """Generate audio using ElevenLabs API."""
    try:
        import httpx

        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "xi-api-key": api_key,
            "Content-Type": "application/json",
        }
        payload = {
            "text": text,
            "model_id": ELEVENLABS_MODEL,
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.1,
                "use_speaker_boost": True,
            },
        }

        resp = httpx.post(url, json=payload, headers=headers, timeout=60)
        resp.raise_for_status()
        Path(output_path).write_bytes(resp.content)
        logger.info(f"ElevenLabs audio saved: {output_path}")
        return True

    except Exception as e:
        logger.warning(f"ElevenLabs TTS failed: {e}")
        return False


def generate_audio_openai(
    text: str,
    output_path: str,
    api_key: str,
    voice: str = OPENAI_TTS_VOICE,
) -> bool:
    """Generate audio using OpenAI TTS as fallback."""
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.audio.speech.create(
            model=OPENAI_TTS_MODEL,
            voice=voice,
            input=text,
            response_format="mp3",
        )
        response.stream_to_file(output_path)
        logger.info(f"OpenAI TTS audio saved: {output_path}")
        return True

    except Exception as e:
        logger.warning(f"OpenAI TTS failed: {e}")
        return False


def generate_segment_audio(
    segment: Dict,
    output_path: str,
    elevenlabs_api_key: Optional[str] = None,
    openai_api_key: Optional[str] = None,
    voice_id: Optional[str] = None,
) -> bool:
    """
    Generate audio for a single script segment.
    Tries ElevenLabs first, falls back to OpenAI TTS.
    """
    text = _clean_for_tts(segment.get("text", ""))
    if not text:
        logger.warning(f"Empty text for segment {segment.get('id')}")
        return False

    el_key = elevenlabs_api_key or os.environ.get("ELEVENLABS_API_KEY", "")
    v_id = voice_id or os.environ.get("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")

    if el_key:
        if generate_audio_elevenlabs(text, output_path, voice_id=v_id, api_key=el_key):
            return True

    oa_key = openai_api_key or os.environ.get("OPENAI_API_KEY", "")
    if oa_key:
        mp3_path = output_path.replace(".wav", ".mp3")
        if generate_audio_openai(text, mp3_path, api_key=oa_key):
            return True

    logger.error(f"All TTS methods failed for segment {segment.get('id')}")
    return False


def generate_all_segment_audio(
    script: Dict,
    output_dir: str,
    elevenlabs_api_key: Optional[str] = None,
    openai_api_key: Optional[str] = None,
    voice_id: Optional[str] = None,
) -> Dict[str, str]:
    """
    Generate audio files for all script segments.
    Returns dict mapping segment_id -> audio_path.
    """
    output_dir_path = Path(output_dir)
    output_dir_path.mkdir(parents=True, exist_ok=True)

    audio_map: Dict[str, str] = {}

    for segment in script.get("segments", []):
        seg_id = segment.get("id", "segment")
        audio_path = str(output_dir_path / f"{seg_id}.mp3")

        success = generate_segment_audio(
            segment,
            audio_path,
            elevenlabs_api_key=elevenlabs_api_key,
            openai_api_key=openai_api_key,
            voice_id=voice_id,
        )

        if success:
            audio_map[seg_id] = audio_path
        else:
            logger.warning(f"No audio generated for segment {seg_id}")

        time.sleep(0.5)  # Rate limit buffer

    return audio_map
