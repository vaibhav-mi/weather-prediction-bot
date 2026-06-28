/**
 * pages/SettingsPage/SettingsPage.js
 */

import { Settings } from '../../components/Settings/Settings.js';

export function SettingsPage(container) {
  container.innerHTML = `<div class="settings-page animate-fadeInUp" id="settingsSlot"></div>`;
  Settings(container.querySelector('#settingsSlot'));
}
