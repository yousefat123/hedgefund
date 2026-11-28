# Machine-readable files (feed the dashboard)

The markdown files are for reading. These JSON sidecars are what `tools/build_site.py` draws.
**Write them in the same step as the markdown.** Unknown values are `null`, never guessed.

## `decisions/YYYY-MM-DD-<TICKER>.json` (one per decision memo, same base name)
```json
{
  "ticker": "AMD",
  "date": "2026-11-28",
  "intent": "buy",
  "decision": "WATCH-FOR-LEVEL",
  "decided_by_gate": "graphie",
  "sleeve": "3-year",
  "one_line": "Quality semis name, but STAND DOWN: extended 18% above the 50 SMA. Watch 142.",
  "price": {"value": 151.20, "asof": "2026-11-27", "kind": "close"},
  "gates": {
    "mandate": {"pass": true, "note": "in universe"},
    "fa":      {"pass": true, "composite": 52, "band": "Buy on weakness", "vetoes": []},
    "police":  {"pass": true, "score": 7, "verified": "5/5"},
    "graphie": {"pass": false, "verdict": "STAND DOWN", "score": 12, "veto": null},
    "risk":    {"pass": null, "verdict": null, "starter_pct": null, "max_pct": null}
  },
  "plan": {"trigger_type": "below", "trigger": 142.0, "trigger_text": "pullback to the 50 SMA ~142",
           "expiry": "2027-01-27", "stop": 129.5, "t1": 168.0, "t2": 185.0, "rr": 2.1},
  "valuation": {
    "weighted": 172.0, "asymmetry": 2.3, "implied_growth_pct": 14.0, "hist_growth_pct": 21.0,
    "scenarios": [
      {"name": "Bear", "weight": 0.25, "value": 110.0, "t3": 125.0, "t5": 140.0},
      {"name": "Base", "weight": 0.50, "value": 175.0, "t3": 205.0, "t5": 240.0},
      {"name": "Bull", "weight": 0.25, "value": 230.0, "t3": 290.0, "t5": 360.0}
    ]
  },
  "thesis": "…", "falsifier": "…", "invalidation": "…",
  "risks": ["…", "…", "…"],
  "next_review": "2026-12-12",
  "research_file": "research/2026-11-28-amd.md"
}
```
Use `null` for gates that didn't run (an earlier gate stopped the run).

## `research/YYYY-MM-DD-scan.json` (written by /scan)
```json
{
  "date": "2026-11-28", "asof": "2026-11-27 close", "screened": 62,
  "shortlist": [
    {"ticker": "XYZ", "lens": "A", "price": 88.1, "off_high_pct": -27, "fpe_vs_median_pct": -22,
     "above_rising_200": true, "why": "…", "risk": "…", "deep_dived": true}
  ]
}
```

## `paper/trades.csv`
See `paper/README.md`. Big Boss appends a PENDING row for every BUY / ADD / CONDITIONAL BUY with a trigger.

## `data/prices/<TICKER>.csv`
`date,open,high,low,close,volume`, refreshed by `python tools/fetch_prices.py` when internet + yfinance are
available. Otherwise, append verified closes by hand.
