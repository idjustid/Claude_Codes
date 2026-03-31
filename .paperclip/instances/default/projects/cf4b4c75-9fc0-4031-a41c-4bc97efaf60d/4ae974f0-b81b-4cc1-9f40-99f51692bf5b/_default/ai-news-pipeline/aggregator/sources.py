"""
RSS feed and scrape source configurations for AI news aggregation.
"""

SOURCES = [
    {
        "name": "ArXiv AI",
        "url": "https://export.arxiv.org/rss/cs.AI",
        "type": "rss",
        "weight": 0.9,
        "category": "research",
    },
    {
        "name": "ArXiv ML",
        "url": "https://export.arxiv.org/rss/cs.LG",
        "type": "rss",
        "weight": 0.9,
        "category": "research",
    },
    {
        "name": "Hugging Face Blog",
        "url": "https://huggingface.co/blog/feed.xml",
        "type": "rss",
        "weight": 1.0,
        "category": "industry",
    },
    {
        "name": "OpenAI Blog",
        "url": "https://openai.com/news/rss.xml",
        "type": "rss",
        "weight": 1.0,
        "category": "industry",
    },
    {
        "name": "Anthropic Blog",
        "url": "https://www.anthropic.com/news/rss.xml",
        "type": "rss",
        "weight": 1.0,
        "category": "industry",
    },
    {
        "name": "Google DeepMind",
        "url": "https://deepmind.google/blog/rss.xml",
        "type": "rss",
        "weight": 1.0,
        "category": "industry",
    },
    {
        "name": "TechCrunch AI",
        "url": "https://techcrunch.com/category/artificial-intelligence/feed/",
        "type": "rss",
        "weight": 0.7,
        "category": "news",
    },
    {
        "name": "The Verge AI",
        "url": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
        "type": "rss",
        "weight": 0.7,
        "category": "news",
    },
    {
        "name": "MIT Technology Review AI",
        "url": "https://www.technologyreview.com/feed/",
        "type": "rss",
        "weight": 0.8,
        "category": "news",
    },
]
