const API_BASE = "http://127.0.0.1:5000/api";
let backendOnline = false;

const connStatus = document.getElementById("connStatus");
const feedback = document.getElementById("feedback");
const erFeed = document.getElementById("erFeed");
const noteInput = document.getElementById("noteInput");
const latInput = document.getElementById("latInput");
const lngInput = document.getElementById("lngInput");

async function checkBackend() {
  try {
    const res = await fetch(`${API_BASE}/health`);
    if (res.ok) {
      backendOnline = true;
      connStatus.textContent = "● Backend Connected (Flask API)";
      connStatus.className = "status-pill online";
      await loadIncidents();
      return;
    }
  } catch (e) {}
  backendOnline = false;
  connStatus.textContent = "● Offline Demo Mode (Start app.py)";
  connStatus.className = "status-pill offline";
}

function renderIncidents(list) {
  if (!list || list.length === 0) {
    erFeed.innerHTML = `<div class="empty">No active crash alerts yet. Trigger an SOS on the left to test.</div>`;
    return;
  }
  erFeed.innerHTML = list.map(inc => `
    <div class="incident ${inc.triage.severity}">
      <div class="inc-top">
        <span class="badge ${inc.triage.severity}">${inc.triage.severity} · Score ${inc.triage.score}</span>
        <span class="inc-time">${inc.id} · ${inc.timestamp}</span>
      </div>
      <div class="inc-eta">ETA ${inc.hospital.eta_min} min (${inc.hospital.distance_km} km)</div>
      <div class="inc-hosp"><b>Assigned Hospital:</b> ${inc.hospital.name} (Free Bays: ${inc.hospital.bays_free})</div>
      <div class="inc-meta"><b>Bystander Report:</b> ${inc.note}</div>
      <ul class="checklist">
        ${inc.triage.checklist.map(item => `<li>${item}</li>`).join("")}
      </ul>
    </div>
  `).join("");
}

async function loadIncidents() {
  if (!backendOnline) return;
  try {
    const res = await fetch(`${API_BASE}/incidents`);
    const data = await res.json();
    renderIncidents(data.incidents);
  } catch (e) {}
}

document.getElementById("voiceBtn").addEventListener("click", () => {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    feedback.textContent = "Voice API not supported in this browser. Type your note above.";
    return;
  }
  const rec = new SR();
  rec.lang = "en-IN";
  rec.onstart = () => feedback.textContent = "Listening... describe the crash clearly.";
  rec.onresult = (e) => {
    noteInput.value = e.results[0][0].transcript;
    feedback.textContent = "Voice captured! Now click Trigger Crash SOS.";
  };
  rec.onerror = () => feedback.textContent = "Could not capture voice. Please try again or type.";
  rec.start();
});

document.getElementById("gpsBtn").addEventListener("click", () => {
  if (!navigator.geolocation) {
    feedback.textContent = "Geolocation not supported; using default demo coordinates.";
    return;
  }
  feedback.textContent = "Fetching GPS coordinates...";
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      latInput.value = pos.coords.latitude.toFixed(4);
      lngInput.value = pos.coords.longitude.toFixed(4);
      feedback.textContent = "Live GPS coordinates locked!";
    },
    () => feedback.textContent = "GPS permission denied; keeping default demo coordinates."
  );
});

document.getElementById("sosBtn").addEventListener("click", async () => {
  const payload = {
    note: noteInput.value.trim() || "Car crash, 2 victims, heavy bleeding, passenger pinned",
    lat: parseFloat(latInput.value) || 22.5726,
    lng: parseFloat(lngInput.value) || 88.3639
  };

  if (backendOnline) {
    feedback.textContent = "Dispatching to Flask backend...";
    const res = await fetch(`${API_BASE}/alert`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    feedback.textContent = `Dispatched ${data.incident.id} to ${data.incident.hospital.name} (ETA ${data.incident.hospital.eta_min} min)!`;
    await loadIncidents();
  } else {
    feedback.textContent = "Backend not running — start backend/app.py for full live sync!";
  }
});

document.getElementById("clearBtn").addEventListener("click", async () => {
  if (backendOnline) {
    await fetch(`${API_BASE}/incidents/clear`, { method: "POST" });
    await loadIncidents();
    feedback.textContent = "Feed cleared.";
  }
});

checkBackend();
setInterval(() => { if (backendOnline) loadIncidents(); }, 4000);
