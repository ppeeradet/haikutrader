"""Offline test of analyze_trades_v1.py with a small synthetic log folder."""
import csv, subprocess, sys, tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
d, out = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())

def write(name, header, rows):
    with (d / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

write("GOLD#_trades_v2.csv", "open_time,close_time,minutes,position,side,lot,open_price,close_price,profit_usd,risk_usd,r,close_reason,atr_entry,sl_dist,spread_entry,spread_exit,mfe_r,mae_r,be_moved".split(","), [
    ["2026.12.18 05:00:07", "2026.12.18 07:31:00", 150, 1, "SELL", 0.01, 3678.72, 3667.42, 11.3, 9.42, 1.2, "tp", 6, 9.42, .3, .3, 1.3, .2, 1],
    ["2026.12.18 12:15:02", "2026.12.18 12:44:00", 29, 2, "BUY", 0.01, 3670, 3660, -10, 10, -1.0, "sl", 6, 10, .3, .3, .1, 1.0, 0],
    ["2026.12.18 16:00:05", "2026.12.18 17:00:00", 60, 3, "BUY", 0.01, 3670, 3670.3, .3, 10, 0.03, "be", 6, 10, .3, .3, 1.0, .4, 1]])
write("GOLD#_decisions_v2.csv", "server_time,id,action,sl_atr,tp_atr,bid,ask,spread,atr14,result,reason".split(","), [
    ["2026.12.18 05:00", "s1", "SELL", 1.5, 2.3, 1, 1, .3, 6, "opened 0.01 lot, risk 9.42 USD", "x"],
    ["2026.12.18 12:15", "s2", "BUY", 1.5, 2.3, 1, 1, .3, 6, "opened 0.01 lot, risk 10.00 USD", "x"],
    ["2026.12.18 15:45", "s3x", "BUY", 1.5, 2.3, 1, 1, .3, 6, "skip: spread", "x"],
    ["2026.12.18 16:00", "s3", "BUY", 1.5, 2.3, 1, 1, .3, 6, "opened 0.01 lot, risk 10.00 USD", "x"]])
write("bridge_calls_v2.csv", ["call_id", "symbol", "role", "prompt_version", "model_id", "latency_sec"], [
    ["s2", "GOLD#", "decide", "e061b64e", "claude-haiku-5-5", "4.2"], ["s3", "GOLD#", "decide", "e061b64e", "claude-haiku-5-5", "5.0"]])
write("sonnet_shadow.csv", ["symbol", "state_id", "sonnet_action", "agree"], [["GOLD#", "s2", "HOLD", "0"], ["GOLD#", "s3", "BUY", "1"]])
before = {p.name: p.read_bytes() for p in d.iterdir()}

p = subprocess.run([sys.executable, str(here / "analyze_trades_v1.py"), "--dir", str(d), "--out", str(out)], capture_output=True, text=True)
assert p.returncode == 0, p.stderr
assert "WARNING" in p.stdout
assert {q.name: q.read_bytes() for q in d.iterdir()} == before, "log folder must stay untouched"
md = next(out.glob("report_*.md")).read_text(encoding="utf-8")
rows = list(csv.DictReader(next(out.glob("trades_*.csv")).open(encoding="utf-8")))
assert [r["decision_id"] for r in rows] == ["s1", "s2", "s3"]
assert rows[0]["prompt_version"] == "pre-v0.16" and rows[1]["prompt_version"] == "e061b64e"
assert [r["sonnet"] for r in rows] == ["no shadow", "disagree", "agree"]
assert rows[0]["hold_minutes"] == "150.9" and rows[0]["hold_bars_m15"] == "10" and rows[1]["session"] == "Europe" and rows[2]["session"] == "US"
assert "| trades | 3 |" in md and "| total R | 0.23 |" in md and "| max drawdown (R, closed trades) | 1.00 |" in md
print("analyze tests passed")
