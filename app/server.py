"""Hedge Fund desktop app: a local web GUI that drives Claude Code headlessly.

Run:  python app/server.py          (or double-click start.bat on Windows)
Then the browser opens http://127.0.0.1:8765

Standard library only. Listens on localhost only. Every agent run is `claude -p` in this repo, so it uses
your Claude subscription login and the repo's CLAUDE.md, agents, commands and settings.json.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import uuid
import webbrowser
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).resolve().parent / "static"
JOBS_DIR = ROOT / "_state" / "app-jobs"
sys.path.insert(0, str(ROOT / "tools"))
import fundlib as fl  # noqa: E402

HOST, PORT = "127.0.0.1", int(os.environ.get("FUND_APP_PORT", "8765"))

# Files the GUI may edit. Everything else is read-only from the app.
EDITABLE = [
    "mandate.md", "universe.md", "lessons.md", "CLAUDE.md",
    "frameworks/*.md", ".claude/agents/*.md", ".claude/commands/*.md", "watchlist/*.md",
]
READABLE_DIRS = ["", "frameworks", "watchlist", "decisions", "research", "paper", "_state", "_state/runs",
                 "_state/done", ".claude/agents", ".claude/commands", "tools", "data/backtests"]


# ---------------------------------------------------------------- prompts for each button
def build_prompt(kind: str, a: dict) -> str:
    t = (a.get("ticker") or "").upper().strip()
    focus = (a.get("focus") or "").strip()
    intent = a.get("intent") or "buy"
    attended = ("ATTENDED-VIA-APP: the PM started this from the desktop app and is watching the live log, but cannot "
                "answer questions mid-run. Do not ask questions; take the most reasonable reading, state it as "
                "'Assumption:' and continue. Follow CLAUDE.md, including the JSON sidecars (tools/SCHEMA.md), paper "
                "rows and commits. Finish with the short summary block.\n\n")
    prompts = {
        "scan": f"/scan {focus}",
        "idea": f"/idea {t} (intent: {intent}) {focus}".strip(),
        "review": f"/review {t}".strip(),
        "weekly": "/weekly",
        "resume": "/resume",
        "chart": f"chart {t}: run graphie-ta only (intent {intent}) and update watchlist/{t}.md levels.",
        "fa": f"fa {t}: run research only and write the research file.",
        "police": f"police {a.get('file', '')}: run police-redteam only on that file.",
        "test": f"test {focus}: run tester (job A) on that rule with real data only.",
        "journal": f"/journal {focus}",
        "ask": focus,
    }
    if kind not in prompts:
        raise ValueError(f"unknown run kind {kind}")
    return attended + prompts[kind]


# ---------------------------------------------------------------- job runner (one agent run at a time)
class Job:
    def __init__(self, kind: str, args: dict):
        self.id = datetime.now().strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:4]
        self.kind, self.args = kind, args
        self.prompt = build_prompt(kind, args)
        self.status = "queued"  # queued | running | done | error | stopped
        self.events: list[dict] = []
        self.started = self.finished = None
        self.result = ""
        self.cost = None
        self.proc: subprocess.Popen | None = None
        self.cond = threading.Condition()

    def summary(self) -> dict:
        return {"id": self.id, "kind": self.kind, "args": self.args, "status": self.status,
                "started": self.started, "finished": self.finished, "result": self.result[:2000],
                "cost_usd": self.cost, "events": len(self.events)}

    def push(self, ev: dict):
        ev["t"] = datetime.now().strftime("%H:%M:%S")
        with self.cond:
            self.events.append(ev)
            self.cond.notify_all()

    def save(self):
        JOBS_DIR.mkdir(parents=True, exist_ok=True)
        (JOBS_DIR / f"{self.id}.json").write_text(
            json.dumps({**self.summary(), "prompt": self.prompt, "log": self.events}, indent=1), encoding="utf-8")


JOBS: dict[str, Job] = {}
QUEUE: list[Job] = []
QLOCK = threading.Lock()

# ---------------------------------------------------------------- notifications + activity
NOTIFS: list[dict] = []
NLOCK = threading.Lock()
SETTINGS_FILE = ROOT / "_state" / "app-settings.json"
DEFAULT_SETTINGS = {"auto_pull_min": 10, "auto_prices_min": 60, "desktop_notifications": True, "auto_push": True}
MYTRADES = ROOT / "portfolio" / "my-trades.csv"
MYTRADE_FIELDS = ["id", "date", "ticker", "action", "price", "size_pct", "sleeve", "decision_file", "followed", "note"]


def settings() -> dict:
    return {**DEFAULT_SETTINGS, **(fl.load_json(SETTINGS_FILE, {}) or {})}


def notify(level: str, title: str, text: str = "", link: str = ""):
    """level: info | good | warn | bad. Shown as a toast, in the feed, and as a desktop notification."""
    with NLOCK:
        NOTIFS.append({"id": len(NOTIFS) + 1, "ts": datetime.now().isoformat(timespec="seconds"),
                       "level": level, "title": title, "text": text[:400], "link": link})
        del NOTIFS[:-200]


def paper_transitions(before: list[dict], after: list[dict]):
    old = {r["id"]: r.get("status") for r in before}
    for r in after:
        prev, now = old.get(r["id"]), r.get("status")
        if prev == now:
            continue
        t = r["ticker"]
        if now == "OPEN":
            notify("good", f"🟢 {t} trigger hit", f"Paper entry at {r.get('entry_price')} on {r.get('entry_date')}. Your real buy trigger fired, check the memo.", f"#/ticker/{t}")
        elif now == "CLOSED" and r.get("exit_reason") == "stop":
            notify("bad", f"🔴 {t} stop hit", f"Paper exit at {r.get('exit_price')} on {r.get('exit_date')}.", f"#/ticker/{t}")
        elif now == "CLOSED":
            notify("good", f"🎯 {t} target hit", f"Paper exit at {r.get('exit_price')} ({r.get('exit_reason')}).", f"#/ticker/{t}")
        elif now == "EXPIRED":
            notify("info", f"⏰ {t} trigger expired", "No fill before expiry.", f"#/ticker/{t}")


def advance_paper():
    before = [dict(r) for r in fl.read_paper()]
    after = fl.update_paper([dict(r) for r in before])
    fl.write_paper(after)
    paper_transitions(before, after)


def git(*a, timeout=60) -> str:
    try:
        return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, timeout=timeout).stdout.strip()
    except Exception:
        return ""


def flags_snapshot() -> dict:
    out = {}
    for p in (ROOT / "watchlist").glob("*.md"):
        if not p.name.startswith("_"):
            fm = fl.read_frontmatter(p)
            out[p.stem.upper()] = (fm.get("flag", "none"), fm.get("status", ""))
    return out


def sync_once(reason="auto") -> dict:
    """Pull new results from background runs, then report what changed."""
    if any(j.status == "running" for j in JOBS.values()):
        return {"ok": False, "out": "skipped: an agent run is in progress"}
    head_before, flags_before = git("rev-parse", "HEAD"), flags_snapshot()
    out = git("pull", "--rebase", "--autostash", timeout=120)
    head_after = git("rev-parse", "HEAD")
    if head_before and head_after and head_before != head_after:
        msgs = git("log", "--format=%s", f"{head_before}..{head_after}").splitlines()
        fund_msgs = [m for m in msgs if not m.startswith("wip:")]
        notify("info", f"⬇️ {len(msgs)} new update(s) synced", "\n".join(fund_msgs[:5]) or "\n".join(msgs[:3]), "#/activity")
        flags_after = flags_snapshot()
        for t, (flag, status) in flags_after.items():
            if flags_before.get(t, ("none", ""))[0] != flag and flag not in ("none", ""):
                lvl = {"red": "bad", "green": "good"}.get(flag, "warn")
                icon = {"red": "🔴", "green": "🟢", "yellow": "🟡", "expiry": "⏰"}.get(flag, "•")
                notify(lvl, f"{icon} {t}: {flag} flag", f"Status {status}", f"#/ticker/{t}")
        advance_paper()
    return {"ok": True, "out": out}


def scheduler():
    last_pull = last_prices = 0.0
    while True:
        s = settings()
        now = time.time()
        if s["auto_pull_min"] and now - last_pull > s["auto_pull_min"] * 60:
            last_pull = now
            try:
                sync_once()
            except Exception as e:
                notify("warn", "Sync failed", str(e))
        if s["auto_prices_min"] and now - last_prices > s["auto_prices_min"] * 60:
            last_prices = now
            if not any(j.status == "running" for j in JOBS.values()):
                r = run_cmd([sys.executable, str(ROOT / "tools" / "fetch_prices.py")], 600)
                if "updated" in r.get("out", ""):
                    advance_paper()
        time.sleep(20)


def read_mytrades() -> list[dict]:
    if not MYTRADES.exists():
        return []
    import csv
    with MYTRADES.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def add_mytrade(t: dict) -> dict:
    import csv
    MYTRADES.parent.mkdir(parents=True, exist_ok=True)
    new = not MYTRADES.exists()
    row = {k: str(t.get(k, "")).replace("\n", " ") for k in MYTRADE_FIELDS}
    row["id"] = datetime.now().strftime("%Y%m%d%H%M%S")
    row["ticker"] = row["ticker"].upper()
    row["date"] = row["date"] or date.today().isoformat()
    with MYTRADES.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MYTRADE_FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)
    notify("good", f"✅ Saved: {row['action']} {row['ticker']}", f"{row['size_pct']}% at {row['price']}", "#/trades")
    return row


def claude_cmd() -> list[str] | None:
    exe = shutil.which("claude") or shutil.which("claude.exe") or shutil.which("claude.cmd")
    if not exe:  # native installer default locations (PATH may not be refreshed yet)
        home = Path.home()
        for c in (home / ".local" / "bin" / "claude.exe", home / ".local" / "bin" / "claude",
                  home / "AppData" / "Roaming" / "npm" / "claude.cmd"):
            if c.exists():
                exe = str(c)
                break
    return [exe] if exe else None


_FLAGS: dict = {}


def claude_flags() -> list[str]:
    """Only pass optional flags this Claude Code version supports."""
    if "v" not in _FLAGS:
        _FLAGS["v"] = []
        cmd = claude_cmd()
        if cmd:
            try:
                h = subprocess.run(cmd + ["--help"], capture_output=True, text=True, timeout=30).stdout
                if "--permission-prompts" in h:
                    _FLAGS["v"] = ["--permission-prompts", "none"]
            except Exception:
                pass
    return _FLAGS["v"]


def diagnose() -> dict:
    cmd = claude_cmd()
    out = {"python": sys.version.split()[0], "repo": str(ROOT), "claude_path": cmd[0] if cmd else None,
           "api_key_env_set": bool(os.environ.get("ANTHROPIC_API_KEY")), "git": bool(shutil.which("git"))}
    if cmd:
        try:
            r = subprocess.run(cmd + ["--version"], capture_output=True, text=True, timeout=30)
            out["claude_version"] = (r.stdout or r.stderr).strip()
        except Exception as e:
            out["claude_version"] = f"error: {e}"
        out["flags"] = claude_flags()
    return out


TOOL_ICONS = {"Agent": "🧑‍💼", "Task": "🧑‍💼", "WebSearch": "🔎", "WebFetch": "🌐", "Read": "📖", "Write": "✍️",
              "Edit": "✏️", "Bash": "⚙️", "Glob": "🗂", "Grep": "🔍", "Skill": "📘", "TodoWrite": "☑️"}


def describe_tool(name: str, inp: dict) -> str:
    if name in ("Agent", "Task"):
        return f"{inp.get('subagent_type', 'agent')}: {inp.get('description', '')}"
    if name == "WebSearch":
        return inp.get("query", "")
    if name == "WebFetch":
        return inp.get("url", "")
    if name in ("Read", "Write", "Edit"):
        return str(inp.get("file_path", "")).replace(str(ROOT), "").lstrip("/\\")
    if name == "Bash":
        return (inp.get("description") or inp.get("command", ""))[:160]
    return json.dumps(inp)[:160]


AGENT_LABEL = {"research": "Research", "police-redteam": "Police", "graphie-ta": "Graphie",
               "risk-boss": "Risk Boss", "tester": "Tester"}


def run_job(job: Job):
    cmd = claude_cmd()
    job.status, job.started = "running", datetime.now().isoformat(timespec="seconds")
    job.push({"kind": "info", "text": f"Starting: {job.prompt.splitlines()[-1]}"})
    if not cmd:
        job.status = "error"
        job.push({"kind": "error", "text": "Claude Code CLI not found. Install it (irm https://claude.ai/install.ps1 | iex) and restart the app."})
        return finish(job)
    full = cmd + ["-p", job.prompt, "--output-format", "stream-json", "--verbose",
                  "--permission-mode", "acceptEdits", *claude_flags()]
    env = dict(os.environ)
    env.pop("ANTHROPIC_API_KEY", None)  # always use the subscription login, never API billing
    try:
        job.proc = subprocess.Popen(full, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, encoding="utf-8", errors="replace", env=env, bufsize=1)
    except OSError as e:
        job.status = "error"
        job.push({"kind": "error", "text": f"Could not start Claude Code: {e}"})
        return finish(job)

    print(f"[run {job.id}] {' '.join(full[:2])} ... (pid {job.proc.pid})", flush=True)
    agent_of: dict[str, str] = {}  # tool_use_id of an Agent call -> agent label
    for line in job.proc.stdout:
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            job.push({"kind": "raw", "text": line[:500]})
            continue
        et = ev.get("type")
        who = agent_of.get(ev.get("parent_tool_use_id") or "", "Big Boss")
        if et == "system" and ev.get("subtype") == "init":
            job.push({"kind": "info", "text": f"Session started · model {ev.get('model', '?')}"})
        elif et == "system" and ev.get("subtype") == "api_retry":
            job.push({"kind": "warn", "text": f"API retry {ev.get('attempt')}/{ev.get('max_retries')} ({ev.get('error')})"})
        elif et == "system" and ev.get("subtype") == "permission_denied":
            job.push({"kind": "warn", "text": f"Permission denied: {ev.get('tool_name', '')}"})
        elif et == "assistant":
            for block in ev.get("message", {}).get("content", []):
                if block.get("type") == "text" and block.get("text", "").strip():
                    job.push({"kind": "text", "who": who, "text": block["text"].strip()[:3000]})
                elif block.get("type") == "tool_use":
                    name, inp = block.get("name", ""), block.get("input", {}) or {}
                    if name in ("Agent", "Task"):
                        label = AGENT_LABEL.get(inp.get("subagent_type", ""), inp.get("subagent_type", "agent"))
                        agent_of[block.get("id", "")] = label
                        job.push({"kind": "agent", "who": who, "agent": label, "text": inp.get("description", "")})
                    else:
                        job.push({"kind": "tool", "who": who, "icon": TOOL_ICONS.get(name, "🔧"), "tool": name,
                                  "text": describe_tool(name, inp)})
        elif et == "user":
            for block in ev.get("message", {}).get("content", []) if isinstance(ev.get("message", {}).get("content"), list) else []:
                if block.get("type") == "tool_result" and block.get("tool_use_id") in agent_of:
                    job.push({"kind": "agent_done", "agent": agent_of[block["tool_use_id"]]})
        elif et == "result":
            job.result = ev.get("result", "") or ""
            job.cost = ev.get("total_cost_usd")
            if ev.get("is_error"):
                job.status = "error"
            job.push({"kind": "result", "text": job.result, "error": bool(ev.get("is_error"))})
    rc = job.proc.wait()
    print(f"[run {job.id}] exited with code {rc}", flush=True)
    if rc != 0 and not job.result:
        job.push({"kind": "error", "text": f"Claude Code exited with code {rc}. If you see 'not logged in' above, open a terminal, run `claude`, then `/login`."})
    if job.status == "running":
        job.status = "done" if rc == 0 else ("stopped" if rc in (143, -15, 1) and job.args.get("_stopped") else "error")
    finish(job)


def finish(job: Job):
    job.finished = datetime.now().isoformat(timespec="seconds")
    job.push({"kind": "end", "status": job.status})
    job.save()
    first = next((l for l in (job.result or "").splitlines() if l.strip()), "")
    lvl = {"done": "good", "error": "bad", "stopped": "warn"}.get(job.status, "info")
    name = {"idea": f"Analyze {job.args.get('ticker', '')}", "scan": "Opportunity scan", "review": "Watchlist review",
            "weekly": "Weekly memo"}.get(job.kind, job.kind.title())
    notify(lvl, f"{'✅' if job.status == 'done' else '⚠️'} {name}: {job.status}", first, f"#/run/{job.id}")
    try:  # advance the paper ledger after every run
        advance_paper()
    except Exception as e:
        job.push({"kind": "warn", "text": f"Paper update skipped: {e}"})
    if settings().get("auto_push", True):
        threading.Thread(target=auto_push, args=(job,), daemon=True).start()


def auto_push(job):
    """Save the run's results to GitHub: commit anything left, pull --rebase, push."""
    git("add", "-A")
    if git("status", "--porcelain"):
        git("commit", "-m", f"fund: app {job.kind} {job.args.get('ticker', '')} {date.today().isoformat()}".replace("  ", " "))
    git("pull", "--rebase", "--autostash", timeout=120)
    r = run_cmd(["git", "push"], 120)
    if r["ok"]:
        notify("info", "⬆️ Saved to GitHub", f"Results of '{job.kind}' pushed.", "#/activity")
    else:
        notify("warn", "Push to GitHub failed", r["out"][-300:] + "\nUse Setup → Git & data → Save & push.", "#/setup/git")


