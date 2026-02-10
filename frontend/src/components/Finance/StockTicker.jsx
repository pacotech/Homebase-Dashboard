export default function StockTicker({ quotes }) {
  if (!quotes || quotes.length === 0) return null;

  return (
    <div className="stock-ticker-bar">
      {quotes.map((q) => (
        <div className="ticker-item" key={q.symbol}>
          <span className="symbol">{q.symbol}</span>
          <span className="price">${q.price.toFixed(2)}</span>
          <span className={`change ${q.change >= 0 ? 'positive' : 'negative'}`}>
            {q.change >= 0 ? '+' : ''}{q.change.toFixed(2)} ({q.change_percent.toFixed(2)}%)
          </span>
        </div>
      ))}
    </div>
  );
}
