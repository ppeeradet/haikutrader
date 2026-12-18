"""Offline test of the bridge with a fake claude CLI (Linux/macOS)."""
import json, os, stat, sys, tempfile, time
from pathlib import Path
import haiku_bridge_v0_16 as b

d = Path(tempfile.mkdtemp())
fake = d / "claude"

def fake_cli(payload, code=0):
    fake.write_text(f"#!{sys.executable}\nimport sys\nsys.stdin.read()\nprint({payload!r})\nsys.exit({code})\n")
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)

def run(sid, seen=None):
    (d / "X_state.json").write_text(json.dumps({"id": sid, "symbol": "X"}))
    return b.process(str(fake), d, d / "X_state.json", {} if seen is None else seen, str(d), 100)

good = {"action": "BUY", "sl_atr": 1.0, "tp_atr": 2.0, "reason": "a\nb=c"}
fake_cli(json.dumps({"is_error": False, "structured_output": good, "usage": {"input_tokens": 10}}))
assert run("1") is False
assert (d / "X_decision.txt").read_text() == "id=1\naction=BUY\nsl_atr=1.0\ntp_atr=2.0\nreason=a b=c\n"
(d / "X_decision.txt").unlink()
fake_cli(json.dumps({"is_error": False, "structured_output": {**good, "action": "ALL_IN"}}))
assert run("2") is False and not (d / "X_decision.txt").exists()
fake_cli(json.dumps({"is_error": True, "result": "usage limit reached"}), 1)
assert run("3") is True and not (d / "X_decision.txt").exists()
assert b.calls_today(d) == 3
assert b.process(str(fake), d, d / "X_state.json", {"X": "3"}, str(d), 100) is False
assert b.calls_today(d) == 3
# v0.16: one bridge_calls_v2.csv row per call, joinable by call_id
import csv
rows = list(csv.DictReader((d / "bridge_calls_v2.csv").open(encoding="utf-8")))
assert [r["call_id"] for r in rows] == ["1", "2", "3"], rows
assert rows[0]["parse_ok"] == "true" and rows[0]["action"] == "BUY" and rows[0]["role"] == "decide"
assert rows[0]["bridge_version"] == "0.16" and rows[0]["prompt_version"] == b.PROMPT_VERSION and len(b.PROMPT_VERSION) == 8
assert rows[1]["parse_ok"] == "false" and "bad action" in rows[1]["error"]
assert rows[2]["parse_ok"] == "false" and "usage limit" in rows[2]["error"]
assert all(r["retry_count"] == "0" and r["t_request_sent"] and float(r["latency_sec"]) >= 0 for r in rows)
# model_id comes from the CLI's own report
fake_cli(json.dumps({"is_error": False, "structured_output": {**good, "action": "HOLD"}, "modelUsage": {"claude-haiku-5-5-20261101": {}}}))
assert run("4") is False
r = list(csv.DictReader((d / "bridge_calls_v2.csv").open(encoding="utf-8")))[-1]
assert r["model_id"] == "claude-haiku-5-5-20261101" and r["t_state_written"], r
# shadow call on a new entry is logged with role=shadow and the same call_id
fake_cli(json.dumps({"is_error": False, "structured_output": good, "modelUsage": {"m": {}}}))
(d / "X_state.json").write_text(json.dumps({"id": "5", "symbol": "X", "position": None, "can_open": True}))
assert b.process(str(fake), d, d / "X_state.json", {}, str(d), 100) is False
last2 = list(csv.DictReader((d / "bridge_calls_v2.csv").open(encoding="utf-8")))[-2:]
assert [(r["call_id"], r["role"]) for r in last2] == [("5", "decide"), ("5", "shadow")], last2
assert last2[1]["prompt_version"] == b.SHADOW_PROMPT_VERSION
print("bridge tests passed")
