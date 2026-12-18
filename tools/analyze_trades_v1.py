"""HaikuTrader trade analysis v1 (read-only: never writes to the MT5 log folder).

Reads  <symbol>_trades_v2.csv, <symbol>_decisions_v2.csv, bridge_calls_v2.csv, sonnet_shadow.csv
Writes results/report_YYYYMMDD.md and results/trades_YYYYMMDD.csv (in this repo, or --out)

Run:  python tools/analyze_trades_v1.py                       (Windows: reads the MT5 Common Files folder)
      python tools/analyze_trades_v1.py --dir <log folder> --symbol GOLD#
Stdlib only.
"""
import argparse, csv, datetime as dt, math, os, statistics as st
from pathlib import Path

MIN_TRADES = 30
# session by SERVER hour (XM server = UTC+2 winter / UTC+3 summer, so London opens ~10:00, New York ~15:30)
SESSIONS = (("Asia", 0, 10), ("Europe", 10, 15), ("US", 15, 24))
# random-direction baseline from docs/HANDOFF.md section 8 (GOLDmicro M15, SL 1 ATR, BE 1 ATR, hold <= 4h)
RANDOM_NOTE = ("Random direction at the same timing (HANDOFF section 8): mean ~ 0 per trade, SD ~ 1.2 USD per trade "
               "at 0.10 lot GOLDmicro; 100 trades without skill land between -19 and +21 USD (90%).")


def default_dir() -> Path:
    if os.environ.get("HAIKU_DIR"):
        return Path(os.environ["HAIKU_DIR"])
    return Path(os.environ.get("APPDATA", ".")) / "MetaQuotes" / "Terminal" / "Common" / "Files" / "HaikuTrader"


def read_csv(path: Path) -> list:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", errors="replace", newline="") as f:  # read only
        return [r for r in csv.DictReader(f)]


