# Weather Bot — Quickstart

This README explains how to run the backend API and frontend dev server locally, configure environment variables, and perform a basic end-to-end test.

Prerequisites
- Python 3.10+ (project tested with 3.12)
- Node.js 18+ and npm
- Windows Long Path support enabled (required for TensorFlow installation)
- Optional: git, curl

⚠️ Windows Long Path Setup (One-time only)
If you encounter a long path error during dependency installation, you need to enable Windows Long Path support:
1. Run the registry file: double-click `weather-bot-backend\enable_long_paths.reg`
2. Confirm any prompts to merge the registry changes
3. **Reboot your computer** for the change to take effect
4. Retry the backend setup

Backend (weather-bot-backend)
1. Set up the virtual environment and install dependencies:

**Recommended: Use the setup script (Windows)**
```powershell
cd weather-bot-backend
.\setup_backend.ps1
```

**Or manually:**
```powershell
cd weather-bot-backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

✅ The setup script automatically installs dependencies into the project's `.venv` folder, avoiding Windows Store Python path issues.

2. Configure environment variables:
- Copy the example env and edit values as needed:

```powershell
copy .env.example .env
# Open .env and set WEATHER_API_KEYS and FRONTEND_URL
```

- For local dev, set `WEATHER_API_KEYS=dev_key_example` and `FRONTEND_URL=http://localhost:3000` to match the frontend.

3. Start the backend server:

**From the repository root:**
```powershell
.\weather-bot-backend\start_backend.ps1
```

**Or from the backend folder:**
```powershell
cd weather-bot-backend
.\start_backend.ps1
```

The API will be available at: `http://localhost:5000/`

⚠️ Troubleshooting: If you see a TensorFlow or interpreter error:
- Do **not** start the backend with plain `python` from the Microsoft Store Python installation
- Always use `.\start_backend.ps1` to ensure the project `.venv` is used
- If the error persists, re-run `.\setup_backend.ps1` to repair the virtual environment

Frontend (weather-bot-frontend)
1. Ensure the frontend env points to the backend API.
- Create `weather-bot-frontend\.env.local` with:

```
VITE_API_URL=http://localhost:5000/api
```

2. Install dependencies and start dev server:

```powershell
cd weather-bot-frontend
npm install
npm run dev
```

The app will be available at `http://localhost:3000/`.

Quick end-to-end test
1. Verify the backend is running:

```powershell
curl http://localhost:5000/
```

2. Test the API prediction endpoint:

```powershell
curl -X POST http://localhost:5000/api/predict -H "Content-Type: application/json" -d '{"image_path":"test.jpg"}'
```

3. Verify the frontend is running at `http://localhost:3000/`

Notes and production tips
- In production:
  - Use strong API keys stored in environment variables or a secret manager.
  - Set `FRONTEND_URL` in backend to your deployed frontend domain (do not use `*`).
  - Serve the backend behind a production WSGI server (gunicorn, waitress) and enable HTTPS via a reverse proxy (nginx, Caddy).
  - Build the frontend for production with `npm run build` and serve the static output using a host or reverse proxy.

Files and setup scripts
- `weather-bot-backend/setup_backend.ps1` — Automated setup script for Windows (recommended)
- `weather-bot-backend/start_backend.ps1` — Starts the API with the correct virtual environment
- `weather-bot-backend/enable_long_paths.reg` — Registry file to enable Windows Long Path support (one-time only)
- `weather-bot-backend/.env.example` — Environment variables template
- `weather-bot-frontend/.env.local` — Frontend configuration (create manually)
