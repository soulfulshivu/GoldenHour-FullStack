# GoldenHour — Emergency Care That Saves Crash Victims
**Built by:** Shivanshi Karanjai  
**Theme:** Emergency Care that Saves Crash Victims

## Why I Built This
In India, road-crash survival often hinges on the **golden hour**. Panic at the accident spot, missing GPS pins, and unprepared hospital ERs waste minutes that people simply don't have. **GoldenHour** bridges the gap between a bystander's phone and the hospital trauma bay—with zero extra hardware.

## Architecture (Connected Full-Stack)
```text
GoldenHour-FullStack/
├── backend/
│   ├── app.py              # Flask REST API (Triage Engine + Hospital Routing + Live Feed)
│   └── requirements.txt    # flask, flask-cors
├── frontend/
│   ├── index.html          # Dual-view UI (Bystander SOS + Live ER Dashboard)
│   ├── style.css           # Clean responsive dark UI
│   └── app.js              # Connects to Flask API + Web Speech API + GPS
└── README.md
```

## How to Run Locally (2 Minutes)
1. **Start the Backend (Flask API):**
   ```bash
   cd backend
   pip install -r requirements.txt
   python app.py
   ```
   You'll see: `GoldenHour API running on http://127.0.0.1:5000`

2. **Open the Frontend:**
   Double-click `frontend/index.html` in Chrome/Edge.  
   The status pill at the top-right will turn green: **● Backend Connected (Flask API)**.

3. **Test the Flow:**
   - Click **Speak (10s Voice Note)** or type a crash description (e.g., *"heavy bleeding, smoke near engine"*).
   - Click **Trigger Crash SOS & Pre-Alert ER**.
   - Watch the right panel instantly receive the backend-scored **CRITICAL** trauma card with ETA, nearest capable hospital, and ER prep checklist.

## Key API Endpoints
- `GET /api/health` — Backend status check
- `POST /api/alert` — Accepts crash note + GPS, runs triage scoring & hospital routing
- `GET /api/incidents` — Returns live ordered list of active trauma alerts
- `POST /api/incidents/clear` — Clears demo feed
