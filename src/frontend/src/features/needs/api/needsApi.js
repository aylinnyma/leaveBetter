// API calls for the needs feature
// All requests attach the JWT from localStorage: Authorization: Bearer <token>

const BASE = '/api';

function authHeaders() {
  const token = localStorage.getItem('access');
  return { Authorization: `Bearer ${token}` };
}

function handleUnauthorized(res) {
  if (res.status === 401) {
    localStorage.removeItem('access');
    localStorage.removeItem('refresh');
    window.location.href = '/login';
  }
}

// UC1: submit a new aid need (multipart/form-data for optional evidence file)
// payload: { title, description, category, urgency, latitude, longitude, evidence? (File) }
// Returns: { message, need }
export async function submitNeed(payload) {
  const form = new FormData();
  Object.entries(payload).forEach(([k, v]) => v !== undefined && form.append(k, v));
  const res = await fetch(`${BASE}/needs/`, {
    method: 'POST', headers: authHeaders(), body: form,
  });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}

// UC7: fetch map needs (verified + in_progress only)
// params: { category?, urgency?, q? }
// Returns: [{ id, title, category, urgency, status, latitude, longitude, is_flagged }]
export async function fetchMapNeeds(params = {}) {
  const qs = new URLSearchParams(params).toString();
  const res = await fetch(`${BASE}/needs/map/${qs ? '?' + qs : ''}`, {
    headers: authHeaders(),
  });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}

// UC9: offer an aid commitment on a need
// payload: { contributions, message?, contact }
// Returns: { id, status, contributions, message, created_at }
export async function offerCommitment(needId, payload) {
  const res = await fetch(`${BASE}/needs/${needId}/commit/`, {
    method: 'POST',
    headers: { ...authHeaders(), 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}

export async function fetchPendingNeeds() {
  const res = await fetch(`${BASE}/needs/pending/`, { headers: authHeaders() });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}

export async function approveNeed(needId) {
  const res = await fetch(`${BASE}/needs/${needId}/approve/`, {
    method: 'POST', headers: authHeaders(),
  });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}

export async function rejectNeed(needId, reason) {
  const res = await fetch(`${BASE}/needs/${needId}/reject/`, {
    method: 'POST',
    headers: { ...authHeaders(), 'Content-Type': 'application/json' },
    body: JSON.stringify({ reason }),
  });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}

export async function fetchMyNeeds() {
  const res = await fetch(`${BASE}/needs/my/`, { headers: authHeaders() });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}

export async function fetchNeedHistory() {
  const res = await fetch(`${BASE}/needs/history/`, { headers: authHeaders() });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}

// UC7/UC9: fetch a single map-visible need (404 if no longer available)
export async function fetchNeed(needId) {
  const res = await fetch(`${BASE}/needs/${needId}/`, { headers: authHeaders() });
  handleUnauthorized(res);
  if (!res.ok) throw Object.assign(new Error("Request failed"), { status: res.status, ...(await res.json().catch(() => ({}))) });
  return res.json();
}

// UC6 (minimal): flag a need as suspicious
export async function flagNeed(needId, reason) {
  const res = await fetch(`${BASE}/needs/${needId}/flag/`, {
    method: 'POST',
    headers: { ...authHeaders(), 'Content-Type': 'application/json' },
    body: JSON.stringify({ reason }),
  });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}

// UC9: the logged-in volunteer's own offers
export async function fetchMyOffers() {
  const res = await fetch(`${BASE}/commitments/my/`, { headers: authHeaders() });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}

// Notifications: { unread, results: [{ id, need, message, is_read, created_at }] }
export async function fetchNotifications() {
  const res = await fetch(`${BASE}/notifications/`, { headers: authHeaders() });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}

export async function markNotificationsRead() {
  const res = await fetch(`${BASE}/notifications/read/`, {
    method: 'POST', headers: authHeaders(),
  });
  handleUnauthorized(res);
  if (!res.ok) throw await res.json();
  return res.json();
}
