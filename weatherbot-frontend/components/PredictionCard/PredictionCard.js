/**
 * components/PredictionCard/PredictionCard.js
 * Big weather hero — icon, label, location, confidence bar, timestamps
 * Reads from store.latestPrediction
 */

import { subscribe, setState, setNested } from '../../utils/store.js';
import { fetchLatestPrediction } from '../../services/api.js';
import { getWeatherIcon, getConfidenceTier, normConf, fmtDatetime } from '../../utils/weather.js';

export function PredictionCard(container) {
  container.innerHTML = `
    <div class="prediction-card__header">
      <span class="section-title" style="margin-bottom:0;">Current Prediction</span>
      <div class="refresh-controls" id="refreshControls">
        <span class="refresh-label font-mono">auto-refresh:</span>
        <button class="interval-btn active" data-ms="0">off</button>
        <button class="interval-btn" data-ms="30000">30s</button>
        <button class="interval-btn" data-ms="60000">1m</button>
        <button class="interval-btn" data-ms="300000">5m</button>
      </div>
    </div>

    <div class="prediction-card__loading" id="pcLoading">
      <div class="spinner"></div>
      <span class="font-mono" style="font-size:13px;color:var(--text-muted);">Fetching latest prediction...</span>
    </div>

    <div class="prediction-card__content" id="pcContent" hidden>
      <div class="weather-hero">
        <div class="weather-hero__icon" id="weatherIcon" aria-hidden="true">🌤️</div>
        <div class="weather-hero__label" id="weatherLabel">—</div>
        <div class="weather-hero__location font-mono" id="weatherLocation">—</div>
      </div>

      <div class="confidence-block">
        <div class="confidence-block__header">
          <span class="confidence-block__title font-mono">Model Confidence</span>
          <span class="confidence-block__pct" id="confPct">—%</span>
        </div>
        <div class="confidence-block__track" role="progressbar" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100">
          <div class="confidence-block__fill" id="confBar" style="width:0%"></div>
        </div>
      </div>

      <div class="prediction-card__timestamps font-mono">
        <span>Updated: <span id="pcUpdated">—</span></span>
        <span>Next: <span id="pcNext">—</span></span>
      </div>
    </div>

    <div class="error-banner" id="pcError" style="display:none;margin-top:14px;"></div>
  `;

  let autoTimer = null;

  // Interval buttons
  container.querySelectorAll('.interval-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      container.querySelectorAll('.interval-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const ms = parseInt(btn.dataset.ms) || 0;
      clearInterval(autoTimer);
      if (ms > 0) {
        autoTimer = setInterval(load, ms);
        container.querySelector('#pcNext').textContent = new Date(Date.now() + ms).toLocaleTimeString();
      } else {
        container.querySelector('#pcNext').textContent = '—';
      }
    });
  });

  async function load() {
    const loading = container.querySelector('#pcLoading');
    const content = container.querySelector('#pcContent');
    const errEl   = container.querySelector('#pcError');
    errEl.style.display = 'none';

    try {
      const data = await fetchLatestPrediction();
      setNested('loading', { latest: false });
      setState({ latestPrediction: data });
      loading.style.display = 'none';
      content.hidden = false;
      render(data);
    } catch (e) {
      setNested('loading', { latest: false });
      loading.style.display = 'none';
      content.hidden = false;
      errEl.style.display = 'block';
      errEl.textContent = `Could not load prediction: ${e.message}. Showing demo data.`;
      render(mockPrediction());
    }
  }

  function render(data) {
    const label  = data.prediction || data.predicted_weather || data.category || data.weather || 'Unknown';
    const conf   = normConf(data.confidence);
    const tier   = conf != null ? getConfidenceTier(conf) : 'high';
    const icon   = container.querySelector('#weatherIcon');
    const lbl    = container.querySelector('#weatherLabel');
    const loc    = container.querySelector('#weatherLocation');
    const pctEl  = container.querySelector('#confPct');
    const barEl  = container.querySelector('#confBar');
    const upd    = container.querySelector('#pcUpdated');

    icon.textContent = getWeatherIcon(label);
    lbl.textContent  = label;
    loc.textContent  = data.location || data.image_name || data.image_path?.split('/').pop() || 'Latest image';

    if (conf != null) {
      pctEl.textContent = `${conf}%`;
      pctEl.className   = `confidence-block__pct conf-${tier}`;
      barEl.className   = `confidence-block__fill fill--${tier}`;
      barEl.parentElement.setAttribute('aria-valuenow', conf);
      // Animate bar fill
      requestAnimationFrame(() => { barEl.style.width = `${conf}%`; });
    }

    upd.textContent = fmtDatetime(data.timestamp || data.created_at);
  }

  function mockPrediction() {
    return {
      prediction: 'Sunny', confidence: 0.87,
      location: 'Demo mode',
      timestamp: new Date().toISOString(),
      probabilities: { Sunny: 0.87, Cloudy: 0.08, Rainy: 0.03, Foggy: 0.01, Snowy: 0.01 },
    };
  }

  load();
}
