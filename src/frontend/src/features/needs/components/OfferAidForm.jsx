import React, { useState } from 'react';
import { offerCommitment } from '../api/needsApi';

export default function OfferAidForm({ need, onCancel, onSuccess, onViewOffers }) {
  const [confirmed, setConfirmed] = useState(!need.is_flagged);
  const [form, setForm] = useState({ contributions: '', message: '', contact: '' });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [unavailable, setUnavailable] = useState(false);

  function handleChange(e) {
    const { name, value } = e.target;
    setForm(f => ({ ...f, [name]: value }));
    setErrors(errs => ({ ...errs, [name]: null }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    const errs = {};
    if (!form.contributions.trim()) errs.contributions = 'This field is required.';
    if (!form.contact.trim()) errs.contact = 'This field is required.';
    if (Object.keys(errs).length) { setErrors(errs); return; }

    setLoading(true);
    try {
      const payload = { contributions: form.contributions, contact: form.contact };
      if (form.message.trim()) payload.message = form.message;
      await offerCommitment(need.id, payload);
      setSubmitted(true);
    } catch (err) {
      const detail = err?.detail || '';
      if (detail.includes('no longer available') || detail.includes('no longer')) {
        setUnavailable(true);
      } else if (detail.includes('own need')) {
        setErrors({ general: "You cannot offer aid on your own need." });
      } else {
        setErrors({ general: detail || 'Submission failed. Please try again.' });
      }
    } finally {
      setLoading(false);
    }
  }

  if (submitted) {
    return (
      <div style={styles.wrap}>
        <div style={styles.successBox}>
          <h3 style={{ margin: '0 0 8px' }}>✅ Offer submitted!</h3>
          <p style={{ margin: '0 0 16px', fontSize: 14, color: '#374151' }}>
            Thank you! Your commitment has been recorded.
          </p>
          <div style={styles.row}>
            <button onClick={onSuccess} style={styles.btn}>Back to map</button>
            {onViewOffers && (
              <button onClick={onViewOffers} style={styles.cancelBtn}>View my offers</button>
            )}
          </div>
        </div>
      </div>
    );
  }

  if (unavailable) {
    return (
      <div style={styles.wrap}>
        <div style={styles.errorBox}>
          <h3 style={{ margin: '0 0 8px' }}>This need is no longer available</h3>
          <p style={{ margin: '0 0 16px', fontSize: 14, color: '#374151' }}>
            It may have been resolved or removed before you submitted.
          </p>
          <button onClick={onCancel} style={styles.btn}>Back to map</button>
        </div>
      </div>
    );
  }

  if (!confirmed) {
    return (
      <div style={styles.wrap}>
        <div style={styles.warningBox}>
          <h3 style={{ margin: '0 0 8px', color: '#a16207' }}>⚠ This need is under review</h3>
          <p style={{ margin: '0 0 20px', fontSize: 14, color: '#374151' }}>
            <strong>{need.title}</strong> has been flagged and is currently under review.
            Do you still want to proceed?
          </p>
          <div style={styles.row}>
            <button onClick={() => setConfirmed(true)} style={styles.btn}>Yes, proceed</button>
            <button onClick={onCancel} style={styles.cancelBtn}>Cancel</button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div style={styles.wrap}>
      <form onSubmit={handleSubmit} style={styles.card}>
        <h2 style={styles.title}>Offer Aid</h2>
        <p style={styles.subtitle}>
          You are offering help for: <strong>{need.title}</strong>
        </p>

        {errors.general && <p style={styles.errorBanner}>{errors.general}</p>}

        <label style={styles.label}>What can you contribute? *
          <input
            name="contributions"
            value={form.contributions}
            onChange={handleChange}
            placeholder="e.g. Volunteer time, Skills, Materials"
            required
            style={styles.input}
          />
          {errors.contributions && <span style={styles.fieldError}>{errors.contributions}</span>}
        </label>

        <label style={styles.label}>Message (optional)
          <textarea
            name="message"
            value={form.message}
            onChange={handleChange}
            rows={3}
            placeholder="Any message for the reporter…"
            style={{ ...styles.input, resize: 'vertical' }}
          />
        </label>

        <label style={styles.label}>Contact / Availability *
          <input
            name="contact"
            value={form.contact}
            onChange={handleChange}
            placeholder="e.g. Available weekends, email@example.com"
            required
            style={styles.input}
          />
          {errors.contact && <span style={styles.fieldError}>{errors.contact}</span>}
          <span style={{ fontSize: 12, color: '#6b7280' }}>
            Your contact details are only shared with the need reporter.
          </span>
        </label>

        <div style={styles.row}>
          <button type="submit" disabled={loading} style={styles.btn}>
            {loading ? 'Submitting…' : 'Submit offer'}
          </button>
          <button type="button" onClick={onCancel} style={styles.cancelBtn}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}

const styles = {
  wrap: { display: 'flex', justifyContent: 'center', paddingTop: 20 },
  card: {
    display: 'flex', flexDirection: 'column', gap: 20,
    width: '100%', maxWidth: 520,
    background: '#fff', border: '1px solid #e2e8f0', borderRadius: 8, padding: 32,
  },
  title: { margin: 0, fontSize: 22, color: '#0F2A44' },
  subtitle: { margin: 0, fontSize: 14, color: '#374151' },
  label: { display: 'flex', flexDirection: 'column', gap: 5, fontSize: 14, color: '#374151' },
  input: {
    padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: 4,
    fontSize: 14, outline: 'none',
  },
  btn: {
    padding: '9px 24px', background: '#0F2A44', color: '#fff',
    border: 'none', borderRadius: 4, cursor: 'pointer', fontSize: 14,
  },
  cancelBtn: {
    padding: '9px 24px', background: '#e2e8f0', color: '#374151',
    border: 'none', borderRadius: 4, cursor: 'pointer', fontSize: 14,
  },
  row: { display: 'flex', gap: 10 },
  errorBanner: {
    background: '#fef2f2', border: '1px solid #fca5a5',
    color: '#b91c1c', padding: '8px 12px', borderRadius: 4, fontSize: 14, margin: 0,
  },
  fieldError: { color: '#b91c1c', fontSize: 12 },
  successBox: {
    maxWidth: 440, padding: 28,
    background: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: 8,
  },
  errorBox: {
    maxWidth: 440, padding: 28,
    background: '#fef2f2', border: '1px solid #fca5a5', borderRadius: 8,
  },
  warningBox: {
    maxWidth: 460, padding: 28,
    background: '#fefce8', border: '1px solid #fde047', borderRadius: 8,
  },
};
