#!/usr/bin/env python3
"""World of Codecraft bridge for Kimi Code: the relay half.

Started by kimi-wocc.ps1 inside a Herdr terminal, before kimi.exe. It is attached to
the terminal's console, which a Kimi hook process is not: it watches the state file the
hook writes (~/.local/state/world-of-codecraft/<HC_TERMINAL_ID>.json) and reports it to
herdr-core as OSC 7501 (Program Status Protocol) through CONOUT$.

Exits when the hook reports SessionEnd (state=clear) or the console is gone.
"""
import json, os, sys, time

term = os.environ.get("HC_TERMINAL_ID")
if not term:
    sys.exit(0)
PATH = os.path.expanduser(f"~/.local/state/world-of-codecraft/{term}.json")
POLL = 0.3
REEMIT = 5.0  # herdr-core drops working/blocked at a new shell prompt: keep the record alive


def emit(record):
    # record None or state=clear: remove every record of this terminal
    payload = "state=clear" if record is None else "state={}:app=kimi{}".format(
        record["state"], ":kind=" + record["kind"] if record.get("kind") and record["state"] == "blocked" else "")
    with open(r"\\.\CONOUT$", "wb") as f:
        f.write(b"\x1b]7501;" + payload.encode() + b"\x07")
        # the current task as the terminal title: the WoC quest line reads it
        task = (record or {}).get("task")
        if task:
            f.write(b"\x1b]2;" + task.encode("utf-8", "replace") + b"\x07")


last_key = None
last_emit = 0.0
fails = 0
cleared = False
while True:
    record = None
    try:
        with open(PATH) as f:
            s = json.load(f)
        st = s.get("state")
        if st in ("idle", "working", "blocked", "done", "error"):
            record = {"state": st, "kind": s.get("kind"), "task": s.get("task") or ""}
        elif st == "clear":
            try:
                os.remove(PATH)
            except OSError:
                pass
            emit(None)
            sys.exit(0)
    except FileNotFoundError:
        pass
    except Exception:
        pass
    key = json.dumps(record, sort_keys=True)
    now = time.time()
    if key != last_key or now - last_emit > REEMIT:
        try:
            emit(record)
            fails = 0
        except Exception:
            fails += 1
            if fails > 20:
                sys.exit(0)  # the console is gone
        last_key = key
        last_emit = now
    time.sleep(POLL)
