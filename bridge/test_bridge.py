"""Offline test of the bridge with a fake claude CLI (Linux/macOS)."""
import json, os, stat, sys, tempfile, time
from pathlib import Path
import haiku_bridge_v0_15 as b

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
print("bridge tests passed")
