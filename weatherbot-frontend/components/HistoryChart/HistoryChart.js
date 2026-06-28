/**
 * components/HistoryChart/HistoryChart.js
 * Line chart showing confidence over time (24h / 7d / 30d)
 * Reads from store.history; uses Chart.js via CDN
 */

import { subscribe } from '../../utils/store.js';
import { normConf } from '../../utils/weather.js';

let chartInstance = null;

export function HistoryChart(container) {
  container.innerHTML = `
    <div class="history-chart__header">
      <span class="section-title" style="margin-bottom:0;">Confidence Over Time</span>
      <div class="history-chart__ranges" role="group" aria-label="Time range">
        <button class="range-btn active" data-range="24h">24h</button>
        <button class="range-btn" data-range="7d">7d</button>
        <button class="range-btn" data-range="30d">30d</button>
      </div>
    </div>
    <div style="position:relative;height:260px;">
      <canvas id="histChartCanvas" aria-label="Confidence trend chart"></canvas>
    </div>
    <div class="history-chart__legend">
      <span class="history-chart__legend-dot"></span>
      <span class="font-mono" style="font-size:12px;color:var(--text-muted);">Prediction confidence %</span>
    </div>
  `;

  let currentRange = '24h';
  let allData      = [];

  container.querySelectorAll('.range-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      container.querySelectorAll('.range-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      currentRange = btn.dataset.range;
      buildChart(allData, currentRange);
    });
  });

  subscribe('historyChart', ({ history }) => {
    allData = history || [];
    buildChart(allData, currentRange);
  });

  function filterByRange(data, range) {
    const now    = Date.now();
    const limits = { '24h': 86_400_000, '7d': 7 * 86_400_000, '30d': 30 * 86_400_000 };
    const cutoff = now - (limits[range] || limits['24h']);
    return [...data]
      .filter(d => { try { return new Date(d.timestamp || d.created_at).getTime() >= cutoff; } catch { return true; } })
      .reverse();
  }

  function buildChart(data, range) {
    const canvas = container.querySelector('#histChartCanvas');
    if (!canvas) return;

    if (typeof Chart === 'undefined') {
      // Chart.js not loaded yet — retry once it loads
      setTimeout(() => buildChart(data, range), 300);
      return;
    }

    if (chartInstance) { chartInstance.destroy(); chartInstance = null; }

    const filtered = filterByRange(data, range);
    const labels   = filtered.map(d => {
      try {
        const dt = new Date(d.timestamp || d.created_at);
        if (range === '24h') return dt.getHours() + ':' + String(dt.getMinutes()).padStart(2, '0');
        return dt.toLocaleDateString([], { month: 'short', day: 'numeric' });
      } catch { return ''; }
    });
    const vals = filtered.map(d => normConf(d.confidence) ?? 0);

    chartInstance = new Chart(canvas, {
      type: 'line',
      data: {
        labels,
        datasets: [{
          label: 'Confidence %',
          data: vals,
          borderColor:     '#00d4ff',
          backgroundColor: 'rgba(0,212,255,0.06)',
          borderWidth: 2,
          pointRadius: 3,
          pointBackgroundColor: '#00d4ff',
          pointHoverRadius: 5,
          tension: 0.38,
          fill: true,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            backgroundColor: '#0b1a38',
            titleColor:      '#8aa8d4',
            bodyColor:       '#e8f0ff',
            borderColor:     'rgba(58,110,204,0.4)',
            borderWidth: 1,
            callbacks: { label: ctx => `Confidence: ${ctx.raw}%` },
          },
        },
        scales: {
          x: {
            ticks:  { color: '#4a6490', font: { size: 11 }, maxRotation: 45, autoSkip: true, maxTicksLimit: 12 },
            grid:   { color: 'rgba(26,56,112,0.25)' },
          },
          y: {
            min: 0, max: 100,
            ticks:  { color: '#4a6490', font: { size: 11 }, callback: v => v + '%' },
            grid:   { color: 'rgba(26,56,112,0.25)' },
          },
        },
        animation: { duration: 500 },
      },
    });
  }
}
