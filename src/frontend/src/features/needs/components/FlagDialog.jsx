import React, { useState } from 'react';
import { flagNeed } from '../api/needsApi';

export default function FlagDialog({ need, onClose, onFlagged }) {
  const [reason, setReason] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    if (!reason.trim()) { setError('Please describe why you are flagging this need.'); return; }
    setLoading(true);
    try {
      await flagNeed(need.id, reason.trim());
      onFlagged(need);
    } catch (err) {
      setError(err?.detail || 'Could not flag this need.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={s.overlay} role="dialog" aria-modal="true" aria-label="Flag need">
      <form onSubmit={handleSubmit} style={s.card}>
        <h3 style={{ margin: 0 }}>Flag "{need.title}"</h3>
        <p style={{ margin: 0, fontSize: 14, color: '#374151' }}>
          Flagged needs are marked "Under review" on the map.
        </p>
        <textarea
          value={reason}
          onChange={e => { setReason(e.target.value); setError(''); }}
          rows={3}
          placeholder="Why is this suspicious or inappropriate?"
          style={s.input}
        />
        {error && <span style={s.error}>{error}</span>}
        <div style={{ display: 'flex', gap: 10 }}>
          <button type="submit" disabled={loading} style={s.btn}>
            {loading ? 'Flagging…' : 'Flag need'}
          </button>
          <button type="button" onClick={onClose} style={s.cancel}>Cancel</button>
        </div>
      </form>
    </div>
  );
}

const s = {
  overlay: {
    position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.45)', zIndex: 2000,
    display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 16,
  },
  card: {
    background: '#fff', borderRadius: 10, padding: 24, width: '100%', maxWidth: 420,
    display: 'flex', flexDirection: 'column', gap: 12,
  },
  input: { padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: 4, fontSize: 14, resize: 'vertical' },
  error: { color: '#b91c1c', fontSize: 13 },
  btn: { padding: '9px 20px', background: '#b91c1c', color: '#fff', border: 'none', borderRadius: 4, cursor: 'pointer' },
  cancel: { padding: '9px 20px', background: '#e2e8f0', color: '#374151', border: 'none', borderRadius: 4, cursor: 'pointer' },
};
