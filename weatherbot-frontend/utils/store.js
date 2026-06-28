/**
 * utils/store.js
 * Minimal reactive store — no framework required.
 * Components subscribe to slices; setState triggers their callbacks.
 */

const state = {
  activeTab:       'dashboard',
  status:          null,
  latestPrediction: null,
  stats:           null,
  categories:      [],
  history:         [],
  refreshInterval: 0,
  apiBaseUrl:      localStorage.getItem('wb_api_url') || 'http://localhost:5000',
  loading: {
    status:   true,
    latest:   true,
    stats:    true,
    history:  false,
  },
  errors: {
    latest:   null,
    history:  null,
  },
};

const subscribers = new Map();

export function getState() { return { ...state }; }

export function setState(partial) {
  Object.assign(state, partial);
  subscribers.forEach(cb => cb({ ...state }));
}

export function setNested(key, partial) {
  state[key] = { ...state[key], ...partial };
  subscribers.forEach(cb => cb({ ...state }));
}

export function subscribe(id, callback) {
  subscribers.set(id, callback);
  callback({ ...state }); // emit immediately
  return () => subscribers.delete(id);
}
