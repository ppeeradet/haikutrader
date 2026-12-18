"""Summarise bridge_usage.csv: tokens per day and what the same calls would cost on the paid API.

Usage:  python token_report_v0_10.py [path\\to\\bridge_usage.csv]
Default path: %APPDATA%\\MetaQuotes\\Terminal\\Common\\Files\\HaikuTrader\\bridge_usage.csv
Writes token_report.csv next to the log. Stdlib only.
"""
import csv, os, sys
from collections import defaultdict
from pathlib import Path

# Claude Haiku 5.5, USD per million tokens, prompts up to 100K tokens
# (https://platform.claude.com/docs/en/about-claude/pricing, read 2026-12-18).
# claude -p writes the cache with the 1-hour price.
PRICE = {"input": 0.10, "cache_write": 0.20, "cache_read": 0.01, "output": 0.50}
TRADING_DAYS_PER_MONTH = 22


def num(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return 0


def main():
    default = Path(os.environ.get("APPDATA", ".")) / "MetaQuotes/Terminal/Common/Files/HaikuTrader/bridge_usage.csv"
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    days = defaultdict(lambda: defaultdict(int))
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = days[r["time"][:10]]
            d["calls"] += 1
            d["errors"] += r["status"] == "error"
            for k in PRICE:
                d[k] += num(r.get(k))
    rows = []
    for day in sorted(days):
        d = days[day]
        usd = sum(d[k] * PRICE[k] for k in PRICE) / 1e6
        rows.append({"date": day, "calls": d["calls"], "errors": d["errors"],
                     **{k: d[k] for k in PRICE},
                     "total_tokens": sum(d[k] for k in PRICE), "api_usd": round(usd, 4)})
    out = path.with_name("token_report.csv")
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f"{'date':10} {'calls':>5} {'err':>3} {'tokens':>9} {'API USD':>8}")
    for r in rows:
        print(f"{r['date']:10} {r['calls']:>5} {r['errors']:>3} {r['total_tokens']:>9} {r['api_usd']:>8.4f}")
    full = [r for r in rows if r["calls"] >= 40] or rows
    avg = sum(r["api_usd"] for r in full) / len(full)
    print(f"\naverage API cost per day: {avg:.3f} USD  ->  about {avg * TRADING_DAYS_PER_MONTH:.2f} USD per month")
    print(f"saved: {out}")


if __name__ == "__main__":
    main()
