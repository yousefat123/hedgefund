---
description: Resume an unfinished pipeline run (e.g. after hitting a usage limit)
---

Houston, resume the interrupted run:

1. Read `_state/current-run.md`. If it doesn't exist, say there's nothing to resume and stop.
2. Read the files already produced for the completed stages. Do **not** redo completed stages.
3. Continue from the first unticked stage, following the pipeline and checkpoint rules in CLAUDE.md.
4. When finished, move the state file to `_state/done/` and give the PM the normal summary.
