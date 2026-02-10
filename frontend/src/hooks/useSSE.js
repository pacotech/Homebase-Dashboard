import { useState, useEffect, useRef } from 'react';

export function useSSE(url) {
  const [data, setData] = useState(null);
  const [connected, setConnected] = useState(false);
  const sourceRef = useRef(null);

  useEffect(() => {
    const source = new EventSource(url);
    sourceRef.current = source;

    source.onopen = () => setConnected(true);

    source.addEventListener('unrest', (e) => {
      try {
        setData(JSON.parse(e.data));
      } catch {}
    });

    source.onerror = () => {
      setConnected(false);
      source.close();
      // Reconnect after 10s
      setTimeout(() => {
        sourceRef.current = new EventSource(url);
      }, 10000);
    };

    return () => source.close();
  }, [url]);

  return { data, connected };
}
