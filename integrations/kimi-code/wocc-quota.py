#!/usr/bin/env python3
"""World of Codecraft bridge for Kimi Code: plan usage poll.

Spawns a throwaway Kimi Code terminal with hc, runs the local /usage panel in it
(no model call), parses the plan usage block, and writes
~/.local/state/world-of-codecraft/quota.json for the WoC Mana plaque.
Fails quietly and keeps the last good file.
"""
import json, os, re, subprocess, time

DIR = os.path.expanduser("~/.local/state/world-of-codecraft")
OUT = os.path.join(DIR, "quota.json")
LOCK = os.path.join(DIR, "quota.lock")


def hc(*args, timeout=20):
    return subprocess.run(["hc", *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout)


def main():
    os.makedirs(DIR, exist_ok=True)
    if os.path.exists(LOCK) and time.time() - os.path.getmtime(LOCK) < 600:
        return
    with open(LOCK, "w") as f:
        f.write(str(os.getpid()))
    term = None
    try:
        term = json.loads(hc("run", "--bg", "kimi", timeout=40).stdout)["address"]
        ready = False
        for _ in range(20):
            time.sleep(2)
            if "Ask When Needed" in hc("read", term).stdout:
                ready = True
                break
        if not ready:
            return
        hc("keys", term, "/", "u", "s", "a", "g", "e", "enter")
        time.sleep(3)
        text = hc("read", term).stdout
        data = {"at": int(time.time() * 1000)}
        for label, key in (("5h limit", "h5"), ("Weekly limit", "week"), ("Monthly limit", "monthly")):
            m = re.search(re.escape(label) + r"[^\n]*?(\d+)% used(?:\s+resets in ([^│\n]+?))?\s*[│\n]", text)
            if m:
                data[key] = {"used_pct": int(m.group(1))}
                if m.group(2):
                    data[key]["reset_in"] = m.group(2).strip()
        m = re.search(r"kimi (\d+)% · code (\d+)%", text)
        if m:
            data["split"] = {"kimi_pct": int(m.group(1)), "code_pct": int(m.group(2))}
        if "h5" in data or "monthly" in data:
            tmp = OUT + ".tmp"
            with open(tmp, "w") as f:
                json.dump(data, f)
            os.replace(tmp, OUT)
    except Exception:
        pass
    finally:
        if term:
            for args in (("kill", term), ("rm", term)):
                try:
                    hc(*args, timeout=10)
                except Exception:
                    pass
        try:
            os.remove(LOCK)
        except OSError:
            pass


main()
