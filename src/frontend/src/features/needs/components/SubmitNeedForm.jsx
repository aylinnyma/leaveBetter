import React, { useState } from 'react';
import { submitNeed } from '../api/needsApi';
import { useNavigate } from 'react-router-dom';
import LocationPicker from './LocationPicker';

const CATEGORIES = ['water', 'food', 'education', 'health', 'construction', 'other'];
const URGENCIES = ['critical', 'medium', 'low'];

export default function SubmitNeedForm({ onSuccess }) {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    title: '',
    description: '',
    category: 'water',
    urgency: 'medium',
    evidence: null,
  });
  const [coords, setCoords] = useState({ latitude: null, longitude: null });
  const [resolvedAddress, setResolvedAddress] = useState('');
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);

  function handleChange(e) {
    const { name, value, files } = e.target;
    if (name === 'evidence') {
      setForm(f => ({ ...f, evidence: files[0] || null }));
      setErrors(errs => ({ ...errs, evidence: null }));
    } else {
      setForm(f => ({ ...f, [name]: value }));
      setErrors(errs => ({ ...errs, [name]: null }));
    }
  }

  function handleLocationSelect({ latitude, longitude, address }) {
    setCoords({ latitude, longitude });
    setResolvedAddress(address || '');
    setErrors(errs => ({ ...errs, latitude: null, longitude: null }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setErrors({});

    if (coords.latitude === null || coords.longitude === null) {
      setErrors({ latitude: 'Please pick a location on the map.' });
      return;
    }

    setLoading(true);
    try {
      const payload = {
        ...form,
        latitude: coords.latitude,
        longitude: coords.longitude,
      };
      if (!payload.evidence) delete payload.evidence;
      const data = await submitNeed(payload);

      // Save pending need to sessionStorage so MapPage can show it immediately
      const pending = JSON.parse(sessionStorage.getItem('pendingNeeds') || '[]');
      pending.push(data.need);
      sessionStorage.setItem('pendingNeeds', JSON.stringify(pending));

      setSubmitted(true);
      onSuccess(data.need);
    } catch (err) {
      setErrors(typeof err === 'object' ? err : { general: 'Submission failed.' });
    } finally {
      setLoading(false);
    }
  }

  if (submitted) {
    return (
      <div style={styles.successBox}>
        <h3 style={{ margin: '0 0 8px' }}>✅ Need submitted!</h3>
        <p style={{ margin: 0, color: '#374151', fontSize: 14 }}>
          Your aid need is awaiting moderation. It will appear on the map once approved.
        </p>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} style={styles.form}>
      <h2 style={styles.title}>Submit an Aid Need</h2>

      {errors.general && <p style={styles.errorBanner}>{errors.general}</p>}

      <label style={styles.label}>Title *
        <input
          name="title"
          value={form.title}
          onChange={handleChange}
          required
          maxLength={200}
          style={styles.input}
        />
        {errors.title && <span style={styles.fieldError}>{[].concat(errors.title).join(' ')}</span>}
      </label>

      <label style={styles.label}>Description *
        <textarea
          name="description"
          value={form.description}
          onChange={handleChange}
          required
          rows={4}
          style={{ ...styles.input, resize: 'vertical' }}
        />
        {errors.description && <span style={styles.fieldError}>{[].concat(errors.description).join(' ')}</span>}
      </label>

      <div style={styles.row}>
        <label style={{ ...styles.label, flex: 1 }}>Category *
          <select name="category" value={form.category} onChange={handleChange} style={styles.input}>
            {CATEGORIES.map(c => (
              <option key={c} value={c}>{c.charAt(0).toUpperCase() + c.slice(1)}</option>
            ))}
          </select>
          {errors.category && <span style={styles.fieldError}>{[].concat(errors.category).join(' ')}</span>}
        </label>

        <label style={{ ...styles.label, flex: 1 }}>Urgency
          <select name="urgency" value={form.urgency} onChange={handleChange} style={styles.input}>
            {URGENCIES.map(u => (
              <option key={u} value={u}>{u.charAt(0).toUpperCase() + u.slice(1)}</option>
            ))}
          </select>
        </label>
      </div>

      <label style={styles.label}>Location *
        <LocationPicker onLocationSelect={handleLocationSelect} />
        {coords.latitude !== null && (
          <span style={styles.locationConfirmed}>
            ✅ Location confirmed{resolvedAddress ? `: ${resolvedAddress}` : ''}
          </span>
        )}
        {errors.latitude && <span style={styles.fieldError}>{[].concat(errors.latitude).join(' ')}</span>}
      </label>

      <label style={styles.label}>Evidence (optional — JPG, PNG, PDF, max 5 MB)
        <input
          type="file"
          name="evidence"
          accept=".jpg,.jpeg,.png,.pdf"
          onChange={handleChange}
          style={{ ...styles.input, padding: '6px 8px' }}
        />
        {errors.evidence && <span style={styles.fieldError}>{[].concat(errors.evidence).join(' ')}</span>}
      </label>

      {errors.latitude && (
        <p style={styles.errorBanner}>{[].concat(errors.latitude).join(' ')}</p>
      )}

      <button type="submit" disabled={loading} style={styles.btn}>
        {loading ? 'Submitting…' : 'Submit Need'}
      </button>
      <button type="button" onClick={() => navigate('/map')} style={styles.cancelBtn}>
        Cancel
      </button>
    </form>
  );
}

const styles = {
  form: {
    display: 'flex', flexDirection: 'column', gap: 20,
    maxWidth: 640, margin: '0 auto',
    background: '#fff', border: '1px solid #e2e8f0', borderRadius: 8, padding: 32,
  },
  title: { margin: 0, fontSize: 22, color: '#0F2A44' },
  label: { display: 'flex', flexDirection: 'column', gap: 6, fontSize: 14, color: '#374151' },
  input: {
    padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: 4,
    fontSize: 14, outline: 'none',
  },
  row: { display: 'flex', gap: 16 },
  cancelBtn: {
    padding: '10px 0', background: '#e2e8f0', color: '#374151',
    border: 'none', borderRadius: 4, fontSize: 15, cursor: 'pointer',
  },
  btn: {
    padding: '10px 0', background: '#0F2A44', color: '#fff',
    border: 'none', borderRadius: 4, fontSize: 15, cursor: 'pointer',
  },
  errorBanner: {
    background: '#fef2f2', border: '1px solid #fca5a5',
    color: '#b91c1c', padding: '8px 12px', borderRadius: 4, fontSize: 14, margin: 0,
  },
  fieldError: { color: '#b91c1c', fontSize: 12 },
  locationConfirmed: { fontSize: 13, color: '#065f46', marginTop: 4 },
  successBox: {
    maxWidth: 480, margin: '40px auto', padding: 24,
    background: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: 8,
  },
};
