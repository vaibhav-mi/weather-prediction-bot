/**
 * services/api.js
 * Centralised API layer for WeatherBot backend (Flask REST API)
 * Endpoints per NCS4651 synopsis:
 *   GET  /api/categories
 *   GET  /api/predictions
 *   GET  /api/predictions/latest
 *   GET  /api/predictions/stats
 *   GET  /api/status
 *   POST /api/predict
 */

let BASE_URL = localStorage.getItem('wb_api_url') || 'http://localhost:5000';
let API_KEY = localStorage.getItem('wb_api_key') || '';

export function setBaseUrl(url) {
  BASE_URL = url.replace(/\/$/, '');
  localStorage.setItem('wb_api_url', BASE_URL);
}

export function getBaseUrl() { return BASE_URL; }

export function setApiKey(key) {
  API_KEY = key.trim();
  localStorage.setItem('wb_api_key', API_KEY);
}

export function getApiKey() { return API_KEY; }

function buildHeaders(extraHeaders = {}) {
  const headers = { Accept: 'application/json', ...extraHeaders };
  if (API_KEY) headers['X-API-KEY'] = API_KEY;
  return headers;
}

async function parseResponse(response) {
  const contentType = response.headers.get('content-type') || '';
  const isJson = contentType.includes('application/json');
  const payload = isJson ? await response.json().catch(() => null) : null;

  if (!response.ok) {
    const message = payload?.error || payload?.message || response.statusText || 'Request failed';
    throw new Error(`HTTP ${response.status}: ${message}`);
  }

  if (payload && typeof payload === 'object' && 'data' in payload) {
    return payload.data;
  }

  return payload;
}

async function request(path, options = {}) {
  const url = `${BASE_URL}${path}`;
  const response = await fetch(url, {
    headers: buildHeaders(options.headers),
    ...options,
  });
  return parseResponse(response);
}

export async function testConnection(baseUrl = BASE_URL, apiKey = API_KEY) {
  const normalizedBaseUrl = baseUrl.replace(/\/$/, '');
  const headers = apiKey
    ? { Accept: 'application/json', 'X-API-KEY': apiKey }
    : { Accept: 'application/json' };
  const response = await fetch(`${normalizedBaseUrl}/api/status`, {
    headers,
    signal: AbortSignal.timeout(5000),
  });
  return parseResponse(response);
}

/** GET /api/status — system health */
export async function fetchStatus() {
  return request('/api/status');
}

/** GET /api/categories — list of weather labels */
export async function fetchCategories() {
  return request('/api/categories');
}

/** GET /api/predictions — history list
 * @param {{ limit?: number, location?: string, days?: number }} params
 */
export async function fetchPredictions(params = {}) {
  const qs = new URLSearchParams();
  if (params.limit)    qs.set('limit', params.limit);
  if (params.location) qs.set('location', params.location);
  if (params.days)     qs.set('days', params.days);
  const query = qs.toString() ? `?${qs}` : '';
  return request(`/api/predictions${query}`);
}

/** GET /api/predictions/latest */
export async function fetchLatestPrediction(location) {
  const qs = location ? `?location=${encodeURIComponent(location)}` : '';
  return request(`/api/predictions/latest${qs}`);
}

/** GET /api/predictions/stats */
export async function fetchStats() {
  return request('/api/predictions/stats');
}

/** POST /api/predict — upload image file
 * @param {File} file
 * @returns {Promise<PredictionResult>}
 */
export async function postPredict(file) {
  const formData = new FormData();
  formData.append('image', file);
  const response = await fetch(`${BASE_URL}/api/predict`, {
    method: 'POST',
    headers: buildHeaders(),
    body: formData,
  });
  return parseResponse(response);
}
