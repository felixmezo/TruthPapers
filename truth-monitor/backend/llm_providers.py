"""
Unified interface for multiple LLM providers.
Supports: Gemini, OpenAI, Anthropic, Grok, and Amazon Nova.
"""

import json
import re
from abc import ABC, abstractmethod
from config import (
    DEFAULT_MODEL_PROVIDER,
    GEMINI_API_KEY,
    OPENAI_API_KEY,
    ANTHROPIC_API_KEY,
    GROK_API_KEY,
    AWS_ACCESS_KEY_ID,
    AWS_SECRET_ACCESS_KEY,
    AWS_REGION
)

# Lazy imports to avoid errors if packages aren't installed
_providers_cache = {}


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generate a response from the LLM."""
        pass
    
    def extract_json(self, text: str) -> dict:
        """Extract JSON from LLM response."""
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        return None


class GeminiProvider(LLMProvider):
    """Google Gemini provider."""
    
    def __init__(self):
        import google.generativeai as genai
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not set in environment")
        genai.configure(api_key=GEMINI_API_KEY)
        # Use Gemini 2.5 Flash (latest stable model)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash')
    
    def generate(self, prompt: str) -> str:
        response = self.model.generate_content(prompt)
        return response.text


class OpenAIProvider(LLMProvider):
    """OpenAI GPT provider."""
    
    def __init__(self):
        import openai
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set in environment")
        self.client = openai.OpenAI(api_key=OPENAI_API_KEY)
    
    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {"role": "system", "content": "You are a fact-checking assistant that analyzes news articles for accuracy."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        return response.choices[0].message.content


class AnthropicProvider(LLMProvider):
    """Anthropic Claude provider."""
    
    def __init__(self):
        import anthropic
        if not ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY not set in environment")
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    
    def generate(self, prompt: str) -> str:
        message = self.client.messages.create(
            model="claude-3-opus-20240229",
            max_tokens=2048,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return message.content[0].text


class GrokProvider(LLMProvider):
    """xAI Grok provider (uses OpenAI-compatible API)."""
    
    def __init__(self):
        import openai
        if not GROK_API_KEY:
            raise ValueError("GROK_API_KEY not set in environment")
        self.client = openai.OpenAI(
            api_key=GROK_API_KEY,
            base_url="https://api.x.ai/v1"
        )
    
    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model="grok-beta",
            messages=[
                {"role": "system", "content": "You are a fact-checking assistant that analyzes news articles for accuracy."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        return response.choices[0].message.content


class NovaProvider(LLMProvider):
    """Amazon Nova provider (via AWS Bedrock)."""
    
    def __init__(self):
        import boto3
        if not AWS_ACCESS_KEY_ID or not AWS_SECRET_ACCESS_KEY:
            raise ValueError("AWS credentials not set in environment")
        self.client = boto3.client(
            service_name='bedrock-runtime',
            region_name=AWS_REGION,
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY
        )
    
    def generate(self, prompt: str) -> str:
        body = json.dumps({
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": prompt}]
                }
            ],
            "inferenceConfig": {
                "temperature": 0.3,
                "maxTokens": 2048
            }
        })
        
        response = self.client.invoke_model(
            modelId='amazon.nova-pro-v1:0',
            body=body
        )
        
        response_body = json.loads(response['body'].read())
        return response_body['output']['message']['content'][0]['text']


PROVIDERS = {
    'gemini': GeminiProvider,
    'openai': OpenAIProvider,
    'anthropic': AnthropicProvider,
    'grok': GrokProvider,
    'nova': NovaProvider
}

def get_available_providers():
    """Return list of available provider names."""
    return list(PROVIDERS.keys())

def get_llm_provider(provider_name: str = None) -> LLMProvider:
    """Factory function to get an LLM provider."""
    if provider_name is None:
        provider_name = DEFAULT_MODEL_PROVIDER
    
    provider_name = provider_name.lower()
    
    # Check cache first
    if provider_name in _providers_cache:
        return _providers_cache[provider_name]
    
    provider_class = PROVIDERS.get(provider_name)
    if not provider_class:
        raise ValueError(f"Unknown LLM provider: {provider_name}. Choose from: {list(PROVIDERS.keys())}")
    
    try:
        provider_instance = provider_class()
        _providers_cache[provider_name] = provider_instance
        return provider_instance
    except Exception as e:
        raise RuntimeError(f"Failed to initialize {provider_name} provider: {str(e)}")


def score_article(article_text: str, media_source: str, date: str, provider_name: str = None) -> dict:
    """
    Use an LLM to analyze and score an article's accuracy.
    Returns a dict with score (0-100) and justification.
    
    Args:
        article_text: The article content
        media_source: Name of the media source
        date: Publication date
        provider_name: LLM provider to use (gemini, openai, anthropic, grok, nova)
    """
    if provider_name is None:
        provider_name = DEFAULT_MODEL_PROVIDER
    
    prompt = f"""You are a professional fact-checker analyzing news articles for accuracy and trustworthiness.

ARTICLE TO ANALYZE:
Source: {media_source}
Date: {date}
Content: {article_text[:3000]}

YOUR TASK:
Analyze this article's factual accuracy using a systematic approach.

STEP 1 - FACT EXTRACTION:
Identify 3-5 specific, verifiable factual claims from the article. Focus on:
- Numerical data (statistics, dates, quantities)
- Direct quotes from named sources
- Specific events or actions described
- Claims about cause and effect

STEP 2 - CLAIM VERIFICATION:
For each claim, evaluate its accuracy based on your knowledge:
- Score 90-100: Claim is accurate, well-documented, and verifiable by reliable sources
- Score 70-89: Claim is mostly accurate but may lack complete context or have minor imprecisions
- Score 40-69: Claim is partially accurate, speculative, or lacks sufficient evidence
- Score 20-39: Claim contains significant inaccuracies or misleading information
- Score 0-19: Claim is demonstrably false or highly misleading

STEP 3 - OVERALL ASSESSMENT:
Calculate the final Accuracy Score as the average of all claim scores.
Provide a clear, detailed justification that explains:
- Which claims were most/least accurate
- Any patterns of bias or misleading framing
- The overall reliability of the article
- Specific concerns about factual accuracy

RESPONSE FORMAT (JSON):
{{
  "claims": [
    {{
      "claim": "Specific factual claim from article",
      "score": 85,
      "reasoning": "Detailed explanation of why this score was assigned, referencing known facts"
    }}
  ],
  "overall_score": 82,
  "justification": "Comprehensive 2-3 sentence explanation of the overall score, highlighting key accuracy issues or strengths"
}}

Be thorough, objective, and specific in your analysis."""
    
    try:
        provider = get_llm_provider(provider_name)
        response_text = provider.generate(prompt)
        result = provider.extract_json(response_text)
        
        if result:
            return {
                'score': result.get('overall_score', 50),
                'justification': result.get('justification', 'Analysis completed'),
                'claims': result.get('claims', []),
                'provider': provider_name
            }
        else:
            return {
                'score': 50,
                'justification': 'Unable to parse LLM response',
                'claims': [],
                'provider': provider_name
            }
            
    except Exception as e:
        print(f"Error scoring article with {provider_name}: {e}")
        return {
            'score': 50,
            'justification': f'Error during analysis: {str(e)}',
            'claims': [],
            'provider': provider_name
        }


def calculate_daily_score(article_scores: list) -> tuple:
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
