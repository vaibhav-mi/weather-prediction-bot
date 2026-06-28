/**
 * components/HistoryTable/HistoryTable.js
 * Filterable, searchable, exportable table of past predictions.
 * Calls GET /api/predictions
 */

import { setState } from '../../utils/store.js';
import { fetchPredictions } from '../../services/api.js';
import { getWeatherIcon, getWeatherBadgeClass, getConfidenceTier, normConf, fmtDatetime, exportCsv, exportJson } from '../../utils/weather.js';

export function HistoryTable(container) {
  container.innerHTML = `
    <div class="history-table__toolbar">
      <div class="section-title" style="margin-bottom:0;">Prediction History</div>
      <div class="history-table__exports">
        <button class="btn btn--ghost btn--sm" id="exportCsvBtn">↓ CSV</button>
        <button class="btn btn--ghost btn--sm" id="exportJsonBtn">↓ JSON</button>
      </div>
    </div>

    <div class="history-table__controls">
      <input class="search-input" type="search" id="searchInput"
             placeholder="Search predictions…" aria-label="Search predictions"/>
      <select class="filter-select" id="weatherFilter" aria-label="Filter by weather">
        <option value="">All weather</option>
        <option>Sunny</option><option>Cloudy</option><option>Rainy</option>
        <option>Foggy</option><option>Snowy</option><option>Stormy</option>
        <option>Windy</option><option>Hazy</option>
      </select>
      <select class="filter-select" id="confFilter" aria-label="Filter by confidence">
        <option value="">All confidence</option>
        <option value="high">High (&gt;70%)</option>
        <option value="medium">Medium (40–70%)</option>
        <option value="low">Low (&lt;40%)</option>
      </select>
    </div>

    <div class="error-banner" id="histError" style="display:none;margin-bottom:12px;"></div>

    <div style="overflow-x:auto;">
      <table class="history-table" role="grid">
        <thead>
          <tr>
            <th scope="col">Date &amp; Time</th>
            <th scope="col">Weather</th>
            <th scope="col">Confidence</th>
            <th scope="col">Location</th>
            <th scope="col">Image</th>
          </tr>
        </thead>
        <tbody id="historyBody">
          <tr><td colspan="5" class="history-table__empty font-mono">Loading history…</td></tr>
        </tbody>
      </table>
    </div>

    <div class="history-table__footer font-mono" id="histFooter"></div>
  `;

  let allData = [];

  async function load() {
    const errEl = container.querySelector('#histError');
    errEl.style.display = 'none';
    try {
      const data = await fetchPredictions({ limit: 200 });
      allData = data.predictions || data || [];
      setState({ history: allData });
      render(allData);
    } catch (e) {
      allData = generateMock();
      setState({ history: allData });
      errEl.style.display = 'block';
      errEl.textContent   = `${e.message} — showing demo data.`;
      render(allData);
    }
  }

  function filter() {
    const search  = (container.querySelector('#searchInput').value || '').toLowerCase();
    const weather = (container.querySelector('#weatherFilter').value || '').toLowerCase();
    const conf    = container.querySelector('#confFilter').value;

    const filtered = allData.filter(item => {
      const label = (item.predicted_weather || item.prediction || item.weather || item.category || '').toLowerCase();
      const pct   = normConf(item.confidence);
      if (search && !label.includes(search) && !fmtDatetime(item.timestamp).toLowerCase().includes(search)) return false;
      if (weather && !label.includes(weather)) return false;
      if (conf === 'high'   && (pct == null || pct < 70))  return false;
      if (conf === 'medium' && (pct == null || pct < 40 || pct >= 70)) return false;
      if (conf === 'low'    && (pct == null || pct >= 40)) return false;
      return true;
    });
    render(filtered);
  }

  function render(data) {
    const tbody  = container.querySelector('#historyBody');
    const footer = container.querySelector('#histFooter');
    footer.textContent = `${data.length} record${data.length !== 1 ? 's' : ''}`;

    if (!data.length) {
      tbody.innerHTML = `<tr><td colspan="5" class="history-table__empty font-mono">No results found.</td></tr>`;
      return;
    }

    tbody.innerHTML = data.map(item => {
      const label   = item.predicted_weather || item.prediction || item.weather || item.category || 'Unknown';
      const pct     = normConf(item.confidence);
      const tier    = pct != null ? getConfidenceTier(pct) : '';
      const badgeC  = getWeatherBadgeClass(label);
      const imgCell = item.image_url
        ? `<a href="${item.image_url}" class="history-table__img-link" target="_blank" rel="noopener">View ↗</a>`
        : `<span style="color:var(--text-muted);">—</span>`;

      return `<tr>
        <td class="font-mono" style="font-size:12px;">${fmtDatetime(item.timestamp || item.created_at)}</td>
        <td><span class="badge badge--${badgeC}">${getWeatherIcon(label)} ${label}</span></td>
        <td class="conf-${tier} font-mono" style="font-weight:500;">${pct != null ? pct + '%' : '—'}</td>
        <td style="font-size:13px;color:var(--text-secondary);">${item.location || '—'}</td>
        <td>${imgCell}</td>
      </tr>`;
    }).join('');
  }

  // Events
  ['searchInput', 'weatherFilter', 'confFilter'].forEach(id =>
    container.querySelector(`#${id}`).addEventListener('input', filter));

  container.querySelector('#exportCsvBtn').addEventListener('click',  () => exportCsv(allData));
  container.querySelector('#exportJsonBtn').addEventListener('click', () => exportJson(allData));

  load();
  // Expose reload so pages can call it when tab is activated
  container.dataset.loaded = '1';
  container._reload = load;

  function generateMock() {
    const cats = ['Sunny','Cloudy','Rainy','Foggy','Snowy'];
    return Array.from({ length: 32 }, (_, i) => ({
      id: i + 1,
      predicted_weather: cats[Math.floor(Math.random() * cats.length)],
      confidence: +(Math.random() * 0.6 + 0.35).toFixed(2),
      location: ['Times Square', 'Abbey Road', 'Mumbai Airport', 'Delhi'][i % 4],
      timestamp: new Date(Date.now() - i * 3_600_000).toISOString(),
    }));
  }
}
