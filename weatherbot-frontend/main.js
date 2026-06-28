/**
 * main.js
 * WeatherBot Frontend — App Entry Point
 * All CSS loaded via <link> tags in index.html
 * Routing handled via reactive store.activeTab
 */

import { subscribe, setState } from './utils/store.js';
import { Header }              from './components/Header/Header.js';
import { DashboardPage }       from './pages/DashboardPage/DashboardPage.js';
import { HistoryPage }         from './pages/HistoryPage/HistoryPage.js';
import { LocationsPage }       from './pages/LocationsPage/LocationsPage.js';
import { SettingsPage }        from './pages/SettingsPage/SettingsPage.js';

// ── Build DOM shell ──
const app = document.getElementById('app');
app.innerHTML = `
  <div id="headerSlot"></div>
  <main class="page-content" id="pageContent" role="main" aria-live="polite"></main>
`;

// Mount persistent header
Header(document.getElementById('headerSlot'));

// Page registry
const pages = {
  dashboard: DashboardPage,
  history:   HistoryPage,
  locations: LocationsPage,
  settings:  SettingsPage,
};

let currentTab = null;

// Client-side router
subscribe('router', ({ activeTab }) => {
  if (activeTab === currentTab) return;
  currentTab = activeTab;

  const content = document.getElementById('pageContent');
  content.innerHTML = '';

  const Page = pages[activeTab];
  if (Page) Page(content);
});

// Boot
setState({ activeTab: 'dashboard' });
