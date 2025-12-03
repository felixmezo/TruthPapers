"""
Legacy scorer module - now uses the unified llm_providers module.
Kept for backward compatibility.
"""
from llm_providers import score_article as llm_score_article
from config import DEFAULT_MODEL_PROVIDER

def score_article(article_text, media_source, date, provider=None):
    """
    Use an LLM to analyze and score an article's accuracy.
    Returns a dict with score (0-100) and justification.
    
    Args:
        article_text: The article content
        media_source: Name of the media source
        date: Publication date
        provider: LLM provider to use (gemini, openai, anthropic, grok, nova)
                 If None, uses DEFAULT_MODEL_PROVIDER from config
    """
    if provider is None:
        provider = DEFAULT_MODEL_PROVIDER
    
    return llm_score_article(article_text, media_source, date, provider)

def calculate_daily_score(article_scores):
    """Calculate the daily media trustworthiness score from individual article scores."""
    if not article_scores:
        return 0, "No articles analyzed"
    
    avg_score = sum(a['score'] for a in article_scores) / len(article_scores)
    
    justification = f"Average of {len(article_scores)} articles. "
    if avg_score >= 80:
        justification += "High accuracy overall."
    elif avg_score >= 60:
        justification += "Moderate accuracy with some concerns."
    else:
        justification += "Significant accuracy issues detected."
    
    return round(avg_score, 1), justification
