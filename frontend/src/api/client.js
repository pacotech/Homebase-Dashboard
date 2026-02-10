const API_BASE = '/api';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    throw new Error(`API error: ${res.status} ${res.statusText}`);
  }
  return res.json();
}

export const api = {
  getWeather: () => request('/weather'),
  getNews: (category = 'national') => request(`/news?category=${category}`),
  searchNews: (q) => request(`/news/search?q=${encodeURIComponent(q)}`),
  getFinance: () => request('/finance'),
  getTickers: () => request('/finance/tickers'),
  addTicker: (symbol) => request(`/finance/tickers/${symbol}`, { method: 'POST' }),
  removeTicker: (symbol) => request(`/finance/tickers/${symbol}`, { method: 'DELETE' }),
  getUnrest: () => request('/unrest'),
  getCameras: () => request('/cameras'),
  getNearbyCameras: (lat, lon, limit = 3) =>
    request(`/cameras/nearby?lat=${lat}&lon=${lon}&limit=${limit}`),
  getSettings: () => request('/settings'),
  updateSettings: (data) =>
    request('/settings', {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  getHealth: () => request('/health'),
};
