import { useState } from 'react';

export default function WebcamViewer({ cameras }) {
  const [failedImages, setFailedImages] = useState(new Set());

  if (!cameras || cameras.length === 0) {
    return (
      <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', padding: 12 }}>
        No camera feeds available
      </div>
    );
  }

  return (
    <div className="webcam-grid">
      {cameras.map((cam) => (
        <div className="webcam-item" key={cam.id}>
          {failedImages.has(cam.id) ? (
            <div style={{
              width: '100%',
              height: 140,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              background: 'var(--bg-secondary)',
              color: 'var(--text-muted)',
              fontSize: '0.8rem',
            }}>
              Feed unavailable
            </div>
          ) : (
            <img
              src={cam.image_url}
              alt={cam.name}
              loading="lazy"
              onError={() => setFailedImages((prev) => new Set(prev).add(cam.id))}
            />
          )}
          <div className="webcam-label">{cam.name}</div>
        </div>
      ))}
    </div>
  );
}
