import { useState, useEffect } from 'react';
import { api } from '../../api/client';

export default function SettingsPanel({ show, onClose, onThemeChange }) {
  const [settings, setSettings] = useState(null);
  const [loading, setLoading] = useState(true);
  const [tickerInput, setTickerInput] = useState('');
  const [keywordInput, setKeywordInput] = useState('');

  useEffect(() => {
    if (show) {
      api.getSettings().then((s) => {
        setSettings(s);
        setLoading(false);
      }).catch(() => setLoading(false));
    }
  }, [show]);

  if (!show) return null;

  const handleSave = async () => {
    try {
      await api.updateSettings(settings);
      if (onThemeChange) onThemeChange(settings.theme);
      onClose();
    } catch (err) {
      alert('Failed to save settings: ' + err.message);
    }
  };

  const addTicker = () => {
    const sym = tickerInput.trim().toUpperCase();
    if (sym && !settings.tickers.includes(sym)) {
      setSettings({ ...settings, tickers: [...settings.tickers, sym] });
    }
    setTickerInput('');
  };

  const removeTicker = (sym) => {
    setSettings({ ...settings, tickers: settings.tickers.filter((t) => t !== sym) });
  };

  const addKeyword = () => {
    const kw = keywordInput.trim().toLowerCase();
    if (kw && !settings.unrest_keywords.includes(kw)) {
      setSettings({ ...settings, unrest_keywords: [...settings.unrest_keywords, kw] });
    }
    setKeywordInput('');
  };

  const removeKeyword = (kw) => {
    setSettings({ ...settings, unrest_keywords: settings.unrest_keywords.filter((k) => k !== kw) });
  };

  return (
    <div className="settings-overlay" onClick={(e) => e.target === e.currentTarget && onClose()}>
      <div className="settings-panel">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
          <h2>Settings</h2>
          <button className="btn btn-ghost" onClick={onClose}>&times; Close</button>
        </div>

        {loading ? (
          <div className="loading"><div className="spinner" />Loading settings...</div>
        ) : settings ? (
          <>
            <div className="setting-group">
              <label>Location</label>
              <input
                value={settings.location_name}
                onChange={(e) => setSettings({ ...settings, location_name: e.target.value })}
              />
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
              <div className="setting-group">
                <label>Latitude</label>
                <input
                  type="number"
                  step="0.0001"
                  value={settings.latitude}
                  onChange={(e) => setSettings({ ...settings, latitude: parseFloat(e.target.value) })}
                />
              </div>
              <div className="setting-group">
                <label>Longitude</label>
                <input
                  type="number"
                  step="0.0001"
                  value={settings.longitude}
                  onChange={(e) => setSettings({ ...settings, longitude: parseFloat(e.target.value) })}
                />
              </div>
            </div>

            <div className="setting-group">
              <label>Theme</label>
              <select
                value={settings.theme}
                onChange={(e) => setSettings({ ...settings, theme: e.target.value })}
              >
                <option value="dark">Dark</option>
                <option value="light">Light</option>
              </select>
            </div>

            <div className="setting-group">
              <label>Stock Tickers</label>
              <div className="tag-input">
                {settings.tickers.map((t) => (
                  <span className="tag" key={t}>{t}<button onClick={() => removeTicker(t)}>&times;</button></span>
                ))}
              </div>
              <div style={{ display: 'flex', gap: 8, marginTop: 6 }}>
                <input
                  value={tickerInput}
                  onChange={(e) => setTickerInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && addTicker()}
                  placeholder="Add ticker..."
                  style={{
                    flex: 1, padding: '6px 10px',
                    background: 'var(--bg-secondary)', border: '1px solid var(--border)',
                    borderRadius: 'var(--radius-sm)', color: 'var(--text-primary)',
                  }}
                />
                <button className="btn btn-primary" onClick={addTicker}>Add</button>
              </div>
            </div>

            <div className="setting-group">
              <label>Unrest Keywords</label>
              <div className="tag-input">
                {settings.unrest_keywords.map((kw) => (
                  <span className="tag" key={kw}>{kw}<button onClick={() => removeKeyword(kw)}>&times;</button></span>
                ))}
              </div>
              <div style={{ display: 'flex', gap: 8, marginTop: 6 }}>
                <input
                  value={keywordInput}
                  onChange={(e) => setKeywordInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && addKeyword()}
                  placeholder="Add keyword..."
                  style={{
                    flex: 1, padding: '6px 10px',
                    background: 'var(--bg-secondary)', border: '1px solid var(--border)',
                    borderRadius: 'var(--radius-sm)', color: 'var(--text-primary)',
                  }}
                />
                <button className="btn btn-primary" onClick={addKeyword}>Add</button>
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
              <div className="setting-group">
                <label>Weather Refresh (min)</label>
                <input type="number" value={settings.weather_refresh}
                  onChange={(e) => setSettings({ ...settings, weather_refresh: parseInt(e.target.value) })} />
              </div>
              <div className="setting-group">
                <label>News Refresh (min)</label>
                <input type="number" value={settings.news_refresh}
                  onChange={(e) => setSettings({ ...settings, news_refresh: parseInt(e.target.value) })} />
              </div>
              <div className="setting-group">
                <label>Finance Refresh (min)</label>
                <input type="number" value={settings.finance_refresh}
                  onChange={(e) => setSettings({ ...settings, finance_refresh: parseInt(e.target.value) })} />
              </div>
              <div className="setting-group">
                <label>Unrest Refresh (min)</label>
                <input type="number" value={settings.unrest_refresh}
                  onChange={(e) => setSettings({ ...settings, unrest_refresh: parseInt(e.target.value) })} />
              </div>
            </div>

            <div style={{ display: 'flex', gap: 8, justifyContent: 'flex-end', marginTop: 16 }}>
              <button className="btn btn-ghost" onClick={onClose}>Cancel</button>
              <button className="btn btn-primary" onClick={handleSave}>Save Settings</button>
            </div>
          </>
        ) : (
          <div className="error-msg">Failed to load settings</div>
        )}
      </div>
    </div>
  );
}
