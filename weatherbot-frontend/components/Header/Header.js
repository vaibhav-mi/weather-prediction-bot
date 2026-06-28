/**
 * components/Header/Header.js
 * Top navigation bar with logo, system status pill, and manual predict trigger
 */

import { subscribe, setState, getState } from '../../utils/store.js';
import { fetchStatus } from '../../services/api.js';

export function Header(container) {
  container.innerHTML = `
    <header class="header">
      <div class="header__logo">
        <div class="header__logo-icon" aria-hidden="true">🌤</div>
        <span class="header__logo-text">Weather<span class="header__logo-accent">Bot</span></span>
        <span class="header__project-tag font-mono">NCS4651</span>
      </div>

      <nav class="header__tabs" role="tablist" aria-label="Main navigation">
        <button class="tab-btn active" data-tab="dashboard" role="tab">Dashboard</button>
        <button class="tab-btn" data-tab="history"   role="tab">History</button>
        <button class="tab-btn" data-tab="locations" role="tab">Locations</button>
        <button class="tab-btn" data-tab="settings"  role="tab">Settings</button>
      </nav>

      <div class="header__right">
        <div class="status-pill" id="statusPill" aria-live="polite">
          <span class="status-dot status-dot--idle" id="statusDot"></span>
          <span id="statusText" class="font-mono">Checking...</span>
        </div>
        <button class="btn btn--ghost btn--sm" id="manualPredictBtn">
          ⚡ Predict Now
        </button>
      </div>
    </header>
  `;

  // Tab switching
  container.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      setState({ activeTab: btn.dataset.tab });
    });
  });

  // Manual predict button — dispatches custom event caught by ImageUpload
  container.querySelector('#manualPredictBtn').addEventListener('click', () => {
    document.dispatchEvent(new CustomEvent('wb:manualPredict'));
  });

  // Sync active tab highlight
  subscribe('header', ({ activeTab }) => {
    container.querySelectorAll('.tab-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.tab === activeTab);
      btn.setAttribute('aria-selected', btn.dataset.tab === activeTab);
    });
  });

  // Poll status
  async function refreshStatus() {
    try {
      const data = await fetchStatus();
      const s = (data.status || '').toLowerCase();
      const dot  = container.querySelector('#statusDot');
      const text = container.querySelector('#statusText');
      dot.className = 'status-dot';
      if (s === 'active' || s === 'ok' || s === 'running' || s === 'healthy' || s === 'operational') {
        dot.classList.add('status-dot--active'); text.textContent = 'System Active';
      } else if (s === 'idle') {
        dot.classList.add('status-dot--idle'); text.textContent = 'Idle';
      } else {
        dot.classList.add('status-dot--error'); text.textContent = 'Error';
      }
    } catch {
      const dot  = container.querySelector('#statusDot');
      const text = container.querySelector('#statusText');
      dot.className = 'status-dot status-dot--error';
      text.textContent = 'Offline';
    }
  }

  refreshStatus();
  setInterval(refreshStatus, 30_000);
}
