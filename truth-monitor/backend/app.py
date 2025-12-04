from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime, timedelta
import database
import llm_providers
import gemini_scorer
import scraper
from config import MEDIA_SOURCES, ARTICLES_PER_SOURCE, DEFAULT_MODEL_PROVIDER

app = Flask(__name__)
CORS(app)

# Initialize database
database.init_db()

@app.route('/api/scores', methods=['GET'])
def get_scores():
    """Get scores for a date range."""
    days = int(request.args.get('days', 30))
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    scores = database.get_scores_by_date_range(start_date, end_date)
    
    # Group by media source
    grouped = {}
    for score in scores:
        source = score['media_source']
        if source not in grouped:
            grouped[source] = []
        grouped[source].append(score)
    
    return jsonify(grouped)

@app.route('/api/articles/<date>/<media_source>', methods=['GET'])
def get_articles(date, media_source):
    """Get article details for a specific date and media source."""
    articles = database.get_article_scores_by_date(date, media_source)
    return jsonify(articles)

@app.route('/api/latest-articles', methods=['GET'])
def get_latest_articles():
    """Get the most recent articles analyzed for all media sources."""
    date = datetime.now().strftime('%Y-%m-%d')
    all_articles = {}
    
    for media_config in MEDIA_SOURCES:
        media_name = media_config['name']
        articles = database.get_article_scores_by_date(date, media_name)
        if articles:
            all_articles[media_name] = articles
    
    return jsonify(all_articles)

@app.route('/api/analyze', methods=['POST'])
def analyze_media():
    """
    Trigger analysis for all media sources with progress updates.
    """
    from flask import Response, stream_with_context
    import json
    
    def generate():
        date = datetime.now().strftime('%Y-%m-%d')
        
        # Get provider from request body or use default
        data = request.get_json() or {}
        provider = data.get('provider', DEFAULT_MODEL_PROVIDER)
        openrouter_model = data.get('openrouter_model', None)
        
        available_providers = llm_providers.get_available_providers()
        if provider not in available_providers:
            yield f"data: {json.dumps({'error': f'Invalid provider. Choose from: {', '.join(available_providers)}'})}\n\n"
            return
        
        results = []
        total_sources = len(MEDIA_SOURCES)
        
        for index, media_config in enumerate(MEDIA_SOURCES):
            media_name = media_config['name']
            
            # Send progress update - scraping
            yield f"data: {json.dumps({'progress': {'current': index, 'total': total_sources, 'status': f'Scraping {media_name}...', 'media': media_name}})}\n\n"
            
            # Get articles from real websites
            articles = scraper.scrape_articles(media_config, ARTICLES_PER_SOURCE)
            
            # Fallback to mock data if scraping fails
            if not articles:
                print(f"No articles scraped from {media_name}, using mock data as fallback")
                articles = scraper.get_mock_articles(media_name, ARTICLES_PER_SOURCE)
            
            if not articles:
                print(f"No articles available for {media_name}, skipping")
                continue
            
            # Send progress update - analyzing
            yield f"data: {json.dumps({'progress': {'current': index, 'total': total_sources, 'status': f'Analyzing {len(articles)} articles from {media_name}...', 'media': media_name}})}\n\n"
            
            # Score each article with specified provider
            article_scores = []
            for article_idx, article in enumerate(articles):
                # Send progress for individual articles
                yield f"data: {json.dumps({'progress': {'current': index, 'total': total_sources, 'status': f'Analyzing {media_name}: {article_idx + 1}/{len(articles)} articles', 'media': media_name}})}\n\n"
                
                score_result = llm_providers.score_article(
                    article['text'],
                    media_name,
                    date,
                    provider_name=provider,
                    openrouter_model=openrouter_model
                )
                
                # Save individual article score with preview
                preview_text = article['text'][:300] + '...' if len(article['text']) > 300 else article['text']
                database.save_article_score(
                    date,
                    media_name,
                    article['title'],
                    article['url'],
                    score_result['score'],
                    score_result['justification'],
                    preview_text
                )
                
                article_scores.append(score_result)
                
                # Send the scored article immediately
                yield f"data: {json.dumps({'article': {'media_source': media_name, 'article_title': article['title'], 'article_url': article['url'], 'accuracy_score': score_result['score'], 'justification': score_result['justification'], 'preview_text': preview_text, 'date': date}})}\n\n"
            
            # Calculate and save daily score
            daily_score, justification = llm_providers.calculate_daily_score(article_scores)
            database.save_daily_score(
                date,
                media_name,
                daily_score,
                len(articles),
                justification
            )
            
            results.append({
                'media_source': media_name,
                'daily_score': daily_score,
                'articles_analyzed': len(articles)
            })
            
            # Send completion for this source
            yield f"data: {json.dumps({'progress': {'current': index + 1, 'total': total_sources, 'status': f'Completed {media_name}', 'media': media_name}})}\n\n"
        
        # Send final result
        yield f"data: {json.dumps({'complete': {'status': 'success', 'date': date, 'provider': provider, 'results': results}})}\n\n"
    
    return Response(stream_with_context(generate()), mimetype='text/event-stream')

