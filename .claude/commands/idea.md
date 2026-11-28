---
description: Run the full fund pipeline on a new idea (Research → Dossi → Steffi → decision memo)
argument-hint: <idea, ticker, or theme>
---

Houston, the PM has a new idea:

> $ARGUMENTS

Run the full pipeline exactly as defined in CLAUDE.md:
1. Read `mandate.md` and `lessons.md`. Frame the idea as a precise question within the mandate universe.
2. Delegate to the `research` subagent.
3. If there's a candidate, delegate the research file to the `dossi-redteam` subagent. Stop if the score is < 7.
4. If it survives, delegate to the `steffi-ta` subagent. If she gives a CONDITIONAL BUY, delegate to
   `risk-manager` (Rita) for sizing and mandate checks.
5. Write the decision memo in `decisions/` from `decisions/_template.md`, update `watchlist/`, and append lessons.
6. Give me a short summary: the decision (BUY / ADD / WATCH-FOR-LEVEL / NO TRADE), why, key levels, and file paths.

Remember: default is NO TRADE, never touch a broker, never invent numbers.
