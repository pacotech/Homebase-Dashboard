import { useState, useCallback, useEffect } from 'react';
import { usePolling } from '../../hooks/usePolling';
import { api } from '../../api/client';
import NewsCard from './NewsCard';

const CATEGORIES = ['local', 'national', 'global', 'tech'];

export default function NewsPanel() {
  const [category, setCategory] = useState('national');
  const fetchNews = useCallback(() => api.getNews(category), [category]);
  const { data, loading, error, refresh } = usePolling(fetchNews, 600000);

  useEffect(() => {
    refresh();
  }, [category]);

  return (
    <div className="card" style={{ gridRow: 'span 2' }}>
      <div className="card-header">
        <h2>News</h2>
        {data && <span className="updated">{data.items?.length || 0} stories</span>}
      </div>

      <div className="news-tabs">
        {CATEGORIES.map((cat) => (
          <button
            key={cat}
            className={`news-tab ${category === cat ? 'active' : ''}`}
            onClick={() => setCategory(cat)}
          >
            {cat.charAt(0).toUpperCase() + cat.slice(1)}
          </button>
        ))}
      </div>

      {loading && <div className="loading"><div className="spinner" />Loading news...</div>}
      {error && <div className="error-msg">News: {error}</div>}

      {data && (
        <div className="news-list">
          {data.items?.map((item, i) => (
            <NewsCard key={`${item.url}-${i}`} item={item} />
          ))}
          {data.items?.length === 0 && (
            <div className="loading">No stories found for this category</div>
          )}
        </div>
      )}
    </div>
  );
}
