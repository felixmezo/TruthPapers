# Truth Monitor

A web dashboard that tracks media trustworthiness over time using AI-powered fact-checking with multiple LLM providers.

## Features

- 🤖 **Multi-LLM Support**: Choose from Gemini, OpenAI, Anthropic Claude, Grok, or Amazon Nova
- 📊 **Time-Series Tracking**: Monitor accuracy scores across multiple news sources over time
- 📈 **Interactive Visualizations**: Beautiful charts showing trustworthiness trends
- 🏆 **Rankings**: Compare media sources by their average accuracy scores
- 🔍 **Detailed Analysis**: View individual article scores and AI justifications

## Supported LLM Providers

| Provider | Model | API Required |
|----------|-------|--------------|
| **Gemini** | gemini-pro | Google AI API Key |
| **OpenAI** | gpt-4-turbo-preview | OpenAI API Key |
| **Anthropic** | claude-3-opus | Anthropic API Key |
| **Grok** | grok-beta | xAI API Key |
| **Amazon Nova** | nova-pro-v1 | AWS Credentials |

## Setup

### 1. Backend Setup

```bash
cd backend
pip install -r requirements.txt
```


### 2. Configure Environment Variables

Copy the example environment file and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```bash
# Choose your default LLM provider
DEFAULT_MODEL_PROVIDER=gemini

# Add API keys for the providers you want to use
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
GROK_API_KEY=your_grok_api_key_here

# For Amazon Nova (AWS Bedrock)
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=us-east-1
```

### 3. Start the Backend

```bash
python app.py
```

The API will run on `http://localhost:5000`

### 4. Frontend Setup

```bash
cd frontend
npm install
npm start
```

The dashboard will open at `http://localhost:3000`

## Usage

1. **Select Time Range**: Choose 7, 30, or 90 days to view historical data
2. **Choose AI Model**: Select which LLM provider to use for analysis
3. **Run Analysis**: Click "Run Analysis" to score articles from configured media sources
4. **View Results**: 
   - Line chart shows trustworthiness trends over time
   - Rankings table displays average scores for each media source

## How It Works

### The Accuracy Score Algorithm

Each article is analyzed by the selected LLM using this process:

1. **Fact Extraction**: The AI identifies 3-5 verifiable factual claims
2. **Verification**: Each claim is scored 0-100 based on accuracy:
   - 100: Fully accurate and verifiable
   - 50: Unverifiable or ambiguous
   - 0: False or misleading
3. **Overall Score**: Average of all claim scores becomes the article score
4. **Daily Score**: Average of all article scores for that day

### API Endpoints

- `GET /api/scores?days=30` - Get historical scores
- `GET /api/rankings?days=30` - Get media rankings
- `GET /api/providers` - List available LLM providers
- `POST /api/analyze` - Trigger new analysis (body: `{"provider": "gemini"}`)
- `GET /api/articles/<date>/<media_source>` - Get article details

## Architecture

```
truth-monitor/
├── backend/
│   ├── app.py              # Flask API server
│   ├── llm_providers.py    # Multi-LLM interface
│   ├── database.py         # SQLite data layer
│   ├── scraper.py          # Article scraping
│   ├── config.py           # Configuration
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.js         # Main React component
│   │   └── App.css        # Styling
│   └── package.json       # Node dependencies
└── README.md
```

## Customization

### Adding New Media Sources

Edit `backend/config.py`:

```python
MEDIA_SOURCES = [
    {
        'name': 'Your News Source',
        'url': 'https://example.com/news',
        'selector': 'article'  # CSS selector for articles
    }
]
```

### Changing Analysis Parameters

In `backend/config.py`:

```python
ARTICLES_PER_SOURCE = 5  # Number of articles to analyze per source
```

## Development Notes

- The current scraper uses mock data for testing
- For production, implement custom scrapers for each news site or use their APIs
- Consider rate limiting when using paid LLM APIs
- Run analysis as a daily cron job for automated monitoring

## License

MIT
