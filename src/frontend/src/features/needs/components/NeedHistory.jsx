import React, { useEffect, useState } from 'react';
import { fetchNeedHistory } from '../api/needsApi';

const STATUS_COLORS = {
  pending_review: '#f59e0b',
  verified: '#10b981',
  in_progress: '#3b82f6',
  resolved: '#6b7280',
  rejected: '#ef4444',
};

const STATUS_LABELS = {
  pending_review: 'Pending Review',
  verified: 'Verified',
  in_progress: 'In Progress',
  resolved: 'Resolved',
  rejected: 'Rejected',
};

export default function NeedHistory() {
  const [needs, setNeeds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [expanded, setExpanded] = useState(null);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchNeedHistory()
      .then(setNeeds)
      .catch(() => setError('Failed to load history.'))
      .finally(() => setLoading(false));
  }, []);

  const filtered = filter === 'all' ? needs : needs.filter(n => n.status === filter);

  if (loading) return <div style={s.center}>Loading…</div>;
  if (error) return <div style={s.error}>{error}</div>;

  return (
    <div style={s.page}>
      <h2 style={s.heading}>Need History</h2>

      <div style={s.filters}>
        {['all', 'verified', 'in_progress', 'resolved', 'rejected'].map(f => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            style={{ ...s.filterBtn, ...(filter === f ? s.filterActive : {}) }}
          >
            {f === 'all' ? 'All' : STATUS_LABELS[f]}
          </button>
        ))}
      </div>

      <p style={s.count}>{filtered.length} need{filtered.length !== 1 ? 's' : ''}</p>

      {filtered.length === 0 ? (
        <p style={s.empty}>No needs match this filter.</p>
      ) : (
        filtered.map(need => (
          <div key={need.id} style={s.card}>
            <div style={s.cardHeader} onClick={() => setExpanded(expanded === need.id ? null : need.id)}>
              <div style={s.cardLeft}>
                <span style={{ ...s.badge, background: STATUS_COLORS[need.status] }}>
                  {STATUS_LABELS[need.status]}
                </span>
                <span style={s.title}>{need.title}</span>
                <span style={s.meta}>{need.category} · {need.urgency} · by {need.reporter_username}</span>
              </div>
              <div style={s.cardRight}>
                <span style={s.date}>{new Date(need.updated_at).toLocaleDateString()}</span>
                <span style={s.toggle}>{expanded === need.id ? '▲' : '▼'}</span>
              </div>
            </div>

            {expanded === need.id && (
              <div style={s.cardBody}>
                <p style={s.desc}>{need.description}</p>

                {need.moderation_logs?.length > 0 && (
                  <div style={s.section}>
                    <h4 style={s.sectionTitle}>Moderation Log</h4>
                    {need.moderation_logs.map(log => (
                      <div key={log.id} style={s.logRow}>
                        <span style={{ ...s.badge, background: log.decision === 'approved' ? '#10b981' : '#ef4444' }}>
                          {log.decision}
                        </span>
                        <span style={s.logText}>by {log.moderator_username}</span>
                        {log.reason && <span style={s.logReason}>— {log.reason}</span>}
                        <span style={s.logDate}>{new Date(log.logged_at).toLocaleDateString()}</span>
                      </div>
                    ))}
                  </div>
                )}

                {need.commitments?.length > 0 && (
                  <div style={s.section}>
                    <h4 style={s.sectionTitle}>Aid Offers ({need.commitments.length})</h4>
                    {need.commitments.map(c => (
                      <div key={c.id} style={s.commitRow}>
                        <div style={s.commitTop}>
                          <strong>{c.volunteer_username}</strong>
                          <span style={{ ...s.badge, background: c.status === 'completed' ? '#10b981' : '#3b82f6' }}>
                            {c.status}
                          </span>
                        </div>
                        <div style={s.commitDetail}><b>Contribution:</b> {c.contributions}</div>
                        {c.message && <div style={s.commitDetail}><b>Message:</b> {c.message}</div>}
                        <div style={s.commitDetail}><b>Contact:</b> {c.contact}</div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        ))
      )}
    </div>
  );
}

const s = {
  page: { maxWidth: 900, margin: '0 auto' },
  heading: { fontSize: 24, fontWeight: 700, marginBottom: 16, color: '#0f172a' },
  filters: { display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 12 },
  filterBtn: { padding: '5px 14px', borderRadius: 20, border: '1px solid #e2e8f0', background: '#f8fafc', cursor: 'pointer', fontSize: 13, color: '#475569' },
  filterActive: { background: '#0f2a44', color: '#fff', border: '1px solid #0f2a44' },
  count: { fontSize: 13, color: '#94a3b8', marginBottom: 12 },
  empty: { color: '#64748b', fontSize: 15 },
  error: { color: '#ef4444', padding: 16 },
  center: { textAlign: 'center', padding: 32, color: '#64748b' },
  card: { background: '#fff', border: '1px solid #e2e8f0', borderRadius: 10, marginBottom: 12, overflow: 'hidden' },
  cardHeader: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '14px 18px', cursor: 'pointer', userSelect: 'none' },
  cardLeft: { display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' },
  cardRight: { display: 'flex', alignItems: 'center', gap: 12 },
  badge: { color: '#fff', fontSize: 11, fontWeight: 600, padding: '2px 8px', borderRadius: 12 },
  title: { fontWeight: 600, fontSize: 15, color: '#1e293b' },
  meta: { fontSize: 12, color: '#94a3b8' },
  date: { fontSize: 12, color: '#94a3b8' },
  toggle: { color: '#94a3b8', fontSize: 12 },
  cardBody: { padding: '0 18px 18px', borderTop: '1px solid #f1f5f9' },
  desc: { color: '#475569', fontSize: 14, margin: '12px 0' },
  section: { marginTop: 16 },
  sectionTitle: { fontSize: 13, fontWeight: 700, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 8 },
  logRow: { display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6, flexWrap: 'wrap' },
  logText: { fontSize: 13, color: '#475569' },
  logReason: { fontSize: 13, color: '#ef4444' },
  logDate: { fontSize: 12, color: '#94a3b8', marginLeft: 'auto' },
  commitRow: { background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 8, padding: 12, marginBottom: 8 },
  commitTop: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 },
  commitDetail: { fontSize: 13, color: '#475569', marginBottom: 3 },
};
