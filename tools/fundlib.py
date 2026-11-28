"""Shared helpers: read the fund's files, run the paper portfolio. Standard library only."""
from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER_CSV = ROOT / "paper" / "trades.csv"
PRICES_DIR = ROOT / "data" / "prices"
PAPER_START_CASH = 100_000.0
BENCHMARKS = ["QQQ", "SPY"]

PAPER_FIELDS = [
    "id", "ticker", "decision_file", "status", "created", "trigger_type", "trigger", "stop",
    "t1", "expiry", "size_pct", "entry_date", "entry_price", "exit_date", "exit_price", "exit_reason",
]


# ---------- parsing ----------
def read_frontmatter(path: Path) -> dict:
    """Minimal YAML-ish frontmatter reader: `key: value  # comment` lines between --- fences."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    out = {}
    for line in text[3:end].splitlines():
        if ":" not in line or line.strip().startswith("#"):
            continue
        key, val = line.split(":", 1)
        val = re.sub(r"\s+#.*$", "", val).strip()
        out[key.strip()] = val
    return out


def first_quote_line(path: Path) -> str:
    """The `> **One line:** ...` / `> **In one line:** ...` summary of a note."""
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r">\s*\*\*(?:In one line|One line):\*\*\s*(.+)", line)
        if m:
            return m.group(1).strip()
    return ""


def load_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def to_float(v):
    try:
        return float(str(v).replace("$", "").replace(",", "").replace("~", "").strip())
    except (TypeError, ValueError):
        return None


def to_date(v):
    try:
        return datetime.strptime(str(v)[:10], "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


# ---------- prices ----------
@dataclass
class Bar:
    d: date
    o: float
    h: float
    l: float
    c: float


def load_prices(ticker: str) -> list[Bar]:
    """data/prices/<TICKER>.csv with date,open,high,low,close[,volume]. Missing o/h/l fall back to close."""
    path = PRICES_DIR / f"{ticker.upper()}.csv"
    if not path.exists():
        return []
    bars = []
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row = {k.strip().lower(): v for k, v in row.items() if k}
            d, c = to_date(row.get("date")), to_float(row.get("close"))
            if d is None or c is None:
                continue
            o = to_float(row.get("open")) or c
            h = to_float(row.get("high")) or max(o, c)
            l = to_float(row.get("low")) or min(o, c)
            bars.append(Bar(d, o, h, l, c))
    bars.sort(key=lambda b: b.d)
    dedup = {}
    for b in bars:
        dedup[b.d] = b
    return list(dedup.values())


def sma(values: list[float], n: int) -> list[float | None]:
    out, s = [], 0.0
    for i, v in enumerate(values):
        s += v
        if i >= n:
            s -= values[i - n]
        out.append(round(s / n, 4) if i >= n - 1 else None)
    return out


# ---------- paper portfolio ----------
def read_paper() -> list[dict]:
    if not PAPER_CSV.exists():
        return []
    with PAPER_CSV.open(encoding="utf-8") as f:
        return [dict(r) for r in csv.DictReader(f)]


def write_paper(rows: list[dict]) -> None:
    PAPER_CSV.parent.mkdir(parents=True, exist_ok=True)
    with PAPER_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=PAPER_FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in PAPER_FIELDS})


def update_paper(rows: list[dict], today: date | None = None) -> list[dict]:
    """Advance every PENDING/OPEN paper trade through the price history. Deterministic and re-runnable.

    Rules (documented in paper/README.md):
      PENDING -> OPEN     trigger_type=above: first close >= trigger, filled at that close.
                          trigger_type=below: first low <= trigger, filled at min(open, trigger).
      PENDING -> EXPIRED  expiry passes without a fill.
      OPEN    -> CLOSED   stop: first low <= stop, filled at min(open, stop).
                          target: first high >= t1, filled at max(open, t1).
                          Same bar hits both: assume the stop (conservative).
      An EXIT/TRIM decision closes a trade manually (exit_reason=decision); this function leaves it alone.
    """
    today = today or date.today()
    for r in rows:
        status = r.get("status", "").upper()
        if status not in ("PENDING", "OPEN"):
            continue
        bars = load_prices(r["ticker"])
        created = to_date(r.get("created")) or today
        trig, stop, t1 = to_float(r.get("trigger")), to_float(r.get("stop")), to_float(r.get("t1"))
        expiry = to_date(r.get("expiry"))
        if status == "PENDING":
            for b in bars:
                if b.d <= created:
                    continue
                if expiry and b.d > expiry:
                    break
                ttype = (r.get("trigger_type") or "above").lower()
                if trig is None:
                    break
                if ttype == "below" and b.l <= trig:
                    r.update(status="OPEN", entry_date=b.d.isoformat(), entry_price=round(min(b.o, trig), 4))
                    break
                if ttype != "below" and b.c >= trig:
                    r.update(status="OPEN", entry_date=b.d.isoformat(), entry_price=round(b.c, 4))
                    break
            if r["status"] == "PENDING" and expiry and today > expiry:
                r.update(status="EXPIRED", exit_reason="trigger not hit before expiry")
        if r["status"] == "OPEN":
            entry_d = to_date(r.get("entry_date"))
            for b in bars:
                if entry_d is None or b.d <= entry_d:
                    continue
                if stop is not None and b.l <= stop:
                    r.update(status="CLOSED", exit_date=b.d.isoformat(), exit_price=round(min(b.o, stop), 4), exit_reason="stop")
                    break
                if t1 is not None and b.h >= t1:
                    r.update(status="CLOSED", exit_date=b.d.isoformat(), exit_price=round(max(b.o, t1), 4), exit_reason="target 1")
                    break
    return rows


def paper_equity(rows: list[dict]) -> dict:
    """Daily NAV of the paper portfolio vs. benchmarks, all indexed to 100 at the first fill."""
    fills = [r for r in rows if r.get("entry_date")]
    if not fills:
        return {"dates": [], "series": {}, "stats": {}}
    start = min(to_date(r["entry_date"]) for r in fills)
    prices = {r["ticker"]: {b.d: b.c for b in load_prices(r["ticker"])} for r in fills}
    bench = {t: {b.d: b.c for b in load_prices(t)} for t in BENCHMARKS}
    all_days = sorted({d for p in prices.values() for d in p if d >= start})
    if not all_days:
        return {"dates": [], "series": {}, "stats": {}}

    nav_series, last_px = [], {}
    for d in all_days:
        cash, value = PAPER_START_CASH, 0.0
        for r in fills:
            e_d, e_p = to_date(r["entry_date"]), to_float(r["entry_price"])
            if d < e_d or not e_p:
                continue
            shares = PAPER_START_CASH * (to_float(r.get("size_pct")) or 2.0) / 100 / e_p
            cash -= shares * e_p
            x_d = to_date(r.get("exit_date"))
            if x_d and d >= x_d:
                cash += shares * to_float(r["exit_price"])
            else:
                px = prices[r["ticker"]].get(d, last_px.get(r["ticker"], e_p))
                last_px[r["ticker"]] = px
                value += shares * px
        nav_series.append(round((cash + value) / PAPER_START_CASH * 100, 3))

    series = {"Paper fund": nav_series}
    for t, p in bench.items():
        base = next((p[d] for d in all_days if d in p), None)
        if base:
            vals, last = [], base
            for d in all_days:
                last = p.get(d, last)
                vals.append(round(last / base * 100, 3))
            series[t] = vals

    closed = [r for r in rows if r.get("status") == "CLOSED" and r.get("exit_price") and r.get("entry_price")]
    rets = [to_float(r["exit_price"]) / to_float(r["entry_price"]) - 1 for r in closed]
    stats = {
        "fund_return_pct": round(nav_series[-1] - 100, 2),
        "trades_closed": len(closed),
        "win_rate_pct": round(100 * sum(1 for x in rets if x > 0) / len(rets), 1) if rets else None,
        "avg_trade_pct": round(100 * sum(rets) / len(rets), 2) if rets else None,
        "since": start.isoformat(),
    }
    for t in BENCHMARKS:
        if t in series:
            stats[f"{t.lower()}_return_pct"] = round(series[t][-1] - 100, 2)
    return {"dates": [d.isoformat() for d in all_days], "series": series, "stats": stats}
