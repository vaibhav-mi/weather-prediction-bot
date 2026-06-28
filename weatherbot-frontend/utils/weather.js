/**
 * utils/weather.js
 * Shared helpers for weather icons, badges, confidence classes, formatting
 */

export const WEATHER_ICONS = {
  sunny:    '☀️', clear:     '☀️',
  cloudy:   '☁️', overcast:  '☁️',
  rainy:    '🌧️', rain:      '🌧️', raining: '🌧️',
  foggy:    '🌫️', fog:       '🌫️', foggy:   '🌫️',
  snowy:    '❄️', snow:      '❄️', snowing: '❄️',
  stormy:   '⛈️', storm:     '⛈️', thunder: '⛈️',
  windy:    '💨', wind:      '💨', breezy:  '💨',
  hazy:     '🌅', haze:      '🌅', smoky:   '🌁',
  default:  '🌤️',
};

/** Returns emoji icon for weather label */
export function getWeatherIcon(label = '') {
  const key = label.toLowerCase();
  return WEATHER_ICONS[key] || WEATHER_ICONS.default;
}

/** Returns CSS badge class modifier for weather label */
export function getWeatherBadgeClass(label = '') {
  const k = label.toLowerCase();
  if (k.includes('sun') || k.includes('clear'))  return 'sunny';
  if (k.includes('rain'))                         return 'rainy';
  if (k.includes('cloud') || k.includes('over')) return 'cloudy';
  if (k.includes('fog'))                          return 'foggy';
  if (k.includes('snow'))                         return 'snowy';
  if (k.includes('storm') || k.includes('thund'))return 'stormy';
  if (k.includes('wind') || k.includes('bree'))  return 'windy';
  return 'hazy';
}

/** Returns confidence tier string: 'high' | 'medium' | 'low' */
export function getConfidenceTier(pct) {
  if (pct >= 70) return 'high';
  if (pct >= 40) return 'medium';
  return 'low';
}

/** Normalises confidence to 0-100 range */
export function normConf(v) {
  if (v == null) return null;
  return v > 1 ? Math.round(v) : Math.round(v * 100);
}

/** Format ISO date string to locale */
export function fmtDatetime(iso) {
  if (!iso) return '—';
  try { return new Date(iso).toLocaleString(); } catch { return iso; }
}

/** Format ISO date string to short time */
export function fmtTime(iso) {
  if (!iso) return '—';
  try { return new Date(iso).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }); } catch { return iso; }
}

/** Export array of objects as CSV download */
export function exportCsv(data, filename = 'predictions.csv') {
  if (!data.length) return;
  const keys = ['id', 'timestamp', 'predicted_weather', 'confidence', 'location'];
  const header = keys.join(',');
  const rows = data.map(d => keys.map(k => JSON.stringify(d[k] ?? '')).join(','));
  const blob = new Blob([header + '\n' + rows.join('\n')], { type: 'text/csv' });
  triggerDownload(blob, filename);
}

/** Export array as JSON download */
export function exportJson(data, filename = 'predictions.json') {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  triggerDownload(blob, filename);
}

function triggerDownload(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url; a.download = filename; a.click();
  URL.revokeObjectURL(url);
}
