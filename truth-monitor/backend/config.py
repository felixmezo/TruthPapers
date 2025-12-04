import os
from dotenv import load_dotenv

load_dotenv()

# API Keys for different providers
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
GROK_API_KEY = os.getenv('GROK_API_KEY')
AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')

# Default model to use (gemini, openai, anthropic, grok, nova, or openrouter)
DEFAULT_MODEL_PROVIDER = os.getenv('DEFAULT_MODEL_PROVIDER', 'openrouter')

DATABASE_PATH = 'truth_monitor.db'

# Media sources to monitor
MEDIA_SOURCES = [
    # {
    #     'name': 'BBC News',
    #     'url': 'https://www.bbc.com/news',
    #     'selector': 'article'
    # },
    # {
    #     'name': 'CNN',
    #     'url': 'https://www.cnn.com',
    #     'selector': 'article'
    # },
    # {
    #     'name': 'The Guardian',
    #     'url': 'https://www.theguardian.com',
    #     'selector': 'article'
    # },
    {
        'name': 'El País',
        'url': 'https://elpais.com',
        'selector': 'article'
    },
    {
        'name': 'El Confidencial',
        'url': 'https://www.elconfidencial.com',
        'selector': 'article'
    },
    {
        'name': 'El Mundo',
        'url': 'https://www.elmundo.es',
        'selector': 'article'
    }
]

# Number of top articles to analyze per source
ARTICLES_PER_SOURCE = 2
