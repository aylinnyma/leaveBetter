import React, { useState, useEffect, useRef } from 'react';
import { MapContainer, TileLayer, Marker, useMapEvents, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix default marker icon broken by webpack
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: require('leaflet/dist/images/marker-icon-2x.png'),
  iconUrl: require('leaflet/dist/images/marker-icon.png'),
  shadowUrl: require('leaflet/dist/images/marker-shadow.png'),
});

const DEFAULT_CENTER = [20, 0];

function ClickHandler({ onMapClick }) {
  useMapEvents({ click: (e) => onMapClick(e.latlng) });
  return null;
}

function FlyTo({ position }) {
  const map = useMap();
  useEffect(() => {
    if (position) map.flyTo(position, 13);
  }, [position, map]);
  return null;
}

async function reverseGeocode(lat, lng) {
  const url = `https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lng}&format=json`;
  const res = await fetch(url, { headers: { 'Accept-Language': 'en' } });
  if (!res.ok) throw new Error('Geocode failed');
  const data = await res.json();
  return data.display_name || '';
}

async function forwardGeocode(query) {
  const url = `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(query)}&format=json&limit=1`;
  const res = await fetch(url, { headers: { 'Accept-Language': 'en' } });
  if (!res.ok) throw new Error('Search failed');
  const data = await res.json();
  if (!data.length) return null;
  return { lat: parseFloat(data[0].lat), lng: parseFloat(data[0].lon), address: data[0].display_name };
}

export default function LocationPicker({ onLocationSelect }) {
  const [pin, setPin] = useState(null);
  const [address, setAddress] = useState('');
  const [geocodeError, setGeocodeError] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [searching, setSearching] = useState(false);

  async function handleMapClick(latlng) {
    setPin(latlng);
    setGeocodeError('');
    try {
      const addr = await reverseGeocode(latlng.lat, latlng.lng);
      setAddress(addr);
    } catch {
      setAddress('');
      setGeocodeError('Address not found. You can still confirm this pin location.');
    }
  }

  async function handleSearch(e) {
    if (e && e.preventDefault) e.preventDefault();
    if (!searchQuery.trim()) return;
    setSearching(true);
    setGeocodeError('');
    try {
      const result = await forwardGeocode(searchQuery);
      if (!result) {
        setGeocodeError('Address not found. Try dragging the pin manually.');
        return;
      }
      const latlng = { lat: result.lat, lng: result.lng };
      setPin(latlng);
      setAddress(result.address);
    } catch {
      setGeocodeError('Search failed. Try again.');
    } finally {
      setSearching(false);
    }
  }

  function handleConfirm() {
    if (!pin) return;
    onLocationSelect({ latitude: pin.lat, longitude: pin.lng, address });
  }

  return (
    <div style={styles.wrap}>
      <div style={styles.searchRow}>
        <input
          type="text"
          placeholder="Search for an address…"
          value={searchQuery}
          onChange={e => setSearchQuery(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleSearch(e)}
          style={styles.searchInput}
        />
        <button type="button" onClick={handleSearch} disabled={searching} style={styles.searchBtn}>
          {searching ? '…' : 'Search'}
        </button>
      </div>

      {geocodeError && <p style={styles.geocodeError}>{geocodeError}</p>}

      <MapContainer
        center={DEFAULT_CENTER}
        zoom={2}
        style={styles.map}
        scrollWheelZoom
      >
        <TileLayer
          url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
        />
        <ClickHandler onMapClick={handleMapClick} />
        {pin && (
          <>
            <FlyTo position={[pin.lat, pin.lng]} />
            <Marker
              position={[pin.lat, pin.lng]}
              draggable
              eventHandlers={{ dragend: (e) => handleMapClick(e.target.getLatLng()) }}
            />
          </>
        )}
      </MapContainer>

      {pin && (
        <div style={styles.confirmation}>
          {address && <p style={styles.addressText}>📍 {address}</p>}
          <p style={styles.coords}>
            Lat: {pin.lat.toFixed(6)}, Lng: {pin.lng.toFixed(6)}
          </p>
          <button type="button" onClick={handleConfirm} style={styles.confirmBtn}>
            Confirm location
          </button>
        </div>
      )}

      {!pin && (
        <p style={styles.hint}>Click on the map or search an address to set the pin.</p>
      )}
    </div>
  );
}

const styles = {
  wrap: { display: 'flex', flexDirection: 'column', gap: 8 },
  searchRow: { display: 'flex', gap: 6 },
  searchInput: {
    flex: 1, padding: '8px 12px', fontSize: 14,
    border: '1px solid #cbd5e1', borderRadius: 4,
  },
  searchBtn: {
    padding: '8px 16px', background: '#0F2A44', color: '#fff',
    border: 'none', borderRadius: 4, cursor: 'pointer', fontSize: 14,
  },
  map: { width: '100%', height: 320, borderRadius: 6, border: '1px solid #e2e8f0' },
  geocodeError: { color: '#b45309', fontSize: 13, margin: '2px 0' },
  confirmation: { background: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: 4, padding: 12 },
  addressText: { margin: '0 0 4px', fontSize: 14, color: '#065f46' },
  coords: { margin: '0 0 8px', fontSize: 12, color: '#374151' },
  confirmBtn: {
    padding: '7px 18px', background: '#0F2A44', color: '#fff',
    border: 'none', borderRadius: 4, cursor: 'pointer', fontSize: 14,
  },
  hint: { fontSize: 13, color: '#6b7280', margin: 0 },
};
