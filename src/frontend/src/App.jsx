import React, { createContext, useContext, useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, Link, useParams, useNavigate } from 'react-router-dom';
import LoginForm from './features/auth/components/LoginForm';
import RegisterForm from './features/auth/components/RegisterForm';
import ProfilePage from './features/auth/components/ProfilePage';
import SubmitNeedForm from './features/needs/components/SubmitNeedForm';
import MapPage from './features/needs/components/MapPage';
import ModerationQueue from './features/needs/components/ModerationQueue';
import OfferAidForm from './features/needs/components/OfferAidForm';
import MyNeeds from './features/needs/components/MyNeeds';
import NeedHistory from './features/needs/components/NeedHistory';
import { getMe } from './features/auth/api/authApi';

export const AuthContext = createContext(null);

export function useAuth() {
  return useContext(AuthContext);
}

function NavBar({ user, onLogout }) {
  return (
    <nav style={styles.nav}>
      <Link to="/map" style={styles.navBrand}>LeaveBetter</Link>
      <div style={styles.navLinks}>
        {user ? (
          <>
            <Link to="/map" style={styles.navLink}>Map</Link>
            <Link to="/submit" style={styles.navLink}>Submit Need</Link>
            <Link to="/my-needs" style={styles.navLink}>My Needs</Link>
            {user.is_moderator && (
              <>
                <Link to="/moderate" style={styles.navLink}>Moderation</Link>
                <Link to="/history" style={styles.navLink}>History</Link>
              </>
            )}
            <Link to="/profile" style={styles.navLink}>Profile</Link>
            <span style={styles.navUser}>Hi, {user.username}</span>
            <button onClick={onLogout} style={styles.navBtn}>Logout</button>
          </>
        ) : (
          <>
            <Link to="/login" style={styles.navLink}>Login</Link>
            <Link to="/register" style={styles.navLink}>Register</Link>
          </>
        )}
      </div>
    </nav>
  );
}

function ProtectedRoute({ children }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  return children;
}

function ModeratorRoute({ children }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (!user.is_moderator) return <Navigate to="/map" replace />;
  return children;
}

function OfferAidFormPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const need = { id: parseInt(id, 10), title: `Need #${id}`, is_flagged: false };
  return (
    <OfferAidForm
      need={need}
      onCancel={() => navigate('/map')}
      onSuccess={() => navigate('/map')}
    />
  );
}

export default function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('access');
    if (token) {
      getMe()
        .then(setUser)
        .catch(() => {
          localStorage.removeItem('access');
          localStorage.removeItem('refresh');
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  function handleLogout() {
    localStorage.removeItem('access');
    localStorage.removeItem('refresh');
    setUser(null);
  }

  if (loading) return <div style={styles.center}>Loading…</div>;

  return (
    <AuthContext.Provider value={{ user, setUser }}>
      <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
        <NavBar user={user} onLogout={handleLogout} />
        <main style={styles.main}>
          <Routes>
            <Route path="/" element={<Navigate to={user ? '/map' : '/login'} replace />} />
            <Route
              path="/login"
              element={user ? <Navigate to="/map" replace /> : <LoginForm onSuccess={setUser} />}
            />
            <Route
              path="/register"
              element={user ? <Navigate to="/map" replace /> : <RegisterForm onSuccess={setUser} />}
            />
            <Route
              path="/map"
              element={<ProtectedRoute><MapPage /></ProtectedRoute>}
            />
            <Route
              path="/submit"
              element={<ProtectedRoute><SubmitNeedForm onSuccess={() => setTimeout(() => window.location.href = '/map', 2000)} /></ProtectedRoute>}
            />
            <Route
              path="/moderate"
              element={<ModeratorRoute><ModerationQueue /></ModeratorRoute>}
            />
            <Route
              path="/history"
              element={<ModeratorRoute><NeedHistory /></ModeratorRoute>}
            />
            <Route
              path="/my-needs"
              element={<ProtectedRoute><MyNeeds /></ProtectedRoute>}
            />
            <Route
              path="/profile"
              element={<ProtectedRoute><ProfilePage /></ProtectedRoute>}
            />
            <Route
              path="/needs/:id/offer"
              element={<ProtectedRoute><OfferAidFormPage /></ProtectedRoute>}
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </BrowserRouter>
    </AuthContext.Provider>
  );
}

const styles = {
  nav: {
    display: 'flex', alignItems: 'center', justifyContent: 'space-between',
    padding: '0 24px', height: 56, background: '#0F2A44', color: '#fff',
  },
  navBrand: { color: '#fff', textDecoration: 'none', fontWeight: 700, fontSize: 20 },
  navLinks: { display: 'flex', alignItems: 'center', gap: 16 },
  navLink: { color: '#cbd5e1', textDecoration: 'none', fontSize: 14 },
  navUser: { color: '#94a3b8', fontSize: 13 },
  navBtn: {
    background: 'none', border: '1px solid #475569', color: '#cbd5e1',
    padding: '4px 12px', borderRadius: 4, cursor: 'pointer', fontSize: 13,
  },
  main: { maxWidth: 1200, margin: '0 auto', padding: '24px 16px' },
  center: {
    display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh',
  },
};
