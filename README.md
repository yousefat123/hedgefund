# One-Person Hedge Fund

A team of AI agents in Claude Code that researches, red-teams, times and sizes investment ideas, then
hands **you** a decision memo. **It never trades.** You execute every order yourself.

## The team
| Agent | File | Job |
|---|---|---|
| **Big Boss** | `CLAUDE.md` | You talk to him. Runs the pipeline, routes work, keeps the brain, commits to git |
| **Research** | `.claude/agents/research.md` | FA Desk: mandate gate, filings, FA score + vetoes, reverse DCF, bear/base/bull, 3/5-yr targets |
| **Police** | `.claude/agents/police-redteam.md` | Red team on Opus: re-verifies numbers, pre-mortem, attacks, score 0–10 (below 7 stops) |
| **Graphie** | `.claude/agents/graphie-ta.md` | TA Desk: computed indicators, 11 rules, V1–V4, Conditional Buy with trigger + expiry |
| **Risk Boss** | `.claude/agents/risk-boss.md` | Mandate compliance, position size, concentration, 25% tax on switches. Can block |
| **Tester** | `.claude/agents/tester.md` | Real-data backtests + weekly audit of the fund's own calls |

**Pipeline:** Research → Police → Graphie → Risk Boss → decision memo. Any gate can stop it, and a buy needs all four.

## Repo map
| Path | What it is |
|---|---|
| `universe.md` | The tickers `/scan` hunts through. Edit freely |
| `mandate.md` | Your investment policy: sleeves, universe, sizing, rules. **The most important file** |
| `frameworks/` | Your FA Desk and TA Desk specs (binding). Paste them in, see `frameworks/README.md` |
| `lessons.md` | Active rules (L1…), open decisions, observations, proposals |
| `watchlist/` | One living note per ticker (`_template.md`) |
| `decisions/` | One memo per decision, including NO TRADE (`_template.md`) |
| `research/` | Dated research reports, reviews, weekly memos, backtests |
| `data/` | Price CSVs and backtest scripts |
| `app/` | The desktop app (server + UI). `start.bat` launches it |
| `tools/` | Price fetcher, paper-trading engine, JSON schema for the app |
| `paper/` | Paper portfolio ledger + rules |
| `portfolio/` | Your real trades log (from the app) |
| `_state/` | `current-run.md` checkpoint, `done/` finished runs, `runs/` background run logs |
| `.claude/commands/` | The slash commands below |
| `.claude/settings.json` | Permissions: web, files, git, python allowed; force-push and `rm -rf` blocked |

## 🖥 The app (Command Center)
**Double-click `start.bat`** (or `py app\server.py`). The app opens in your browser at http://127.0.0.1:8765.
Everything is buttons, so no chat is needed:

| Page | What you do there |
|---|---|
| **Dashboard** | What needs you, open buy plans with live distance to the trigger, paper fund vs. QQQ/SPY, latest scan, decisions, activity |
| **Run Center** | Launch any job (scan, analyze, review, weekly, chart, FA, backtest, ask Big Boss, resume). Watch every agent, search and file **live**; stop a run; see run history |
| **Opportunities** | Latest scan shortlist; one click analyzes a name |
| **Watchlist** | Holdings with P/L, watchlist with flags; a ticker page with price chart, SMAs and plan levels |
| **Decisions** | Each memo as a visual report: 5 gates, chart with trigger/stop/targets, bear/base/bull fan with 3/5-yr targets |
| **Paper Fund** | The bot's track record: every recommended buy traded on paper, equity curve vs. QQQ/SPY |
| **My Trades** | Log what you actually did ("I bought" on any plan); optionally updates the fund's brain |
| **Activity** | Notifications, fund history (git), background run logs, reports |
| **Setup** | Edit mandate, universe (ticker chips), lessons (approve proposals), agents, commands, frameworks; git sync; prices; app settings |

**Live:** the app pulls results from background runs every 10 minutes, refreshes prices hourly, and shows toasts and
desktop notifications for finished runs, triggers hit, stops hit, expiries and new flags. Runs use `claude -p` with
your subscription login (the app strips any `ANTHROPIC_API_KEY`), one at a time, with the rest queued.

Needs: Python 3.10+ and Claude Code. Prices need `pip install yfinance` (optional; without it, agents add closes).

## Setup (Windows)
1. **Claude Code:** `irm https://claude.ai/install.ps1 | iex`, then reopen PowerShell.
   Check with `claude --version`. If it asks for Git Bash, install Git for Windows.
2. **Use your subscription, not an API key:** `echo $env:ANTHROPIC_API_KEY` must print nothing.
   In Claude Code, run `/login` and choose your Claude (Pro/Max) account, then check with `/status`.
3. **Python** (optional but recommended, used for indicator math and backtests): install it from python.org,
   then `pip install pandas yfinance`.
4. **Obsidian:** Open folder as vault → this repo folder. That's your view of the brain.
5. **Fill in `mandate.md`** (resolve the `[confirm]` items) and **paste your framework files** into `frameworks/`.

## Daily use
```powershell
cd C:\Users\youse\projects\hedgefund
git pull
claude
```
| You type | What happens |
|---|---|
| `NVDA` | Big Boss asks: buy / add / review held / chart only? |
| `/idea <ticker, theme or question>` | Full pipeline → decision memo |
| `chart NVDA` | Graphie only |
| `fa NVDA` | Research only |
| `police research/<file>.md` | Police re-attacks an existing report |
| `test <rule>` | Tester backtests a rule on real data |
| `/scan [focus]` or "any trades?" | Hunts `universe.md` for cheap quality + buy setups (long only), deep-dives the best 1–2 |
| `/review [tickers]` | Re-checks the watchlist; flags 🔴 invalidation · 🟢 trigger · ⏰ expiry · 🟡 news |
| `/weekly` | Weekly memo: risk check, self-audit, earnings calendar, focus for next week |
| `/journal bought NBIS 2% at 92.40` | Logs a real trade against its decision memo |
| `/resume` | Continues a run that stopped (e.g. at a usage limit) |

## Usage limits
The fund runs on your Pro/Max plan, which has 5-hour and weekly limits.
- When you hit a limit, **decline** any offer to switch to API credits or extra usage. It just stops.
- Every stage is checkpointed in `_state/current-run.md` and committed, so nothing is lost.
- After the reset: `claude`, then `/resume`.
- Keep runs small (max 3 tickers). `/review` only re-runs agents on flagged tickers.

## Background runs (scheduled)
Scheduled tasks run in the cloud on this GitHub repo, so your PC can be off. Each run starts in **unattended mode**:
no questions, resume any unfinished run first, commit + push at the end, and a ≤ 6-line summary with the most
important flag first. Run logs go to `_state/runs/`.
Suggested: `/review` Mon–Fri after the US close, `/weekly` on Saturday morning. Do a `git pull` before you work locally.

## Guardrails (don't remove)
- No broker or trading-API connection. Ever.
- Every number has a source + date; "unknown" beats a guess.
- No account numbers or personal identifiers in this repo.
- Unattended runs never change `mandate.md`, `frameworks/` or Active rules.
- For big decisions, get a second opinion from a different AI model on the research + Police sections.
- AI-assisted investing has a short track record. Size accordingly.

*This is a research tool, not financial advice. You make and own every decision.*
