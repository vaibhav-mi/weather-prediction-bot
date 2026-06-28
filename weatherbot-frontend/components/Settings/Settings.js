/**
 * components/Settings/Settings.js
 * API URL, auth key, refresh interval, display toggles, About section
 */

import { setBaseUrl, getBaseUrl, setApiKey, getApiKey, testConnection } from '../../services/api.js';

export function Settings(container) {
  const savedUrl = getBaseUrl();
  const savedApiKey = getApiKey();

  container.innerHTML = `
    <div class="grid-2">

      <!-- Left column -->
      <div>
        <div class="card" style="margin-bottom:16px;">
          <div class="settings-section">
            <div class="settings-section__title">API Configuration</div>

            <div class="setting-row">
              <div class="setting-row__info">
                <div class="setting-row__name">Backend URL</div>
                <div class="setting-row__desc font-mono">Flask server address (no trailing slash)</div>
              </div>
            </div>
            <div style="margin-top:6px;">
              <input class="settings-input" type="url" id="apiUrlInput"
                     value="${savedUrl}" placeholder="http://localhost:5000"
                     aria-label="Backend API URL"/>
              <input class="settings-input" type="password" id="apiKeyInput"
                     value="${savedApiKey}" placeholder="Enter API key for protected endpoints"
                     aria-label="Backend API key" style="margin-top:10px;"/>
              <div style="display:flex;gap:8px;margin-top:10px;">
                <button class="btn btn--primary btn--sm" id="saveUrlBtn">Save & Reconnect</button>
                <button class="btn btn--ghost btn--sm" id="testUrlBtn">Test Connection</button>
              </div>
              <div id="urlStatus" class="settings-url-status font-mono"></div>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="settings-section">
            <div class="settings-section__title">Auto-Refresh</div>
            <div class="setting-row">
              <div class="setting-row__info">
                <div class="setting-row__name">Refresh interval</div>
                <div class="setting-row__desc font-mono">How often to poll for new predictions</div>
              </div>
              <select class="settings-select" id="refreshSelect" aria-label="Refresh interval">
                <option value="0">Off</option>
                <option value="30000">30 seconds</option>
                <option value="60000">1 minute</option>
                <option value="300000">5 minutes</option>
              </select>
            </div>
          </div>
        </div>
      </div>

      <!-- Right column -->
      <div>
        <div class="card" style="margin-bottom:16px;">
          <div class="settings-section">
            <div class="settings-section__title">Notifications</div>
            <div class="setting-row">
              <div class="setting-row__info">
                <div class="setting-row__name">Desktop notifications</div>
                <div class="setting-row__desc font-mono">Alert when a new prediction arrives</div>
              </div>
              <label class="toggle"><input type="checkbox" id="notifToggle"/><span class="toggle__slider"></span></label>
            </div>
            <div class="setting-row">
              <div class="setting-row__info">
                <div class="setting-row__name">Low-confidence alerts</div>
                <div class="setting-row__desc font-mono">Warn when confidence drops below 40%</div>
              </div>
              <label class="toggle"><input type="checkbox" id="lowConfToggle"/><span class="toggle__slider"></span></label>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="settings-section__title" style="margin-bottom:14px;">About WeatherBot</div>
          <div class="settings-about font-mono">
            <div class="settings-about__row">
              <span class="settings-about__key">Project</span>
              <span>Weather &amp; Time Display Bot</span>
            </div>
            <div class="settings-about__row">
              <span class="settings-about__key">Course</span>
              <span>NCS4651 - Minor Project</span>
            </div>
            <div class="settings-about__row">
              <span class="settings-about__key">University</span>
              <span>BBD University, Lucknow</span>
            </div>
            <div class="settings-about__row">
              <span class="settings-about__key">Model</span>
              <span>MobileNetV2 (Transfer Learning)</span>
            </div>
            <div class="settings-about__row">
              <span class="settings-about__key">Categories</span>
              <span>Sunny - Cloudy - Rainy - Foggy - Snowy</span>
            </div>
            <div class="settings-about__row">
              <span class="settings-about__key">Target Acc.</span>
              <span>70%+ across 5 categories</span>
            </div>
            <div class="settings-about__row">
              <span class="settings-about__key">Backend</span>
              <span>Flask 2.3 + SQLite + APScheduler</span>
            </div>
            <div style="margin-top:14px;display:flex;flex-wrap:wrap;gap:6px;">
              <span class="settings-tag">REST API</span>
              <span class="settings-tag">Auto-scheduler</span>
              <span class="settings-tag">SQLite DB</span>
              <span class="settings-tag">CV Pipeline</span>
              <span class="settings-tag">Selenium Scraper</span>
            </div>
          </div>

          <div style="margin-top:18px;border-top:1px solid var(--glass-border);padding-top:14px;">
            <div class="settings-section__title" style="margin-bottom:10px;">API Endpoints</div>
            <table class="settings-endpoints font-mono">
              <tbody>
                <tr><td class="method get">GET</td><td>/api/status</td></tr>
                <tr><td class="method get">GET</td><td>/api/categories</td></tr>
                <tr><td class="method get">GET</td><td>/api/predictions</td></tr>
                <tr><td class="method get">GET</td><td>/api/predictions/latest</td></tr>
                <tr><td class="method get">GET</td><td>/api/predictions/stats</td></tr>
                <tr><td class="method post">POST</td><td>/api/predict</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  `;

  container.querySelector('#saveUrlBtn').addEventListener('click', () => {
    const url = container.querySelector('#apiUrlInput').value.trim();
    const apiKey = container.querySelector('#apiKeyInput').value.trim();
    if (!url) return;
    setBaseUrl(url);
    setApiKey(apiKey);
    showUrlStatus('Saved. Reloading data...', 'success');
    window.location.reload();
  });

  container.querySelector('#testUrlBtn').addEventListener('click', async () => {
    const url = container.querySelector('#apiUrlInput').value.trim();
    const apiKey = container.querySelector('#apiKeyInput').value.trim();
    showUrlStatus('Testing...', 'muted');
    try {
      const status = await testConnection(url, apiKey);
      showUrlStatus(`Connection successful. Backend status: ${status?.status || 'ok'}`, 'success');
    } catch (e) {
      showUrlStatus(`Connection failed: ${e.message}`, 'error');
    }
  });

  function showUrlStatus(msg, type) {
    const el = container.querySelector('#urlStatus');
    el.textContent = msg;
    el.className = `settings-url-status font-mono settings-url-status--${type}`;
    el.style.display = 'block';
  }
}
