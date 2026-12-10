import React, { useEffect, useState } from 'react';
import { fetchNotifications, markNotificationsRead } from '../api/needsApi';

export default function NotificationsPage({ onRead }) {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchNotifications()
      .then(async data => {
        setItems(data.results);
        if (data.unread > 0) {
          await markNotificationsRead();
          if (onRead) onRead();
        }
      })
      .catch(() => setError('Failed to load notifications.'))
      .finally(() => setLoading(false));
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  if (loading) return <div style={s.msg}>Loading…</div>;
  if (error) return <div style={{ ...s.msg, color: '#b91c1c' }}>{error}</div>;

  return (
    <div style={s.page}>
      <h2 style={s.heading}>Notifications</h2>
      {items.length === 0 ? (
        <p style={s.msg}>No notifications yet.</p>
      ) : items.map(n => (
        <div key={n.id} style={{ ...s.card, ...(n.is_read ? {} : s.unread) }}>
          <span>{n.message}</span>
          <span style={s.meta}>{new Date(n.created_at).toLocaleString()}</span>
        </div>
      ))}
    </div>
  );
}

const s = {
  page: { maxWidth: 720, margin: '0 auto', display: 'flex', flexDirection: 'column', gap: 10 },
  heading: { margin: 0, color: '#0F2A44' },
  msg: { textAlign: 'center', color: '#6b7280', padding: 20 },
  card: {
    display: 'flex', flexDirection: 'column', gap: 4, fontSize: 14,
    background: '#fff', border: '1px solid #e2e8f0', borderRadius: 8, padding: 14,
  },
  unread: { borderLeft: '4px solid #2563eb', background: '#eff6ff' },
  meta: { color: '#6b7280', fontSize: 12 },
};
