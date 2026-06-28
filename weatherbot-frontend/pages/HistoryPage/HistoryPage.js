/**
 * pages/HistoryPage/HistoryPage.js
 * History table + time-range chart
 */

import { HistoryTable } from '../../components/HistoryTable/HistoryTable.js';
import { HistoryChart } from '../../components/HistoryChart/HistoryChart.js';

export function HistoryPage(container) {
  container.innerHTML = `
    <div class="history-page animate-fadeInUp">
      <div class="card" style="margin-bottom:20px;" id="historyTableSlot"></div>
      <div class="card" id="historyChartSlot"></div>
    </div>
  `;

  HistoryTable(container.querySelector('#historyTableSlot'));
  HistoryChart(container.querySelector('#historyChartSlot'));
}
