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
  const [selectedProvider, setSelectedProvider] = useState('gemini');
  const [analysisProgress, setAnalysisProgress] = useState({ current: 0, total: 0, status: '' });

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
    setAnalysisProgress({ current: 0, total: 0, status: 'Starting analysis...' });
    
    try {
      const response = await axios.post(`${API_BASE}/analyze`, {
        provider: selectedProvider
      });
      
      // Simulate progress updates (since we don't have real-time updates yet)
      const results = response.data.results || [];
      for (let i = 0; i < results.length; i++) {
        setAnalysisProgress({
          current: i + 1,
          total: results.length,
          status: `Analyzed ${results[i].media_source}`
        });
        await new Promise(resolve => setTimeout(resolve, 100));
      }
      
      await fetchData();
      setAnalysisProgress({ current: 0, total: 0, status: 'Complete!' });
    } catch (error) {
      console.error('Error triggering analysis:', error);
      alert('Analysis failed. Check console for details.');
      setAnalysisProgress({ current: 0, total: 0, status: 'Failed' });
    }
    
    setTimeout(() => {
      setAnalyzing(false);
      setAnalysisProgress({ current: 0, total: 0, status: '' });
    }, 1000);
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
            <label>AI Model: </label>
            <select value={selectedProvider} onChange={(e) => setSelectedProvider(e.target.value)}>
              {providers.map(p => (
                <option key={p} value={p}>
                  {p.charAt(0).toUpperCase() + p.slice(1)}
                </option>
              ))}
            </select>
          </div>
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

        <div className="dashboard">
          <div className="chart-container">
            <h2>Trustworthiness Trends</h2>
            {Object.keys(scores).length > 0 ? (
              <Line data={chartData} options={chartOptions} />
            ) : (
              <p>No data available. Click "Run Analysis" to start.</p>
            )}
          </div>

          <div className="rankings-container">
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
        </div>

        <ArticlesList />
      </div>
    </div>
  );
}

function ArticlesList() {
  const [articles, setArticles] = React.useState({});
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    fetchArticles();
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
    return <div className="articles-section"><p>Loading articles...</p></div>;
  }

  if (Object.keys(articles).length === 0) {
    return (
      <div className="articles-section">
        <h2>📄 Analyzed Articles</h2>
        <p>No articles available. Run an analysis to see results.</p>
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
                  {article.preview_text || article.justification}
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
                  <span className="article-justification">
                    {article.justification}
                  </span>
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
