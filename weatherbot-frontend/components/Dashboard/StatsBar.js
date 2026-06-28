/**
 * components/Dashboard/StatsBar.js
 * Three metric cards: Total Predictions, Avg Confidence, Most Common
 * Reads from GET /api/predictions/stats
 */

import { fetchStats } from '../../services/api.js';
import { getWeatherIcon, normConf } from '../../utils/weather.js';

export function StatsBar(container) {
  container.innerHTML = `
    <div class="grid-3">
      <div class="metric-card">
        <div class="metric-label">Total Predictions</div>
        <div class="metric-value" id="statTotal"><span class="skeleton" style="display:inline-block;width:60px;height:28px;"></span></div>
        <div class="metric-sub" id="statTotalSub">all time</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">Avg Confidence</div>
        <div class="metric-value" id="statAvgConf"><span class="skeleton" style="display:inline-block;width:60px;height:28px;"></span></div>
        <div class="metric-sub">across all predictions</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">Most Common</div>
        <div class="metric-value" id="statCommon" style="font-size:20px;"><span class="skeleton" style="display:inline-block;width:80px;height:24px;"></span></div>
        <div class="metric-sub" id="statCommonSub">most frequent</div>
      </div>
    </div>
  `;

  async function load() {
    try {
      const data = await fetchStats();
      const total = data.total_predictions ?? data.total ?? data.count;
      const avg   = data.avg_confidence ?? data.average_confidence ?? data.avgConfidence;
      const top   = data.most_common ?? data.top_category ?? data.dominant;

      if (total != null) {
        container.querySelector('#statTotal').textContent    = Number(total).toLocaleString();
        container.querySelector('#statTotalSub').textContent = 'predictions logged';
      }
      if (avg != null) {
        const pct = normConf(avg);
        container.querySelector('#statAvgConf').textContent = pct + '%';
      }
      if (top) {
        container.querySelector('#statCommon').textContent    = getWeatherIcon(top) + ' ' + top;
        container.querySelector('#statCommonSub').textContent = 'most frequent category';
      }
    } catch {
      container.querySelector('#statTotal').textContent   = '—';
      container.querySelector('#statAvgConf').textContent = '—';
      container.querySelector('#statCommon').textContent  = '—';
    }
  }

  load();
}
