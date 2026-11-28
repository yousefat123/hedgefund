---
description: Resume an unfinished pipeline run (e.g. after hitting a usage limit)
---

Big Boss, resume the interrupted run:

1. Read `_state/current-run.md`. If it doesn't exist, say there's nothing to resume and stop.
2. Read the files already produced for the ticked stages. **Do not redo completed stages.**
   If a stage is unticked but its output file looks complete, verify it quickly, tick it and move on.
3. If the run is older than 3 trading days, tell the PM (attended) or note it in the run log (unattended), and
   re-check prices before Graphie or Risk Boss use them, because levels may be stale.
4. Continue from the first unticked stage, following the pipeline, checkpoint and git rules in CLAUDE.md.
5. When finished, move the state file to `_state/done/` and give the normal summary.
