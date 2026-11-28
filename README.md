# One-Person Hedge Fund: Claude Code starter kit

An AI "fund team" that researches, red-teams and times ideas, then hands **you** a decision memo.
It never trades. You execute manually.

## Team
- **Houston** (`CLAUDE.md`): chief of staff, runs the pipeline, maintains the brain
- **Research** (`.claude/agents/research.md`): fundamentals, filings, valuation
- **Dossi** (`.claude/agents/dossi-redteam.md`): red team, runs on a *different model* (Opus)
- **Steffi** (`.claude/agents/steffi-ta.md`): technicals and entry timing
- **Desmond** (`.claude/agents/desmond-backtest.md`): backtests and weekly self-audit

## Setup (≈30 min)
1. **Subscription:** use Claude Pro/Max login, not a pay-per-token API key, so there are no surprise bills.
   If you ever use an API key, set a hard monthly spend limit and turn off auto-reload.
2. **Install Claude Code:** see https://docs.claude.com (Claude Code → Quickstart). Log in with your Claude account.
3. **Unzip** this folder to e.g. `~/hedgefund`.
4. **Open it in Obsidian** as a vault (Open folder as vault). That's your "corporate brain" viewer.
5. **Fill in `mandate.md`.** This is the most important step. Paste your FA/TA scoring rules from your Claude Projects.
6. Optional: `git init` so every change the team makes is versioned.

## Daily use
```bash
cd ~/hedgefund
claude
```
| Command | What it does |
|---|---|
| `/idea <idea>` | Full pipeline: Research → Dossi → Steffi → decision memo |
| `/review` | Re-checks all watchlist theses, levels and invalidations |
| `/weekly` | Weekly memo + self-audit + earnings calendar |
| `/journal <trade>` | Logs a trade you actually executed (or skipped) |

Examples:
- `/idea best entry among neocloud stocks (NBIS, CRWV) within my mandate`
- `/idea is AMD still a hold for my 3-year sleeve after the last earnings?`
- `/idea find the 3 most attractive Nasdaq-100 stocks near support with forward P/E below their 5y average`

## Rollout plan
1. **Week 1, pilot:** run `/idea` on 3–5 tickers you already know well. Judge the output: is the analysis deep
   enough, are the numbers right, does Dossi actually push back? Edit the agent files to taste.
2. **Week 2:** start the watchlist, use `/review` mid-week and `/weekly` on Friday.
3. **Week 3+:** automate `/weekly` on a schedule, e.g. a Friday-night scheduled task, or ask Claude to set one up.
4. Every month: promote good proposals in `lessons.md` to active rules.

## Guardrails (don't remove)
- No broker / trading API connection. Ever.
- Numbers must have a source + date; "unknown" beats invented.
- No account numbers or personal identifiers in this folder.
- Second opinion: for big decisions, paste the research file + Dossi's section into ChatGPT/Gemini/Grok
  and ask it to attack the thesis too. A different model has different blind spots.
- AI backtests and AI investing have a short track record. Size positions accordingly.

*This is a research tool, not financial advice. You make and own every decision.*
