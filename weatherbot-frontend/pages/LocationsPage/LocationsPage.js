/**
 * pages/LocationsPage/LocationsPage.js
 * Location cards grid + comparison chart
 */

import { LocationGrid } from '../../components/LocationGrid/LocationGrid.js';

export function LocationsPage(container) {
  container.innerHTML = `
    <div class="locations-page animate-fadeInUp">
      <div class="card" id="locationGridSlot"></div>
    </div>
  `;

  LocationGrid(container.querySelector('#locationGridSlot'));
}
