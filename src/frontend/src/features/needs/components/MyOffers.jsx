import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { fetchMyOffers } from '../api/needsApi';

export default function MyOffers() {
  const [offers, setOffers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchMyOffers()
      .then(setOffers)
      .catch(() => setError('Failed to load your offers.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div style={s.msg}>Loading…</div>;
  if (error) return <div style={{ ...s.msg, color: '#b91c1c' }}>{error}</div>;

  return (
    <div style={s.page}>
      <h2 style={s.heading}>My Offers</h2>
      {offers.length === 0 ? (
        <p style={s.msg}>You haven't offered aid yet. <Link to="/map">Browse the map</Link>.</p>
      ) : offers.map(o => (
        <div key={o.id} style={s.card}>
          <strong>{o.need_title}</strong>
          <span style={s.meta}>
            Offer: {o.status} · Need: {o.need_status.replace('_', ' ')} ·{' '}
            {new Date(o.created_at).toLocaleDateString()}
          </span>
          <span>Contribution: {o.contributions}</span>
          {o.message && <span style={s.meta}>"{o.message}"</span>}
        </div>
      ))}
    </div>
  );
}

const s = {
  page: { maxWidth: 720, margin: '0 auto', display: 'flex', flexDirection: 'column', gap: 12 },
  heading: { margin: 0, color: '#0F2A44' },
  msg: { textAlign: 'center', color: '#6b7280', padding: 20 },
  card: {
    display: 'flex', flexDirection: 'column', gap: 4, fontSize: 14,
    background: '#fff', border: '1px solid #e2e8f0', borderRadius: 8, padding: 16,
  },
  meta: { color: '#6b7280', fontSize: 13 },
};
