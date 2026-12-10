import React, { useState, useEffect, useCallback, useRef } from 'react';
import { MapContainer, TileLayer } from 'react-leaflet';
import { useNavigate } from 'react-router-dom';
import 'leaflet/dist/leaflet.css';
import { fetchMapNeeds } from '../api/needsApi';
import NeedMarker from './NeedMarker';
import NeedDetailCard from './NeedDetailCard';
import FlagDialog from './FlagDialog';

const DEFAULT_CENTER = [20, 0];
const CATEGORIES = ['', 'water', 'food', 'education', 'health', 'construction', 'other'];
const URGENCIES = ['', 'critical', 'medium', 'low'];
const RADII = ['', '5', '10', '25', '50', '100'];
const TILE_ERROR_THRESHOLD = 4;

function loadPendingFromSession() {
  try {
    return JSON.parse(sessionStorage.getItem('pendingNeeds') || '[]');
  } catch {
    return [];
  }
}

export default function MapPage() {
  const navigate = useNavigate();
  const [needs, setNeeds] = useState([]);
  const [pendingNeeds, setPendingNeeds] = useState(loadPendingFromSession);
  const [selectedNeed, setSelectedNeed] = useState(null);
  const [filters, setFilters] = useState({ category: '', urgency: '', q: '', radius: '' });
  const [fetchError, setFetchError] = useState(false);
  const [userPos, setUserPos] = useState(null);
  const [geoError, setGeoError] = useState('');
  const [tileErrors, setTileErrors] = useState(0);
  const [mapKey, setMapKey] = useState(0);
  const [flagTarget, setFlagTarget] = useState(null);
  const [notice, setNotice] = useState('');
  const qTimer = useRef(null);

  const loadNeeds = useCallback(async (f, pos) => {
    setFetchError(false);
    try {
      const params = { category: f.category, urgency: f.urgency, q: f.q };
      if (f.radius && pos) {
        params.lat = pos.lat;
        params.lng = pos.lng;
        params.radius_km = f.radius;
      }
      const clean = Object.fromEntries(
        Object.entries(params).filter(([, v]) => v !== '')
      );
      const data = await fetchMapNeeds(clean);
      // Remove pending needs that are now approved (appear in map data)
      const approvedIds = new Set(data.map(n => n.id));
      setPendingNeeds(prev => {
        const remaining = prev.filter(n => !approvedIds.has(n.id));
        sessionStorage.setItem('pendingNeeds', JSON.stringify(remaining));
        return remaining;
      });
      setNeeds(data);
    } catch {
      setFetchError(true);
    }
  }, []);

  useEffect(() => { loadNeeds(filters, userPos); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  function handleFilterChange(key, value) {
    const next = { ...filters, [key]: value };
    setFilters(next);
    if (key === 'q') {
      clearTimeout(qTimer.current);
      qTimer.current = setTimeout(() => loadNeeds(next, userPos), 400);
    } else if (key === 'radius' && value && !userPos) {
      // Distance filter needs the volunteer's position
      setGeoError('');
      if (!navigator.geolocation) {
        setGeoError('Your browser does not support location access.');
        setFilters(f => ({ ...f, radius: '' }));
        return;
      }
      navigator.geolocation.getCurrentPosition(
        pos => {
          const p = { lat: pos.coords.latitude, lng: pos.coords.longitude };
          setUserPos(p);
          loadNeeds(next, p);
        },
        () => {
          setGeoError('Location access was denied, so the distance filter is unavailable.');
          setFilters(f => ({ ...f, radius: '' }));
        },
      );
    } else {
      loadNeeds(next, userPos);
    }
  }

  function handleRetry() {
    setFetchError(false);
    setTileErrors(0);
    setMapKey(k => k + 1); // remount the map so tiles are requested again
    loadNeeds(filters, userPos);
  }

  const mapUnavailable = tileErrors >= TILE_ERROR_THRESHOLD;

  function handleOfferHelp(need) {
    navigate(`/needs/${need.id}/offer`);
  }

  function handleFlag(need) {
    setFlagTarget(need);
  }

  function handleFlagged() {
    setFlagTarget(null);
    setSelectedNeed(null);
    setNotice('Thanks — the need is now marked "Under review".');
    loadNeeds(filters, userPos);
  }

  const allVisible = needs.length + pendingNeeds.length;

  return (
    <div style={styles.wrap}>
      <div style={styles.controls}>
        <input
          type="text"
          placeholder="Search needs…"
          value={filters.q}
          onChange={e => handleFilterChange('q', e.target.value)}
          style={styles.searchInput}
        />
        <select
          value={filters.category}
          onChange={e => handleFilterChange('category', e.target.value)}
          style={styles.select}
        >
          {CATEGORIES.map(c => (
            <option key={c} value={c}>{c ? c.charAt(0).toUpperCase() + c.slice(1) : 'All categories'}</option>
          ))}
        </select>
        <select
          value={filters.urgency}
          onChange={e => handleFilterChange('urgency', e.target.value)}
          style={styles.select}
        >
          {URGENCIES.map(u => (
            <option key={u} value={u}>{u ? u.charAt(0).toUpperCase() + u.slice(1) : 'All urgencies'}</option>
          ))}
        </select>
        <select
          value={filters.radius}
          onChange={e => handleFilterChange('radius', e.target.value)}
          style={styles.select}
          aria-label="Distance"
        >
          {RADII.map(r => (
            <option key={r} value={r}>{r ? `Within ${r} km` : 'Any distance'}</option>
          ))}
        </select>
      </div>

      {geoError && <div style={styles.fetchError}>{geoError}</div>}
      {notice && <div style={styles.pendingBanner}>{notice}</div>}

      {pendingNeeds.length > 0 && (
        <div style={styles.pendingBanner}>
          🕐 {pendingNeeds.length} of your submitted need{pendingNeeds.length > 1 ? 's are' : ' is'} awaiting moderation (shown in orange)
        </div>
      )}

      {fetchError && (
        <div style={styles.fetchError}>
          Could not load needs.
          <button onClick={handleRetry} style={styles.retryInline}>Retry</button>
        </div>
      )}

      {mapUnavailable && (
        <div style={styles.fetchError}>
          The map is temporarily unavailable.
          <button onClick={handleRetry} style={styles.retryInline}>Retry</button>
        </div>
      )}

      {!fetchError && allVisible === 0 && (
        <div style={styles.noResults}>No matching needs found.</div>
      )}

      <MapContainer
        key={mapKey}
        center={DEFAULT_CENTER}
        zoom={2}
        style={styles.map}
        scrollWheelZoom
      >
        <TileLayer
          url="https://tile.openstreetmap.bzh/br/{z}/{x}/{y}.png"
          eventHandlers={{
            tileerror: () => setTileErrors(n => n + 1),
            tileload: () => setTileErrors(0),
          }}
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        />
        {needs.map(need => (
          <NeedMarker key={need.id} need={need} onClick={setSelectedNeed} />
        ))}
        {pendingNeeds.map(need => (
          <NeedMarker key={`pending-${need.id}`} need={need} onClick={setSelectedNeed} />
        ))}
      </MapContainer>

      <div style={styles.legend}>
        <span style={styles.legendItem}><span style={{...styles.dot, background:'#f97316'}}/>Pending (yours)</span>
        <span style={styles.legendItem}><span style={{...styles.dot, background:'#dc2626'}}/>Critical</span>
        <span style={styles.legendItem}><span style={{...styles.dot, background:'#ca8a04'}}/>Medium</span>
        <span style={styles.legendItem}><span style={{...styles.dot, background:'#2563eb'}}/>Low</span>
        <span style={styles.legendItem}><span style={{...styles.dot, background:'#16a34a'}}/>In progress</span>
        <span style={styles.legendItem}><span style={{...styles.dot, background:'#6b7280'}}/>Flagged</span>
      </div>

      {flagTarget && (
        <FlagDialog
          need={flagTarget}
          onClose={() => setFlagTarget(null)}
          onFlagged={handleFlagged}
        />
      )}

      {selectedNeed && (
        <NeedDetailCard
          need={selectedNeed}
          onClose={() => setSelectedNeed(null)}
          onOfferHelp={handleOfferHelp}
          onFlag={handleFlag}
        />
      )}
    </div>
  );
}

const styles = {
  wrap: { display: 'flex', flexDirection: 'column', gap: 12 },
  controls: { display: 'flex', gap: 10, flexWrap: 'wrap' },
  searchInput: {
    flex: 2, minWidth: 160, padding: '8px 12px',
    border: '1px solid #cbd5e1', borderRadius: 4, fontSize: 14,
  },
  select: {
    flex: 1, minWidth: 130, padding: '8px 10px',
    border: '1px solid #cbd5e1', borderRadius: 4, fontSize: 14,
  },
  map: { width: '100%', height: 'calc(100vh - 220px)', borderRadius: 8 },
  pendingBanner: {
    background: '#fff7ed', border: '1px solid #fed7aa',
    color: '#c2410c', padding: '8px 14px', borderRadius: 4, fontSize: 13,
  },
  fetchError: {
    display: 'flex', alignItems: 'center', gap: 10,
    background: '#fef2f2', border: '1px solid #fca5a5',
    color: '#b91c1c', padding: '8px 14px', borderRadius: 4, fontSize: 14,
  },
  noResults: {
    textAlign: 'center', color: '#6b7280', fontSize: 14, padding: '10px 0',
  },
  retryInline: {
    padding: '4px 12px', background: '#0F2A44', color: '#fff',
    border: 'none', borderRadius: 4, cursor: 'pointer', fontSize: 13,
  },
  legend: {
    display: 'flex', gap: 16, flexWrap: 'wrap',
    fontSize: 12, color: '#475569', padding: '4px 2px',
  },
  legendItem: { display: 'flex', alignItems: 'center', gap: 5 },
  dot: { width: 10, height: 10, borderRadius: '50%', display: 'inline-block' },
};
