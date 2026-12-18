"""HaikuTrader bridge v0.15: MT5 state file -> `claude -p` (plan login) -> decision file.

Sends no orders. The EA validates every answer and applies all risk rules.
Stdlib only.  Run:  python haiku_bridge_v0_15.py          (loop)
                    python haiku_bridge_v0_15.py --test   (one sample call, shows token use)
"""
import argparse, csv, datetime as dt, json, os, shutil, socket, subprocess, sys, tempfile, time
from pathlib import Path

MODEL = "claude-haiku-5-5"
SHADOW_MODEL = "claude-sonnet-5-5"  # second opinion on entries only; logged, never traded
TIMEOUT_S = 90
LIMIT_PAUSE_S = 1800
ACTIONS = ("BUY", "SELL", "HOLD", "CLOSE")
RECENT = {}  # symbol -> last answers (lost on restart, acceptable)
SCHEMA = {
    "type": "object",
    "properties": {
        "action": {"type": "string", "enum": list(ACTIONS)},
        "sl_atr": {"type": "number"},
        "tp_atr": {"type": "number"},
        "reason": {"type": "string"},
    },
    "required": ["action", "sl_atr", "tp_atr", "reason"],
    "additionalProperties": False,
}
SYSTEM = """You trade one symbol on a small DEMO account. Priority: protect capital, then profit after spread.
You get closed bars [time,open,high,low,close,tick_volume] (oldest first), indicators and any open position.
Use only that data; you have no news feed. Decide by your own analysis.
- No position: BUY, SELL or HOLD. HOLD unless the edge clearly exceeds the spread. If can_open is false, answer HOLD.
- Open position: HOLD or CLOSE.
- sl_atr: stop distance in ATR14 units, inside [sl_atr_min, sl_atr_max]. tp_atr: target in ATR14 units, 0 = no target; if set, at least 1.5 x sl_atr (the EA raises smaller targets).
- Once profit reaches the stop distance (1R) the EA moves the stop to break-even.
- recent_decisions: your own last answers on this symbol. Do not flip direction without new evidence in the bars.
- reason: one short English sentence."""

SHADOW_SCHEMA = {
    "type": "object",
    "properties": {
        "action": {"type": "string", "enum": ["BUY", "SELL", "HOLD"]},
        "reason": {"type": "string"},
    },
    "required": ["action", "reason"],
    "additionalProperties": False,
}
SHADOW_SYSTEM = """You review a proposed trade on a small DEMO account. Priority: protect capital, then profit after spread.
You get closed bars [time,open,high,low,close,tick_volume] (oldest first), indicators, and in "proposal" the entry another model wants.
Use only that data; you have no news feed. Decide independently: BUY, SELL or HOLD (HOLD unless the edge clearly exceeds the spread).
The EA moves the stop to break-even at 1R and needs a target of at least 1.5R.
reason: one short English sentence."""


def common_dir() -> Path:
    base = os.environ.get("HAIKU_DIR")
    if base:
        return Path(base)
    return Path(os.environ["APPDATA"]) / "MetaQuotes" / "Terminal" / "Common" / "Files" / "HaikuTrader"


def find_claude() -> str:
    path = os.environ.get("CLAUDE_EXE") or shutil.which("claude")
    if not path:
        sys.exit("claude CLI not found. Install Claude Code, then run `claude` once and log in with your Pro account.")
    if path.lower().endswith((".cmd", ".bat")):
        sys.exit(f"{path} is a .cmd shim which mangles JSON arguments. Install the native claude.exe or set CLAUDE_EXE.")
    return path


def ask(claude: str, state: dict, workdir: str, model=MODEL, system=SYSTEM, schema=None, timeout=TIMEOUT_S):
    env = dict(os.environ)
    for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):  # keep usage on the Pro plan, never paid API
        env.pop(k, None)
    cmd = [claude, "-p", "--model", model, "--effort", "low",
           "--output-format", "json", "--json-schema", json.dumps(schema or SCHEMA),
           "--system-prompt", system, "--tools", "", "--strict-mcp-config",
           "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence"]
    p = subprocess.run(cmd, input=json.dumps(state, separators=(",", ":")), capture_output=True,
                       text=True, encoding="utf-8", timeout=timeout, cwd=workdir, env=env)
    try:
        out = json.loads(p.stdout)
    except ValueError:
        raise RuntimeError(f"bad CLI output (exit {p.returncode}): {(p.stderr or p.stdout)[:300]}")
    if p.returncode != 0 or out.get("is_error"):
        raise RuntimeError(str(out.get("result") or p.stderr)[:300])
    ans = out.get("structured_output")
    if ans is None:
        ans = json.loads(out.get("result", ""))
    return (validate(ans) if schema is None else ans), out.get("usage", {})


