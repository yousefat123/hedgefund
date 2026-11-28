"""Refresh data/prices/<TICKER>.csv for every ticker the fund tracks (needs internet + `pip install yfinance`).

Usage:  python tools/fetch_prices.py            # holdings, watchlist, paper trades, benchmarks
        python tools/fetch_prices.py NVDA AMD   # specific tickers

If yfinance or the network is unavailable it says so and exits 0. Agents then append verified closes by hand
(date,open,high,low,close,volume; unknown o/h/l may repeat the close) and cite the source in their report.
"""
import sys

from fundlib import BENCHMARKS, PRICES_DIR, ROOT, read_frontmatter, read_paper


def tracked_tickers() -> list[str]:
    t = set(BENCHMARKS)
    for p in (ROOT / "watchlist").glob("*.md"):
        if not p.name.startswith("_"):
            t.add(p.stem.upper())
    for r in read_paper():
        t.add(r["ticker"].upper())
    for line in (ROOT / "mandate.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and line.split("|")[1].strip().isupper() and 1 < len(line.split("|")[1].strip()) <= 5:
            t.add(line.split("|")[1].strip())
    t.discard("TICKER")
    return sorted(t)


def main():
    tickers = [a.upper() for a in sys.argv[1:]] or tracked_tickers()
    try:
        import yfinance as yf
    except ImportError:
        print("yfinance not installed (pip install yfinance). Skipping price refresh.")
        return
    PRICES_DIR.mkdir(parents=True, exist_ok=True)
    ok, failed = [], []
    for t in tickers:
        try:
            df = yf.download(t, period="2y", interval="1d", auto_adjust=False, progress=False)
            if df is None or df.empty:
                failed.append(t)
                continue
            if hasattr(df.columns, "levels"):
                df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
            df = df.reset_index()[["Date", "Open", "High", "Low", "Close", "Volume"]]
            df.columns = ["date", "open", "high", "low", "close", "volume"]
            df["date"] = df["date"].dt.strftime("%Y-%m-%d")
            df.round(4).to_csv(PRICES_DIR / f"{t}.csv", index=False)
            ok.append(t)
        except Exception as e:  # network blocked, bad ticker, etc.
            failed.append(f"{t} ({type(e).__name__})")
    print(f"updated {len(ok)}: {' '.join(ok)}")
    if failed:
        print(f"failed {len(failed)}: {' '.join(failed)}")


if __name__ == "__main__":
    main()
