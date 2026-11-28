---
description: Run the full fund pipeline on an idea, ticker or theme (Research → Police → Graphie → Risk Boss → memo)
argument-hint: <ticker, theme or question>
---

Big Boss, the PM has an idea:

> $ARGUMENTS

1. Check `_state/current-run.md` first. If a run is unfinished, handle it as CLAUDE.md says.
2. Read `mandate.md`, `frameworks/` and `lessons.md`. **Frame** the idea as a precise question inside the mandate
   universe (max 3 tickers to deep-analyze), and state the intent: buy / add / review held.
3. Create `_state/current-run.md` with the stage checkboxes.
4. Run the pipeline from CLAUDE.md, checkpointing and committing after each stage:
   `research` → `police-redteam` (stop if < 7) → `graphie-ta` → `risk-boss` (only on CONDITIONAL BUY).
5. Write the decision memo from `decisions/_template.md`, update `watchlist/`, append lessons, final commit.
6. Reply with:
   - **Decision:** BUY / ADD / WATCH-FOR-LEVEL / HOLD / TRIM / EXIT / NO TRADE
   - **Why:** 1–2 lines (and the veto or gate that decided it)
   - **Trigger / levels / expiry**, and **size** if a buy
   - **Files** written

Default is NO TRADE. Never touch a broker. Never invent numbers.
