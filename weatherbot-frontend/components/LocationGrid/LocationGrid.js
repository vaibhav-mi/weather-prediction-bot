/**
 * components/LocationGrid/LocationGrid.js
 * Shows cards for each distinct location found in prediction history.
 * Includes a bar chart comparing avg confidence across locations.
 */

import { subscribe } from '../../utils/store.js';
import { fetchPredictions } from '../../services/api.js';
import { getWeatherIcon, normConf } from '../../utils/weather.js';

let locChartInst = null;

export function LocationGrid(container) {
  container.innerHTML = `
    <div class="section-title">Monitored Locations</div>
    <div class="location-grid" id="locationGrid">
      <div class="location-grid__empty font-mono">Loading location data…</div>
    </div>

    <div id="locationChartWrap" class="card" style="margin-top:20px;display:none;">
      <div class="section-title">Average Confidence by Location</div>
      <div style="position:relative;height:240px;">
        <canvas id="locationChartCanvas" aria-label="Location comparison chart"></canvas>
      </div>
    </div>
  `;

  async function load() {
    const grid = container.querySelector('#locationGrid');
    try {
      const data  = await fetchPredictions({ limit: 500 });
      const preds = data.predictions || data || [];
      const map   = buildLocationMap(preds);
      renderGrid(map);
      renderChart(map);
    } catch {
      grid.innerHTML = `<p class="font-mono" style="font-size:13px;color:var(--text-muted);">
        Could not load location data. Check your API connection in Settings.
      </p>`;
    }
  }

  function buildLocationMap(preds) {
    const map = new Map();
    preds.forEach(p => {
      const loc = p.location || p.city || 'Unknown';
      if (!map.has(loc)) map.set(loc, []);
      map.get(loc).push(p);
    });
    return map;
  }

  function renderGrid(map) {
    const grid = container.querySelector('#locationGrid');
    if (!map.size) {
      grid.innerHTML = `<p class="font-mono" style="font-size:13px;color:var(--text-muted);">
        No location data found. Your backend may not include a location field yet.
      </p>`;
      return;
    }

    const cards = [...map.entries()].map(([loc, items], i) => {
      const last    = items[0];
      const label   = last?.predicted_weather || last?.prediction || last?.weather || '—';
      const conf    = normConf(last?.confidence);
      const avgConf = Math.round(
        items.reduce((s, p) => s + (normConf(p.confidence) || 0), 0) / items.length
      );
      return `
        <div class="location-card ${i === 0 ? 'location-card--selected' : ''}"
             role="button" tabindex="0" aria-label="${loc} weather: ${label}">
          <div class="location-card__icon" aria-hidden="true">${getWeatherIcon(label)}</div>
          <div class="location-card__name">${loc}</div>
          <div class="location-card__label">${label}</div>
          <div class="location-card__meta font-mono">
            <span>${conf != null ? conf + '% confidence' : '—'}</span>
            <span>${items.length} prediction${items.length !== 1 ? 's' : ''}</span>
          </div>
          <div class="location-card__avg-bar">
            <div class="location-card__avg-fill" style="width:${avgConf}%"></div>
          </div>
        </div>`;
    });

    grid.innerHTML = cards.join('');

    grid.querySelectorAll('.location-card').forEach(card => {
      card.addEventListener('click', () => {
        grid.querySelectorAll('.location-card').forEach(c => c.classList.remove('location-card--selected'));
        card.classList.add('location-card--selected');
      });
      card.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') card.click();
      });
    });
  }

  function renderChart(map) {
    const wrap   = container.querySelector('#locationChartWrap');
    const canvas = container.querySelector('#locationChartCanvas');
    if (map.size < 2) { wrap.style.display = 'none'; return; }
    wrap.style.display = 'block';

    if (typeof Chart === 'undefined') { setTimeout(() => renderChart(map), 300); return; }
    if (locChartInst) { locChartInst.destroy(); locChartInst = null; }

    const entries = [...map.entries()];
    const labels  = entries.map(([loc]) => loc);
    const vals    = entries.map(([, items]) =>
      Math.round(items.reduce((s, p) => s + (normConf(p.confidence) || 0), 0) / items.length)
    );

    locChartInst = new Chart(canvas, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: 'Avg Confidence %',
          data: vals,
          backgroundColor: 'rgba(0,212,255,0.16)',
          borderColor:     '#00d4ff',
          borderWidth: 1.5,
          borderRadius: 6,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { ticks: { color: '#4a6490', font: { size: 12 } }, grid: { display: false } },
          y: { min: 0, max: 100, ticks: { color: '#4a6490', callback: v => v + '%' }, grid: { color: 'rgba(26,56,112,0.25)' } },
        },
      },
    });
  }

  load();
  container._reload = load;
}
