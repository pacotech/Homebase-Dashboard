import { useState } from 'react';
import { api } from '../../api/client';

export default function TickerConfig({ tickers, onUpdate }) {
  const [input, setInput] = useState('');
  const [show, setShow] = useState(false);

  const handleAdd = async () => {
    const sym = input.trim().toUpperCase();
    if (!sym) return;
    await api.addTicker(sym);
    setInput('');
    onUpdate();
  };

  const handleRemove = async (sym) => {
    await api.removeTicker(sym);
    onUpdate();
  };

  if (!show) {
    return (
      <button className="btn btn-ghost" onClick={() => setShow(true)} style={{ fontSize: '0.75rem', padding: '4px 10px' }}>
        Edit tickers
      </button>
    );
  }

  return (
    <div style={{ marginTop: 8 }}>
      <div className="tag-input">
        {tickers.map((t) => (
          <span className="tag" key={t}>
            {t}
            <button onClick={() => handleRemove(t)}>&times;</button>
          </span>
        ))}
      </div>
      <div style={{ display: 'flex', gap: 8, marginTop: 8 }}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleAdd()}
          placeholder="Add ticker..."
          style={{
            flex: 1,
            padding: '6px 10px',
            background: 'var(--bg-secondary)',
            border: '1px solid var(--border)',
            borderRadius: 'var(--radius-sm)',
            color: 'var(--text-primary)',
          }}
        />
        <button className="btn btn-primary" onClick={handleAdd}>Add</button>
        <button className="btn btn-ghost" onClick={() => setShow(false)}>Done</button>
      </div>
    </div>
  );
}