def validate(a: dict) -> dict:
    if a.get("action") not in ACTIONS:
        raise ValueError(f"bad action {a.get('action')!r}")
    sl, tp = float(a["sl_atr"]), float(a["tp_atr"])
    if not (0 <= sl <= 10 and 0 <= tp <= 20):  # also rejects NaN
        raise ValueError("sl_atr/tp_atr out of range")
    reason = " ".join(str(a.get("reason", "")).split())[:200]
    return {"action": a["action"], "sl_atr": sl, "tp_atr": tp, "reason": reason}


def write_decision(path: Path, state_id: str, a: dict):
    text = "".join(f"{k}={v}\n" for k, v in {"id": state_id, **a}.items())
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text, encoding="utf-8")
    for _ in range(10):  # the EA may be reading the old file
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.2)
    raise RuntimeError(f"cannot replace {path}")


def log_usage(folder: Path, symbol: str, status: str, seconds: float, u: dict):
    path = folder / "bridge_usage.csv"
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time", "symbol", "status", "seconds", "input", "cache_read", "cache_write", "output"])
        w.writerow([dt.datetime.now().isoformat(timespec="seconds"), symbol, status, round(seconds, 1),
                    u.get("input_tokens", ""), u.get("cache_read_input_tokens", ""),
                    u.get("cache_creation_input_tokens", ""), u.get("output_tokens", "")])


def shadow(claude, folder: Path, state: dict, answer: dict, workdir: str):
    """Ask the second model about an entry Haiku just made. Logging only: never affects trading or pauses."""
    st = dict(state, proposal={k: answer[k] for k in ("action", "sl_atr", "tp_atr", "reason")})
    st.pop("recent_decisions", None)
    start, u, act, why = time.time(), {}, "error", ""
    try:
        res, u = ask(claude, st, workdir, model=SHADOW_MODEL, system=SHADOW_SYSTEM, schema=SHADOW_SCHEMA, timeout=150)
        act = res.get("action", "error") if res.get("action") in ("BUY", "SELL", "HOLD") else "error"
        why = " ".join(str(res.get("reason", "")).split())[:200]
    except Exception as e:
        why = str(e)[:200]
    path = folder / "sonnet_shadow.csv"
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time", "symbol", "state_id", "server_time", "haiku_action", "sl_atr", "tp_atr", "sonnet_action",
                        "agree", "seconds", "input", "cache_read", "cache_write", "output", "sonnet_reason"])
        w.writerow([dt.datetime.now().isoformat(timespec="seconds"), state.get("symbol"), state.get("id"), state.get("server_time"),
                    answer["action"], answer["sl_atr"], answer["tp_atr"], act, int(act == answer["action"]),
                    round(time.time() - start, 1), u.get("input_tokens", ""), u.get("cache_read_input_tokens", ""),
                    u.get("cache_creation_input_tokens", ""), u.get("output_tokens", ""), why])
    print(f"   shadow {SHADOW_MODEL}: {act} ({'agree' if act == answer['action'] else 'DISAGREE'}) | {why}")


def calls_today(folder: Path) -> int:
    path = folder / "bridge_usage.csv"
    if not path.exists():
        return 0
    today = dt.date.today().isoformat()
    with path.open(encoding="utf-8") as f:
        return sum(1 for r in csv.reader(f) if r and r[0].startswith(today))