def worker():
    while True:
        job = None
        with QLOCK:
            if QUEUE and not any(j.status == "running" for j in JOBS.values()):
                job = QUEUE.pop(0)
        if job:
            try:
                run_job(job)
            except Exception as e:  # never let the worker die
                job.status = "error"
                job.push({"kind": "error", "text": f"{type(e).__name__}: {e}"})
                finish(job)
        time.sleep(0.5)


def load_past_jobs():
    if not JOBS_DIR.exists():
        return []
    out = []
    for p in sorted(JOBS_DIR.glob("*.json"), reverse=True)[:30]:
        d = fl.load_json(p, {})
        d.pop("log", None)
        d.pop("prompt", None)
        out.append(d)
    return out


# ---------------------------------------------------------------- state for the GUI
HOLDINGS = ROOT / "portfolio" / "holdings.csv"
HOLD_FIELDS = ["ticker", "name", "lot", "shares", "sellable", "avg_cost", "sleeve", "currency", "value_usd", "value_date",
               "last_price", "last_price_date", "note"]


def read_lots() -> list[dict]:
    if not HOLDINGS.exists():
        return []
    import csv
    with HOLDINGS.open(encoding="utf-8") as f:
        rows = [dict(r) for r in csv.DictReader(f) if (r.get("ticker") or "").strip()]
    for r in rows:
        r["ticker"] = r["ticker"].strip().upper()
        r["shares"] = fl.to_float(r.get("shares")) or 0.0
        r["avg_cost"] = fl.to_float(r.get("avg_cost"))
        r["sellable"] = str(r.get("sellable", "yes")).strip().lower() not in ("no", "false", "0", "")
        px = last_close(r["ticker"])
        hint_p, hint_d = fl.to_float(r.get("last_price")), r.get("last_price_date") or ""
        if px and (not hint_d or px["date"] >= hint_d):
            r["price"] = px
        elif hint_p:
            r["price"] = {"close": hint_p, "date": hint_d, "chg_pct": None, "hint": True}
        else:
            r["price"] = px
        # value: live from shares x price when shares are known; else the saved value (funds, wallet, cash)
        if r["shares"] and r["price"]:
            r["value"], r["value_live"] = round(r["shares"] * r["price"]["close"], 2), not r["price"].get("hint")
        else:
            r["value"], r["value_live"] = fl.to_float(r.get("value_usd")), False
    return rows


