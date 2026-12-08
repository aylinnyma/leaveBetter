// Auth API calls
const BASE = '/api/auth';

// UC12: register a new account
// payload: { username, email, password }
// Returns: { user: { id, username, email, is_moderator }, access, refresh }
export async function register(payload) {
  const res = await fetch(`${BASE}/register/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw await res.json();
  return res.json();
}

// UC13: log in and get JWT tokens
// payload: { username, password }
// Returns: { access, refresh }
export async function login(payload) {
  const res = await fetch(`${BASE}/login/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw await res.json();
  return res.json();
}

// Refresh the access token using the refresh token
// Returns: { access }
export async function refreshToken(refresh) {
  const res = await fetch(`${BASE}/token/refresh/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh }),
  });
  if (!res.ok) throw await res.json();
  return res.json();
}

// Get current user info
// Returns: { id, username, email, is_moderator, profile }
export async function getMe() {
  const token = localStorage.getItem('access');
  const res = await fetch(`${BASE}/me/`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) throw await res.json();
  return res.json();
}

// Get/update profile
export async function getProfile() {
  const token = localStorage.getItem('access');
  const res = await fetch(`${BASE}/profile/`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) throw await res.json();
  return res.json();
}

export async function updateProfile(formData) {
  const token = localStorage.getItem('access');
  const res = await fetch(`${BASE}/profile/`, {
    method: 'PATCH',
    headers: { Authorization: `Bearer ${token}` },
    body: formData,
  });
  if (!res.ok) throw await res.json();
  return res.json();
}