def ptime(s: str):
    s = (s or "").strip()
    for fmt in ("%Y.%m.%d %H:%M:%S", "%Y.%m.%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return dt.datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def num(s, default=None):
    try:
        v = float(s)
        return v if math.isfinite(v) else default
    except (TypeError, ValueError):
        return default


def session(t) -> str:
    if t is None:
        return "?"
    for name, a, b in SESSIONS:
        if a <= t.hour < b:
            return name
    return "?"


def max_dd(rs) -> float:
    peak = cum = dd = 0.0
    for r in rs:
        cum += r
        peak = max(peak, cum)
        dd = max(dd, peak - cum)
    return dd


def q(vals, p):
    if not vals:
        return None
    v = sorted(vals)
    k = (len(v) - 1) * p
    lo, hi = math.floor(k), math.ceil(k)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def f2(x, nd=2):
    return "-" if x is None else f"{x:.{nd}f}"


def opening_decision(trade_open, side, decisions):
    """Last decision that opened this side at or before the fill (within 20 min)."""
    best = None
    for d in decisions:
        t = d["_t"]
        if t is None or d.get("action") != side or "opened" not in (d.get("result") or ""):
            continue
        if t <= trade_open + dt.timedelta(minutes=1) and trade_open - t <= dt.timedelta(minutes=20):
            if best is None or t > best["_t"]:
                best = d
    return best


def build(folder: Path, symbol: str):
    trades = read_csv(folder / f"{symbol}_trades_v2.csv")
    decisions = read_csv(folder / f"{symbol}_decisions_v2.csv")
    calls = read_csv(folder / "bridge_calls_v2.csv")
    shadow = read_csv(folder / "sonnet_shadow.csv")
    for d in decisions:
        d["_t"] = ptime(d.get("server_time"))
    decide_call = {c["call_id"]: c for c in calls if c.get("role") == "decide" and c.get("symbol") == symbol}
    shadow_by_id = {s.get("state_id"): s for s in shadow if s.get("symbol") == symbol}
    rows = []
    for t in trades:
        to, tc = ptime(t.get("open_time")), ptime(t.get("close_time"))
        hold_min = (tc - to).total_seconds() / 60 if to and tc else num(t.get("minutes"))
        bars = None
        if to and tc:
            bars = int((tc.timestamp() // 900) - (to.timestamp() // 900))  # M15 bar closes while holding
        dec = opening_decision(to, t.get("side"), decisions) if to else None
        did = dec.get("id") if dec else ""
        call = decide_call.get(did, {})
        sh = shadow_by_id.get(did)
        agree = "" if not sh else ("agree" if sh.get("agree") == "1" else "disagree")
        rows.append({
            "open_time": t.get("open_time"), "close_time": t.get("close_time"), "side": t.get("side"),
            "lot": t.get("lot"), "r": num(t.get("r")), "profit_usd": num(t.get("profit_usd")),
            "mfe_r": num(t.get("mfe_r")), "mae_r": num(t.get("mae_r")), "close_reason": t.get("close_reason"),
            "be_moved": t.get("be_moved"), "hold_minutes": None if hold_min is None else round(hold_min, 1),
            "hold_bars_m15": bars, "session": session(to), "decision_id": did,
            "prompt_version": call.get("prompt_version") or ("pre-v0.16" if did else "?"),
            "model_id": call.get("model_id", ""), "latency_sec": num(call.get("latency_sec")),
            "sonnet": sonnet_label(agree, sh),
        })
    return rows, {"trades": len(trades), "decisions": len(decisions), "calls": len(calls), "shadow": len(shadow)}


def sonnet_label(agree, sh):
    if not sh:
        return "no shadow"
    if sh.get("sonnet_action") == "error":
        return "shadow error"
    return agree


def summary(rows):
    rs = [r["r"] for r in rows if r["r"] is not None]
    holds = [r["hold_minutes"] for r in rows if r["hold_minutes"] is not None]
    n = len(rs)
    s = {"n": n, "exp": st.mean(rs) if rs else None, "sum": sum(rs) if rs else None,
         "win": (sum(1 for r in rs if r > 0.05) / n) if n else None,
         "be": (sum(1 for r in rs if abs(r) <= 0.05) / n) if n else None,
         "dd": max_dd(rs) if rs else None, "sd": st.stdev(rs) if n > 1 else None,
         "hold_avg": st.mean(holds) if holds else None, "hold_med": st.median(holds) if holds else None}
    return s


def group_table(rows, key):
    groups = {}
    for r in rows:
        groups.setdefault(r[key] or "?", []).append(r)
    lines = [f"| {key} | trades | expectancy R | win % | total R | max DD R |", "|---|---|---|---|---|---|"]
    for g in sorted(groups):
        s = summary(groups[g])
        lines.append(f"| {g} | {s['n']} | {f2(s['exp'])} | {f2(None if s['win'] is None else s['win'] * 100, 0)} | "
                     f"{f2(s['sum'])} | {f2(s['dd'])} |")
    return "\n".join(lines)


def report(rows, counts, symbol, folder) -> str:
    s = summary(rows)
    mfe = [r["mfe_r"] for r in rows if r["mfe_r"] is not None]
    mae = [r["mae_r"] for r in rows if r["mae_r"] is not None]
    lat = [r["latency_sec"] for r in rows if r["latency_sec"] is not None]
    out = [f"# HaikuTrader report {dt.date.today():%Y-%m-%d} ({symbol})", "",
           f"Source: `{folder}` · rows read: trades {counts['trades']}, decisions {counts['decisions']}, "
           f"bridge calls {counts['calls']}, Sonnet shadow {counts['shadow']}", ""]
    if s["n"] < MIN_TRADES:
        out += [f"> **WARNING: only {s['n']} closed trades (< {MIN_TRADES}). Nothing here is conclusive; "
                "early results are indistinguishable from luck.**", ""]
    out += ["## Overall", "",
            "| metric | value |", "|---|---|",
            f"| trades | {s['n']} |", f"| expectancy (R/trade) | {f2(s['exp'], 3)} |", f"| total R | {f2(s['sum'])} |",
            f"| win rate (R > 0.05) | {f2(None if s['win'] is None else s['win'] * 100, 1)}% |",
            f"| break-even (abs R <= 0.05) | {f2(None if s['be'] is None else s['be'] * 100, 1)}% |",
            f"| max drawdown (R, closed trades) | {f2(s['dd'])} |",
            f"| hold minutes avg / median | {f2(s['hold_avg'], 0)} / {f2(s['hold_med'], 0)} |",
            f"| MFE R p25 / p50 / p75 / max | {f2(q(mfe, .25))} / {f2(q(mfe, .5))} / {f2(q(mfe, .75))} / {f2(max(mfe) if mfe else None)} |",
            f"| MAE R p25 / p50 / p75 / max | {f2(q(mae, .25))} / {f2(q(mae, .5))} / {f2(q(mae, .75))} / {f2(max(mae) if mae else None)} |",
            f"| latency of opening decision (s) median / max | {f2(q(lat, .5), 1)} / {f2(max(lat) if lat else None, 1)} |",
            "", "## Versus random direction", "", RANDOM_NOTE]
    if s["n"] > 1 and s["sd"]:
        band = 1.645 * s["sd"] / math.sqrt(s["n"])
        verdict = "outside" if abs(s["exp"]) > band else "inside"
        out += ["", f"With the observed SD of {s['sd']:.2f} R per trade, a no-skill system (mean 0 R) would show an "
                f"expectancy between {-band:+.3f} and {band:+.3f} R in 90% of samples of {s['n']} trades. "
                f"Observed {s['exp']:+.3f} R is **{verdict}** that band."]
    out += ["", "## By session (server time)", "", group_table(rows, "session"),
            "", "## By direction", "", group_table(rows, "side"),
            "", "## By prompt version", "", group_table(rows, "prompt_version"),
            "", "## By Sonnet shadow", "", group_table(rows, "sonnet"),
            "", "## Trades", "",
            "| open | side | R | MFE | MAE | hold min | bars | close reason | latency s | Sonnet |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['open_time']} | {r['side']} | {f2(r['r'])} | {f2(r['mfe_r'])} | {f2(r['mae_r'])} | "
                   f"{f2(r['hold_minutes'], 0)} | {r['hold_bars_m15'] if r['hold_bars_m15'] is not None else '-'} | "
                   f"{r['close_reason']} | {f2(r['latency_sec'], 1)} | {r['sonnet']} |")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", type=Path, default=default_dir(), help="MT5 HaikuTrader log folder (read only)")
    ap.add_argument("--symbol", default="GOLD#")
    here = Path(__file__).resolve().parent  # repo: tools/ -> results/ ; flat Dell folder: ./results
    ap.add_argument("--out", type=Path, default=(here.parent if here.name == "tools" else here) / "results")
    a = ap.parse_args()
    if a.out.resolve() == a.dir.resolve():
        raise SystemExit("--out must not be the log folder (this script never writes there)")
    rows, counts = build(a.dir, a.symbol)
    a.out.mkdir(parents=True, exist_ok=True)
    stamp = f"{dt.date.today():%Y%m%d}"
    md = a.out / f"report_{stamp}.md"
    md.write_text(report(rows, counts, a.symbol, a.dir), encoding="utf-8")
    with (a.out / f"trades_{stamp}.csv").open("w", newline="", encoding="utf-8") as f:
        cols = list(rows[0]) if rows else ["open_time"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    n = sum(1 for r in rows if r["r"] is not None)
    print(f"{n} trades -> {md}")
    if n < MIN_TRADES:
        print(f"WARNING: fewer than {MIN_TRADES} trades; results are not conclusive yet.")


if __name__ == "__main__":
    main()
