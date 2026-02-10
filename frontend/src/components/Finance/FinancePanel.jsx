import { useCallback } from 'react';
import { usePolling } from '../../hooks/usePolling';
import { api } from '../../api/client';
import StockTicker from './StockTicker';
import TickerConfig from './TickerConfig';
import NewsCard from '../News/NewsCard';

export default function FinancePanel() {
  const fetchFinance = useCallback(() => api.getFinance(), []);
  const { data, loading, error, refresh } = usePolling(fetchFinance, 300000);

  if (loading) return <div className="card"><div className="loading"><div className="spinner" />Loading finance...</div></div>;
  if (error) return <div className="card"><div className="error-msg">Finance: {error}</div></div>;
  if (!data) return null;

  return (
    <div className="card">
      <div className="card-header">
        <h2>Finance</h2>
        <TickerConfig
          tickers={data.quotes?.map((q) => q.symbol) || []}
          onUpdate={refresh}
        />
      </div>

      <StockTicker quotes={data.quotes} />

      <div style={{ marginTop: 8 }}>
        <div style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 8, textTransform: 'uppercase' }}>
          Headlines
        </div>
        <div className="finance-headlines">
          {data.headlines?.slice(0, 6).map((item, i) => (
            <NewsCard key={`${item.url}-${i}`} item={item} />
          ))}
        </div>
      </div>
    </div>
  );
}