def write_lots(rows: list[dict]):
    import csv
    HOLDINGS.parent.mkdir(parents=True, exist_ok=True)
    with HOLDINGS.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HOLD_FIELDS)
        w.writeheader()
        for r in rows:
            t = str(r.get("ticker", "")).strip().upper()
            if not t:
                continue
            w.writerow({**{k: r.get(k, "") for k in HOLD_FIELDS}, "ticker": t,
                        "sellable": "yes" if str(r.get("sellable", "yes")).lower() in ("yes", "true", "1") else "no"})


def parse_holdings() -> list[dict]:
    """One row per ticker (lots merged) for the parts of the app that need 'do I hold this?'."""
    out = {}
    for r in read_lots():
        h = out.setdefault(r["ticker"], {"ticker": r["ticker"], "sleeve": r.get("sleeve", ""), "shares": 0.0,
                                         "sellable_shares": 0.0, "cost_sum": 0.0, "cost_sh": 0.0, "price": r.get("price")})
        if r["ticker"] == "CASH":
            continue
        h["shares"] += r["shares"]
        if r["sellable"]:
            h["sellable_shares"] += r["shares"]
        if r["avg_cost"]:
            h["cost_sum"] += r["avg_cost"] * r["shares"]
            h["cost_sh"] += r["shares"]
    out.pop("CASH", None)
    for h in out.values():
        h["avg_cost"] = round(h["cost_sum"] / h["cost_sh"], 4) if h["cost_sh"] else None
    return list(out.values())


