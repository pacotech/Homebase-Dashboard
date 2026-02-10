import { useState, useEffect } from 'react';
import Dashboard from './components/Layout/Dashboard';
import SettingsPanel from './components/Settings/SettingsPanel';
import { useSSE } from './hooks/useSSE';

export default function App() {
  const [theme, setTheme] = useState('dark');
  const [showSettings, setShowSettings] = useState(false);
  const { data: sseData, connected } = useSSE('/api/stream');

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  const now = new Date();
  const timeStr = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
  const dateStr = now.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' });

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <div>
          <h1>Homebase</h1>
          <span className="meta">{dateStr} &middot; {timeStr}</span>
        </div>
        <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
          {sseData && (
            <span style={{
              fontSize: '0.75rem',
              padding: '4px 10px',
              borderRadius: 20,
              background: connected ? 'rgba(52, 211, 153, 0.15)' : 'rgba(248, 113, 113, 0.15)',
              color: connected ? 'var(--green)' : 'var(--red)',
            }}>
              {connected ? 'Live' : 'Disconnected'}
            </span>
          )}
          <button
            className="btn btn-ghost"
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
          >
            {theme === 'dark' ? 'Light' : 'Dark'}
          </button>
          <button className="btn btn-ghost" onClick={() => setShowSettings(true)}>
            Settings
          </button>
        </div>
      </div>

      <Dashboard />

      <SettingsPanel
        show={showSettings}
        onClose={() => setShowSettings(false)}
        onThemeChange={setTheme}
      />
    </div>
  );
}
