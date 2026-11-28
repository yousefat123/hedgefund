/* Fund Command Center: single-page app. Talks to app/server.py. */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const F = (v, d = 2) => Charts.fmt(v, d);
const pct = (v, d = 1) => (v == null || isNaN(v) ? "—" : `${v > 0 ? "+" : ""}${Number(v).toFixed(d)}%`);
const cls = (v) => (v == null ? "" : v >= 0 ? "up" : "down");
let offline = false;
function setOffline(v) {
  if (v === offline) return; offline = v;
  let b = $("#offline"); if (!b) { b = document.createElement("div"); b.id = "offline"; b.className = "offline"; document.body.appendChild(b); }
  b.innerHTML = location.protocol === "file:"
    ? "⚠️ You opened the HTML file directly. Start the app with <b>start.bat</b> and use <b>http://127.0.0.1:8765</b>."
    : "⚠️ Can't reach the app server. Start <b>start.bat</b> and keep its black window open, then refresh.";
  b.classList.toggle("hidden", !v);
}
async function call(u, opt) {
  try {
    const r = await fetch(u, opt); setOffline(false);
    const j = await r.json().catch(() => ({ error: `HTTP ${r.status}` }));
    if (!r.ok && !j.error) j.error = `HTTP ${r.status}`;
    return j;
  } catch (e) { setOffline(true); throw e; }
}
const api = {
  get: (u) => call(u),
  post: (u, b) => call(u, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b || {}) }),
};
let S = null; // last state
let lastNotif = 0, unread = 0, editing = false;
const NOTIF_LOG = [];

/* ---------------- labels & badges ---------------- */
const DEC = {
  "BUY": "good", "ADD": "good", "WATCH-FOR-LEVEL": "info", "HOLD": "info", "TRIM": "warn", "EXIT": "bad", "NO TRADE": "",
};
const decTag = (d) => `<span class="tag ${DEC[(d || "").toUpperCase()] ?? ""}">${esc(d || "?")}</span>`;
const FLAG = { red: ["bad", "🔴 Invalidation"], green: ["good", "🟢 Trigger hit"], yellow: ["warn", "🟡 News"], expiry: ["warn", "⏰ Expired"] };
const flagTag = (f) => (FLAG[f] ? `<span class="tag ${FLAG[f][0]}">${FLAG[f][1]}</span>` : `<span class="muted xs">—</span>`);
const statusTag = (s) => {
  const c = { HOLDING: "good", ACTIVE: "info", "WATCH-FOR-LEVEL": "info", WATCH: "info", CLOSED: "", REJECTED: "", EXPIRED: "warn",
    PENDING: "info", OPEN: "good" }[(s || "").toUpperCase()];
  return `<span class="tag ${c ?? ""}">${esc(s || "—")}</span>`;
};
const AGENTS = [["Research", "📚"], ["Police", "🚓"], ["Graphie", "📈"], ["Risk Boss", "🛡"]];

/* ---------------- privacy + portfolio filter ---------------- */
let HIDE = localStorage.getItem("hide") === "1";
const MASK = "•••••";
const money = (v, d = 0) => (HIDE ? MASK : v == null || isNaN(v) ? "—" : (v < 0 ? "−$" : "$") + Math.abs(v).toLocaleString(undefined, { minimumFractionDigits: d, maximumFractionDigits: d }));
const smoney = (v, d = 0) => (HIDE ? MASK : v == null || isNaN(v) ? "—" : (v > 0 ? "+" : v < 0 ? "−" : "") + "$" + Math.abs(v).toLocaleString(undefined, { minimumFractionDigits: d, maximumFractionDigits: d }));
const qty = (v) => (HIDE ? "•••" : v == null ? "—" : Number(v).toLocaleString(undefined, { maximumFractionDigits: 4 }));
function paintHide() { $("#hide-btn").textContent = HIDE ? "🙈" : "👁"; $("#hide-btn").title = HIDE ? "Amounts hidden: click to show" : "Click to hide amounts"; }
function loadPF() { try { return { excluded: [], unvested: false, ...JSON.parse(localStorage.getItem("pf") || "{}") }; } catch (e) { return { excluded: [], unvested: false }; } }
let PF = loadPF();
const savePF = () => localStorage.setItem("pf", JSON.stringify(PF));
/* Portfolio math on the lots, honoring the filter: excluded tickers out; unvested RSUs only if toggled on. */
function portfolio() {
  const lots = (S.lots || []).map((l) => ({ ...l, px: l.price?.close ?? null, value: l.value ?? (l.price?.close != null && l.shares ? l.price.close * l.shares : null) }));
  const counted = lots.filter((l) => !PF.excluded.includes(l.ticker) && (l.sellable || PF.unvested));
  const total = counted.reduce((a, l) => a + (l.value || 0), 0);
  const byT = {};
  counted.forEach((l) => { const b = (byT[l.ticker] ||= { ticker: l.ticker, value: 0, day: 0, dayKnown: false, sleeve: l.sleeve, chg: l.price?.chg_pct ?? null });
    b.value += l.value || 0; if (l.price?.chg_pct != null && l.value) { b.day += l.value - l.value / (1 + l.price.chg_pct / 100); b.dayKnown = true; } });
  const tickers = Object.values(byT).map((b) => ({ ...b, w: total ? (b.value / total) * 100 : 0 })).sort((a, b) => b.value - a.value);
  const day = tickers.filter((t) => t.dayKnown).reduce((a, t) => a + t.day, 0);
  const sleeves = {}; counted.forEach((l) => (sleeves[l.sleeve || "unassigned"] = (sleeves[l.sleeve || "unassigned"] || 0) + (l.value || 0)));
  const unvested = lots.filter((l) => !l.sellable).reduce((a, l) => a + (l.value || 0), 0);
  return { lots, counted, total, tickers, day, dayKnown: tickers.some((t) => t.dayKnown), sleeves, unvested };
}

