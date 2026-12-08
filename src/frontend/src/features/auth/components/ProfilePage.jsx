import React, { useEffect, useRef, useState } from 'react';
import { getProfile, updateProfile } from '../../auth/api/authApi';
import { useAuth } from '../../../../App';

export default function ProfilePage() {
  const { setUser } = useAuth();
  const [form, setForm] = useState(null);
  const [preview, setPreview] = useState(null);
  const [avatarFile, setAvatarFile] = useState(null);
  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');
  const fileRef = useRef();

  useEffect(() => {
    getProfile().then(data => {
      setForm({
        username: data.username || '',
        email: data.email || '',
        first_name: data.first_name || '',
        last_name: data.last_name || '',
        phone_number: data.profile?.phone_number || '',
        bio: data.profile?.bio || '',
        date_of_birth: data.profile?.date_of_birth || '',
        city: data.profile?.city || '',
        country: data.profile?.country || '',
      });
      if (data.profile?.avatar) setPreview(data.profile.avatar);
    }).catch(() => setError('Failed to load profile.'));
  }, []);

  function handleChange(e) {
    setForm(f => ({ ...f, [e.target.name]: e.target.value }));
  }

  function handleAvatar(e) {
    const file = e.target.files[0];
    if (!file) return;
    setAvatarFile(file);
    setPreview(URL.createObjectURL(file));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setSaving(true);
    setError('');
    setSuccess('');
    try {
      const fd = new FormData();
      Object.entries(form).forEach(([k, v]) => v !== '' && fd.append(k, v));
      if (avatarFile) fd.append('avatar', avatarFile);
      const updated = await updateProfile(fd);
      setUser(updated);
      setSuccess('Profile updated successfully.');
    } catch (err) {
      const msg = typeof err === 'object' ? Object.values(err).flat().join(' ') : 'Update failed.';
      setError(msg);
    } finally {
      setSaving(false);
    }
  }

  if (!form) return <div style={s.center}>{error || 'Loading…'}</div>;

  return (
    <div style={s.page}>
      <h2 style={s.heading}>My Profile</h2>
      <form onSubmit={handleSubmit} style={s.form}>

        {/* Avatar */}
        <div style={s.avatarSection}>
          <div style={s.avatarWrap} onClick={() => fileRef.current.click()}>
            {preview
              ? <img src={preview} alt="avatar" style={s.avatar} />
              : <div style={s.avatarPlaceholder}>{form.username?.[0]?.toUpperCase() || '?'}</div>
            }
            <div style={s.avatarOverlay}>Change</div>
          </div>
          <input ref={fileRef} type="file" accept="image/*" style={{ display: 'none' }} onChange={handleAvatar} />
          <p style={s.avatarHint}>Click to upload a profile picture</p>
        </div>

        {/* Account info */}
        <h3 style={s.sectionTitle}>Account</h3>
        <div style={s.row}>
          <Field label="Username" name="username" value={form.username} onChange={handleChange} required />
          <Field label="Email" name="email" type="email" value={form.email} onChange={handleChange} required />
        </div>
        <div style={s.row}>
          <Field label="First Name" name="first_name" value={form.first_name} onChange={handleChange} />
          <Field label="Last Name" name="last_name" value={form.last_name} onChange={handleChange} />
        </div>

        {/* Demographics */}
        <h3 style={s.sectionTitle}>Demographics</h3>
        <div style={s.row}>
          <Field label="Date of Birth" name="date_of_birth" type="date" value={form.date_of_birth} onChange={handleChange} />
          <Field label="Phone Number" name="phone_number" value={form.phone_number} onChange={handleChange} />
        </div>
        <div style={s.row}>
          <Field label="City" name="city" value={form.city} onChange={handleChange} />
          <Field label="Country" name="country" value={form.country} onChange={handleChange} />
        </div>

        {/* Bio */}
        <h3 style={s.sectionTitle}>About</h3>
        <label style={s.label}>Bio</label>
        <textarea
          name="bio"
          value={form.bio}
          onChange={handleChange}
          rows={4}
          maxLength={500}
          placeholder="Tell us a bit about yourself…"
          style={s.textarea}
        />
        <p style={s.charCount}>{form.bio.length}/500</p>

        {error && <p style={s.error}>{error}</p>}
        {success && <p style={s.success}>{success}</p>}

        <button type="submit" disabled={saving} style={s.btn}>
          {saving ? 'Saving…' : 'Save Changes'}
        </button>
      </form>
    </div>
  );
}

function Field({ label, name, type = 'text', value, onChange, required }) {
  return (
    <div style={{ flex: 1, minWidth: 200 }}>
      <label style={s.label}>{label}{required && ' *'}</label>
      <input
        type={type}
        name={name}
        value={value}
        onChange={onChange}
        required={required}
        style={s.input}
      />
    </div>
  );
}

const s = {
  page: { maxWidth: 680, margin: '0 auto' },
  heading: { fontSize: 24, fontWeight: 700, marginBottom: 24, color: '#0f172a' },
  form: { background: '#fff', borderRadius: 12, border: '1px solid #e2e8f0', padding: '28px 32px' },
  avatarSection: { display: 'flex', flexDirection: 'column', alignItems: 'center', marginBottom: 28 },
  avatarWrap: { position: 'relative', cursor: 'pointer', borderRadius: '50%', overflow: 'hidden', width: 96, height: 96 },
  avatar: { width: 96, height: 96, objectFit: 'cover', display: 'block' },
  avatarPlaceholder: { width: 96, height: 96, borderRadius: '50%', background: '#0f2a44', color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 36, fontWeight: 700 },
  avatarOverlay: { position: 'absolute', bottom: 0, left: 0, right: 0, background: 'rgba(0,0,0,0.45)', color: '#fff', textAlign: 'center', fontSize: 11, padding: '4px 0' },
  avatarHint: { fontSize: 12, color: '#94a3b8', marginTop: 8 },
  sectionTitle: { fontSize: 13, fontWeight: 700, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.06em', margin: '20px 0 12px' },
  row: { display: 'flex', gap: 16, marginBottom: 14, flexWrap: 'wrap' },
  label: { display: 'block', fontSize: 13, fontWeight: 500, color: '#475569', marginBottom: 4 },
  input: { width: '100%', padding: '8px 12px', border: '1px solid #e2e8f0', borderRadius: 7, fontSize: 14, boxSizing: 'border-box', outline: 'none' },
  textarea: { width: '100%', padding: '8px 12px', border: '1px solid #e2e8f0', borderRadius: 7, fontSize: 14, boxSizing: 'border-box', resize: 'vertical', outline: 'none', fontFamily: 'inherit' },
  charCount: { fontSize: 11, color: '#94a3b8', textAlign: 'right', marginTop: 2 },
  error: { color: '#ef4444', fontSize: 14, margin: '12px 0' },
  success: { color: '#10b981', fontSize: 14, margin: '12px 0' },
  btn: { marginTop: 20, width: '100%', padding: '11px', background: '#0f2a44', color: '#fff', border: 'none', borderRadius: 8, fontSize: 15, fontWeight: 600, cursor: 'pointer' },
  center: { textAlign: 'center', padding: 32, color: '#64748b' },
};
