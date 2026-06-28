/**
 * pages/DashboardPage/DashboardPage.js
 * Main dashboard: StatsBar + PredictionCard + CategoryBreakdown + MiniChart + ImageUpload
 */

import { StatsBar }           from '../../components/Dashboard/StatsBar.js';
import { PredictionCard }     from '../../components/PredictionCard/PredictionCard.js';
import { CategoryBreakdown }  from '../../components/CategoryBreakdown/CategoryBreakdown.js';
import { MiniChart }          from '../../components/HistoryChart/MiniChart.js';
import { ImageUpload }        from '../../components/ImageUpload/ImageUpload.js';
import { fetchPredictions }   from '../../services/api.js';
import { setState }           from '../../utils/store.js';

export function DashboardPage(container) {
  container.innerHTML = `
    <div class="dashboard-page animate-fadeInUp">

      <!-- Stats row -->
      <div id="statsBarSlot" style="margin-bottom:20px;"></div>

      <!-- Main two-column grid -->
      <div class="grid-main">

        <!-- LEFT: current prediction + image upload -->
        <div style="display:flex;flex-direction:column;gap:20px;">
          <div class="card" id="predictionCardSlot"></div>
          <div class="card">
            <div id="imageUploadSlot"></div>
          </div>
        </div>

        <!-- RIGHT: breakdown + mini-chart -->
        <div style="display:flex;flex-direction:column;gap:16px;">
          <div class="card" id="breakdownSlot"></div>
          <div class="card" id="miniChartSlot"></div>
        </div>

      </div>
    </div>
  `;

  StatsBar(container.querySelector('#statsBarSlot'));
  PredictionCard(container.querySelector('#predictionCardSlot'));
  CategoryBreakdown(container.querySelector('#breakdownSlot'));
  MiniChart(container.querySelector('#miniChartSlot'));
  ImageUpload(container.querySelector('#imageUploadSlot'));

  // Pre-load history for mini chart and category breakdown
  fetchPredictions({ limit: 100 })
    .then(data => setState({ history: data.predictions || data || [] }))
    .catch(() => {});
}