/* ---------------- shell ---------------- */
function setTheme(t) { document.documentElement.dataset.theme = t; localStorage.setItem("theme", t); }
setTheme(localStorage.getItem("theme") || "dark");
$("#theme-btn").onclick = () => { setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark"); render(); };
paintHide();
$("#hide-btn").onclick = () => { HIDE = !HIDE; localStorage.setItem("hide", HIDE ? "1" : "0"); paintHide(); render(); };
$("#bell-btn").onclick = () => { $("#drawer").classList.toggle("hidden"); unread = 0; paintBell(); paintDrawer(); };
$("#drawer-x").onclick = () => $("#drawer").classList.add("hidden");
$("#quick-btn").onclick = () => quickRun();
$("#sync-btn").onclick = async () => { $("#sync-btn").disabled = true; const r = await api.post("/api/git", { action: "pull" }); $("#sync-btn").disabled = false; toast(r.ok ? "good" : "warn", r.ok ? "Synced" : "Sync skipped", r.out || ""); refresh(); };
$("#modal").onclick = (e) => { if (e.target.id === "modal") closeModal(); };
setInterval(() => { $("#clock").textContent = new Date().toLocaleString([], { weekday: "short", hour: "2-digit", minute: "2-digit" }) + " · NY " + new Date().toLocaleTimeString("en-US", { timeZone: "America/New_York", hour: "2-digit", minute: "2-digit" }); }, 1000);

function toast(level, title, text = "", link = "") {
  const t = document.createElement("div");
  t.className = `toast ${level}`;
  t.innerHTML = `<b>${esc(title)}</b>${text ? `<span>${esc(text)}</span>` : ""}`;
  t.onclick = () => { if (link) location.hash = link; t.remove(); };
  $("#toasts").appendChild(t);
  setTimeout(() => t.remove(), 9000);
}
function paintBell() { const b = $("#bell-n"); b.textContent = unread; b.classList.toggle("hidden", !unread); }
function paintDrawer() {
  $("#drawer-list").innerHTML = NOTIF_LOG.slice().reverse().map((n) =>
    `<div class="nitem ${n.level}" onclick="location.hash='${n.link || "#/activity"}'"><small>${n.ts.slice(11, 16)}</small><b>${esc(n.title)}</b><div class="muted sm" style="white-space:pre-line">${esc(n.text)}</div></div>`).join("") || '<div class="empty">Nothing yet</div>';
}
async function pollNotifs() {
  try {
    const list = await api.get(`/api/notifs?since=${lastNotif}`);
    for (const n of list) {
      lastNotif = Math.max(lastNotif, n.id); NOTIF_LOG.push(n); unread++;
      toast(n.level, n.title, n.text, n.link);
      if (S?.settings?.desktop_notifications && "Notification" in window && Notification.permission === "granted" && document.hidden) {
        new Notification(n.title, { body: n.text });
      }
    }
    if (list.length) { paintBell(); paintDrawer(); refresh(); }
  } catch (e) { /* server restarting */ }
}
if ("Notification" in window && Notification.permission === "default") setTimeout(() => Notification.requestPermission(), 3000);

function openModal(html) { $("#modal-c").innerHTML = html; $("#modal").classList.remove("hidden"); }
function closeModal() { $("#modal").classList.add("hidden"); }

/* ---------------- data ---------------- */
async function refresh() {
  try { S = await api.get("/api/state"); } catch (e) { return; }
  if (S.error) { toast("bad", "Server error", S.error); return; }
  const running = S.jobs.find((j) => j.status === "running");
  const queued = S.jobs.filter((j) => j.status === "queued").length;
  const pill = $("#runner-pill");
  pill.className = "pill " + (running ? "run" : "idle");
  pill.innerHTML = running ? `● Running: ${esc(running.kind)}${queued ? ` (+${queued})` : ""}` : "● Idle";
  pill.onclick = running ? () => (location.hash = `#/run/${running.id}`) : null;
  $("#sync-info").textContent = S.git.last_commit ? `Last: ${S.git.last_commit}` : "";
  // Re-render live pages; leave chart/report/editor pages alone unless a run finished.
  const [page] = route();
  const sig = S.jobs.map((j) => j.id + j.status).join("|") + (page === "run" ? "" : S.activity[0]?.hash);
  const live = ["", "portfolio", "watchlist", "decisions", "paper", "trades", "activity", "scan"].includes(page);
  const ae = document.activeElement, typing = ae && ["INPUT", "TEXTAREA", "SELECT"].includes(ae.tagName);
  const dialog = !$("#modal").classList.contains("hidden");
  if (typing || dialog) { refresh.sig = refresh.sig; return; }
  if (!editing && (live || (sig !== refresh.sig && page !== "file" && page !== "setup") || !refresh.done)) render();
  refresh.sig = sig; refresh.done = true;
}
setInterval(refresh, 20000);
setInterval(pollNotifs, 4000);

/* ---------------- router ---------------- */
document.addEventListener("keydown", (e) => { if (e.key === "Escape") { closeModal(); $("#drawer").classList.add("hidden"); } });
window.addEventListener("hashchange", () => { editing = false; closeModal(); if (streamES) { streamES.close(); streamES = null; } render(); });
function route() { const h = location.hash.replace(/^#\/?/, ""); const [p, ...rest] = h.split("/"); return [p || "", rest.join("/")]; }
function render() {
  if (!S) return;
  const [page, arg] = route();
  $$("#nav a").forEach((a) => a.classList.toggle("on", a.dataset.r === page || (page === "ticker" && a.dataset.r === "watchlist") || (page === "decision" && a.dataset.r === "decisions")));
  const views = { "": vDashboard, run: vRun, scan: vScan, watchlist: vWatchlist, ticker: vTicker, decisions: vDecisions, decision: vDecision,
    paper: vPaper, trades: vTrades, portfolio: vPortfolio, activity: vActivity, setup: vSetup, file: vFile };
  (views[page] || vDashboard)(arg);
}
const setView = (title, html) => { $("#crumb").innerHTML = title; $("#view").innerHTML = html; };

/* ---------------- helpers ---------------- */
function lastPrice(t) {
  const w = S.watchlist.find((x) => x.ticker === t), h = S.holdings.find((x) => x.ticker === t);
  return (w && w.price) || (h && h.price) || null;
}
function openPlans() {
  const seen = new Set(), out = [];
  for (const d of S.decisions) {
    if (seen.has(d.ticker)) continue; seen.add(d.ticker);
    if (d.plan && d.plan.trigger != null && ["BUY", "ADD", "WATCH-FOR-LEVEL"].includes((d.decision || "").toUpperCase())) {
      const p = lastPrice(d.ticker), expired = d.plan.expiry && d.plan.expiry < S.today;
      out.push({ ...d, price: p, dist: p ? (d.plan.trigger / p.close - 1) * 100 : null, expired });
    }
  }
  return out.sort((a, b) => Math.abs(a.dist ?? 999) - Math.abs(b.dist ?? 999));
}
function needsYou() {
  const items = [];
  if (!S.claude_found) items.push({ level: "bad", t: "Claude Code not found", s: "Install it, then restart the app: irm https://claude.ai/install.ps1 | iex", link: "#/setup" });
  if (S.unfinished_run) items.push({ level: "warn", t: "Unfinished run waiting", s: "A run stopped mid-way (maybe a usage limit). Resume it.", link: "#/run", act: "resume" });
  S.watchlist.filter((w) => FLAG[w.flag]).forEach((w) => items.push({ level: FLAG[w.flag][0], t: `${w.ticker}: ${FLAG[w.flag][1]}`, s: w.one_line, link: `#/ticker/${w.ticker}` }));
  openPlans().filter((p) => p.dist != null && Math.abs(p.dist) <= 3 && !p.expired).forEach((p) => items.push({ level: "good", t: `${p.ticker} near trigger (${pct(p.dist)})`, s: p.plan.trigger_text || `trigger ${p.plan.trigger}`, link: `#/ticker/${p.ticker}` }));
  S.watchlist.filter((w) => w.next_review && w.next_review <= S.today && w.status !== "CLOSED").forEach((w) => items.push({ level: "info", t: `${w.ticker}: review due`, s: `Due ${w.next_review}`, link: `#/ticker/${w.ticker}` }));
  return items;
}
function md(src) {
  const lines = String(src || "").replace(/^---[\s\S]*?\n---\n/, "").split("\n");
  let out = "", inTable = false, inList = false, inCode = false;
  const inline = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\[\[([^\]]+)\]\]/g, (m, p) => `<a href="#/file/${encodeURIComponent(p.endsWith(".md") ? p : p + ".md")}">${esc(p)}</a>`)
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, (m, t, u) => /^https?:/.test(u) ? `<a href="${u}" target="_blank">${t}</a>` : `<a href="#/file/${encodeURIComponent(u)}">${t}</a>`);
  for (const l of lines) {
    if (l.startsWith("```")) { out += inCode ? "</pre>" : "<pre class='mono'>"; inCode = !inCode; continue; }
    if (inCode) { out += esc(l) + "\n"; continue; }
    if (/^\|/.test(l)) {
      if (/^\|[\s:|-]+\|$/.test(l.trim())) continue;
      const cells = l.trim().replace(/^\||\|$/g, "").split("|").map((c) => inline(c.trim()));
      if (!inTable) { out += "<table><tr>" + cells.map((c) => `<th>${c}</th>`).join("") + "</tr>"; inTable = true; } else out += "<tr>" + cells.map((c) => `<td>${c}</td>`).join("") + "</tr>";
      continue;
    } else if (inTable) { out += "</table>"; inTable = false; }
    if (/^\s*[-*] /.test(l)) { if (!inList) { out += "<ul>"; inList = true; } out += `<li>${inline(l.replace(/^\s*[-*] (\[[ x]\] )?/, ""))}</li>`; continue; }
    else if (inList) { out += "</ul>"; inList = false; }
    const h = l.match(/^(#{1,4}) (.*)/);
    if (h) out += `<h${h[1].length}>${inline(h[2])}</h${h[1].length}>`;
    else if (l.startsWith(">")) out += `<blockquote>${inline(l.replace(/^>\s?/, ""))}</blockquote>`;
    else if (l.trim()) out += `<p>${inline(l)}</p>`;
  }
  return out + (inTable ? "</table>" : "") + (inList ? "</ul>" : "");
}
const empty = (title, sub, btn = "") => `<div class="empty"><b>${title}</b>${sub}${btn ? `<div style="margin-top:12px">${btn}</div>` : ""}</div>`;

/* ---------------- runs ---------------- */
const KINDS = {
  scan: { i: "✦", t: "Find opportunities", d: "Scan the universe for cheap quality + buy setups. Deep-dives the best 1–2.", f: ["focus"] },
  idea: { i: "🔬", t: "Analyze a stock", d: "Full pipeline on one ticker: Research → Police → Graphie → Risk Boss → memo.", f: ["ticker", "intent"] },
  review: { i: "◉", t: "Review watchlist", d: "Re-check theses, triggers, stops, expiries and news.", f: ["ticker?"] },
  weekly: { i: "🗓", t: "Weekly memo", d: "Portfolio risk, self-audit, earnings calendar, next week's focus.", f: [] },
  chart: { i: "📈", t: "Chart only (Graphie)", d: "TA Desk read: levels, vetoes, trigger + expiry.", f: ["ticker", "intent"] },
  fa: { i: "📚", t: "Fundamentals only", d: "FA Desk: score, vetoes, reverse DCF, scenarios.", f: ["ticker"] },
  test: { i: "🧪", t: "Backtest a rule", d: "Tester runs a rule on real data (in/out of sample, costs).", f: ["focus"] },
  ask: { i: "💬", t: "Ask Big Boss", d: "Free-form instruction to the fund.", f: ["focus"] },
  resume: { i: "⏯", t: "Resume", d: "Continue a run that stopped (e.g. usage limit).", f: [] },
};
function runForm(kind, preset = {}) {
  const k = KINDS[kind];
  const fields = k.f.map((f) => {
    if (f.startsWith("ticker")) return `<label>Ticker ${f.endsWith("?") ? "(optional)" : ""}<input id="f-ticker" value="${esc(preset.ticker || "")}" placeholder="e.g. NVDA" style="text-transform:uppercase"></label>`;
    if (f === "intent") return `<label>Intent<select id="f-intent">${["buy", "add", "review-held"].map((x) => `<option ${preset.intent === x ? "selected" : ""}>${x}</option>`).join("")}</select></label>`;
    if (f === "focus") return `<label>${kind === "ask" ? "Instruction" : kind === "test" ? "Rule to test" : "Focus (optional)"}<input id="f-focus" value="${esc(preset.focus || "")}" placeholder="${kind === "scan" ? "e.g. semis, cheap quality, pullbacks" : kind === "test" ? "buy pullbacks to the 50 SMA in uptrends, NVDA AMD MU, 2018–2026" : "What should the fund do?"}"></label>`;
    return "";
  }).join("");
  openModal(`<div class="form"><div class="spread"><h2 style="margin:0">${k.i} ${k.t}</h2><button class="ghost sm" onclick="closeModal()">✕</button></div>
    <div class="muted sm">${k.d}</div>${fields}
    <div class="muted xs">Runs headless with Claude Code on your subscription. One run at a time; others queue. Default is NO TRADE. Long only.</div>
    <div class="row" style="justify-content:flex-end"><button onclick="closeModal()">Cancel</button><button class="primary" id="f-go">▶ Run</button></div></div>`);
  setTimeout(() => ($("#f-ticker") || $("#f-focus"))?.focus(), 50);
  const go = async () => {
    const args = { ticker: $("#f-ticker")?.value.trim().toUpperCase(), intent: $("#f-intent")?.value, focus: $("#f-focus")?.value.trim() };
    if (k.f.includes("ticker") && !args.ticker) return toast("warn", "Ticker needed", "Type a ticker, e.g. AMD");
    if (kind === "ask" && !args.focus) return toast("warn", "Write an instruction");
    const btn = $("#f-go"); btn.disabled = true; btn.textContent = "Starting…";
    const j = await startRun(kind, args);
    btn.disabled = false; btn.textContent = "▶ Run";
    if (j) { closeModal(); location.hash = `#/run/${j.id}`; }
  };
  $("#f-go").onclick = go;
  $$("#modal input").forEach((i) => i.addEventListener("keydown", (e) => { if (e.key === "Enter") go(); }));
}
async function startRun(kind, args = {}) {
  if (S && !S.claude_found) { toast("bad", "Claude Code not found", "Install it, open a new terminal, run `claude` once to log in, then restart the app.", "#/setup"); return null; }
  let j;
  try { j = await api.post("/api/run", { kind, args }); } catch (e) { toast("bad", "App server not reachable", "Start start.bat and keep its window open."); return null; }
  if (j.error) { toast("bad", "Couldn't start", j.error); return null; }
  toast("info", `▶ Started: ${KINDS[kind]?.t || kind}`, "Watch it live in the Run Center.", `#/run/${j.id}`);
  await refresh(); return j;
}
function quickRun() {
  openModal(`<div class="form"><div class="spread"><h2 style="margin:0">▶ Quick run</h2><button class="ghost sm" onclick="closeModal()">✕</button></div>
  <div class="launch">${Object.entries(KINDS).map(([k, v]) => `<div class="lcard" onclick="runForm('${k}')"><div class="i">${v.i}</div><b>${v.t}</b><p>${v.d}</p></div>`).join("")}</div></div>`);
}
window.runForm = runForm; window.closeModal = closeModal; window.startRun = startRun;

let streamES = null;
function attachStream(jobId) {
  if (streamES) streamES.close();
  const log = $("#log"); if (!log) return;
  const stages = {};
  const paintStage = (agent, state) => { stages[agent] = state; $$(".stage").forEach((s) => { s.className = "stage " + (stages[s.dataset.a] || ""); }); };
  const add = (ev) => {
    if (ev.kind === "agent") paintStage(ev.agent, "active");
    if (ev.kind === "agent_done") paintStage(ev.agent, "done");
    if (ev.kind === "end") { refresh(); $("#stop-btn")?.remove(); $("#job-status").innerHTML = statusTag(ev.status.toUpperCase()); return; }
    const icon = { info: "ℹ️", text: "💬", tool: ev.icon || "🔧", agent: "🧑‍💼", agent_done: "✅", result: ev.error ? "⚠️" : "🏁", error: "⛔", warn: "⚠️", raw: "·" }[ev.kind] || "·";
    let body = "";
    if (ev.kind === "agent") body = `<b>${esc(ev.agent)}</b> started · <span class="muted">${esc(ev.text)}</span>`;
    else if (ev.kind === "agent_done") body = `<b>${esc(ev.agent)}</b> finished`;
    else if (ev.kind === "tool") body = `<span class="who">${esc(ev.who || "")}</span><b>${esc(ev.tool)}</b> <span class="muted">${esc(ev.text)}</span>`;
    else if (ev.kind === "text") body = `<span class="who">${esc(ev.who || "")}</span>${esc(ev.text)}`;
    else if (ev.kind === "result") body = `<div class="md">${md(ev.text)}</div>`;
    else body = esc(ev.text);
    const d = document.createElement("div");
    d.className = `ev ${ev.kind}${ev.kind === "result" && ev.error ? " err" : ""}`;
    d.innerHTML = `<span class="t">${ev.t || ""}</span><span>${icon}</span><div class="body">${body}</div>`;
    const atBottom = log.scrollTop + log.clientHeight >= log.scrollHeight - 40;
    log.appendChild(d); if (atBottom) log.scrollTop = log.scrollHeight;
  };
  const job = S.jobs.find((j) => j.id === jobId);
  if (job && (job.status === "running" || job.status === "queued")) {
    streamES = new EventSource(`/api/jobs/${jobId}/stream`);
    streamES.onmessage = (m) => add(JSON.parse(m.data));
    streamES.onerror = () => streamES.close();
  } else {
    api.get(`/api/jobs/${jobId}`).then((j) => (j.log || []).forEach(add));
  }
}

/* ================= VIEWS ================= */
function vDashboard() {
  const plans = openPlans(), needs = needsYou(), eq = S.paper.equity, st = eq.stats || {};
  const pend = S.paper.rows.filter((r) => r.status === "PENDING").length, open = S.paper.rows.filter((r) => r.status === "OPEN").length;
  const flags = S.watchlist.filter((w) => FLAG[w.flag]).length;
  const scan = S.scan;
  setView("Dashboard", `
  ${!S.claude_found ? `<div class="warnbox">⚠️ <b>Claude Code isn't installed or not on PATH.</b> Agent buttons won't work until it is. In PowerShell: <code>irm https://claude.ai/install.ps1 | iex</code>, then restart the app.</div>` : ""}
  <div class="grid g4">
    <div class="card kpi"><div class="l">Needs you</div><div class="v ${needs.length ? "down" : ""}">${needs.length}</div><div class="s">${flags} flag(s) · ${needs.length - flags} other</div></div>
    <div class="card kpi"><div class="l">Open buy plans</div><div class="v">${plans.filter((p) => !p.expired).length}</div><div class="s">${pend} pending · ${open} open (paper)</div></div>
    <div class="card kpi"><div class="l">Paper fund</div><div class="v ${cls(st.fund_return_pct)}">${pct(st.fund_return_pct)}</div><div class="s">QQQ ${pct(st.qqq_return_pct)} · SPY ${pct(st.spy_return_pct)}${st.since ? ` · since ${st.since}` : ""}</div></div>
    ${(() => { const P = portfolio(); return `<div class="card kpi" style="cursor:pointer" onclick="location.hash='#/portfolio'"><div class="l">Portfolio${PF.excluded.length || PF.unvested ? " (filtered)" : ""}</div><div class="v">${money(P.total)}</div><div class="s">${P.dayKnown ? `<span class="${cls(P.day)}">${smoney(P.day)}</span> last session · ` : ""}${P.tickers.length} positions</div></div>`; })()}
  </div>
  <div class="grid g21" style="margin-top:16px">
    <div class="card"><div class="spread"><h2>⚡ Needs you</h2><button class="sm" onclick="startRun('review')">◉ Review now</button></div>
      ${needs.length ? `<div class="feed">${needs.map((n) => `<div class="it" style="cursor:pointer" onclick="location.hash='${n.link}'"><span class="tag ${n.level}">${n.level === "bad" ? "Action" : n.level === "good" ? "Opportunity" : n.level === "warn" ? "Check" : "Info"}</span><div><b>${esc(n.t)}</b><div class="muted sm">${esc(n.s || "")}</div></div></div>`).join("")}</div>`
        : empty("All quiet", "No flags, no triggers near, no reviews due.")}
    </div>
    <div class="card"><h2>▶ Launch</h2><div class="grid" style="gap:8px">
      <button class="primary" onclick="runForm('scan')">✦ Find opportunities</button>
      <button onclick="runForm('idea')">🔬 Analyze a stock</button>
      <button onclick="startRun('review')">◉ Review watchlist</button>
      <button onclick="startRun('weekly')">🗓 Weekly memo</button>
      ${S.unfinished_run ? `<button class="danger" onclick="startRun('resume')">⏯ Resume unfinished run</button>` : ""}
    </div></div>
  </div>
  <div class="card flush" style="margin-top:16px"><h2>🎯 Open buy plans</h2>
    ${plans.length ? `<table><thead><tr><th>Ticker</th><th>Decision</th><th class="num">Last</th><th class="num">Trigger</th><th class="num">Distance</th><th class="num">Stop</th><th class="num">T1</th><th class="num">R:R</th><th>Expiry</th><th></th></tr></thead><tbody>
      ${plans.map((p) => `<tr class="click" onclick="location.hash='#/decision/${encodeURIComponent(p.file)}'"><td class="tk">${p.ticker}</td><td>${decTag(p.decision)}</td>
      <td class="num">${p.price ? F(p.price.close) : "—"}</td><td class="num">${F(p.plan.trigger)}</td><td class="num dist ${Math.abs(p.dist ?? 99) <= 3 ? "up" : ""}">${pct(p.dist)}</td>
      <td class="num">${F(p.plan.stop)}</td><td class="num">${F(p.plan.t1)}</td><td class="num">${p.plan.rr ?? "—"}</td><td>${p.expired ? '<span class="tag warn">expired</span>' : esc(p.plan.expiry || "—")}</td>
      <td><button class="sm" onclick="event.stopPropagation();logTrade({ticker:'${p.ticker}',action:'BUY',price:'${p.plan.trigger}',decision_file:'${p.file}'})">✓ I bought</button></td></tr>`).join("")}</tbody></table>`
      : `<div style="padding:0 18px 18px">${empty("No buy plans yet", "Run a scan or analyze a stock. Plans with a trigger show up here with live distance to the trigger.", `<button class="primary" onclick="runForm('scan')">✦ Find opportunities</button>`)}</div>`}
  </div>
  <div class="grid g2" style="margin-top:16px">
    <div class="card"><div class="spread"><h2>◔ Paper fund vs. market</h2><a href="#/paper" class="sm">Details →</a></div><div id="dash-eq"></div></div>
    <div class="card flush"><div class="spread" style="padding:16px 18px 0"><h2>✦ Latest scan${scan ? ` · ${esc(scan.date)}` : ""}</h2><a href="#/scan" class="sm">All →</a></div>
      ${scan && scan.shortlist?.length ? `<table><tbody>${scan.shortlist.slice(0, 5).map((s) => `<tr class="click" onclick="location.hash='#/ticker/${s.ticker}'"><td class="tk">${s.ticker}</td><td><span class="tag info">${s.lens === "A" ? "Quality on sale" : s.lens === "B" ? "Buy setup" : "Both"}</span></td><td class="muted sm">${esc(s.why || "")}</td></tr>`).join("")}</tbody></table>`
        : `<div style="padding:0 18px 18px">${empty("No scan yet", "The scan looks for long-only opportunities in your universe.")}</div>`}
    </div>
  </div>
  <div class="grid g2" style="margin-top:16px">
    <div class="card flush"><div class="spread" style="padding:16px 18px 0"><h2>⚖ Latest decisions</h2><a href="#/decisions" class="sm">All →</a></div>${decisionsTable(S.decisions.slice(0, 6))}</div>
    <div class="card"><div class="spread"><h2>≋ Activity</h2><a href="#/activity" class="sm">All →</a></div>
      <div class="feed">${S.activity.slice(0, 8).map((a) => `<div class="it"><span class="muted xs">${esc(a.when)}</span><span class="sm">${esc(a.msg)}</span></div>`).join("")}</div></div>
  </div>`);
  equityChart($("#dash-eq"), 220);
}
function decisionsTable(list) {
  if (!list.length) return `<div style="padding:0 18px 18px">${empty("No decisions yet", "Every analysis ends in a memo, including NO TRADE.")}</div>`;
  return `<table><thead><tr><th>Date</th><th>Ticker</th><th>Decision</th><th>Decided by</th><th>Why</th></tr></thead><tbody>${list.map((d) =>
    `<tr class="click" onclick="location.hash='#/decision/${encodeURIComponent(d.file)}'"><td class="muted">${esc(d.date)}</td><td class="tk">${esc(d.ticker)}</td><td>${decTag(d.decision)}</td><td class="muted sm">${esc(d.decided_by_gate || "")}</td><td class="sm">${esc(d.one_line || "")}</td></tr>`).join("")}</tbody></table>`;
}
function equityChart(host, h = 300) {
  const eq = S.paper.equity;
  if (!eq.dates?.length) { host.innerHTML = empty("No paper trades filled yet", "Every BUY the fund recommends becomes a paper trade. Once one fills, its result vs QQQ and SPY is drawn here."); return; }
  const colors = { "Paper fund": "--series-1", QQQ: "--series-2", SPY: "--series-3" };
  host.innerHTML = `<div class="legend">${Object.keys(eq.series).map((k) => `<span><i style="background:var(${colors[k] || "--series-4"})"></i>${k}</span>`).join("")}</div><div class="c"></div>`;
  Charts.lineChart($(".c", host), { dates: eq.dates, height: h, series: Object.entries(eq.series).map(([k, v]) => ({ name: k, values: v, color: colors[k] || "--series-4" })),
    hlines: [{ y: 100, label: "start", color: "--text-muted", dash: "2 4" }], tipfmt: (v) => (v == null ? "—" : (v - 100).toFixed(2) + "%"), yfmt: (v) => (v - 100).toFixed(0) + "%" });
}

function vRun(jobId) {
  const jobs = S.jobs.length ? S.jobs : [];
  const cur = jobId ? (S.jobs.find((j) => j.id === jobId) || S.past_jobs.find((j) => j.id === jobId)) : (S.jobs.find((j) => j.status === "running") || S.jobs[0]);
  const id = cur?.id;
  setView("Run Center", `
  <div class="launch">${Object.entries(KINDS).map(([k, v]) => `<div class="lcard" onclick="runForm('${k}')"><div class="i">${v.i}</div><b>${v.t}</b><p>${v.d}</p></div>`).join("")}</div>
  <div class="grid g21" style="margin-top:16px">
    <div class="card">${cur ? `
      <div class="spread"><h2>${esc(KINDS[cur.kind]?.t || cur.kind)} ${cur.args?.ticker ? `· ${esc(cur.args.ticker)}` : ""} <span id="job-status">${statusTag((cur.status || "").toUpperCase())}</span></h2>
        <div class="row">${cur.cost_usd != null ? `<span class="muted xs">≈ $${Number(cur.cost_usd).toFixed(2)} of subscription usage (estimate)</span>` : ""}
        ${["running", "queued"].includes(cur.status) ? `<button class="danger sm" id="stop-btn">■ Stop</button>` : ""}</div></div>
      <div class="pipeline">${AGENTS.map(([a, i]) => `<div class="stage" data-a="${a}"><b>${i} ${a}</b>${{ Research: "fundamentals", Police: "red team", Graphie: "technicals", "Risk Boss": "size & limits" }[a]}</div>`).join("")}</div>
      <div class="log" id="log"></div>` : empty("No runs yet", "Pick an action above. You'll see every agent, search and file live here.")}
    </div>
    <div class="card flush"><h2>History</h2><table><tbody>${[...jobs, ...S.past_jobs.filter((p) => !S.jobs.find((j) => j.id === p.id))].slice(0, 25).map((j) =>
      `<tr class="click" onclick="location.hash='#/run/${j.id}'"><td>${statusTag((j.status || "").toUpperCase())}</td><td><b>${esc(KINDS[j.kind]?.t || j.kind)}</b> ${esc(j.args?.ticker || "")}<div class="muted xs">${esc((j.started || "").replace("T", " "))}</div></td></tr>`).join("") || `<tr><td class="muted">—</td></tr>`}</tbody></table></div>
  </div>`);
  if (id) {
    attachStream(id);
    $("#stop-btn") && ($("#stop-btn").onclick = async () => { await api.post(`/api/jobs/${id}/stop`); toast("warn", "Stopping run…"); });
  }
}

function vScan() {
  const s = S.scan;
  setView("Opportunities", `
  <div class="spread" style="margin-bottom:14px"><div class="muted">Long-only hunt through ${Object.values(S.universe).flat().length} tickers in your universe.</div>
    <div class="row"><button onclick="location.hash='#/setup/universe'">Edit universe</button><button class="primary" onclick="runForm('scan')">✦ Run scan</button></div></div>
  ${s ? `<div class="grid g4" style="margin-bottom:16px">
      <div class="card kpi"><div class="l">Scan date</div><div class="v" style="font-size:20px">${esc(s.date)}</div><div class="s">${esc(s.asof || "")}</div></div>
      <div class="card kpi"><div class="l">Screened</div><div class="v">${s.screened ?? "—"}</div></div>
      <div class="card kpi"><div class="l">Shortlist</div><div class="v">${s.shortlist?.length || 0}</div></div>
      <div class="card kpi"><div class="l">Deep-dived</div><div class="v">${(s.shortlist || []).filter((x) => x.deep_dived).length}</div></div></div>
    <div class="card flush"><table><thead><tr><th>Ticker</th><th>Lens</th><th class="num">Price</th><th class="num">Off high</th><th class="num">Fwd P/E vs 5y</th><th>Trend</th><th>Why</th><th>Main risk</th><th></th></tr></thead><tbody>
    ${(s.shortlist || []).map((x) => `<tr class="click" onclick="location.hash='#/ticker/${x.ticker}'"><td class="tk">${x.ticker}</td><td><span class="tag info">${x.lens === "A" ? "Quality on sale" : x.lens === "B" ? "Buy setup" : "Both"}</span></td>
      <td class="num">${F(x.price)}</td><td class="num ${cls(x.off_high_pct)}">${pct(x.off_high_pct, 0)}</td><td class="num ${x.fpe_vs_median_pct < 0 ? "up" : ""}">${pct(x.fpe_vs_median_pct, 0)}</td>
      <td>${x.above_rising_200 ? '<span class="tag good">↗ above rising 200</span>' : '<span class="tag">—</span>'}</td><td class="sm">${esc(x.why || "")}</td><td class="sm muted">${esc(x.risk || "")}</td>
      <td>${x.deep_dived ? '<span class="tag good">memo</span>' : `<button class="sm" onclick="event.stopPropagation();startRun('idea',{ticker:'${x.ticker}',intent:'buy'})">🔬 Analyze</button>`}</td></tr>`).join("")}</tbody></table></div>`
    : `<div class="card">${empty("No scan yet", "A scan screens your whole universe through two lenses (quality on sale, buy setups), shortlists 5 and runs the full team on the best 1–2.", `<button class="primary" onclick="runForm('scan')">✦ Run first scan</button>`)}</div>`}`);
}

function vWatchlist() {
  const rows = [...S.watchlist].sort((a, b) => (FLAG[b.flag] ? 1 : 0) - (FLAG[a.flag] ? 1 : 0));
  setView("Watchlist", `
  <div class="spread" style="margin-bottom:14px"><div class="row"><input id="add-t" placeholder="Add ticker…" style="width:160px;text-transform:uppercase"><button onclick="addTicker()">＋ Analyze</button></div>
    <button class="primary" onclick="startRun('review')">◉ Review all</button></div>
  <div class="grid g2" style="margin-bottom:16px">
    <div class="card flush"><div class="spread" style="padding:16px 18px 0"><h2>💼 Holdings</h2><a class="sm" href="#/portfolio">Portfolio →</a></div><table><thead><tr><th>Ticker</th><th>Sleeve</th><th class="num">Sellable sh.</th><th class="num">Last</th><th class="num">P/L</th><th class="num">Day</th></tr></thead><tbody>
    ${S.holdings.map((h) => { const p = h.price; const pl = p && h.avg_cost ? (p.close / h.avg_cost - 1) * 100 : null;
      return `<tr class="click" onclick="location.hash='#/ticker/${h.ticker}'"><td class="tk">${h.ticker}</td><td>${esc(h.sleeve)}</td><td class="num">${qty(h.sellable_shares)}${h.shares !== h.sellable_shares ? ` <span class="muted xs">/ ${qty(h.shares)}</span>` : ""}</td><td class="num">${p ? F(p.close) : "—"}</td><td class="num ${cls(pl)}">${pct(pl)}</td><td class="num ${cls(p?.chg_pct)}">${pct(p?.chg_pct, 2)}</td></tr>`; }).join("")}</tbody></table></div>
    <div class="card"><h2>Benchmarks</h2>${Object.entries(S.benchmarks).map(([b, p]) => `<div class="spread" style="padding:6px 0"><b>${b}</b><span>${p ? F(p.close) : "—"} <span class="${cls(p?.chg_pct)}">${pct(p?.chg_pct, 2)}</span></span></div>`).join("")}
      <div class="muted xs" style="margin-top:8px">Prices refresh automatically (Setup → App). Last close shown.</div></div>
  </div>
  <div class="card flush"><h2>◉ Watchlist</h2>${rows.length ? `<table><thead><tr><th>Ticker</th><th>Status</th><th>Flag</th><th>Sleeve</th><th class="num">Last</th><th>Next review</th><th>Next earnings</th><th>View</th></tr></thead><tbody>
  ${rows.map((w) => `<tr class="click" onclick="location.hash='#/ticker/${w.ticker}'"><td class="tk">${w.ticker}</td><td>${statusTag(w.status)}</td><td>${flagTag(w.flag)}</td><td>${esc(w.sleeve || "")}</td>
   <td class="num">${w.price ? F(w.price.close) : "—"}</td><td class="${w.next_review && w.next_review <= S.today ? "down" : ""}">${esc(w.next_review || "—")}</td><td class="muted">${esc(w.next_earnings || "—")}</td><td class="sm">${esc(w.one_line || "")}</td></tr>`).join("")}</tbody></table>`
    : `<div style="padding:0 18px 18px">${empty("Watchlist is empty", "Analyzed tickers land here with their levels, flags and review dates.")}</div>`}</div>`);
}
window.addTicker = () => { const t = $("#add-t").value.trim().toUpperCase(); if (t) runForm("idea", { ticker: t, intent: "buy" }); };

async function vTicker(t) {
  t = (t || "").toUpperCase();
  const w = S.watchlist.find((x) => x.ticker === t), h = S.holdings.find((x) => x.ticker === t);
  const decs = S.decisions.filter((d) => d.ticker === t);
  const latest = decs[0], plan = latest?.plan || {}, price = lastPrice(t);
  setView(`<a href="#/watchlist">Watchlist</a> / ${t}`, `
  <div class="card"><div class="hero"><div class="big">${t}</div>${price ? `<div><div style="font-size:22px;font-weight:650">${F(price.close)}</div><div class="${cls(price.chg_pct)} sm">${pct(price.chg_pct, 2)} · ${price.date}</div></div>` : ""}
    ${w ? statusTag(w.status) : ""} ${w ? flagTag(w.flag) : ""} ${h ? `<span class="tag good">Holding · ${esc(h.sleeve)}</span>` : ""} ${latest ? decTag(latest.decision) : ""}
    <div class="row" style="margin-left:auto"><button class="primary" onclick="runForm('idea',{ticker:'${t}',intent:'${h ? "review-held" : "buy"}'})">🔬 Full analysis</button>
    <button onclick="runForm('chart',{ticker:'${t}'})">📈 Chart</button><button onclick="runForm('fa',{ticker:'${t}'})">📚 FA</button>
    <button onclick="logTrade({ticker:'${t}'})">✓ Log trade</button></div></div>
    ${w?.one_line || latest?.one_line ? `<p class="muted" style="margin:10px 0 0">${esc(w?.one_line || latest.one_line)}</p>` : ""}</div>
  <div class="card" style="margin-top:16px"><div class="spread"><h2>Price · 50/200 SMA · plan levels</h2><span class="muted xs">hover for values</span></div><div class="legend"><span><i style="background:var(--series-1)"></i>Close</span><span><i style="background:var(--series-2)"></i>SMA 50</span><span><i style="background:var(--series-3)"></i>SMA 200</span></div><div id="px"></div></div>
  <div class="grid g2" style="margin-top:16px">
    <div class="card flush"><h2>⚖ Decisions</h2>${decisionsTable(decs)}</div>
    <div class="card"><div class="spread"><h2>📝 Note</h2>${w ? `<a class="sm" href="#/file/${encodeURIComponent(w.file)}">Open / edit</a>` : ""}</div><div class="md" id="note">${w ? "Loading…" : empty("Not on the watchlist yet", "Run a full analysis to create its note.")}</div></div>
  </div>`);
  const p = await api.get(`/api/prices/${t}`);
  Charts.lineChart($("#px"), { dates: p.dates, height: 340, series: [
    { name: "Close", values: p.close, color: "--series-1" }, { name: "SMA 50", values: p.sma50, color: "--series-2", width: 1.5 }, { name: "SMA 200", values: p.sma200, color: "--series-3", width: 1.5 }],
    hlines: [{ y: plan.trigger, label: "Trigger", color: "--good" }, { y: plan.stop, label: "Stop", color: "--critical" }, { y: plan.t1, label: "T1", color: "--accent", dash: "2 4" }, { y: plan.t2, label: "T2", color: "--accent", dash: "2 4" },
      h?.avg_cost ? { y: h.avg_cost, label: "Cost", color: "--warning", dash: "1 3" } : {}] });
  if (w) { const f = await api.get(`/api/file?path=${encodeURIComponent(w.file)}`); $("#note").innerHTML = md(f.content); }
}

function vDecisions() {
  const counts = {}; S.decisions.forEach((d) => (counts[d.decision] = (counts[d.decision] || 0) + 1));
  setView("Decisions", `<div class="row" style="margin-bottom:14px">${Object.entries(counts).map(([k, v]) => `${decTag(k)} <b>${v}</b>`).join(" &nbsp; ") || ""}</div>
  <div class="card flush">${decisionsTable(S.decisions)}</div>`);
}

async function vDecision(file) {
  file = decodeURIComponent(file);
  const d = S.decisions.find((x) => x.file === file) || {};
  const [mdf, js] = await Promise.all([api.get(`/api/file?path=${encodeURIComponent(file)}`), d.json ? api.get(`/api/file?path=${encodeURIComponent(d.json)}`) : Promise.resolve(null)]);
  let J = {}; try { J = js ? JSON.parse(js.content) : {}; } catch (e) {}
  const t = J.ticker || d.ticker, plan = J.plan || {}, g = J.gates || {}, val = J.valuation || {};
  const gate = (n, key, txt) => { const x = g[key]; const c = x == null || x.pass == null ? "skip" : x.pass ? "pass" : "fail";
    return `<div class="gate ${c}"><div class="n">${n}</div><div class="r">${c === "pass" ? "✓" : c === "fail" ? "✗" : "—"} ${esc(txt(x || {}) || "")}</div></div>`; };
  const paper = S.paper.rows.find((r) => r.decision_file === file);
  const sc = val.scenarios || [], by = (n) => sc.find((s) => (s.name || "").toLowerCase() === n) || {};
  setView(`<a href="#/decisions">Decisions</a> / ${esc(t)} · ${esc(J.date || d.date)}`, `
  <div class="card"><div class="hero"><div class="big">${esc(t)}</div><span class="verdict tag ${DEC[(J.decision || d.decision || "").toUpperCase()] ?? ""}" style="font-size:15px;padding:6px 14px">${esc(J.decision || d.decision)}</span>
    <div class="muted">${esc(J.one_line || d.one_line || "")}</div>
    <div class="row" style="margin-left:auto"><button onclick="logTrade({ticker:'${t}',action:'BUY',price:'${plan.trigger ?? ""}',decision_file:'${file}'})">✓ I acted on this</button>
    <button onclick="runForm('idea',{ticker:'${t}'})">↻ Re-run</button><a class="sm" href="#/file/${encodeURIComponent(file)}">Raw memo</a></div></div></div>
  ${js ? `<div class="gates" style="margin-top:16px">
    ${gate("Mandate", "mandate", (x) => x.note || (x.pass ? "in" : "out"))}
    ${gate("FA Desk", "fa", (x) => x.composite != null ? `${x.composite} · ${x.band || ""}${x.vetoes?.length ? " · " + x.vetoes.join(", ") : ""}` : "")}
    ${gate("Police", "police", (x) => x.score != null ? `${x.score}/10 · verified ${x.verified || "?"}` : "")}
    ${gate("Graphie", "graphie", (x) => x.verdict ? `${x.verdict}${x.veto ? " (" + x.veto + ")" : ""}` : "")}
    ${gate("Risk Boss", "risk", (x) => x.verdict ? `${x.verdict}${x.starter_pct ? " · " + x.starter_pct + "%" : ""}` : "")}</div>
  <div class="grid g21" style="margin-top:16px">
    <div class="card"><h2>Chart with the plan</h2><div id="px"></div></div>
    <div class="card"><h2>Trade plan</h2>${plan.trigger != null ? `<table><tbody>
      <tr><td>Trigger</td><td class="num"><b>${F(plan.trigger)}</b></td></tr><tr><td colspan=2 class="muted sm">${esc(plan.trigger_text || "")}</td></tr>
      <tr><td>Stop</td><td class="num down">${F(plan.stop)}</td></tr><tr><td>Target 1</td><td class="num up">${F(plan.t1)}</td></tr><tr><td>Target 2</td><td class="num up">${F(plan.t2)}</td></tr>
      <tr><td>Reward : risk</td><td class="num">${plan.rr ?? "—"}</td></tr><tr><td>Expiry</td><td class="num">${esc(plan.expiry || "—")}</td></tr>
      <tr><td>Size (Risk Boss)</td><td class="num">${g.risk?.starter_pct != null ? `${g.risk.starter_pct}% → ${g.risk.max_pct ?? "?"}%` : "—"}</td></tr></tbody></table>` : empty("No trade plan", "This decision has no trigger.")}
      ${paper ? `<div style="margin-top:12px" class="muted sm">Paper trade: ${statusTag(paper.status)} ${paper.entry_price ? `in @ ${paper.entry_price}` : ""} ${paper.exit_price ? `· out @ ${paper.exit_price} (${esc(paper.exit_reason)})` : ""}</div>` : ""}</div>
  </div>
  <div class="grid g2" style="margin-top:16px">
    <div class="card"><h2>Valuation · bear / base / bull</h2><div id="scen"></div>
      <div class="muted sm" style="margin-top:8px">Weighted value <b>${F(val.weighted)}</b> · asymmetry <b>${val.asymmetry ?? "—"}:1</b> (bar 2:1) · price implies <b>${val.implied_growth_pct ?? "—"}%</b> growth vs <b>${val.hist_growth_pct ?? "—"}%</b> history</div></div>
    <div class="card"><h2>Thesis</h2><p>${esc(J.thesis || "—")}</p><h3>Lead falsifier</h3><p>${esc(J.falsifier || "—")}</p><h3>Invalidation</h3><p>${esc(J.invalidation || "—")}</p>
      <h3>Top risks (Police)</h3><ol>${(J.risks || []).map((r) => `<li>${esc(r)}</li>`).join("") || "<li>—</li>"}</ol></div>
  </div>` : `<div class="warnbox" style="margin-top:16px">This memo has no JSON sidecar, so only the text is shown. New runs write one automatically.</div>`}
  <div class="card" style="margin-top:16px"><h2>Full memo</h2><div class="md">${md(mdf.content)}</div></div>`);
  if (js) {
    const p = await api.get(`/api/prices/${t}`);
    Charts.lineChart($("#px"), { dates: p.dates, height: 300, series: [{ name: "Close", values: p.close, color: "--series-1" }, { name: "SMA 50", values: p.sma50, color: "--series-2", width: 1.5 }, { name: "SMA 200", values: p.sma200, color: "--series-3", width: 1.5 }],
      hlines: [{ y: plan.trigger, label: "Trigger", color: "--good" }, { y: plan.stop, label: "Stop", color: "--critical" }, { y: plan.t1, label: "T1", color: "--accent", dash: "2 4" }] });
    Charts.scenarioChart($("#scen"), { price: J.price?.value, rows: [
      { label: "Now", bear: by("bear").value, base: by("base").value, bull: by("bull").value },
      { label: "3 years", bear: by("bear").t3, base: by("base").t3, bull: by("bull").t3 },
      { label: "5 years", bear: by("bear").t5, base: by("base").t5, bull: by("bull").t5 }] });
  }
}

function vPaper() {
  const st = S.paper.equity.stats || {}, rows = S.paper.rows;
  setView("Paper Fund", `
  <div class="muted" style="margin-bottom:14px">Every buy the fund recommends is traded on paper with fixed rules (trigger fill, stop, target 1, expiry) on a $100k paper portfolio. This is how you find out whether the bot is any good before trusting it. <a href="#/file/paper%2FREADME.md">Rules</a></div>
  <div class="grid g4"><div class="card kpi"><div class="l">Paper return</div><div class="v ${cls(st.fund_return_pct)}">${pct(st.fund_return_pct)}</div><div class="s">${st.since ? "since " + st.since : "no fills yet"}</div></div>
    <div class="card kpi"><div class="l">vs QQQ / SPY</div><div class="v" style="font-size:20px">${pct(st.qqq_return_pct)} / ${pct(st.spy_return_pct)}</div><div class="s">same period, buy & hold</div></div>
    <div class="card kpi"><div class="l">Closed trades</div><div class="v">${st.trades_closed ?? 0}</div><div class="s">win rate ${st.win_rate_pct != null ? st.win_rate_pct + "%" : "—"}</div></div>
    <div class="card kpi"><div class="l">Avg trade</div><div class="v ${cls(st.avg_trade_pct)}">${pct(st.avg_trade_pct, 2)}</div><div class="s">${rows.filter((r) => r.status === "PENDING").length} pending · ${rows.filter((r) => r.status === "OPEN").length} open</div></div></div>
  <div class="card" style="margin-top:16px"><div class="spread"><h2>Equity vs market (indexed)</h2><button class="sm" onclick="api.post('/api/paper/update').then(refresh)">↻ Recalculate</button></div><div id="eq"></div></div>
  <div class="card flush" style="margin-top:16px"><h2>Ledger</h2>${rows.length ? `<table><thead><tr><th>Ticker</th><th>Status</th><th>Created</th><th class="num">Trigger</th><th class="num">Stop</th><th class="num">T1</th><th class="num">Size</th><th class="num">Entry</th><th class="num">Exit</th><th class="num">Result</th><th>Reason</th></tr></thead><tbody>
    ${rows.slice().reverse().map((r) => { const res = r.exit_price && r.entry_price ? (r.exit_price / r.entry_price - 1) * 100 : null; const last = lastPrice(r.ticker); const live = !res && r.entry_price && last ? (last.close / r.entry_price - 1) * 100 : null;
      return `<tr class="click" onclick="location.hash='#/decision/${encodeURIComponent(r.decision_file || "")}'"><td class="tk">${r.ticker}</td><td>${statusTag(r.status)}</td><td class="muted">${esc(r.created)}</td><td class="num">${F(+r.trigger)} <span class="muted xs">${esc(r.trigger_type)}</span></td><td class="num">${F(+r.stop)}</td><td class="num">${F(+r.t1)}</td><td class="num">${esc(r.size_pct)}%</td>
      <td class="num">${r.entry_price ? F(+r.entry_price) : "—"}<div class="muted xs">${esc(r.entry_date)}</div></td><td class="num">${r.exit_price ? F(+r.exit_price) : "—"}<div class="muted xs">${esc(r.exit_date)}</div></td>
      <td class="num ${cls(res ?? live)}">${res != null ? pct(res) : live != null ? pct(live) + " <span class='muted xs'>open</span>" : "—"}</td><td class="muted sm">${esc(r.exit_reason)}</td></tr>`; }).join("")}</tbody></table>`
    : `<div style="padding:0 18px 18px">${empty("Ledger is empty", "The first BUY / CONDITIONAL BUY the fund recommends will appear here as PENDING.")}</div>`}</div>`);
  equityChart($("#eq"), 320);
}

window.logTrade = (pre = {}) => {
  openModal(`<div class="form"><div class="spread"><h2 style="margin:0">✓ Log a trade I made</h2><button class="ghost sm" onclick="closeModal()">✕</button></div>
  <div class="grid g2"><label>Ticker<input id="m-t" value="${esc(pre.ticker || "")}" style="text-transform:uppercase"></label>
  <label>Action<select id="m-a">${["BUY", "ADD", "TRIM", "SELL", "SKIPPED"].map((a) => `<option ${pre.action === a ? "selected" : ""}>${a}</option>`).join("")}</select></label>
  <label>Price<input id="m-p" type="number" step="0.01" value="${esc(pre.price || "")}"></label><label>Size (% of portfolio)<input id="m-s" type="number" step="0.1" placeholder="2"></label>
  <label>Date<input id="m-d" type="date" value="${S.today}"></label><label>Sleeve<select id="m-sl"><option>3-year</option><option>core</option><option>crypto</option></select></label></div>
  <label>Followed the fund's recommendation?<select id="m-f"><option>yes</option><option>partly</option><option>no</option><option>n/a</option></select></label>
  <label>Note<input id="m-n" placeholder="why / anything to remember"></label>
  <label class="row" style="color:var(--text-primary)"><input type="checkbox" id="m-j" checked style="width:auto"> Also update the fund's brain (runs /journal: memo, watchlist, holdings)</label>
  <div class="muted xs">Never enter account numbers. This is a private log in your repo.</div>
  <div class="row" style="justify-content:flex-end"><button onclick="closeModal()">Cancel</button><button class="primary" id="m-go">Save</button></div></div>`);
  $("#m-go").onclick = async () => {
    const t = { ticker: $("#m-t").value.trim().toUpperCase(), action: $("#m-a").value, price: $("#m-p").value, size_pct: $("#m-s").value, date: $("#m-d").value,
      sleeve: $("#m-sl").value, followed: $("#m-f").value, note: $("#m-n").value, decision_file: pre.decision_file || "" };
    if (!t.ticker) return toast("warn", "Ticker needed");
    await api.post("/api/mytrades", t);
    if ($("#m-j").checked) startRun("journal", { focus: `${t.action.toLowerCase()} ${t.ticker} ${t.size_pct || "?"}% at ${t.price || "?"} on ${t.date}; followed recommendation: ${t.followed}. ${t.note}` });
    closeModal(); refresh();
  };
};

const SLEEVE_TARGET = { core: 60, "3-year": 25, crypto: 10, cash: 5 };
const SLEEVE_NAME = { employer: "employer (AMZN)", bonds: "bonds" };
function vPortfolio(mode) {
  const P = portfolio(), allT = [...new Set((S.lots || []).map((l) => l.ticker))];
  const top = P.tickers[0], over = P.tickers.filter((t) => t.w > 15 && t.sleeve !== "employer");
  const hasUnvested = (S.lots || []).some((l) => !l.sellable);
  if (mode === "edit") return vPortfolioEdit();
  setView("Portfolio", `
  <div class="card" style="margin-bottom:16px"><div class="spread"><div><h2 style="margin:0 0 6px">Filter</h2><div class="muted xs">Click a ticker to include / exclude it from totals and weights. Saved on this computer.</div></div>
    <div class="row"><button class="sm" id="pf-amzn">${PF.excluded.includes("AMZN") ? "＋ Include employer stock (AMZN)" : "− Exclude employer stock (AMZN)"}</button>
    ${hasUnvested ? `<label class="row" style="color:var(--text-primary);font-size:13px"><input type="checkbox" id="pf-unv" ${PF.unvested ? "checked" : ""} style="width:auto"> Include unvested RSUs</label>` : ""}
    <button class="sm ghost" id="pf-reset">Reset</button><button class="sm" onclick="location.hash='#/portfolio/edit'">✏️ Edit holdings</button></div></div>
    <div class="chips" style="margin-top:10px">${allT.map((t) => `<span class="chip" data-t="${t}" style="cursor:pointer;padding-right:10px;${PF.excluded.includes(t) ? "opacity:.45;text-decoration:line-through" : ""}">${PF.excluded.includes(t) ? "○" : "●"} ${t.replace("-USD", "")}</span>`).join("")}</div></div>
  <div class="grid g4">
    <div class="card kpi"><div class="l">Value${PF.excluded.length || PF.unvested ? " (filtered)" : ""}</div><div class="v">${money(P.total)}</div><div class="s">${PF.unvested ? "incl. unvested RSUs" : "sellable only"}${PF.excluded.length ? " · excl. " + PF.excluded.join(", ") : ""}</div></div>
    <div class="card kpi"><div class="l">Last session</div><div class="v ${cls(P.day)}">${P.dayKnown ? smoney(P.day) : "—"}</div><div class="s">${P.dayKnown ? pct(P.total ? (P.day / (P.total - P.day)) * 100 : null, 2) : "needs price history (Setup → Git & data → Refresh prices)"}</div></div>
    <div class="card kpi"><div class="l">Largest position</div><div class="v ${top && top.w > 15 && top.sleeve !== "employer" ? "down" : ""}">${top ? top.ticker + " " + top.w.toFixed(1) + "%" : "—"}</div><div class="s">limit 15% per stock${top?.sleeve === "employer" ? " · employer stock, flagged separately" : ""}</div></div>
    <div class="card kpi"><div class="l">Unvested RSUs</div><div class="v">${hasUnvested ? money(P.unvested) : "—"}</div><div class="s">${PF.unvested ? "included in totals" : "not counted (can't sell yet)"}</div></div>
  </div>
  ${over.length ? `<div class="warnbox" style="margin-top:16px">⚠️ Over the 15% single-stock limit: <b>${over.map((t) => `${t.ticker} ${t.w.toFixed(1)}%`).join(", ")}</b>. Risk Boss will flag new buys in these.</div>` : ""}
  ${top && top.sleeve === "employer" && top.w > 15 ? `<div class="warnbox" style="margin-top:16px">🏢 Employer stock <b>${top.ticker}</b> is ${top.w.toFixed(0)}% of the filtered portfolio. That's concentration in the same company that pays your salary. Use the filter to see the rest of the portfolio on its own.</div>` : ""}
  <div class="grid g2" style="margin-top:16px">
    <div class="card"><h2>Weights</h2><div id="pf-w"></div><div class="muted xs" style="margin-top:6px">Dashed line = 15% single-stock limit</div></div>
    <div class="card"><h2>Sleeves vs. target</h2>${Object.entries({ ...Object.fromEntries(Object.keys(SLEEVE_TARGET).map((k) => [k, 0])), ...P.sleeves }).map(([k, v]) => { const w = P.total ? (v / P.total) * 100 : 0, tgt = SLEEVE_TARGET[k];
      return `<div style="margin:10px 0"><div class="spread sm"><b>${esc(k)}</b><span>${w.toFixed(1)}%${tgt != null ? ` <span class="muted">/ target ${tgt}%</span>` : ' <span class="muted">(not in mandate)</span>'} · ${money(v)}</span></div>
      <div class="bar" style="position:relative;margin-top:4px"><i style="width:${Math.min(w, 100)}%;background:var(${tgt == null ? "--series-4" : Math.abs(w - tgt) > 5 ? "--warning" : "--series-1"})"></i>${tgt != null ? `<span style="position:absolute;left:${tgt}%;top:-3px;bottom:-3px;border-left:2px dashed var(--text-secondary)"></span>` : ""}</div></div>`; }).join("")}
      <div class="muted xs">Dashed = mandate target. Amber = more than 5 points off target. Set each holding's sleeve in ✏️ Edit holdings.</div></div>
  </div>
  <div class="card flush" style="margin-top:16px"><h2>Positions</h2><table><thead><tr><th>Ticker</th><th>Lot</th><th class="num">Shares</th><th class="num">Price</th><th class="num">Value</th><th class="num">Weight</th><th class="num">Day</th><th class="num">Avg cost</th><th class="num">P/L</th><th>Sleeve</th></tr></thead><tbody>
  ${P.lots.map((l) => { const inc = !PF.excluded.includes(l.ticker) && (l.sellable || PF.unvested); const pl = l.avg_cost && l.px ? (l.px / l.avg_cost - 1) * 100 : null;
    return `<tr class="click" style="${inc ? "" : "opacity:.45"}" onclick="location.hash='#/ticker/${l.ticker}'"><td><span class="tk">${l.ticker}</span><div class="muted xs">${esc(l.name || "")}</div></td><td>${l.sellable ? esc(l.lot) : `<span class="tag warn">${esc(l.lot)}</span>`}</td><td class="num">${l.shares ? qty(l.shares) : "—"}</td>
    <td class="num">${l.px != null && l.shares ? F(l.px) : "—"}<div class="muted xs">${l.shares ? esc(l.price?.date || "") + (l.price?.hint ? " · last known" : "") : ""}</div></td><td class="num">${money(l.value)}${!l.value_live && l.value != null ? `<div class="muted xs">${l.shares ? "" : "as of " + esc(l.value_date || "?")}${l.currency === "ILS" ? " · ₪ fund" : ""}</div>` : ""}</td>
    <td class="num">${inc && P.total ? ((l.value / P.total) * 100).toFixed(1) + "%" : "—"}</td><td class="num ${cls(l.price?.chg_pct)}">${pct(l.price?.chg_pct, 2)}</td>
    <td class="num">${HIDE ? MASK : F(l.avg_cost)}</td><td class="num ${cls(pl)}">${pct(pl)}${pl != null ? `<div class="muted xs">${smoney((l.px - l.avg_cost) * l.shares)}</div>` : ""}</td><td>${esc(l.sleeve)}</td></tr>`; }).join("")}</tbody></table></div>
  <div class="muted xs" style="margin-top:10px">Prices: latest close from price data, or the last known price saved with the holding. 👁 in the top bar hides all amounts.</div>`);
  $$(".chip[data-t]").forEach((c) => (c.onclick = () => { const t = c.dataset.t; PF.excluded = PF.excluded.includes(t) ? PF.excluded.filter((x) => x !== t) : [...PF.excluded, t]; savePF(); render(); }));
  $("#pf-amzn").onclick = () => { PF.excluded = PF.excluded.includes("AMZN") ? PF.excluded.filter((x) => x !== "AMZN") : [...PF.excluded, "AMZN"]; savePF(); render(); };
  $("#pf-unv") && ($("#pf-unv").onchange = (e) => { PF.unvested = e.target.checked; savePF(); render(); });
  $("#pf-reset").onclick = () => { PF = { excluded: [], unvested: false }; savePF(); render(); };
  // weights bar chart (horizontal bars, 15% limit line)
  const host = $("#pf-w"), max = Math.max(20, ...P.tickers.map((t) => t.w));
  host.innerHTML = P.tickers.map((t) => `<div style="display:grid;grid-template-columns:58px 1fr 64px;gap:8px;align-items:center;margin:6px 0" title="${t.ticker} ${t.w.toFixed(1)}%"><b class="sm">${t.ticker}</b>
    <div style="position:relative;height:14px;background:var(--surface-2);border-radius:4px"><i style="position:absolute;left:0;top:0;bottom:0;width:${(t.w / max) * 100}%;background:var(${t.sleeve === "employer" ? "--series-4" : t.w > 15 ? "--critical" : "--series-1"});border-radius:4px"></i>
    <span style="position:absolute;left:${(15 / max) * 100}%;top:-3px;bottom:-3px;border-left:2px dashed var(--text-secondary)"></span></div><span class="num sm">${t.w.toFixed(1)}%</span></div>`).join("") || empty("No holdings", "Add them in ✏️ Edit holdings.");
}
function vPortfolioEdit() {
  editing = true;
  const rows = (S.lots || []).map((l) => ({ ticker: l.ticker, name: l.name || "", lot: l.lot, shares: l.shares || "", sellable: l.sellable ? "yes" : "no", avg_cost: l.avg_cost ?? "", sleeve: l.sleeve, currency: l.currency || "USD", value_usd: l.value_usd || "", value_date: l.value_date || "", last_price: l.last_price || "", last_price_date: l.last_price_date || "", note: l.note || "" }));
  const sleeves = ["core", "3-year", "crypto", "bonds", "cash", "employer", "unassigned"];
  const paint = () => {
    setView(`<a href="#/portfolio">Portfolio</a> / Edit holdings`, `<div class="card flush"><div class="spread" style="padding:16px 18px"><div class="muted sm">One row per lot. For RSUs, put vested and unvested in separate rows and set <b>Sellable = no</b> on unvested ones. Saved to <code>portfolio/holdings.csv</code>. No account numbers.</div>
      <div class="row"><button id="pe-add">＋ Add row</button><button onclick="editing=false;location.hash='#/portfolio'">Cancel</button><button class="primary" id="pe-save">Save</button></div></div>
      <table><thead><tr><th>Ticker</th><th>Name</th><th>Lot</th><th>Shares</th><th>Sellable</th><th>Avg cost $</th><th>Sleeve</th><th>Value $ (if no shares)</th><th>Note</th><th></th></tr></thead><tbody>
      ${rows.map((r, i) => `<tr data-i="${i}"><td><input data-k="ticker" value="${esc(r.ticker)}" style="width:90px;text-transform:uppercase"></td><td><input data-k="name" value="${esc(r.name)}" style="width:150px"></td><td><input data-k="lot" value="${esc(r.lot)}" style="width:110px"></td>
      <td><input data-k="shares" type="number" step="any" value="${esc(r.shares)}" style="width:100px"></td><td><select data-k="sellable"><option ${r.sellable === "yes" ? "selected" : ""}>yes</option><option ${r.sellable === "no" ? "selected" : ""}>no</option></select></td>
      <td><input data-k="avg_cost" type="number" step="any" value="${esc(r.avg_cost)}" placeholder="optional" style="width:100px"></td><td><select data-k="sleeve">${sleeves.map((x) => `<option ${r.sleeve === x ? "selected" : ""}>${x}</option>`).join("")}</select></td>
      <td><input data-k="value_usd" type="number" step="any" value="${esc(r.value_usd)}" style="width:110px"></td>
      <td><input data-k="note" value="${esc(r.note)}"></td><td><button class="ghost sm" data-del="${i}">🗑</button></td></tr>`).join("")}</tbody></table></div>`);
    $$("tr[data-i] [data-k]").forEach((el) => (el.oninput = el.onchange = () => (rows[+el.closest("tr").dataset.i][el.dataset.k] = el.value)));
    $$("[data-del]").forEach((b) => (b.onclick = () => { rows.splice(+b.dataset.del, 1); paint(); }));
    $("#pe-add").onclick = () => { rows.push({ ticker: "", name: "", lot: "shares", shares: "", sellable: "yes", avg_cost: "", sleeve: "unassigned", currency: "USD", value_usd: "", value_date: S.today, note: "" }); paint(); };
    $("#pe-save").onclick = async () => { const r = await api.post("/api/holdings", { rows }); if (r.ok) { editing = false; await refresh(); location.hash = "#/portfolio"; } else toast("bad", "Not saved", r.error || ""); };
  };
  paint();
}

function vTrades() {
  const r = S.mytrades;
  setView("My Trades", `<div class="spread" style="margin-bottom:14px"><div class="muted">What you actually did, saved in <code>portfolio/my-trades.csv</code>. Tester uses it to check whether following the fund helps.</div><button class="primary" onclick="logTrade()">＋ Log a trade</button></div>
  <div class="grid g3" style="margin-bottom:16px"><div class="card kpi"><div class="l">Logged</div><div class="v">${r.length}</div></div>
  <div class="card kpi"><div class="l">Followed the fund</div><div class="v">${r.filter((x) => x.followed === "yes").length}</div><div class="s">${r.filter((x) => x.followed === "no").length} overrides</div></div>
  <div class="card kpi"><div class="l">This month</div><div class="v">${r.filter((x) => (x.date || "").slice(0, 7) === S.today.slice(0, 7)).length}</div></div></div>
  <div class="card flush">${r.length ? `<table><thead><tr><th>Date</th><th>Ticker</th><th>Action</th><th class="num">Price</th><th class="num">Size</th><th class="num">Since</th><th>Sleeve</th><th>Followed</th><th>Note</th></tr></thead><tbody>
  ${r.map((x) => { const l = lastPrice(x.ticker); const ch = l && x.price && ["BUY", "ADD"].includes(x.action) ? (l.close / x.price - 1) * 100 : null;
    return `<tr class="click" onclick="location.hash='#/ticker/${x.ticker}'"><td class="muted">${esc(x.date)}</td><td class="tk">${esc(x.ticker)}</td><td>${decTag(x.action === "SELL" ? "EXIT" : x.action)}</td><td class="num">${F(+x.price)}</td><td class="num">${esc(x.size_pct)}%</td><td class="num ${cls(ch)}">${pct(ch)}</td><td>${esc(x.sleeve)}</td><td>${x.followed === "yes" ? '<span class="tag good">yes</span>' : x.followed === "no" ? '<span class="tag warn">no</span>' : esc(x.followed)}</td><td class="sm muted">${esc(x.note)}</td></tr>`; }).join("")}</tbody></table>`
  : `<div style="padding:0 18px 18px">${empty("Nothing logged yet", "Hit “I bought” on a plan, or log any trade you made.")}</div>`}</div>`);
}

function vActivity() {
  setView("Activity", `<div class="grid g3">
  <div class="card"><h2>🔔 Notifications</h2><div class="feed">${NOTIF_LOG.slice().reverse().map((n) => `<div class="it" style="cursor:pointer" onclick="location.hash='${n.link || ""}'"><span class="muted xs">${n.ts.slice(5, 16).replace("T", " ")}</span><div><span class="tag ${n.level}">${n.level}</span> <b>${esc(n.title)}</b><div class="muted sm" style="white-space:pre-line">${esc(n.text)}</div></div></div>`).join("") || empty("No notifications this session", "")}</div></div>
  <div class="card"><h2>⑂ Fund history (git)</h2><div class="feed">${S.activity.map((a) => `<div class="it"><span class="muted xs">${esc(a.when)}</span><span class="sm"><span class="mono muted">${esc(a.hash)}</span> ${esc(a.msg)}</span></div>`).join("")}</div></div>
  <div class="card"><h2>📜 Background run logs</h2><div class="feed">${S.runs.map((r) => `<div class="it"><span></span><a href="#/file/${encodeURIComponent(r.file)}">${esc(r.name)}</a></div>`).join("") || empty("No background runs yet", "Scheduled runs write logs here.")}</div>
    <h2 style="margin-top:16px">📄 Reports</h2><div class="feed">${S.reports.map((r) => `<div class="it"><span></span><a href="#/file/${encodeURIComponent(r.file)}">${esc(r.name)}</a></div>`).join("") || '<div class="muted">—</div>'}</div></div></div>`);
}

async function vFile(path) {
  path = decodeURIComponent(path);
  const f = await api.get(`/api/file?path=${encodeURIComponent(path)}`);
  if (f.error) return setView(esc(path), empty("Not found", esc(path)));
  setView(`<span class="muted">File /</span> ${esc(f.path)}`, `<div class="card"><div class="spread"><div class="tabs" style="margin:0;border:0"><button class="on" id="tv">View</button>${f.editable ? '<button id="te">Edit</button>' : ""}</div>
  <div class="row">${f.editable ? '<button class="primary sm hidden" id="save">Save</button>' : '<span class="muted xs">read-only</span>'}</div></div>
  <div id="fbody" class="md">${f.path.endsWith(".md") ? md(f.content) : `<pre class="mono">${esc(f.content)}</pre>`}</div></div>`);
  if (f.editable) {
    $("#te").onclick = () => { editing = true; $("#tv").classList.remove("on"); $("#te").classList.add("on"); $("#save").classList.remove("hidden"); $("#fbody").innerHTML = `<textarea id="ed">${esc(f.content)}</textarea>`; };
    $("#tv").onclick = () => { editing = false; render(); };
    $("#save").onclick = async () => { const r = await api.post("/api/file", { path: f.path, content: $("#ed").value }); toast(r.ok ? "good" : "bad", r.ok ? "Saved" : "Not saved", r.error || "Push from Setup → Git to sync it."); editing = false; render(); };
  }
}

/* ---------------- setup ---------------- */
function vSetup(tab) {
  tab = tab || "app";
  const tabs = [["app", "App"], ["mandate", "Mandate"], ["universe", "Universe"], ["lessons", "Lessons"], ["agents", "Agents"], ["files", "All files"], ["git", "Git & data"]];
  setView("Setup", `<div class="tabs">${tabs.map(([k, l]) => `<button class="${k === tab ? "on" : ""}" onclick="location.hash='#/setup/${k}'">${l}</button>`).join("")}</div><div id="setup-body"></div>`);
  const body = $("#setup-body");
  if (tab === "app") {
    const s = S.settings;
    body.innerHTML = `<div class="grid g2"><div class="card form"><h2>Live updates</h2>
      <label>Auto-sync results from background runs every (minutes, 0 = off)<input id="s-pull" type="number" min="0" value="${s.auto_pull_min}"></label>
      <label>Auto-refresh prices every (minutes, 0 = off; needs internet + yfinance)<input id="s-px" type="number" min="0" value="${s.auto_prices_min}"></label>
      <label class="row" style="color:var(--text-primary)"><input type="checkbox" id="s-ap" ${s.auto_push !== false ? "checked" : ""} style="width:auto"> Push results to GitHub automatically after every run</label>
      <label class="row" style="color:var(--text-primary)"><input type="checkbox" id="s-dn" ${s.desktop_notifications ? "checked" : ""} style="width:auto"> Desktop notifications when the app is in the background</label>
      <div class="row"><button class="primary" id="s-save">Save</button><button id="s-diag">🩺 Test setup</button><button onclick="Notification.requestPermission().then(p=>toast('info','Notifications: '+p))">Allow browser notifications</button></div></div>
      <div class="card"><h2>Status</h2><table><tbody>
      <tr><td>Claude Code</td><td>${S.claude_found ? '<span class="tag good">found</span>' : '<span class="tag bad">not found</span>'}</td></tr>
      <tr><td>Git</td><td class="sm">${esc(S.git.branch_line)} · ${S.git.dirty} changed file(s)</td></tr>
      <tr><td>Last commit</td><td class="sm">${esc(S.git.last_commit)}</td></tr>
      <tr><td>Unfinished run</td><td>${S.unfinished_run ? '<span class="tag warn">yes</span>' : "no"}</td></tr></tbody></table>
      <p class="muted sm">Agent runs use your Claude subscription login (the app removes any ANTHROPIC_API_KEY for its runs). If you hit a usage limit, the run checkpoints; press Resume after the reset.</p></div></div>`;
    $("#s-diag").onclick = async () => {
      const d = await api.get("/api/diag");
      openModal(`<div class="form"><div class="spread"><h2 style="margin:0">🩺 Setup check</h2><button class="ghost sm" onclick="closeModal()">✕</button></div><table><tbody>
        <tr><td>Claude Code</td><td>${d.claude_path ? `<span class="tag good">found</span> <span class="mono xs">${esc(d.claude_path)}</span>` : '<span class="tag bad">not found</span>'}</td></tr>
        <tr><td>Version</td><td class="mono sm">${esc(d.claude_version || "—")}</td></tr>
        <tr><td>ANTHROPIC_API_KEY set</td><td>${d.api_key_env_set ? '<span class="tag warn">yes (the app ignores it for runs)</span>' : '<span class="tag good">no</span>'}</td></tr>
        <tr><td>Git</td><td>${d.git ? '<span class="tag good">found</span>' : '<span class="tag bad">not found</span>'}</td></tr>
        <tr><td>Python</td><td>${esc(d.python)}</td></tr><tr><td>Repo</td><td class="mono xs">${esc(d.repo)}</td></tr></tbody></table>
        ${d.claude_path ? '<div class="muted sm">If runs fail with "not logged in": open PowerShell, run <code>claude</code>, then <code>/login</code> and pick your Claude account.</div>' : '<div class="warnbox">Install: <code>irm https://claude.ai/install.ps1 | iex</code>, close and reopen PowerShell, run <code>claude</code> once to log in, then restart start.bat.</div>'}</div>`);
    };
    $("#s-save").onclick = async () => { await api.post("/api/settings", { auto_pull_min: +$("#s-pull").value, auto_prices_min: +$("#s-px").value, desktop_notifications: $("#s-dn").checked, auto_push: $("#s-ap").checked }); toast("good", "Settings saved"); refresh(); };
  } else if (tab === "mandate" || tab === "lessons") {
    editorInto(body, tab === "mandate" ? "mandate.md" : "lessons.md", tab === "lessons");
  } else if (tab === "universe") {
    const U = JSON.parse(JSON.stringify(S.universe)); editing = true;
    const paint = () => {
      body.innerHTML = `<div class="spread" style="margin-bottom:12px"><span class="muted">Tickers the scan hunts through. Click ✕ to remove, type to add.</span><button class="primary" id="u-save">Save universe</button></div>
      <div class="grid g2">${Object.entries(U).map(([g, ts]) => `<div class="card"><h2>${esc(g)} <span class="muted xs">${ts.length}</span></h2><div class="chips">${ts.map((t, i) => `<span class="chip">${t}<button data-g="${esc(g)}" data-i="${i}">✕</button></span>`).join("")}</div>
        <div class="row" style="margin-top:10px"><input data-add="${esc(g)}" placeholder="Add ticker(s), comma separated" class="grow"></div></div>`).join("")}</div>`;
      $$(".chip button", body).forEach((b) => (b.onclick = () => { U[b.dataset.g].splice(+b.dataset.i, 1); paint(); }));
      $$("input[data-add]", body).forEach((inp) => (inp.onkeydown = (e) => { if (e.key === "Enter") { inp.value.split(",").map((x) => x.trim().toUpperCase()).filter(Boolean).forEach((t) => U[inp.dataset.add].includes(t) || U[inp.dataset.add].push(t)); paint(); } }));
      $("#u-save").onclick = async () => { await api.post("/api/universe", { groups: U }); editing = false; toast("good", "Universe saved"); refresh(); };
    };
    paint();
  } else if (tab === "agents") {
    const files = S.editable.filter((f) => f.startsWith(".claude/agents/") || f === "CLAUDE.md" || f.startsWith(".claude/commands/") || f.startsWith("frameworks/"));
    body.innerHTML = `<div class="grid g12"><div class="card flush"><table><tbody>${files.map((f) => `<tr class="click" data-f="${esc(f)}"><td class="sm">${esc(f.replace(".claude/", ""))}</td></tr>`).join("")}</tbody></table></div><div id="ag-ed" class="card">${empty("Pick a file", "Agents, commands, frameworks and Big Boss's instructions.")}</div></div>`;
    $$("tr[data-f]", body).forEach((tr) => (tr.onclick = () => editorInto($("#ag-ed"), tr.dataset.f)));
  } else if (tab === "files") {
    body.innerHTML = `<div class="card">${S.editable.map((f) => `<div><a href="#/file/${encodeURIComponent(f)}">${esc(f)}</a></div>`).join("")}</div>`;
  } else if (tab === "git") {
    body.innerHTML = `<div class="grid g2"><div class="card form"><h2>Git sync</h2><div class="muted sm">${esc(S.git.branch_line)} · ${S.git.dirty} changed file(s)</div>
      <div class="row"><button id="g-pull">⬇ Pull (sync results)</button></div>
      <label>Commit message<input id="g-msg" value="app: update settings"></label><button class="primary" id="g-push">⬆ Save & push my edits</button><pre class="mono sm" id="g-out" style="white-space:pre-wrap"></pre></div>
      <div class="card form"><h2>Data</h2><button id="p-ref">↻ Refresh prices now</button><button id="p-up">↻ Recalculate paper fund</button><pre class="mono sm" id="p-out" style="white-space:pre-wrap"></pre></div></div>`;
    $("#g-pull").onclick = async () => { $("#g-out").textContent = "…"; const r = await api.post("/api/git", { action: "pull" }); $("#g-out").textContent = r.out; refresh(); };
    $("#g-push").onclick = async () => { $("#g-out").textContent = "…"; const r = await api.post("/api/git", { action: "push", message: $("#g-msg").value }); $("#g-out").textContent = r.out; toast(r.ok ? "good" : "bad", r.ok ? "Pushed" : "Push failed"); refresh(); };
    $("#p-ref").onclick = async () => { $("#p-out").textContent = "Fetching…"; const r = await api.post("/api/prices/refresh", {}); $("#p-out").textContent = r.out; refresh(); };
    $("#p-up").onclick = async () => { await api.post("/api/paper/update"); toast("good", "Paper fund recalculated"); refresh(); };
  }
}
async function editorInto(host, path, lessons = false) {
  const f = await api.get(`/api/file?path=${encodeURIComponent(path)}`);
  editing = true;
  const proposals = lessons ? (f.content.split("## Proposals")[1] || "").split("\n").filter((l) => /^-\s+\S/.test(l)) : [];
  host.innerHTML = `${lessons && proposals.length ? `<div class="card" style="margin-bottom:12px"><h2>Pending proposals (from Tester)</h2>${proposals.map((p) => `<div class="spread" style="padding:6px 0"><span class="sm">${esc(p)}</span><button class="sm primary" data-p="${esc(p)}">✓ Approve as rule</button></div>`).join("")}</div>` : ""}
  <div class="${host.classList.contains("card") ? "" : "card"}"><div class="spread"><h2 style="margin:0">${esc(path)}</h2><div class="row"><span class="muted xs">Saved locally. Push in Setup → Git.</span><button class="primary sm" id="ed-save">Save</button></div></div>
  <textarea id="ed" style="margin-top:10px">${esc(f.content)}</textarea></div>`;
  $("#ed-save", host).onclick = async () => { const r = await api.post("/api/file", { path, content: $("#ed", host).value }); toast(r.ok ? "good" : "bad", r.ok ? `Saved ${path}` : "Not saved", r.error || ""); };
  $$("button[data-p]", host).forEach((b) => (b.onclick = async () => { const r = await api.post("/api/lessons/promote", { line: b.dataset.p }); toast(r.ok ? "good" : "bad", r.ok ? `Approved as ${r.id}` : r.error); editorInto(host, path, true); }));
}

/* ---------------- boot ---------------- */
(async () => {
  await refresh();
  try { const n = await api.get("/api/notifs?since=0"); n.forEach((x) => { NOTIF_LOG.push(x); lastNotif = Math.max(lastNotif, x.id); }); paintDrawer(); } catch (e) {}
})();
window.addEventListener("resize", () => { clearTimeout(window._rt); window._rt = setTimeout(() => !editing && render(), 250); });
