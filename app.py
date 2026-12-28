from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import math

app = Flask(__name__)
CORS(app)  # Allow frontend HTML to talk to Flask backend seamlessly

# In-memory incident log (reset on restart; ready for SQLite/PostgreSQL swap)
INCIDENTS = []

# Sample trauma-capable hospitals (Kolkata demo coordinates)
HOSPITALS = [
    {"id": "H1", "name": "SSKM Trauma Care Centre", "lat": 22.5396, "lng": 88.3426, "bays_free": 2, "blood_o_neg": True},
    {"id": "H2", "name": "Apollo Multispeciality ER", "lat": 22.5746, "lng": 88.4017, "bays_free": 3, "blood_o_neg": True},
    {"id": "H3", "name": "NRS Medical College Trauma", "lat": 22.5644, "lng": 88.3688, "bays_free": 1, "blood_o_neg": False},
]

CRITICAL_KEYWORDS = [
    "bleed", "bleeding", "unconscious", "pinned", "trapped", "fire", "smoke",
    "head", "not breathing", "chest", "severe", "blood", "crush", "fainted", "behosh"
]
HAZARD_KEYWORDS = ["fire", "smoke", "fuel", "leak", "spark", "aag", "dhua", "gas"]

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return round(2 * R * math.asin(math.sqrt(a)), 2)

def run_triage(note_text):
    lower = note_text.lower()
    matched_critical = [k for k in CRITICAL_KEYWORDS if k in lower]
    matched_hazards = [k for k in HAZARD_KEYWORDS if k in lower]
    is_critical = len(matched_critical) > 0

    severity = "CRITICAL" if is_critical else "MODERATE"
    score = min(98, 55 + len(matched_critical) * 14 + len(matched_hazards) * 10) if is_critical else 42

    if is_critical:
        checklist = [
            "Clear Trauma Bay 1 immediately",
            "Prep O-negative blood units & airway kit",
            "Alert on-call trauma surgeon & anaesthetist"
        ]
    else:
        checklist = [
            "Assign ER Observation Bed",
            "Prep dressing, splints & X-ray/CT queue",
            "Alert duty emergency physician"
        ]

    if matched_hazards:
        checklist.append(f"HAZARD FLAG ({', '.join(matched_hazards)}): Notify Fire & Rescue unit")

    return {
        "severity": severity,
        "score": score,
        "signals": matched_critical,
        "hazards": matched_hazards,
        "checklist": checklist
    }

def pick_best_hospital(lat, lng, severity):
    ranked = []
    for h in HOSPITALS:
        dist = haversine_km(lat, lng, h["lat"], h["lng"])
        eta_min = max(3, int(round(dist * 2.8)))
        # For critical cases, prefer hospitals with O-neg blood & free bays
        priority = dist - (1.5 if (severity == "CRITICAL" and h["blood_o_neg"] and h["bays_free"] > 0) else 0)
        ranked.append({**h, "distance_km": dist, "eta_min": eta_min, "_priority": priority})
    ranked.sort(key=lambda x: x["_priority"])
    best = ranked[0]
    best.pop("_priority", None)
    return best

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "GoldenHour Backend", "total_incidents": len(INCIDENTS)})

@app.route("/api/alert", methods=["POST"])
def create_alert():
    data = request.get_json(force=True)
    note = (data.get("note") or "").strip()
    if not note:
        note = "Car crash, 2 victims, heavy bleeding, passenger pinned"
    lat = float(data.get("lat", 22.5726))
    lng = float(data.get("lng", 88.3639))

    triage = run_triage(note)
    hospital = pick_best_hospital(lat, lng, triage["severity"])

    incident = {
        "id": f"GH-{1001 + len(INCIDENTS)}",
        "timestamp": datetime.now().strftime("%I:%M:%S %p"),
        "note": note,
        "location": {"lat": lat, "lng": lng},
        "triage": triage,
        "hospital": hospital
    }
    INCIDENTS.insert(0, incident)  # newest first
    return jsonify({"status": "dispatched", "incident": incident}), 201

@app.route("/api/incidents", methods=["GET"])
def list_incidents():
    return jsonify({"incidents": INCIDENTS})

@app.route("/api/incidents/clear", methods=["POST"])
def clear_incidents():
    INCIDENTS.clear()
    return jsonify({"status": "cleared"})

if __name__ == "__main__":
    print("GoldenHour API running on http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)
