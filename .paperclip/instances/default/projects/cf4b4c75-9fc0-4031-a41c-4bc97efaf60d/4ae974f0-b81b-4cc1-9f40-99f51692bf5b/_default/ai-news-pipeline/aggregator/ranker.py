"""
Selects and ranks the top N stories from a fetched story list.
Applies keyword boosting for high-value AI topics.
"""

from typing import Dict, List

HIGH_VALUE_KEYWORDS = [
    "gpt", "llm", "large language model", "claude", "gemini", "mistral",
    "agent", "multimodal", "diffusion", "transformer", "reasoning",
    "openai", "anthropic", "google deepmind", "meta ai", "hugging face",
    "breakthrough", "state-of-the-art", "sota", "benchmark",
    "released", "launches", "announces", "new model",
]


def keyword_boost(story: Dict) -> float:
    """Returns a boost multiplier (1.0–1.5) based on title keyword matches."""
    text = (story.get("title", "") + " " + story.get("summary", "")).lower()
    matches = sum(1 for kw in HIGH_VALUE_KEYWORDS if kw in text)
    return min(1.5, 1.0 + matches * 0.05)


def select_top(stories: List[Dict], n: int = 10, max_per_source: int = 3) -> List[Dict]:
    """
    Re-score stories with keyword boost and return top N.
    Stories are expected to already be pre-sorted by fetch score.

    max_per_source caps how many stories from any single source can appear in
    the final list — prevents high-volume feeds (e.g. ArXiv) from crowding out
    lower-frequency industry sources.
    """
    scored = []
    for story in stories:
        base_score = story.get("source_weight", 0.5)
        boost = keyword_boost(story)
        scored.append((base_score * boost, story))

    scored.sort(key=lambda x: x[0], reverse=True)

    top = []
    source_counts: Dict[str, int] = {}
    for score, story in scored:
        src = story.get("source_name", "")
        if source_counts.get(src, 0) >= max_per_source:
            continue
        source_counts[src] = source_counts.get(src, 0) + 1
        top.append(story)
        if len(top) >= n:
            break

    return top
