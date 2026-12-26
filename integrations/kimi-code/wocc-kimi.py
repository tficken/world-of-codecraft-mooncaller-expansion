#!/usr/bin/env python3
"""World of Codecraft bridge for Kimi Code: what this agent is doing, for Herdr's Valbrume.

Kimi Code hook (fails open, never blocks). Writes ~/.local/state/world-of-codecraft/<HC_TERMINAL_ID>.json:
  - the `state` / `kind` fields are read by wocc-relay.py (started by the kimi-wocc wrapper),
    which turns them into OSC 7501 reports so Herdr sees this terminal as an agent;
  - the other fields match integrations/claude-code/wocc-activity.py, so the
    world-of-codecraft mod plays the hero's activity scenes (activite.js).

Outside Herdr (no HC_TERMINAL_ID) it does nothing.
"""
import json, os, re, sys, time

term = os.environ.get("HC_TERMINAL_ID")
if not term:
    sys.exit(0)
try:
    ev = json.load(sys.stdin)
except Exception:
    sys.exit(0)

DIR = os.path.expanduser("~/.local/state/world-of-codecraft")
os.makedirs(DIR, exist_ok=True)
path = os.path.join(DIR, f"{term}.json")
name = ev.get("hook_event_name", "")
tool = ev.get("tool_name") or ""
now = int(time.time() * 1000)
cmd = str((ev.get("tool_input") or {}).get("command") or "") if tool == "Bash" else ""
# drop heredoc bodies and quoted strings: only the commands themselves count
cmd = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n.*?\n\s*\1\b", " ", cmd, flags=re.S)
cmd = re.sub(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", "''", cmd)
# only real commands: at the start of the command line or after ; & | (
AT = r"(?:^|[;&|(]\s*)(?:\w+=\S+\s+)*"
TEST = re.compile(AT + r"((bun|npm|pnpm|yarn|npx|bunx)\s+(run\s+)?test|vitest|jest|pytest|playwright\s+test|cargo\s+test|go\s+test|rspec|phpunit|mix\s+test|deno\s+test)\b", re.M)
COMMIT = re.compile(AT + r"git\s+(-C\s+\S+\s+)?commit\b", re.M)
PUSH = re.compile(AT + r"git\s+(-C\s+\S+\s+)?push\b", re.M)

READ = {"Read", "Grep", "Glob", "LS", "NotebookRead"}
EDIT = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
WEB = {"WebSearch", "FetchURL"}


def scene(t):
    if t in EDIT:
        return "code"
    if t in READ:
        return "eclaire"
    if t == "Bash":
        return "test" if TEST.search(cmd) else "commande"
    if t in WEB:
        return "web"
    return None  # Agent, TodoList, Skill, ...: keep the current scene


if name == "SessionEnd":
    # tell the relay to clear the record, then let it remove the file
    try:
        with open(path) as f:
            s = json.load(f)
    except Exception:
        s = {}
    s.update(state="clear", t=now)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(s, f)
    os.replace(tmp, path)
    sys.exit(0)

try:
    with open(path) as f:
        s = json.load(f)
except Exception:
    s = {}
s.setdefault("tache", 0)
s.setdefault("subs", 0)


def act(a):
    if s.get("act") != a:
        s["act"], s["depuis"] = a, now


def text_of(p):
    # prompts may arrive as content parts ([{"type": "text", "text": ...}]) or a plain string
    if isinstance(p, list):
        return " ".join(str(part.get("text") or "") for part in p if isinstance(part, dict))
    return str(p or "")


def clean(p):
    task = re.sub(r"[\x00-\x1f\x7f]+", " ", text_of(p))
    task = re.sub(r"</?hc\b[^>]*>", "", task)  # hc send marks machine-sent text
    return re.sub(r"\s+", " ", task).strip()[:80]


if name == "SessionStart":
    s.update(subs=0, err=0, coups=0, state="idle")
    act("fini")
    # a resumed session's title stands in for its task until the next prompt
    st = clean(ev.get("session_title"))
    if st:
        s["task"] = st
elif name == "UserPromptSubmit":
    s.update(tache=s["tache"] + 1, coups=0, err=0, errTache=0, state="working")
    act("pense")
    # the current task, for the relay to set as the terminal title (WoC quest line)
    task = clean(ev.get("prompt")) or clean(ev.get("session_title"))
    if task:
        s["task"] = task
elif name == "TurnStarted":
    s["state"] = "working"
elif name == "PreToolUse":
    k = scene(tool)
    if k:
        act(k)
    s["outil"] = tool
    s["state"] = "working"
    if tool == "Bash":
        s["pending_cmd"] = cmd
elif name == "PostToolUse":
    if tool in EDIT or tool == "Bash":  # every successful edit or command is a blow on the creature
        s["coups"] = s.get("coups", 0) + 1
    s["err"] = 0
    cmd = s.pop("pending_cmd", cmd)
    if TEST.search(cmd):
        s["essai"] = {"ok": True, "t": now}
    if COMMIT.search(cmd):
        s["commitT"] = now
    if PUSH.search(cmd):
        s["pushT"] = now
    s["state"] = "working"
elif name == "PostToolUseFailure":
    s["err"] = s.get("err", 0) + 1
    s["errTache"] = s.get("errTache", 0) + 1
    s["errT"] = now
    cmd = s.pop("pending_cmd", cmd)
    if TEST.search(cmd):
        s["essai"] = {"ok": False, "t": now}
    s["state"] = "working"
elif name == "PermissionRequest":
    s["state"] = "blocked"
    s["kind"] = "permission"
elif name == "PermissionResult":
    s["state"] = "working"
    s.pop("kind", None)
elif name == "Stop":
    s["subs"] = 0
    s["state"] = "done"
    act("fini")
    # mana: today's token use across every kimi session, for the WoC top bar
    u = ev.get("usage") or {}
    def uget(*keys):
        return sum(int(u[k]) for k in keys if isinstance(u.get(k), (int, float)) and not isinstance(u.get(k), bool))
    inp = uget("inputOther", "inputCacheRead", "inputCacheCreation", "input_tokens", "input", "prompt_tokens")
    out = uget("output", "output_tokens", "completion_tokens")
    tot = inp + out
    if tot:
        day = time.strftime("%Y-%m-%d")
        mp = os.path.join(DIR, "mana.json")
        try:
            with open(mp) as f:
                m = json.load(f)
        except Exception:
            m = {}
        if m.get("day") != day:
            m = {"day": day, "input": 0, "output": 0, "total": 0}
        m["input"] = m.get("input", 0) + inp
        m["output"] = m.get("output", 0) + out
        m["total"] = m.get("total", 0) + tot
        m["at"] = now
        mtmp = mp + ".tmp"
        with open(mtmp, "w") as f:
            json.dump(m, f)
        os.replace(mtmp, mp)
        # history: one entry per day, kept for a fortnight, for the Mana tooltip
        hp = os.path.join(DIR, "mana-history.json")
        try:
            with open(hp) as f:
                hist = json.load(f)
        except Exception:
            hist = {}
        hist[day] = {"input": m["input"], "output": m["output"], "total": m["total"]}
        hist = dict(sorted(hist.items())[-14:])
        htmp = hp + ".tmp"
        with open(htmp, "w") as f:
            json.dump(hist, f)
        os.replace(htmp, hp)
elif name == "StopFailure":
    s["state"] = "error"
elif name == "Interrupt":
    s["subs"] = 0
    s["state"] = "idle"
    act("fini")
elif name == "PreCompact":
    act("medite")
elif name == "PostCompact":
    act("pense")
elif name == "SubagentStart":
    s["subs"] = s["subs"] + 1
elif name == "SubagentStop":
    s["subs"] = max(0, s["subs"] - 1)
s["t"] = now
tmp = path + ".tmp"
with open(tmp, "w") as f:
    json.dump(s, f)
os.replace(tmp, path)
