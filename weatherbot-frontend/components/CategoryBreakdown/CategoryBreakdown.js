/**
 * components/CategoryBreakdown/CategoryBreakdown.js
 * Horizontal probability bars for each weather category.
 * Data comes from the latest prediction's probabilities / scores field.
 */

import { subscribe } from '../../utils/store.js';
import { getWeatherIcon, normConf } from '../../utils/weather.js';

export function CategoryBreakdown(container) {
  container.innerHTML = `
    <div class="section-title">Category Probabilities</div>
    <div class="breakdown-list" id="breakdownList">
      <p class="font-mono" style="font-size:13px;color:var(--text-muted);">No prediction loaded yet.</p>
    </div>
  `;

  subscribe('breakdown', ({ latestPrediction }) => {
    if (!latestPrediction) return;
    const probs =
      latestPrediction.probabilities ||
      latestPrediction.scores ||
      latestPrediction.all_scores ||
      latestPrediction.all_predictions;

    if (probs && typeof probs === 'object') {
      renderProbs(probs);
    } else {
      // Fallback: single label + confidence
      const label = latestPrediction.prediction || latestPrediction.predicted_weather || latestPrediction.weather;
      const conf  = normConf(latestPrediction.confidence);
      if (label && conf != null) renderProbs({ [label]: conf / 100 });
    }
  });

  function renderProbs(probs) {
    const list = container.querySelector('#breakdownList');
    const entries = Object.entries(probs)
      .map(([k, v]) => [k, v > 1 ? v / 100 : v])
      .sort((a, b) => b[1] - a[1]);
    const max = entries[0]?.[1] || 1;

    list.innerHTML = entries.map(([label, prob], i) => {
      const pct    = Math.round(prob * 100);
      const barW   = Math.round((prob / max) * 100);
      const isTop  = i === 0;
      return `
        <div class="breakdown-item">
          <span class="breakdown-item__icon" aria-hidden="true">${getWeatherIcon(label)}</span>
          <span class="breakdown-item__name">${label}</span>
          <div class="breakdown-item__track">
            <div class="breakdown-item__bar ${isTop ? 'breakdown-item__bar--top' : ''}"
                 style="width:${barW}%"
                 role="progressbar"
                 aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100"
                 aria-label="${label}: ${pct}%"></div>
          </div>
          <span class="breakdown-item__pct font-mono">${pct}%</span>
        </div>`;
    }).join('');
  }
}
