import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time

def scrape_bbc_news(max_articles=5):
    """Scrape articles from BBC News."""
    articles = []
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        response = requests.get('https://www.bbc.com/news', headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # BBC uses specific data attributes for articles
        article_links = soup.find_all('a', {'data-testid': 'internal-link'}, limit=max_articles * 3)
        
        for link in article_links:
            if len(articles) >= max_articles:
                break
                
            title = link.get_text(strip=True)
            url = link.get('href', '')
            
            if not url or not title or len(title) < 10:
                continue
                
            # Make URL absolute
            if url.startswith('/'):
                url = f'https://www.bbc.com{url}'
            
            # Fetch article content
            try:
                article_response = requests.get(url, headers=headers, timeout=10)
                article_soup = BeautifulSoup(article_response.content, 'html.parser')
                
                # Extract article text
                paragraphs = article_soup.find_all('p')
                text = ' '.join([p.get_text(strip=True) for p in paragraphs[:10]])
                
                if len(text) > 200:
                    articles.append({
                        'title': title,
                        'url': url,
                        'text': text[:3000]
                    })
                    time.sleep(0.5)  # Be respectful
            except:
                continue
                
    except Exception as e:
        print(f"Error scraping BBC News: {e}")
    
    return articles

def scrape_cnn(max_articles=5):
    """Scrape articles from CNN."""
    articles = []
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        response = requests.get('https://www.cnn.com', headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # CNN article links
        article_links = soup.find_all('a', href=True, limit=max_articles * 3)
        
        for link in article_links:
            if len(articles) >= max_articles:
                break
                
            url = link.get('href', '')
            if not url or '/2024/' not in url and '/2025/' not in url:
                continue
                
            title_elem = link.find(['span', 'h3', 'h2'])
            if not title_elem:
                continue
                
            title = title_elem.get_text(strip=True)
            if len(title) < 10:
                continue
            
            if url.startswith('/'):
                url = f'https://www.cnn.com{url}'
            
            try:
                article_response = requests.get(url, headers=headers, timeout=10)
                article_soup = BeautifulSoup(article_response.content, 'html.parser')
                
                paragraphs = article_soup.find_all('p', class_='paragraph')
                if not paragraphs:
                    paragraphs = article_soup.find_all('p')
                    
                text = ' '.join([p.get_text(strip=True) for p in paragraphs[:10]])
                
                if len(text) > 200:
                    articles.append({
                        'title': title,
                        'url': url,
                        'text': text[:3000]
                    })
                    time.sleep(0.5)
            except:
                continue
                
    except Exception as e:
        print(f"Error scraping CNN: {e}")
    
    return articles

def scrape_guardian(max_articles=5):
    """Scrape articles from The Guardian."""
    articles = []
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        response = requests.get('https://www.theguardian.com/international', headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        article_links = soup.find_all('a', {'data-link-name': 'article'}, limit=max_articles * 2)
        
        for link in article_links:
            if len(articles) >= max_articles:
                break
                
            url = link.get('href', '')
            title_elem = link.find(['span', 'h3'])
            
            if not title_elem or not url:
                continue
                
            title = title_elem.get_text(strip=True)
            
            try:
                article_response = requests.get(url, headers=headers, timeout=10)
                article_soup = BeautifulSoup(article_response.content, 'html.parser')
                
                paragraphs = article_soup.find_all('p')
                text = ' '.join([p.get_text(strip=True) for p in paragraphs[:10]])
                
                if len(text) > 200:
                    articles.append({
                        'title': title,
                        'url': url,
                        'text': text[:3000]
                    })
                    time.sleep(0.5)
            except:
                continue
                
    except Exception as e:
        print(f"Error scraping The Guardian: {e}")
    
    return articles

def scrape_elpais(max_articles=5):
    """Scrape articles from El País."""
    articles = []
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        response = requests.get('https://elpais.com', headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # El País article structure
        article_links = soup.find_all('article', limit=max_articles * 2)
        
        for article in article_links:
            if len(articles) >= max_articles:
                break
                
            link = article.find('a', href=True)
            title_elem = article.find(['h2', 'h3'])
            
            if not link or not title_elem:
                continue
                
            url = link.get('href', '')
            title = title_elem.get_text(strip=True)
            
            if not url.startswith('http'):
                url = f'https://elpais.com{url}'
            
            try:
                article_response = requests.get(url, headers=headers, timeout=10)
                article_soup = BeautifulSoup(article_response.content, 'html.parser')
                
                paragraphs = article_soup.find_all('p')
                text = ' '.join([p.get_text(strip=True) for p in paragraphs[:10]])
                
                if len(text) > 200:
                    articles.append({
                        'title': title,
                        'url': url,
                        'text': text[:3000]
                    })
                    time.sleep(0.5)
            except:
                continue
                
    except Exception as e:
        print(f"Error scraping El País: {e}")
    
    return articles

def scrape_elconfidencial(max_articles=5):
    """Scrape articles from El Confidencial."""
    articles = []
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        response = requests.get('https://www.elconfidencial.com', headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        article_links = soup.find_all('article', limit=max_articles * 2)
        
        for article in article_links:
            if len(articles) >= max_articles:
                break
                
            link = article.find('a', href=True)
            title_elem = article.find(['h2', 'h3', 'h4'])
            
            if not link or not title_elem:
                continue
                
            url = link.get('href', '')
            title = title_elem.get_text(strip=True)
            
            if not url.startswith('http'):
                url = f'https://www.elconfidencial.com{url}'
            
            try:
                article_response = requests.get(url, headers=headers, timeout=10)
                article_soup = BeautifulSoup(article_response.content, 'html.parser')
                
                paragraphs = article_soup.find_all('p')
                text = ' '.join([p.get_text(strip=True) for p in paragraphs[:10]])
                
                if len(text) > 200:
                    articles.append({
                        'title': title,
                        'url': url,
                        'text': text[:3000]
                    })
                    time.sleep(0.5)
            except:
                continue
                
    except Exception as e:
        print(f"Error scraping El Confidencial: {e}")
    
    return articles

def scrape_elmundo(max_articles=5):
    """Scrape articles from El Mundo."""
    articles = []
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        response = requests.get('https://www.elmundo.es', headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        article_links = soup.find_all('article', limit=max_articles * 2)
        
        for article in article_links:
            if len(articles) >= max_articles:
                break
                
            link = article.find('a', href=True)
            title_elem = article.find(['h2', 'h3'])
            
            if not link or not title_elem:
                continue
                
            url = link.get('href', '')
            title = title_elem.get_text(strip=True)
            
            if not url.startswith('http'):
                url = f'https://www.elmundo.es{url}'
            
            try:
                article_response = requests.get(url, headers=headers, timeout=10)
                article_soup = BeautifulSoup(article_response.content, 'html.parser')
                
                paragraphs = article_soup.find_all('p')
                text = ' '.join([p.get_text(strip=True) for p in paragraphs[:10]])
                
                if len(text) > 200:
                    articles.append({
                        'title': title,
                        'url': url,
                        'text': text[:3000]
                    })
                    time.sleep(0.5)
            except:
                continue
                
    except Exception as e:
        print(f"Error scraping El Mundo: {e}")
    
    return articles

def scrape_articles(media_source_config, max_articles=5):
    """
    Scrape articles from a media source using site-specific scrapers.
    Returns a list of dicts with title, url, and text.
    """
    media_name = media_source_config['name']
    
    scrapers = {
        'BBC News': scrape_bbc_news,
        'CNN': scrape_cnn,
        'The Guardian': scrape_guardian,
        'El País': scrape_elpais,
        'El Confidencial': scrape_elconfidencial,
        'El Mundo': scrape_elmundo
    }
    
    scraper_func = scrapers.get(media_name)
    if scraper_func:
        print(f"Scraping {media_name}...")
        articles = scraper_func(max_articles)
        print(f"Found {len(articles)} articles from {media_name}")
        return articles
    else:
        print(f"No scraper available for {media_name}")
        return []

def get_mock_articles(media_source_name, count=5):
    """
    Generate mock articles for testing without actual scraping.
    Use this for development/testing.
    """
    mock_articles = {
        'BBC News': [
            {
                'title': 'Global Climate Summit Reaches Historic Agreement',
                'url': 'https://bbc.com/news/climate-1',
                'text': 'World leaders at the climate summit agreed to reduce carbon emissions by 50% by 2030. The agreement includes 195 countries and establishes a $100 billion fund for developing nations.'
            },
            {
                'title': 'New Study Shows Benefits of Mediterranean Diet',
                'url': 'https://bbc.com/news/health-1',
                'text': 'Researchers found that people following a Mediterranean diet had 25% lower risk of heart disease. The study tracked 10,000 participants over 5 years.'
            }
        ],
        'CNN': [
            {
                'title': 'Tech Giant Announces Revolutionary AI Chip',
                'url': 'https://cnn.com/tech/ai-chip',
                'text': 'The new chip promises 10x faster AI processing while using 50% less power. Industry experts call it a breakthrough in computing technology.'
            }
        ],
        'The Guardian': [
            {
                'title': 'Economic Growth Exceeds Expectations',
                'url': 'https://theguardian.com/economy-1',
                'text': 'GDP grew by 3.2% last quarter, surpassing analyst predictions of 2.5%. Employment rates reached a 20-year high.'
            }
        ],
        'El País': [
            {
                'title': 'España alcanza un acuerdo histórico en energías renovables',
                'url': 'https://elpais.com/economia/energia-renovable-1',
                'text': 'El gobierno español anunció que el 60% de la energía del país proviene ahora de fuentes renovables. La inversión en energía solar aumentó un 45% en el último año, creando 50,000 nuevos empleos en el sector.'
            },
            {
                'title': 'Investigación revela avances en tratamiento del Alzheimer',
                'url': 'https://elpais.com/ciencia/alzheimer-1',
                'text': 'Un equipo de investigadores españoles ha desarrollado un nuevo tratamiento que reduce los síntomas del Alzheimer en un 30%. Los ensayos clínicos con 500 pacientes mostraron resultados prometedores.'
            },
            {
                'title': 'La economía española crece un 2.8% en el último trimestre',
                'url': 'https://elpais.com/economia/crecimiento-1',
                'text': 'El PIB español superó las expectativas con un crecimiento del 2.8%, impulsado por el turismo y las exportaciones. El desempleo bajó al 11.5%, el nivel más bajo en una década.'
            }
        ],
        'El Confidencial': [
            {
                'title': 'Escándalo financiero sacude al sector bancario español',
                'url': 'https://elconfidencial.com/economia/banco-escandalo-1',
                'text': 'Fuentes cercanas revelan irregularidades en las operaciones de uno de los principales bancos del país. La CNMV ha abierto una investigación que podría afectar a miles de inversores.'
            },
            {
                'title': 'Startup española recibe inversión récord de 200 millones',
                'url': 'https://elconfidencial.com/tecnologia/startup-inversion-1',
                'text': 'Una empresa tecnológica de Barcelona ha cerrado la mayor ronda de financiación del año. Los fondos se destinarán a expandir su plataforma de inteligencia artificial a 15 países europeos.'
            },
            {
                'title': 'Informe exclusivo: El futuro del mercado inmobiliario',
                'url': 'https://elconfidencial.com/vivienda/mercado-1',
                'text': 'Expertos predicen una estabilización de los precios de la vivienda en 2024. Madrid y Barcelona verán un aumento moderado del 3%, mientras que ciudades medianas experimentarán mayor crecimiento.'
            }
        ],
        'El Mundo': [
            {
                'title': 'España lidera la investigación europea en energía de fusión',
                'url': 'https://elmundo.es/ciencia/fusion-1',
                'text': 'El proyecto de fusión nuclear en Granada ha logrado mantener plasma estable durante 8 minutos, un récord mundial. La UE ha comprometido 300 millones de euros adicionales para la investigación.'
            },
            {
                'title': 'Récord histórico de turistas en España: 85 millones en 2024',
                'url': 'https://elmundo.es/economia/turismo-1',
                'text': 'El sector turístico español batió todos los récords con 85 millones de visitantes internacionales. Los ingresos alcanzaron los 95,000 millones de euros, un 12% más que el año anterior.'
            },
            {
                'title': 'Nueva ley de educación digital entra en vigor',
                'url': 'https://elmundo.es/educacion/digital-1',
                'text': 'Todos los colegios públicos recibirán tablets y acceso a internet de alta velocidad. El programa incluye formación para 200,000 profesores en herramientas digitales educativas.'
            }
        ]
    }
    
    return mock_articles.get(media_source_name, [])[:count]
