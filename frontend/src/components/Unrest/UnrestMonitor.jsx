import { useCallback } from 'react';
import { usePolling } from '../../hooks/usePolling';
import { api } from '../../api/client';
import UnrestMap from './UnrestMap';
import WebcamViewer from './WebcamViewer';

function severityClass(summary) {
  if (summary.startsWith('HIGH')) return 'severity-high';
  if (summary.startsWith('ELEVATED') || summary.startsWith('MONITOR')) return 'severity-moderate';
  return 'severity-low';
}

function eventSeverityClass(sev) {
  if (sev >= 4) return 'sev-high';
  if (sev >= 2) return 'sev-med';
  return 'sev-low';
}

export default function UnrestMonitor() {
  const fetchUnrest = useCallback(() => api.getUnrest(), []);
  const { data, loading, error } = usePolling(fetchUnrest, 600000);

  if (loading) return <div className="card"><div className="loading"><div className="spinner" />Loading unrest data...</div></div>;
  if (error) return <div className="card"><div className="error-msg">Unrest: {error}</div></div>;
  if (!data) return null;

  return (
    <div className="card" style={{ gridColumn: 'span 2' }}>
      <div className="card-header">
        <h2>Unrest Monitor</h2>
        <span className="updated">{data.events?.length || 0} events</span>
      </div>

      <div className={`severity-banner ${severityClass(data.severity_summary)}`}>
        {data.severity_summary}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        <div>
          <UnrestMap events={data.events} cameras={data.nearby_cameras} />
          <div className="unrest-events">
            {data.events?.slice(0, 10).map((event, i) => (
              <a
                key={i}
                className={`unrest-event ${eventSeverityClass(event.severity)}`}
                href={event.url}
                target="_blank"
                rel="noopener noreferrer"
                style={{ textDecoration: 'none', color: 'inherit', display: 'block' }}
              >
                <h4>{event.title}</h4>
                <div className="event-meta">
                  {event.event_type} &middot; Severity {event.severity}/5
                  {event.keywords?.length > 0 && ` &middot; ${event.keywords.join(', ')}`}
                </div>
              </a>
            ))}
            {(!data.events || data.events.length === 0) && (
              <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', padding: 12 }}>
                No unrest events detected in your area
              </div>
            )}
          </div>
        </div>
        <div>
          <div style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 8, textTransform: 'uppercase' }}>
            Nearby Cameras
          </div>
          <WebcamViewer cameras={data.nearby_cameras} />
        </div>
      </div>
    </div>
  );
}
