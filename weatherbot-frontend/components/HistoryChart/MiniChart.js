/**
 * components/HistoryChart/MiniChart.js
 * Compact sparkline showing last 24 prediction confidence values.
 * Used in the dashboard sidebar.
 */

import { subscribe } from '../../utils/store.js';
import { normConf } from '../../utils/weather.js';

let miniInst = null;

export function MiniChart(container) {
  container.innerHTML = `
    <div class="section-title">24h Confidence Trend</div>
    <div style="position:relative;height:130px;">
      <canvas id="miniChartCanvas" aria-label="24 hour confidence sparkline"></canvas>
    </div>
  `;

  subscribe('miniChart', ({ history }) => {
    if (!history?.length) return;
    draw(history);
  });

  function draw(data) {
    const canvas = container.querySelector('#miniChartCanvas');
    if (!canvas || typeof Chart === 'undefined') {
      setTimeout(() => draw(data), 300);
      return;
    }
    if (miniInst) { miniInst.destroy(); miniInst = null; }

    const recent = [...data].reverse().slice(-24);
    const labels = recent.map(d => {
      try { return new Date(d.timestamp || d.created_at).getHours() + 'h'; } catch { return ''; }
    });
    const vals = recent.map(d => normConf(d.confidence) ?? 0);

    miniInst = new Chart(canvas, {
      type: 'line',
      data: {
        labels,
        datasets: [{
          data: vals,
          borderColor:     '#00d4ff',
          backgroundColor: 'rgba(0,212,255,0.07)',
          borderWidth: 1.5,
          pointRadius: 0,
          tension: 0.4,
          fill: true,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false }, tooltip: { enabled: false } },
        scales:  {
          x: { display: false },
          y: { min: 0, max: 100, display: false },
        },
        animation: { duration: 400 },
      },
    });
  }
}
