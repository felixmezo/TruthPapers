import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import './App.css';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const API_BASE = 'http://localhost:5000/api';

function App() {
  const [scores, setScores] = useState({});
  const [rankings, setRankings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [days, setDays] = useState(30);
  const [analyzing, setAnalyzing] = useState(false);
  const [providers, setProviders] = useState([]);
  const [selectedProvider, setSelectedProvider] = useState('openrouter');
  const [analysisProgress, setAnalysisProgress] = useState({ current: 0, total: 0, status: '' });
  const [openRouterModels, setOpenRouterModels] = useState([]);
  const [selectedOpenRouterModel, setSelectedOpenRouterModel] = useState('');
  const [loadingModels, setLoadingModels] = useState(false);
  const [modelSearchQuery, setModelSearchQuery] = useState('');

  useEffect(() => {
    fetchData();
    fetchProviders();
  }, [days]);

  const fetchProviders = async () => {
    try {
      const res = await axios.get(`${API_BASE}/providers`);
      setProviders(res.data.providers);
      setSelectedProvider(res.data.default);
    } catch (error) {
      console.error('Error fetching providers:', error);
    }
  };

  const fetchOpenRouterModels = async () => {
    setLoadingModels(true);
    try {
      const res = await axios.get(`${API_BASE}/openrouter-models`);
      setOpenRouterModels(res.data.models || []);
      if (res.data.models && res.data.models.length > 0) {
        setSelectedOpenRouterModel(res.data.models[0].id);
      }
    } catch (error) {
      console.error('Error fetching OpenRouter models:', error);
    }
    setLoadingModels(false);
  };

  // Fetch OpenRouter models when provider changes to openrouter
  useEffect(() => {
    if (selectedProvider === 'openrouter' && openRouterModels.length === 0) {
      fetchOpenRouterModels();
    }
  }, [selectedProvider]);

  // Fetch OpenRouter models on initial load since it's the default
  useEffect(() => {
    fetchOpenRouterModels();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [scoresRes, rankingsRes] = await Promise.all([
        axios.get(`${API_BASE}/scores?days=${days}`),
        axios.get(`${API_BASE}/rankings?days=${days}`)
      ]);
      setScores(scoresRes.data);
      setRankings(rankingsRes.data);
    } catch (error) {
      console.error('Error fetching data:', error);
    }
    setLoading(false);
  };

  const triggerAnalysis = async () => {
    setAnalyzing(true);
    setAnalysisProgress({ current: 0, total: 6, status: 'Starting analysis...' });
    
    // Clear previous articles from UI immediately
    window.dispatchEvent(new CustomEvent('clearArticles'));
    
    try {
      const response = await fetch(`${API_BASE}/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          provider: selectedProvider,
          openrouter_model: selectedProvider === 'openrouter' ? selectedOpenRouterModel : null
        })
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = JSON.parse(line.substring(6));

            if (data.progress) {
              setAnalysisProgress({
                current: data.progress.current + 1,
                total: data.progress.total,
                status: data.progress.status
              });
            } else if (data.article) {
              // Dispatch event to add article to the list immediately
              window.dispatchEvent(new CustomEvent('newArticle', { detail: data.article }));
            } else if (data.complete) {
              // Fetch updated data
              await fetchData();
              window.dispatchEvent(new CustomEvent('refreshArticles'));

              setAnalysisProgress({
                current: data.complete.results.length,
                total: data.complete.results.length,
                status: 'Complete!'
              });

              setTimeout(() => {
                setAnalyzing(false);
                setAnalysisProgress({ current: 0, total: 0, status: '' });
              }, 1500);
            } else if (data.error) {
              alert('Analysis failed: ' + data.error);
              setAnalyzing(false);
              setAnalysisProgress({ current: 0, total: 0, status: 'Failed' });
            }
          }
        }
      }
    } catch (error) {
      console.error('Error triggering analysis:', error);
      alert('Analysis failed. Check console for details.');
      setAnalyzing(false);
      setAnalysisProgress({ current: 0, total: 0, status: 'Failed' });
    }
  };

  const getScoreClass = (score) => {
    if (score >= 80) return 'high';
    if (score >= 60) return 'medium';
    return 'low';
  };

  const chartData = {
    labels: Object.values(scores)[0]?.map(s => s.date) || [],
    datasets: Object.entries(scores).map(([source, data], index) => ({
      label: source,
      data: data.map(d => d.daily_score),
      borderColor: `hsl(${index * 120}, 70%, 50%)`,
      backgroundColor: `hsla(${index * 120}, 70%, 50%, 0.1)`,
      tension: 0.4
    }))
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Media Trustworthiness Trends'
      }
    },
    scales: {
      y: {
        min: 0,
        max: 100,
        title: {
          display: true,
          text: 'Accuracy Score'
        }
      }
    }
  };

  if (loading) {
    return (
      <div className="App">
        <div className="loading">Loading Truth Monitor...</div>
      </div>
    );
  }

  return (
    <div className="App">
      <div className="container">
        <div className="header">
          <h1>📰 Truth Monitor</h1>
          <p>Tracking media trustworthiness with AI-powered fact-checking</p>
        </div>

        <div className="controls">
          <div className="control-group">
            <label>Time Range: </label>
            <select value={days} onChange={(e) => setDays(Number(e.target.value))}>
              <option value={7}>Last 7 days</option>
              <option value={30}>Last 30 days</option>
              <option value={90}>Last 90 days</option>
            </select>
          </div>
          <div className="control-group">
            <label>AI Provider: </label>
            <select value={selectedProvider} onChange={(e) => setSelectedProvider(e.target.value)}>
              {providers.map(p => (
                <option key={p} value={p}>
                  {p.charAt(0).toUpperCase() + p.slice(1)}
                </option>
              ))}
            </select>
          </div>
          {selectedProvider === 'openrouter' && (
            <div className="control-group openrouter-controls">
              <label>Free Model: </label>
              {loadingModels ? (
                <span className="loading-models">Loading free models...</span>
              ) : (
                <div className="model-selector">
                  <input
                    type="text"
                    placeholder="Search models..."
                    value={modelSearchQuery}
                    onChange={(e) => setModelSearchQuery(e.target.value)}
                    className="model-search-input"
                  />
                  <select 
                    value={selectedOpenRouterModel} 
                    onChange={(e) => setSelectedOpenRouterModel(e.target.value)}
                    className="openrouter-model-select"
                    disabled={openRouterModels.length === 0}
                  >
                    {openRouterModels.length === 0 ? (
                      <option value="">No free models available</option>
                    ) : (
                      openRouterModels
                        .filter(model => 
                          model.name.toLowerCase().includes(modelSearchQuery.toLowerCase()) ||
                          model.id.toLowerCase().includes(modelSearchQuery.toLowerCase())
                        )
                        .map(model => (
                          <option key={model.id} value={model.id}>
                            {model.name}
                          </option>
                        ))
                    )}
                  </select>
                </div>
              )}
              <button 
                onClick={fetchOpenRouterModels} 
                className="refresh-btn"
                disabled={loadingModels}
                title="Refresh models list"
              >
                🔄
              </button>
            </div>
          )}
          <button onClick={triggerAnalysis} disabled={analyzing}>
            {analyzing ? 'Analyzing...' : 'Run Analysis'}
          </button>
        </div>

        {analyzing && (
          <div className="progress-container">
            <div className="progress-info">
              <span>{analysisProgress.status}</span>
              {analysisProgress.total > 0 && (
                <span>{analysisProgress.current} / {analysisProgress.total}</span>
              )}
            </div>
            <div className="progress-bar">
              <div 
                className="progress-fill"
                style={{
                  width: analysisProgress.total > 0 
                    ? `${(analysisProgress.current / analysisProgress.total) * 100}%`
                    : '0%'
                }}
              />
            </div>
          </div>
        )}

        <div className="rankings-container-full">
          <h2>Rankings ({days}-Day Average)</h2>
          {rankings.length > 0 ? (
            rankings.map((rank, index) => (
              <div 
                key={rank.media_source} 
                className={`ranking-item rank-${index + 1}`}
              >
                <div>
                  <div style={{ fontWeight: 'bold' }}>
                    #{index + 1} {rank.media_source}
                  </div>
                  <div style={{ fontSize: '0.9rem', color: '#666' }}>
                    {rank.data_points} data points
                  </div>
                </div>
                <div className={`score ${getScoreClass(rank.average_score)}`}>
                  {rank.average_score}
                </div>
              </div>
            ))
          ) : (
            <p>No rankings available yet.</p>
          )}
        </div>

        <ArticlesList />
      </div>
    </div>
  );
}

function ArticlesList() {
  const [articles, setArticles] = React.useState({});
  const [loading, setLoading] = React.useState(false);

  React.useEffect(() => {
    // Listen for clear, refresh, and new article events
    const handleClear = () => {
      setArticles({});
      setLoading(true);
    };
    
    const handleRefresh = () => {
      fetchArticles();
    };

    const handleNewArticle = (event) => {
      const article = event.detail;
      setArticles(prev => {
        const updated = { ...prev };
        if (!updated[article.media_source]) {
          updated[article.media_source] = [];
        }
        // Check for duplicates by URL to avoid adding the same article twice
        const exists = updated[article.media_source].some(
          a => a.article_url === article.article_url
        );
        if (!exists) {
          updated[article.media_source] = [...updated[article.media_source], article];
        }
        return updated;
      });
      setLoading(false);
    };

    window.addEventListener('clearArticles', handleClear);
    window.addEventListener('refreshArticles', handleRefresh);
    window.addEventListener('newArticle', handleNewArticle);

    return () => {
      window.removeEventListener('clearArticles', handleClear);
      window.removeEventListener('refreshArticles', handleRefresh);
      window.removeEventListener('newArticle', handleNewArticle);
    };
  }, []);

  const fetchArticles = async () => {
    setLoading(true);
    try {
      const res = await axios.get(`${API_BASE}/latest-articles`);
      setArticles(res.data);
    } catch (error) {
      console.error('Error fetching articles:', error);
    }
    setLoading(false);
  };

  const getScoreClass = (score) => {
    if (score >= 80) return 'high';
    if (score >= 60) return 'medium';
    return 'low';
  };

  if (loading) {
    return (
      <div className="articles-section">
        <h2>📄 Analyzed Articles</h2>
        <p>Analyzing articles, please wait...</p>
      </div>
    );
  }

  if (Object.keys(articles).length === 0) {
    return (
      <div className="articles-section">
        <h2>📄 Analyzed Articles</h2>
        <p>No articles available. Click "Run Analysis" to start analyzing news articles.</p>
      </div>
    );
  }

  return (
    <div className="articles-section">
      <h2>📄 Analyzed Articles</h2>
      {Object.entries(articles).map(([source, sourceArticles]) => (
        <div key={source} className="source-articles">
          <h3>{source}</h3>
          <div className="articles-grid">
            {sourceArticles.map((article, index) => (
              <div key={index} className="article-card">
                <div className="article-header">
                  <h4>{article.article_title}</h4>
                  <div className={`article-score ${getScoreClass(article.accuracy_score)}`}>
                    {article.accuracy_score}
                  </div>
                </div>
                <p className="article-preview">
                  {article.preview_text}
                </p>
                <div className="article-footer">
                  <a 
                    href={article.article_url} 
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="article-link"
                  >
                    Read Original Article →
                  </a>
                  <div className="article-justification">
                    <strong>AI Analysis:</strong> {article.justification}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}

export default App;
