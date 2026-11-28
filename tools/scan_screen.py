"""Quick /scan screen: technicals from data/prices + a few yfinance fundamentals.

Usage: python tools/scan_screen.py T1 T2 ...   -> prints CSV to stdout
Fundamentals come from yfinance .info / .calendar (aggregator, quick screen only; deep dives use filings).
"""
import sys
import csv
import io

import pandas as pd

from fundlib import PRICES_DIR


def tech(t):
    df = pd.read_csv(PRICES_DIR / f"{t}.csv").dropna()
    c = df["close"]
    last = c.iloc[-1]
    hi52 = df["high"].iloc[-252:].max()
    s200 = c.rolling(200).mean()
    s50 = c.rolling(50).mean()
    slope200 = (s200.iloc[-1] / s200.iloc[-21] - 1) * 100 if len(c) > 221 else None
    vol20 = (df["volume"].iloc[-20:] * c.iloc[-20:]).mean() / 1e6
    return dict(asof=df["date"].iloc[-1], price=round(last, 2), off_high=round((last / hi52 - 1) * 100, 1),
                vs200=round((last / s200.iloc[-1] - 1) * 100, 1) if pd.notna(s200.iloc[-1]) else None,
                slope200_1m=round(slope200, 2) if slope200 is not None else None,
                vs50=round((last / s50.iloc[-1] - 1) * 100, 1), adv_musd=round(vol20, 0))


def fund(t):
    out = dict(mcap_b=None, fpe=None, tpe=None, fcf_yield=None, rev_g=None, earn_g=None, op_margin=None, next_earn=None)
    try:
        import yfinance as yf
        tk = yf.Ticker(t)
        i = tk.info
        mc = i.get("marketCap")
        out["mcap_b"] = round(mc / 1e9, 1) if mc else None
        out["fpe"] = round(i["forwardPE"], 1) if i.get("forwardPE") else None
        out["tpe"] = round(i["trailingPE"], 1) if i.get("trailingPE") else None
        fcf = i.get("freeCashflow")
        out["fcf_yield"] = round(fcf / mc * 100, 1) if fcf and mc else None
        out["rev_g"] = round(i["revenueGrowth"] * 100, 1) if i.get("revenueGrowth") is not None else None
        out["earn_g"] = round(i["earningsGrowth"] * 100, 1) if i.get("earningsGrowth") is not None else None
        out["op_margin"] = round(i["operatingMargins"] * 100, 1) if i.get("operatingMargins") is not None else None
        try:
            cal = tk.calendar
            ed = cal.get("Earnings Date") if isinstance(cal, dict) else None
            if ed:
                out["next_earn"] = str(ed[0])
        except Exception:
            pass
    except Exception as e:
        out["err"] = type(e).__name__
    return out


def main():
    rows = []
    for t in sys.argv[1:]:
        r = {"ticker": t}
        r.update(tech(t))
        r.update(fund(t))
        rows.append(r)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=keys)
    w.writeheader()
    w.writerows(rows)
    print(buf.getvalue())


if __name__ == "__main__":
    main()
