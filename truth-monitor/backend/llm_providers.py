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
    AWS_REGION,
    OPENROUTER_API_KEY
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


class OpenRouterProvider(LLMProvider):
    """OpenRouter provider - FREE models only."""
    
    # Default free model (using a reliable one)
    DEFAULT_MODEL = 'nousresearch/hermes-3-llama-3.1-405b:free'
    
    def __init__(self, model_id=None):
        import requests
        if not OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY not set in environment")
        self.api_key = OPENROUTER_API_KEY
        self.model = model_id if model_id else self.DEFAULT_MODEL
        self.requests = requests
    
    def generate(self, prompt: str) -> str:
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'HTTP-Referer': 'http://localhost:3000',
            'X-Title': 'Truth Monitor'
        }
        
        data = {
            'model': self.model,
            'messages': [
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            'temperature': 0.3,
            'max_tokens': 2048
        }
        
        print(f"OpenRouter: Using model {self.model}")
        
        response = self.requests.post(
            'https://openrouter.ai/api/v1/chat/completions',
            headers=headers,
            json=data,
            timeout=120
        )
        
        if response.status_code != 200:
            try:
                error_data = response.json()
                error_msg = error_data.get('error', {}).get('message', str(error_data))
            except:
                error_msg = response.text
            print(f"OpenRouter error response: {error_msg}")
            raise Exception(f"OpenRouter API error ({response.status_code}): {error_msg}")
        
        result = response.json()
        
        if 'choices' not in result or len(result['choices']) == 0:
            raise Exception(f"OpenRouter returned no choices: {result}")
        
        return result['choices'][0]['message']['content']


PROVIDERS = {
    'gemini': GeminiProvider,
    'openai': OpenAIProvider,
    'anthropic': AnthropicProvider,
    'grok': GrokProvider,
    'nova': NovaProvider,
    'openrouter': OpenRouterProvider
}

def get_available_providers():
    """Return list of available provider names."""
    return list(PROVIDERS.keys())

def get_openrouter_free_models():
    """Fetch the list of FREE models from OpenRouter API at runtime."""
    import requests
    
    try:
        # Fetch all models from OpenRouter
        response = requests.get(
            'https://openrouter.ai/api/v1/models',
            timeout=10
        )
        
        if response.status_code != 200:
            print(f"Failed to fetch OpenRouter models: {response.status_code}")
            return _get_fallback_free_models()
        
        data = response.json()
        models = data.get('data', [])
        
        # Filter only FREE models (pricing is 0 for both prompt and completion)
        free_models = []
        for model in models:
            pricing = model.get('pricing', {})
            prompt_price = float(pricing.get('prompt', '1') or '1')
            completion_price = float(pricing.get('completion', '1') or '1')
            
            # Check if model is free (both prices are 0)
            if prompt_price == 0 and completion_price == 0:
                model_id = model.get('id', '')
                model_name = model.get('name', model_id)
                
                # Skip models that are not suitable for text generation
                if any(skip in model_id.lower() for skip in ['vision', 'image', 'audio', 'video', 'embedding']):
                    continue
                
                free_models.append({
                    'id': model_id,
                    'name': model_name,
                    'context_length': model.get('context_length', 0)
                })
        
        # Sort by context length (larger = better) and name
        free_models.sort(key=lambda x: (-x.get('context_length', 0), x['name']))
        
        print(f"Found {len(free_models)} free models on OpenRouter")
        
        if not free_models:
            return _get_fallback_free_models()
        
        return free_models
        
    except Exception as e:
        print(f"Error fetching OpenRouter models: {e}")
        return _get_fallback_free_models()


def _get_fallback_free_models():
    """Fallback list of free models if API fetch fails."""
    return [
        {'id': 'meta-llama/llama-3.2-3b-instruct:free', 'name': 'Llama 3.2 3B (Meta)'},
        {'id': 'google/gemma-2-9b-it:free', 'name': 'Gemma 2 9B (Google)'},
        {'id': 'mistralai/mistral-7b-instruct:free', 'name': 'Mistral 7B'},
    ]

def get_llm_provider(provider_name: str = None, openrouter_model: str = None) -> LLMProvider:
    """Factory function to get an LLM provider."""
    if provider_name is None:
        provider_name = DEFAULT_MODEL_PROVIDER
    
    provider_name = provider_name.lower()
    
    # For OpenRouter, create a new instance with the specified model (don't cache)
    if provider_name == 'openrouter':
        provider_class = PROVIDERS.get(provider_name)
        try:
            return provider_class(model_id=openrouter_model)
        except Exception as e:
            raise RuntimeError(f"Failed to initialize {provider_name} provider: {str(e)}")
    
    # Check cache first for other providers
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


def score_article(article_text: str, media_source: str, date: str, provider_name: str = None, openrouter_model: str = None) -> dict:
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
        provider = get_llm_provider(provider_name, openrouter_model=openrouter_model)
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
