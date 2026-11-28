/* Tiny SVG chart kit: line chart with crosshair tooltip + level lines, and a scenario range chart. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim() || v;
  const el = (tag, attrs = {}, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };
  const niceTicks = (lo, hi, n = 5) => {
    const span = hi - lo || 1, step0 = span / n, mag = Math.pow(10, Math.floor(Math.log10(step0)));
    const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => span / s <= n) || mag * 10;
    const out = [];
    for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toFixed(6));
    return out;
  };
  const fmt = (v, d = 2) => (v == null || isNaN(v) ? "—" : Number(v).toLocaleString(undefined, { minimumFractionDigits: d, maximumFractionDigits: d }));

  function lineChart(host, o) {
    host.innerHTML = "";
    host.classList.add("chart");
    const H = o.height || 300, W = Math.max(host.clientWidth || 600, 320);
    const m = { l: 8, r: 92, t: 10, b: 26 };
    const n = o.dates.length;
    if (!n) { host.innerHTML = '<div class="empty"><b>No price data yet</b>Refresh prices in Setup, or let the next agent run add them.</div>'; return; }
    const vals = [];
    o.series.forEach((s) => s.values.forEach((v) => v != null && vals.push(v)));
    (o.hlines || []).forEach((h) => h.y != null && vals.push(h.y));
    let lo = Math.min(...vals), hi = Math.max(...vals);
    const pad = (hi - lo) * 0.06 || 1; lo -= pad; hi += pad;
    const x = (i) => m.l + (i / Math.max(n - 1, 1)) * (W - m.l - m.r);
    const y = (v) => m.t + (1 - (v - lo) / (hi - lo)) * (H - m.t - m.b);
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, height: H }, host);
    const grid = el("g", {}, svg);
    niceTicks(lo, hi, 5).forEach((t) => {
      el("line", { x1: m.l, x2: W - m.r, y1: y(t), y2: y(t), stroke: css("--line"), "stroke-width": 1 }, grid);
      const tx = el("text", { x: W - m.r + 8, y: y(t) + 4, fill: css("--text-muted"), "font-size": 11 }, grid);
      tx.textContent = (o.yfmt || ((v) => fmt(v, v >= 100 ? 0 : 2)))(t);
    });
    const step = Math.max(1, Math.round(n / 6));
    for (let i = 0; i < n; i += step) {
      const tx = el("text", { x: x(i), y: H - 6, fill: css("--text-muted"), "font-size": 11, "text-anchor": "middle" }, grid);
      tx.textContent = o.dates[i].slice(2, 7).replace("-", "/");
    }
    (o.hlines || []).forEach((h) => {
      if (h.y == null) return;
      const c = css(h.color || "--text-secondary");
      el("line", { x1: m.l, x2: W - m.r, y1: y(h.y), y2: y(h.y), stroke: c, "stroke-width": 1.5, "stroke-dasharray": h.dash || "5 4", opacity: .9 }, svg);
      const g = el("g", {}, svg);
      el("rect", { x: W - m.r + 2, y: y(h.y) - 9, width: m.r - 2, height: 18, rx: 4, fill: c }, g);
      const tx = el("text", { x: W - m.r + 6, y: y(h.y) + 4, fill: "#fff", "font-size": 10.5, "font-weight": 700 }, g);
      tx.textContent = `${h.label} ${fmt(h.y, h.y >= 100 ? 0 : 2)}`;
    });
    o.series.forEach((s) => {
      let d = "", pen = false;
      s.values.forEach((v, i) => {
        if (v == null) { pen = false; return; }
        d += `${pen ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`; pen = true;
      });
      el("path", { d, fill: "none", stroke: css(s.color), "stroke-width": s.width || 2, "stroke-linejoin": "round",
        "stroke-linecap": "round", "stroke-dasharray": s.dash || "none" }, svg);
    });
    // hover layer
    const cross = el("line", { y1: m.t, y2: H - m.b, stroke: css("--text-muted"), "stroke-width": 1, opacity: 0 }, svg);
    const dots = o.series.map((s) => el("circle", { r: 4.5, fill: css(s.color), stroke: css("--surface-1"), "stroke-width": 2, opacity: 0 }, svg));
    const tip = document.createElement("div"); tip.className = "tip hidden"; host.appendChild(tip);
    const hit = el("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, fill: "transparent" }, svg);
    const move = (ev) => {
      const r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * (W / r.width);
      const i = Math.max(0, Math.min(n - 1, Math.round(((px - m.l) / (W - m.l - m.r)) * (n - 1))));
      cross.setAttribute("x1", x(i)); cross.setAttribute("x2", x(i)); cross.setAttribute("opacity", .6);
      let rows = `<b>${o.dates[i]}</b>`;
      o.series.forEach((s, k) => {
        const v = s.values[i];
        dots[k].setAttribute("opacity", v == null ? 0 : 1);
        if (v != null) { dots[k].setAttribute("cx", x(i)); dots[k].setAttribute("cy", y(v)); }
        rows += `<div><span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${css(s.color)};margin-right:6px"></span>${s.name}: <b>${(o.tipfmt || fmt)(v)}</b></div>`;
      });
      tip.innerHTML = rows; tip.classList.remove("hidden");
      const left = (x(i) / W) * r.width;
      tip.style.left = Math.min(left + 14, r.width - tip.offsetWidth - 4) + "px"; tip.style.top = "8px";
    };
    hit.addEventListener("mousemove", move);
    hit.addEventListener("mouseleave", () => { tip.classList.add("hidden"); cross.setAttribute("opacity", 0); dots.forEach((d) => d.setAttribute("opacity", 0)); });
  }

  /* Scenario chart: one row per horizon (now / 3y / 5y), bear-base-bull as a whisker with the base dot, price line. */
  function scenarioChart(host, o) {
    host.innerHTML = ""; host.classList.add("chart");
    const rows = o.rows.filter((r) => r.bear != null || r.base != null || r.bull != null);
    if (!rows.length) { host.innerHTML = '<div class="empty">No scenario values yet</div>'; return; }
    const W = Math.max(host.clientWidth || 500, 300), rowH = 50, H = rows.length * rowH + 48, m = { l: 70, r: 20, t: 18 };
    const all = [o.price]; rows.forEach((r) => all.push(r.bear, r.base, r.bull));
    const v = all.filter((x) => x != null); let lo = Math.min(...v), hi = Math.max(...v); const pad = (hi - lo) * .08 || 1; lo -= pad; hi += pad;
    const x = (val) => m.l + ((val - lo) / (hi - lo)) * (W - m.l - m.r);
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, height: H }, host);
    niceTicks(lo, hi, 5).forEach((t) => {
      el("line", { x1: x(t), x2: x(t), y1: m.t, y2: H - 22, stroke: css("--line") }, svg);
      const tx = el("text", { x: x(t), y: H - 6, "text-anchor": "middle", fill: css("--text-muted"), "font-size": 11 }, svg); tx.textContent = fmt(t, 0);
    });
    if (o.price != null) {
      el("line", { x1: x(o.price), x2: x(o.price), y1: m.t - 4, y2: H - 36, stroke: css("--text-primary"), "stroke-width": 1.5, "stroke-dasharray": "4 3" }, svg);
      const tx = el("text", { x: x(o.price), y: H - 24, "text-anchor": "middle", fill: css("--text-primary"), "font-size": 11, "font-weight": 700 }, svg);
      tx.textContent = `price ${fmt(o.price)}`;
    }
    rows.forEach((r, i) => {
      const cy = m.t + 12 + i * rowH;
      const lab = el("text", { x: 0, y: cy + 4, fill: css("--text-secondary"), "font-size": 12, "font-weight": 600 }, svg); lab.textContent = r.label;
      if (r.bear != null && r.bull != null) {
        el("line", { x1: x(r.bear), x2: x(r.bull), y1: cy, y2: cy, stroke: css("--series-1"), "stroke-width": 3, "stroke-linecap": "round", opacity: .55 }, svg);
        [["bear", r.bear], ["bull", r.bull]].forEach(([n, val]) => {
          el("line", { x1: x(val), x2: x(val), y1: cy - 7, y2: cy + 7, stroke: css("--series-1"), "stroke-width": 2 }, svg);
          const t = el("text", { x: x(val), y: cy + 20, "text-anchor": "middle", fill: css("--text-muted"), "font-size": 10.5 }, svg); t.textContent = `${n} ${fmt(val, 0)}`;
        });
      }
      if (r.base != null) {
        el("circle", { cx: x(r.base), cy, r: 6, fill: css("--series-1"), stroke: css("--surface-1"), "stroke-width": 2 }, svg);
        const t = el("text", { x: x(r.base), y: cy - 11, "text-anchor": "middle", fill: css("--text-primary"), "font-size": 11, "font-weight": 700 }, svg); t.textContent = `base ${fmt(r.base, 0)}`;
      }
    });
  }

  window.Charts = { lineChart, scenarioChart, fmt };
})();
