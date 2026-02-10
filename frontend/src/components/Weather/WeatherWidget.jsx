import { useCallback } from 'react';
import { usePolling } from '../../hooks/usePolling';
import { api } from '../../api/client';

const WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

function windDirection(deg) {
  const dirs = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
  return dirs[Math.round(deg / 45) % 8];
}

export default function WeatherWidget() {
  const fetchWeather = useCallback(() => api.getWeather(), []);
  const { data, loading, error } = usePolling(fetchWeather, 900000);

  if (loading) return <div className="card"><div className="loading"><div className="spinner" />Loading weather...</div></div>;
  if (error) return <div className="card"><div className="error-msg">Weather: {error}</div></div>;
  if (!data) return null;

  const { current, daily, location } = data;

  return (
    <div className="card">
      <div className="card-header">
        <h2>Weather</h2>
        <span className="updated">{location}</span>
      </div>

      <div className="weather-current">
        <div className="weather-temp">{Math.round(current.temperature)}&deg;F</div>
        <div className="weather-details">
          <div>{current.description}</div>
          <div>Feels like {Math.round(current.feels_like)}&deg;F</div>
          <div>Humidity {current.humidity}%</div>
          <div>Wind {Math.round(current.wind_speed)} mph {windDirection(current.wind_direction)}</div>
          {current.uv_index > 0 && <div>UV Index {current.uv_index}</div>}
        </div>
      </div>

      <div className="weather-forecast">
        {daily.slice(0, 7).map((day) => {
          const date = new Date(day.date + 'T00:00:00');
          return (
            <div className="forecast-day" key={day.date}>
              <div style={{ fontWeight: 500 }}>{WEEKDAYS[date.getDay()]}</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', margin: '2px 0' }}>
                {day.description}
              </div>
              <div className="temp-range">
                <span style={{ color: 'var(--red)' }}>{Math.round(day.temp_max)}&deg;</span>
                {' / '}
                <span style={{ color: 'var(--accent)' }}>{Math.round(day.temp_min)}&deg;</span>
              </div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                {day.precipitation_probability}% rain
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
