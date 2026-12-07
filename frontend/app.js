const API_BASE = "http://localhost:8080/api";

async function loadAlerts() {
  try {
    const res = await fetch(`${API_BASE}/alerts`);
    const alerts = await res.json();
    const container = document.getElementById("alerts-list");

    if (alerts.length === 0) {
      container.innerHTML = "<p>No intrusions detected yet. Click 'Simulate DDoS Flow' to test.</p>";
      return;
    }

    container.innerHTML = alerts.map((a) => `
      <div class="alert-item" onclick='renderAttention(${JSON.stringify(a)})'>
        <strong>[${a.attack_type}]</strong> ${a.src_ip} &rarr; Port ${a.dst_port}
        <div style="font-size:0.8rem; color:#94a3b8;">Confidence: ${(a.confidence * 100).toFixed(1)}% | ${a.detected_at}</div>
      </div>
    `).join("");

    renderAttention(alerts[0]);
  } catch (err) {
    console.error("Failed to fetch alerts:", err);
  }
}

function renderAttention(alert) {
  document.getElementById("selected-meta").innerText =
    `Alert #${alert.alert_id} (${alert.attack_type} from ${alert.src_ip})`;
  const bars = document.getElementById("attention-bars");
  bars.innerHTML = Object.entries(alert.attention_weights).map(([feat, weight]) => `
    <div class="bar-row">
      <span class="bar-label">${feat}</span>
      <div class="bar-track">
        <div class="bar-fill" style="width: ${(weight * 100).toFixed(1)}%"></div>
      </div>
      <span>${(weight * 100).toFixed(1)}%</span>
    </div>
  `).join("");
}

async function simulateAttack() {
  await fetch(`${API_BASE}/ingest`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      src_ip: "45.33.22." + Math.floor(Math.random() * 250),
      dst_ip: "10.0.0.12",
      dst_port: 443,
      features: [0.4, 1.2, 5.2, 0.3, 0.9, 0.1]
    })
  });
  loadAlerts();
}

loadAlerts();
setInterval(loadAlerts, 5000);
