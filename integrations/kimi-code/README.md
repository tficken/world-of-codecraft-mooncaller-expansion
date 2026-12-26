# Kimi Code integration (bridge)

The Mooncaller Expansion shows Kimi Code sessions as mooncaller heroes and shows
their daily token use as the Mana plaque. Kimi Code does not emit OSC 7501 agent
status itself, so this small bridge supplies it. Optional: without it, the layout
works exactly like the original World of Codecraft.

## What each file does

- `wocc-kimi.py` — a Kimi Code hook. On every hook event it writes
  `~/.local/state/world-of-codecraft/<HC_TERMINAL_ID>.json` (hero activity scenes)
  and accumulates per-day token usage into `mana.json` (the Mana plaque).
  Does nothing outside Herdr terminals (no `HC_TERMINAL_ID`).
- `wocc-relay.py` — turns the state file into OSC 7501 agent status reports for
  Herdr, and sets the terminal title to the session's current task (the WoC
  quest lines show it for unnamed tabs). It must be a console-attached child of
  the terminal's shell; use `kimi-wocc.ps1` to launch Kimi through it.
- `wocc-quota.py` — plan usage poll: spawns a throwaway Kimi Code terminal
  with `hc`, runs the local `/usage` panel in it (no model call), parses the
  rolling 5-hour window and monthly total (percent used + reset time) into
  `quota.json`. The layout's Mana plaque shows them and calls this every
  45 minutes itself. Needs `hc` (herdr-core) on PATH.
- `kimi-wocc.ps1` — PowerShell wrapper: starts the relay, then `kimi`.

## Install

1. Copy the four files to `~/.kimi-code/hooks/`.
2. Register the hook in `~/.kimi-code/config.toml` (one `[[hooks]]` block per
   event, all with the same command):

   ```toml
   [[hooks]]
   event = "SessionStart"
   command = 'python C:/Users/<you>/.kimi-code/hooks/wocc-kimi.py'
   timeout = 5
   ```

   Repeat for: `SessionEnd`, `UserPromptSubmit`, `TurnStarted`, `PreToolUse`,
   `PostToolUse`, `PostToolUseFailure`, `PermissionRequest`, `PermissionResult`,
   `Stop`, `StopFailure`, `Interrupt`, `PreCompact`, `PostCompact`,
   `SubagentStart`, `SubagentStop`.
3. In `~/.config/herdr-app/programs.json`, give the `kimi` entry the wrapper as
   its `run`, so agents started from Herdr's + menu get the relay:

   ```json
   {
     "programs": {
       "kimi": {
         "name": "Kimi Code",
         "tile": "#1f4fd8",
         "color": "#ffffff",
         "match": ["kimi", "kimi-code"],
         "run": ["pwsh", "-NoExit", "-File", "C:\\Users\\<you>\\.kimi-code\\hooks\\kimi-wocc.ps1"]
       }
     }
   }
   ```

   `match` needs both spellings: newer kimi builds also self-report as
   `kimi-code`, and without it the hero flickers to the rogue fallback class
   each time the two reports trade places.
4. For `kimi` typed by hand (and `tab.new --argv '["kimi"]'`) in PowerShell
   terminals, add a `kimi` function to your PowerShell profile that calls
   `kimi-wocc.ps1` (see your profile's existing function for the pattern).

Requires Python 3 on PATH for the hook.