def process(claude, folder: Path, path: Path, seen: dict, workdir: str, cap: int) -> bool:
    """Handle one state file. Returns True when the plan limit was hit."""
    try:
        state = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return False  # being written; retry next loop
    symbol, sid = state["symbol"], state["id"]
    if seen.get(symbol) == sid or time.time() - path.stat().st_mtime > TIMEOUT_S:
        return False
    seen[symbol] = sid
    hist = RECENT.setdefault(symbol, [])
    state["recent_decisions"] = hist[-5:]
    try:  # full snapshot of what the model saw: for later analysis and offline replay of other models/prompts
        with (folder / f"{symbol}_states.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(state, separators=(",", ":")) + "\n")
    except OSError as e:
        print(f"state log failed: {e}")
    if calls_today(folder) >= cap:
        print(f"daily cap of {cap} calls reached; no new decisions until tomorrow")
        return False
    start = time.time()
    try:
        answer, usage = ask(claude, state, workdir)
    except Exception as e:  # any failure means: no new trade
        log_usage(folder, symbol, "error", time.time() - start, {})
        print(f"{symbol} {sid}: ERROR {e}")
        return "limit" in str(e).lower()
    write_decision(folder / f"{symbol}_decision.txt", sid, answer)
    hist.append({"time": state.get("server_time", ""), "action": answer["action"], "had_position": state.get("position") is not None})
    del hist[:-5]
    log_usage(folder, symbol, answer["action"], time.time() - start, usage)
    print(f"{dt.datetime.now():%H:%M:%S} {symbol} {answer['action']} sl={answer['sl_atr']} tp={answer['tp_atr']} | {answer['reason']}")
    if answer["action"] in ("BUY", "SELL") and state.get("position") is None and state.get("can_open"):
        shadow(claude, folder, state, answer, workdir)  # after the decision file: never delays the trade
    return False


def backup(folder: Path, dest: Path):
    try:
        dest.mkdir(parents=True, exist_ok=True)
        for f in folder.glob("*.csv"):
            shutil.copy2(f, dest / f.name)
    except OSError as e:  # a backup problem must never stop trading decisions
        print(f"backup failed: {e}")


def sample_state() -> dict:
    bars = [[f"bar{i}", 2000 + i, 2003 + i, 1999 + i, 2002 + i, 500] for i in range(40)]
    return {"id": "test", "symbol": "SAMPLE", "entry_tf": "PERIOD_M15", "bid": 2041.0, "ask": 2041.4,
            "atr14": 4.0, "ema20": 2032.0, "ema50": 2017.0, "rsi14": 68.0, "can_open": True,
            "sl_atr_min": 0.5, "sl_atr_max": 2.0, "position": None, "bars_entry": bars}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--daily-cap", type=int, default=100)
    ap.add_argument("--backup-dir", help="copy the CSV logs here every 10 minutes (e.g. a Google Drive synced folder)")
    args = ap.parse_args()
    claude = find_claude()
    workdir = tempfile.mkdtemp(prefix="haiku_")  # empty: no project files or CLAUDE.md get loaded
    if args.test:
        t = time.time()
        answer, usage = ask(claude, sample_state(), workdir)
        print(json.dumps(answer, indent=1), "\nusage:", usage, f"\nseconds: {time.time() - t:.1f}")
        t = time.time()
        st = dict(sample_state(), proposal={"action": "BUY", "sl_atr": 1.0, "tp_atr": 1.5, "reason": "test"})
        res, usage = ask(claude, st, workdir, model=SHADOW_MODEL, system=SHADOW_SYSTEM, schema=SHADOW_SCHEMA, timeout=150)
        print(f"\nshadow {SHADOW_MODEL}:", json.dumps(res), "\nusage:", usage, f"\nseconds: {time.time() - t:.1f}")
        return
    lock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:  # one bridge only: two would ask Haiku twice per bar
        lock.bind(("127.0.0.1", 47615))
    except OSError:
        sys.exit("Another HaikuTrader bridge is already running. Close this window.")
    folder = common_dir()
    folder.mkdir(parents=True, exist_ok=True)
    print(f"watching {folder}  (Ctrl+C to stop)")
    seen, pause_until, next_backup = {}, 0.0, 0.0
    while True:
        if args.backup_dir and time.time() >= next_backup:
            backup(folder, Path(args.backup_dir))
            next_backup = time.time() + 600
        if time.time() >= pause_until:
            for path in folder.glob("*_state.json"):
                if process(claude, folder, path, seen, workdir, args.daily_cap):
                    pause_until = time.time() + LIMIT_PAUSE_S
                    print("usage limit reached: pausing 30 minutes")
        time.sleep(2)


if __name__ == "__main__":
    main()