@app.route('/api/analyze-simple', methods=['POST'])
def analyze_media_simple():
    """
    Simple non-streaming analysis endpoint (fallback).
    """
    date = datetime.now().strftime('%Y-%m-%d')
    
    # Get provider from request body or use default
    data = request.get_json() or {}
    provider = data.get('provider', DEFAULT_MODEL_PROVIDER)
    
    available_providers = llm_providers.get_available_providers()
    if provider not in available_providers:
        return jsonify({
            'status': 'error',
            'message': f'Invalid provider. Choose from: {", ".join(available_providers)}'
        }), 400
    
    results = []
    
    for media_config in MEDIA_SOURCES:
        media_name = media_config['name']
        
        # Get articles from real websites
        articles = scraper.scrape_articles(media_config, ARTICLES_PER_SOURCE)
        
        # Fallback to mock data if scraping fails
        if not articles:
            print(f"No articles scraped from {media_name}, using mock data as fallback")
            articles = scraper.get_mock_articles(media_name, ARTICLES_PER_SOURCE)
        
        if not articles:
            print(f"No articles available for {media_name}, skipping")
            continue
        
        # Score each article with specified provider
        article_scores = []
        for article in articles:
            score_result = gemini_scorer.score_article(
                article['text'],
                media_name,
                date,
                provider=provider
            )
            
            # Save individual article score with preview
            preview_text = article['text'][:300] + '...' if len(article['text']) > 300 else article['text']
            database.save_article_score(
                date,
                media_name,
                article['title'],
                article['url'],
                score_result['score'],
                score_result['justification'],
                preview_text
            )
            
            article_scores.append(score_result)
        
        # Calculate and save daily score
        daily_score, justification = llm_providers.calculate_daily_score(article_scores)
        database.save_daily_score(
            date,
            media_name,
            daily_score,
            len(articles),
            justification
        )
        
        results.append({
            'media_source': media_name,
            'daily_score': daily_score,
            'articles_analyzed': len(articles)
        })
    
    return jsonify({
        'status': 'success',
        'date': date,
        'provider': provider,
        'results': results
    })

@app.route('/api/providers', methods=['GET'])
def get_providers():
    """Get list of available LLM providers."""
    return jsonify({
        'providers': llm_providers.get_available_providers(),
        'default': DEFAULT_MODEL_PROVIDER
    })

@app.route('/api/openrouter-models', methods=['GET'])
def get_openrouter_models():
    """Get list of FREE OpenRouter models (fetched at runtime)."""
    models = llm_providers.get_openrouter_free_models()
    return jsonify({
        'models': models,
        'count': len(models)
    })

@app.route('/api/rankings', methods=['GET'])
def get_rankings():
    """Get media sources ranked by their average score."""
    days = int(request.args.get('days', 30))
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    scores = database.get_scores_by_date_range(start_date, end_date)
    
    # Calculate averages per source
    source_stats = {}
    for score in scores:
        source = score['media_source']
        if source not in source_stats:
            source_stats[source] = {'scores': [], 'name': source}
        source_stats[source]['scores'].append(score['daily_score'])
    
    rankings = []
    for source, stats in source_stats.items():
        avg_score = sum(stats['scores']) / len(stats['scores'])
        rankings.append({
            'media_source': source,
            'average_score': round(avg_score, 1),
            'data_points': len(stats['scores'])
        })
    
    rankings.sort(key=lambda x: x['average_score'], reverse=True)
    return jsonify(rankings)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
