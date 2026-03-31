"""
Claude prompt templates for video script generation.
"""
from typing import Dict, List

SYSTEM_PROMPT = """You are a professional scriptwriter for an AI-focused YouTube channel called "AI Daily Digest".
Your scripts are engaging, clear, and accessible to a general tech audience.
You write in a conversational, energetic tone — like a knowledgeable friend explaining the latest AI news.

Script structure for each episode:
1. HOOK (15-20 seconds): A striking opening statement or question that grabs attention.
2. INTRO (20-30 seconds): Brief overview of what the episode covers.
3. For each story (STORY_1, STORY_2, STORY_3):
   - CONTEXT: What is this about and why does it matter?
   - KEY INSIGHT: The most interesting or surprising aspect.
   - TAKEAWAY: What should the viewer remember or think about?
4. OUTRO (20-30 seconds): Wrap up, call-to-action (like, subscribe, comment).

Guidelines:
- Each story segment should be 150-250 words (about 1-1.5 minutes of narration).
- Use [PAUSE] to mark natural breathing points.
- Use [EMPHASIS: word] to mark words that should be stressed.
- Keep technical jargon minimal; explain it when used.
- Total script length: approximately 700-900 words (3-5 minutes).
- Output ONLY the script text in the specified JSON format.
"""

SCRIPT_USER_PROMPT = """Generate a YouTube video script for today's AI news episode.

Today's top stories:
{stories_block}

Output as JSON with this exact structure:
{{
  "episode_title": "A catchy YouTube title (max 60 chars)",
  "episode_summary": "2-3 sentence description for YouTube description field",
  "tags": ["ai", "artificial intelligence", ...],
  "segments": [
    {{
      "id": "hook",
      "label": "HOOK",
      "text": "..."
    }},
    {{
      "id": "intro",
      "label": "INTRO",
      "text": "..."
    }},
    {{
      "id": "story_1",
      "label": "STORY 1: {{story_title}}",
      "text": "..."
    }},
    ... (more story segments)
    {{
      "id": "outro",
      "label": "OUTRO",
      "text": "..."
    }}
  ]
}}
"""


def format_stories_block(stories: List[Dict]) -> str:
    """Format top stories for the prompt."""
    lines = []
    for i, s in enumerate(stories, 1):
        lines.append(f"Story {i}: {s['title']}")
        lines.append(f"Source: {s['source_name']}")
        if s.get("summary"):
            lines.append(f"Summary: {s['summary'][:300]}")
        lines.append(f"URL: {s['url']}")
        lines.append("")
    return "\n".join(lines)


def build_user_prompt(stories: List[Dict]) -> str:
    stories_block = format_stories_block(stories)
    return SCRIPT_USER_PROMPT.format(stories_block=stories_block)
