# WeatherBot Frontend

**BBD University — NCS4651 Minor Project**
*Weather & Time Display Bot — UI Layer*

---

## Project Structure

```
weatherbot-frontend/
├── index.html                        # Entry point
├── main.js                           # App bootstrap + router
│
├── assets/
│   ├── global.css                    # Design tokens, base styles, utilities
│   └── layout.css                    # Page shell & content wrapper
│
├── services/
│   └── api.js                        # All backend API calls (axios-free fetch wrapper)
│
├── utils/
│   ├── weather.js                    # Icons, badge classes, confidence helpers, export
│   └── store.js                      # Lightweight reactive state store
│
├── components/
│   ├── Header/
│   │   ├── Header.js                 # Logo, tab nav, status pill, manual predict
│   │   └── Header.css
│   │
│   ├── Dashboard/
│   │   └── StatsBar.js               # 3 metric cards (total, avg conf, most common)
│   │
│   ├── PredictionCard/
│   │   ├── PredictionCard.js         # Weather hero, confidence bar, auto-refresh
│   │   └── PredictionCard.css
│   │
│   ├── CategoryBreakdown/
│   │   ├── CategoryBreakdown.js      # Probability bars per weather category
│   │   └── CategoryBreakdown.css
│   │
│   ├── ImageUpload/
│   │   ├── ImageUpload.js            # Drag-drop upload → POST /api/predict
│   │   └── ImageUpload.css
│   │
│   ├── HistoryTable/
│   │   ├── HistoryTable.js           # Filterable table + CSV/JSON export
│   │   └── HistoryTable.css
│   │
│   ├── HistoryChart/
│   │   ├── HistoryChart.js           # 24h/7d/30d confidence line chart
│   │   ├── MiniChart.js              # Compact 24h sparkline for dashboard
│   │   └── HistoryChart.css
│   │
│   ├── LocationGrid/
│   │   ├── LocationGrid.js           # Location cards + comparison bar chart
│   │   └── LocationGrid.css
│   │
│   └── Settings/
│       ├── Settings.js               # API URL, refresh, notifications, about
│       └── Settings.css
│
└── pages/
    ├── DashboardPage/DashboardPage.js
    ├── HistoryPage/HistoryPage.js
    ├── LocationsPage/LocationsPage.js
    └── SettingsPage/SettingsPage.js
```

---

## Getting Started

### Prerequisites
- Your Flask backend running (default: `http://localhost:5000`)
- A modern browser (Chrome 90+, Firefox 88+, Safari 14+)
- No build tool required — pure ES Modules

### Run Locally

**Option A — VS Code Live Server**
1. Install the *Live Server* extension
2. Right-click `index.html` → *Open with Live Server*

**Option B — Python HTTP server**
```bash
cd weatherbot-frontend
python -m http.server 3000
# Open http://localhost:3000
```

**Option C — Node http-server**
```bash
npx http-server . -p 3000 -c-1
```

> **Note:** Must be served over HTTP (not `file://`) for ES Modules to work.

### Connect to Your Backend
1. Open the **Settings** tab
2. Enter your Flask server URL (e.g. `http://localhost:5000`)
3. Click **Save & Reconnect**

---

## API Compatibility

| Endpoint | Method | Used By |
|---|---|---|
| `/api/status` | GET | Header status pill |
| `/api/categories` | GET | CategoryBreakdown labels |
| `/api/predictions` | GET | HistoryTable, MiniChart, LocationGrid |
| `/api/predictions/latest` | GET | PredictionCard |
| `/api/predictions/stats` | GET | StatsBar |
| `/api/predict` | POST | ImageUpload |

The frontend gracefully falls back to **demo/mock data** when the backend is unreachable, so you can develop the UI independently.

---

## Features

- **Dashboard** — Live prediction with animated weather icon, confidence bar (green/yellow/red), category probability breakdown, auto-refresh (30s / 1m / 5m)
- **Image Upload** — Drag-and-drop or click-to-browse; calls `POST /api/predict`; supports JPG, PNG, WEBP, BMP
- **History** — Searchable, filterable table; CSV + JSON export; 24h/7d/30d confidence trend chart
- **Locations** — Auto-detected from predictions; comparison bar chart for multi-location deployments
- **Settings** — API URL configuration with live connection test; notification toggles
- **Responsive** — Works on mobile, tablet, and desktop
- **Accessible** — ARIA roles, labels, keyboard navigation, focus indicators

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Vanilla JavaScript (ES Modules, no framework) |
| Styling | CSS3 with custom properties (no preprocessor) |
| Charts | Chart.js 4.4 via CDN |
| Fonts | Syne (display) + DM Mono (code) via Google Fonts |
| State | Custom 30-line reactive store (`utils/store.js`) |
| HTTP | Native `fetch` API (`services/api.js`) |

---

## Customisation

**Change accent colour** — edit `--accent-cyan` in `assets/global.css`

**Add a new weather category** — add entry to `WEATHER_ICONS` and a `.badge--*` class in `utils/weather.js` and `assets/global.css`

**Add a new page** — create `pages/MyPage/MyPage.js`, register it in `main.js` pages object, add a tab button in `components/Header/Header.js`

---

*Submitted by: Vaibhav Mishra · Vikas Gupta · Sudhanshu Singh — CS3K VIth Semester*