def parse_universe() -> dict:
    groups, cur = {}, None
    for line in (ROOT / "universe.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            cur = line[3:].strip()
            groups[cur] = []
        elif cur and line.strip() and not line.startswith(">"):
            groups[cur] += [t.strip().upper() for t in line.split(",") if t.strip()]
    return groups


def last_close(ticker: str):
    bars = fl.load_prices(ticker)
    if not bars:
        return None
    b = bars[-1]
    prev = bars[-2].c if len(bars) > 1 else None
    return {"close": b.c, "date": b.d.isoformat(), "chg_pct": round((b.c / prev - 1) * 100, 2) if prev else None}


def git_info() -> dict:
    def g(*a):
        try:
            return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
        except Exception:
            return ""
    status = g("status", "-sb")
    return {"branch_line": status.splitlines()[0] if status else "", "dirty": len(status.splitlines()) - 1 if status else 0,
            "last_commit": g("log", "-1", "--format=%h · %s · %cr")}


def state() -> dict:
    watch = []
    for p in sorted((ROOT / "watchlist").glob("*.md")):
        if p.name.startswith("_"):
            continue
        fm = fl.read_frontmatter(p)
        t = (fm.get("ticker") or p.stem).upper()
        watch.append({**fm, "ticker": t, "one_line": fl.first_quote_line(p), "file": f"watchlist/{p.name}",
                      "price": last_close(t)})
    decisions = []
    for p in sorted((ROOT / "decisions").glob("*.md"), reverse=True):
        if p.name.startswith("_"):
            continue
        j = fl.load_json(p.with_suffix(".json"), None)
        fm = fl.read_frontmatter(p)
        decisions.append({"file": f"decisions/{p.name}", "json": f"decisions/{p.stem}.json" if j else None,
                          "ticker": (j or {}).get("ticker") or fm.get("ticker") or p.stem.split("-")[-1],
                          "date": (j or {}).get("date") or fm.get("date") or p.stem[:10],
                          "decision": (j or {}).get("decision") or fm.get("decision", "?"),
                          "decided_by_gate": (j or {}).get("decided_by_gate") or fm.get("decided_by_gate", ""),
                          "one_line": (j or {}).get("one_line") or fl.first_quote_line(p),
                          "plan": (j or {}).get("plan"), "gates": (j or {}).get("gates")})
    scans = sorted((ROOT / "research").glob("*-scan.json"), reverse=True)
    paper = fl.update_paper(fl.read_paper())
    runs = sorted((ROOT / "_state" / "runs").glob("*.md"), reverse=True)[:10]
    reports = sorted([p for p in (ROOT / "research").glob("*.md")], reverse=True)[:40]
    holdings = parse_holdings()
    return {
        "today": date.today().isoformat(),
        "claude_found": bool(claude_cmd()),
        "unfinished_run": (ROOT / "_state" / "current-run.md").exists(),
        "holdings": holdings,
        "lots": read_lots(),
        "watchlist": watch,
        "decisions": decisions,
        "scan": fl.load_json(scans[0], None) if scans else None,
        "paper": {"rows": paper, "equity": fl.paper_equity(paper)},
        "benchmarks": {b: last_close(b) for b in fl.BENCHMARKS},
        "universe": parse_universe(),
        "runs": [{"file": f"_state/runs/{p.name}", "name": p.stem} for p in runs],
        "reports": [{"file": f"research/{p.name}", "name": p.stem} for p in reports],
        "jobs": [j.summary() for j in sorted(JOBS.values(), key=lambda j: j.id, reverse=True)] or [],
        "past_jobs": load_past_jobs(),
        "git": git_info(),
        "activity": [dict(zip(("hash", "when", "msg"), l.split("\x1f"))) for l in
                     git("log", "-40", "--format=%h\x1f%cr\x1f%s").splitlines() if l],
        "mytrades": read_mytrades()[::-1],
        "settings": settings(),
        "notifs_last": NOTIFS[-1]["id"] if NOTIFS else 0,
        "editable": sorted({str(p.relative_to(ROOT)).replace("\\", "/") for pat in EDITABLE for p in ROOT.glob(pat)
                            if not p.name.startswith("_")}),
    }


def prices_payload(ticker: str) -> dict:
    bars = fl.load_prices(ticker)[-260:]
    closes = [b.c for b in fl.load_prices(ticker)]
    s50, s200 = fl.sma(closes, 50)[-260:], fl.sma(closes, 200)[-260:]
    return {"ticker": ticker, "dates": [b.d.isoformat() for b in bars], "close": [b.c for b in bars],
            "high": [b.h for b in bars], "low": [b.l for b in bars], "sma50": s50, "sma200": s200}


# ---------------------------------------------------------------- safety helpers
def safe_path(rel: str) -> Path | None:
    rel = unquote(rel).replace("\\", "/").lstrip("/")
    p = (ROOT / rel).resolve()
    if ROOT not in p.parents and p != ROOT:
        return None
    if ".git" in p.parts or p.suffix.lower() not in (".md", ".json", ".csv", ".py", ".txt"):
        return None
    return p


def is_editable(rel: str) -> bool:
    rel = rel.replace("\\", "/").lstrip("/")
    return any(Path(rel).match(pat) for pat in EDITABLE)


def run_cmd(args: list[str], timeout=300) -> dict:
    try:
        r = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        return {"ok": r.returncode == 0, "out": (r.stdout + r.stderr).strip()[-4000:]}
    except Exception as e:
        return {"ok": False, "out": f"{type(e).__name__}: {e}"}


# ---------------------------------------------------------------- HTTP
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def body(self) -> dict:
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def origin_ok(self) -> bool:
        o = self.headers.get("Origin") or self.headers.get("Referer") or ""
        ok = not o or o == "null" or any(o.startswith(f"http://{h}:{PORT}") for h in (HOST, "localhost", "[::1]"))
        if not ok:
            print(f"rejected request from origin {o}", flush=True)
        return ok

    def handle_one_request(self):
        try:
            super().handle_one_request()
        except OSError:
            pass

    def do_GET(self):
        try:
            return self._get()
        except OSError:
            return None  # client went away
        except Exception as e:
            import traceback
            traceback.print_exc()
            return self.send_json({"error": f"{type(e).__name__}: {e}"}, 500)

    def do_POST(self):
        try:
            return self._post()
        except Exception as e:
            import traceback
            traceback.print_exc()
            return self.send_json({"error": f"{type(e).__name__}: {e}"}, 500)

    def _get(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/api/state":
            return self.send_json(state())
        if u.path == "/api/diag":
            return self.send_json(diagnose())
        if u.path == "/api/notifs":
            since = int(q.get("since", ["0"])[0])
            with NLOCK:
                return self.send_json([n for n in NOTIFS if n["id"] > since])
        if u.path.startswith("/api/prices/"):
            return self.send_json(prices_payload(u.path.rsplit("/", 1)[-1].upper()))
        if u.path == "/api/file":
            p = safe_path(q.get("path", [""])[0])
            if not p or not p.exists():
                return self.send_json({"error": "not found"}, 404)
            rel = str(p.relative_to(ROOT)).replace("\\", "/")
            return self.send_json({"path": rel, "content": p.read_text(encoding="utf-8"), "editable": is_editable(rel)})
        if u.path.startswith("/api/jobs/") and u.path.endswith("/stream"):
            return self.stream(u.path.split("/")[3])
        if u.path.startswith("/api/jobs/"):
            jid = u.path.split("/")[3]
            if jid in JOBS:
                return self.send_json({**JOBS[jid].summary(), "log": JOBS[jid].events})
            d = fl.load_json(JOBS_DIR / f"{jid}.json", None)
            return self.send_json(d or {"error": "not found"}, 200 if d else 404)
        return self.static(u.path)

    def static(self, path):
        path = "/index.html" if path in ("/", "") else path
        p = (STATIC / path.lstrip("/")).resolve()
        if STATIC not in p.parents or not p.exists():
            self.send_response(404)
            self.end_headers()
            return
        ctype = {".html": "text/html", ".js": "application/javascript", ".css": "text/css",
                 ".svg": "image/svg+xml"}.get(p.suffix, "application/octet-stream")
        data = p.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def stream(self, jid):
        job = JOBS.get(jid)
        if not job:
            return self.send_json({"error": "not found"}, 404)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        i = 0
        try:
            while True:
                with job.cond:
                    while i >= len(job.events) and job.status in ("queued", "running"):
                        job.cond.wait(timeout=15)
                        if i >= len(job.events):
                            self.wfile.write(b": ping\n\n")
                            self.wfile.flush()
                    new = job.events[i:]
                for ev in new:
                    self.wfile.write(f"data: {json.dumps(ev)}\n\n".encode())
                i += len(new)
                self.wfile.flush()
                if job.status not in ("queued", "running") and i >= len(job.events):
                    break
        except OSError:  # browser closed the live log (ConnectionAborted/Reset/BrokenPipe): normal
            pass

    def _post(self):
        if not self.origin_ok():
            return self.send_json({"error": "bad origin"}, 403)
        u = urlparse(self.path)
        b = self.body()
        if u.path == "/api/run":
            try:
                job = Job(b.get("kind", ""), b.get("args", {}) or {})
            except ValueError as e:
                return self.send_json({"error": str(e)}, 400)
            JOBS[job.id] = job
            with QLOCK:
                QUEUE.append(job)
            print(f"[queued {job.id}] {job.kind} {job.args}", flush=True)
            return self.send_json(job.summary())
        if u.path.startswith("/api/jobs/") and u.path.endswith("/stop"):
            job = JOBS.get(u.path.split("/")[3])
            if job:
                with QLOCK:
                    if job in QUEUE:
                        QUEUE.remove(job)
                        job.status = "stopped"
                        finish(job)
                if job.proc and job.proc.poll() is None:
                    job.args["_stopped"] = True
                    job.status = "stopped"
                    job.proc.terminate()
            return self.send_json({"ok": True})
        if u.path == "/api/file":
            rel = b.get("path", "")
            p = safe_path(rel)
            if not p or not is_editable(str(p.relative_to(ROOT))):
                return self.send_json({"error": "this file is read-only in the app"}, 403)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(b.get("content", ""), encoding="utf-8")
            return self.send_json({"ok": True})
        if u.path == "/api/universe":
            groups = b.get("groups", {})
            head = ("# Scan Universe\n\n> The tickers `/scan` checks. US-listed, inside the mandate's three sectors. Edited in the app.\n"
                    "> Holdings and watchlist tickers are always included automatically.\n")
            body = "".join(f"\n## {g}\n{', '.join(dict.fromkeys(t.upper() for t in ts if t))}\n" for g, ts in groups.items())
            (ROOT / "universe.md").write_text(head + body, encoding="utf-8")
            return self.send_json({"ok": True})
        if u.path == "/api/holdings":
            write_lots(b.get("rows", []))
            notify("good", "💼 Portfolio saved", f"{len(b.get('rows', []))} lot(s)", "#/portfolio")
            return self.send_json({"ok": True})
        if u.path == "/api/mytrades":
            return self.send_json(add_mytrade(b))
        if u.path == "/api/settings":
            s = {**settings(), **{k: b[k] for k in DEFAULT_SETTINGS if k in b}}
            SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
            SETTINGS_FILE.write_text(json.dumps(s, indent=1), encoding="utf-8")
            return self.send_json(s)
        if u.path == "/api/git":
            act = b.get("action")
            if act == "pull":
                return self.send_json(sync_once("manual"))
            if act == "push":
                msg = (b.get("message") or "app: update").replace('"', "'")
                r1 = run_cmd(["git", "add", "-A"])
                r2 = run_cmd(["git", "commit", "-m", msg])
                r3 = run_cmd(["git", "push"])
                return self.send_json({"ok": r3["ok"], "out": "\n".join(x["out"] for x in (r1, r2, r3))})
            return self.send_json({"error": "unknown action"}, 400)
        if u.path == "/api/prices/refresh":
            return self.send_json(run_cmd([sys.executable, str(ROOT / "tools" / "fetch_prices.py"), *b.get("tickers", [])], 600))
        if u.path == "/api/paper/update":
            advance_paper()
            return self.send_json({"ok": True})
        if u.path == "/api/lessons/promote":
            return self.send_json(promote_lesson(b.get("line", "")))
        return self.send_json({"error": "not found"}, 404)


def promote_lesson(line: str) -> dict:
    """Move one proposal line from 'Proposals' into the Active rules table as the next L-number."""
    p = ROOT / "lessons.md"
    text = p.read_text(encoding="utf-8")
    if not line or line not in text:
        return {"ok": False, "error": "proposal not found"}
    nums = [int(n) for n in re.findall(r"\| L(\d+) \|", text)]
    nxt = (max(nums) + 1) if nums else 1
    rule = re.sub(r"^-\s*", "", line).strip()
    text = text.replace(line + "\n", "").replace(line, "")
    marker = "\n## Open decisions"
    row = f"| L{nxt} | {rule} | PM approved {date.today().isoformat()} (app) |\n"
    i = text.find(marker)
    text = text[:i].rstrip("\n") + "\n" + row + text[i:] if i != -1 else text + "\n" + row
    p.write_text(text, encoding="utf-8")
    return {"ok": True, "id": f"L{nxt}"}


def main():
    threading.Thread(target=worker, daemon=True).start()
    threading.Thread(target=scheduler, daemon=True).start()
    notify("info", "👋 Fund app started", "Auto-sync and price refresh are on. Change them in Setup.")
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://{HOST}:{PORT}"
    print(f"Hedge Fund app running at {url}  (Ctrl+C to stop). Keep this window open.")
    d = diagnose()
    print(f"Claude Code: {d.get('claude_path') or 'NOT FOUND'} {d.get('claude_version', '')}")
    if "--no-browser" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("bye")


if __name__ == "__main__":
    main()
