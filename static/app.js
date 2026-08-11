async function jfetch(url, opts) {
  const r = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(opts?.headers || {}) },
    ...opts,
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

function money(n) {
  return `$${Number(n).toFixed(4)}`;
}

function tierClass(target) {
  const t = (target || "").toLowerCase();
  if (t.includes("strong") || t.includes("frontier")) return "strong";
  if (t.includes("local")) return "local";
  return "lightning";
}

function renderSteps(steps) {
  const el = document.getElementById("steps");
  el.innerHTML = steps
    .map(
      (s) => `
    <div class="step-card">
      <span class="badge ${tierClass(s.target)}">${s.target}</span>
      <div class="step-body">
        <p class="content"><strong>${s.type}</strong> · ${escapeHtml(s.content)}</p>
        <p class="reason">${escapeHtml(s.reason)}${s.score != null ? ` · score ${s.score.toFixed(2)}` : ""}</p>
      </div>
      <div class="step-meta">
        ${s.tokens_in + s.tokens_out} tok<br/>
        ${(s.signals || []).join(", ") || "—"}
      </div>
    </div>`
    )
    .join("");
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function setMetrics(report) {
  document.getElementById("m-routed").textContent = money(report.routed_cost_usd);
  document.getElementById("m-frontier").textContent = money(report.frontier_only_usd);
  document.getElementById("m-save").textContent = `${report.savings_pct}%`;
  document.getElementById("m-tiers").textContent = Object.entries(report.tier_counts || {})
    .map(([k, v]) => `${k}:${v}`)
    .join(" ");
}

async function loadScenarios() {
  const list = await jfetch("/api/scenarios");
  const sel = document.getElementById("scenario");
  sel.innerHTML = list
    .map((s) => `<option value="${s.id}">${s.title} (${s.steps} steps)</option>`)
    .join("");
}

async function runSim() {
  const scenario_id = document.getElementById("scenario").value;
  const strategy = document.getElementById("strategy").value;
  const data = await jfetch("/api/simulate", {
    method: "POST",
    body: JSON.stringify({ scenario_id, strategy }),
  });
  document.getElementById("compare-table").classList.add("hidden");
  setMetrics(data.report);
  renderSteps(data.steps);
}

async function runCompare() {
  const scenario_id = document.getElementById("scenario").value;
  const data = await jfetch("/api/compare", {
    method: "POST",
    body: JSON.stringify({ scenario_id }),
  });
  const box = document.getElementById("compare-table");
  box.classList.remove("hidden");
  box.innerHTML = `
    <table>
      <thead><tr><th>Strategy</th><th>Routed</th><th>Frontier</th><th>Save %</th><th>Tiers</th></tr></thead>
      <tbody>
        ${data.rows
          .map(
            (r) => `<tr>
            <td>${escapeHtml(r.strategy)}</td>
            <td>${money(r.routed_cost_usd)}</td>
            <td>${money(r.frontier_only_usd)}</td>
            <td>${r.savings_pct}%</td>
            <td class="mono">${escapeHtml(JSON.stringify(r.tier_counts))}</td>
          </tr>`
          )
          .join("")}
      </tbody>
    </table>`;
  if (data.rows[0]) {
    setMetrics({
      routed_cost_usd: data.rows[0].routed_cost_usd,
      frontier_only_usd: data.rows[0].frontier_only_usd,
      savings_pct: data.rows[0].savings_pct,
      tier_counts: data.rows[0].tier_counts,
    });
  }
}

async function runChat() {
  const message = document.getElementById("chat-input").value.trim();
  if (!message) return;
  const out = document.getElementById("chat-out");
  out.textContent = "…";
  try {
    const data = await jfetch("/api/chat", {
      method: "POST",
      body: JSON.stringify({ message }),
    });
    out.textContent = data.offline
      ? `${data.content}\n\n→ ${data.target} (${data.model})`
      : data.content;
  } catch (e) {
    out.textContent = String(e);
  }
}

async function init() {
  try {
    const meta = await jfetch("/api/meta");
    document.getElementById("meta-hint").textContent = meta.offline
      ? `v${meta.version} · offline simulation (no API key) · upstream ${meta.upstream}`
      : `v${meta.version} · live chat enabled · upstream ${meta.upstream}`;
    await loadScenarios();
    document.getElementById("run").onclick = () => runSim().catch(alert);
    document.getElementById("compare").onclick = () => runCompare().catch(alert);
    document.getElementById("chat-btn").onclick = () => runChat();
  } catch (e) {
    document.getElementById("meta-hint").textContent = `Failed to load: ${e}`;
  }
}

init();
