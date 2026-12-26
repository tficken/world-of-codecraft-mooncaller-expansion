# World of Codecraft — The Mooncaller Expansion

An expansion of [kevinpardo/world-of-codecraft](https://github.com/kevinpardo/world-of-codecraft)
for [Herdr](https://herdr.dev). Everything the original village of Valbrume does —
heroes for every coding agent, districts for spaces, day and night, an immersive
mode — plus a new hero class for Kimi Code, familiars for sub-agents, recruit
buttons on every district, a notice board that reopens closed districts, and a
Mana plaque with today's token use. The art is the original's; the mooncaller
reuses the priest's sprites under a floating moon sigil.

![World of Codecraft — The Mooncaller Expansion](preview.png)

## What you see

Everything the original shows, plus:

- **Mooncallers.** Kimi Code agents are a new class, the mooncaller
  (FR *lunaire*), living at the **Moonspire** — a moonlit blue tower beside
  the temple, baked into the world art (day and night tiles, glowing windows
  at night). Gemini's priests keep the temple, restored to its original name,
  the Temple of Dawn. A small glowing moon sigil floats beside a mooncaller's
  head — dim by day, bright at night — and where other heroes swap to
  darkened night sprites, mooncallers stay bright and gain a soft pulsing
  halo: they are lit by moonlight. Double-clicking the Moonspire recruits a
  Kimi hero, like the tower, forge and barracks recruit theirs; double-clicking
  the temple recruits Gemini again. In fight scenes mooncallers duel
  **spectres**.
- **Familiars.** Up to three little moon-wisp minions hover beside any hero
  that has live sub-agents, softly pulsing — Herdr sub-agent terminals
  (`hc run` children; tooltip names them, a click runs `terminal.peek` to look
  inside) and Kimi's internal subagents, counted from the bridge's `subs`
  field in the activity files.
- **Real moon phases.** The mooncallers' sigil follows the actual lunar phase:
  its glow waxes and wanes, it shows a full disc near the full moon, and its
  tooltip names the phase (English and French).
- **The Fields of Load.** The barn's plowed rows grow wheat with the machine's
  load: one row each for CPU, memory and disk C:, taller and drier the fuller
  they are (green, then gold, then parched brown past 90%). A scarecrow stands
  in the field — upright on a calm machine, slumped when the processor toils
  past 50%, hopping for help past 90%. Hovering the field shows the exact
  numbers. Sampled locally every 30 seconds; no network.
- **Quests named by the current task.** An unnamed quest line in the left
  column shows what its hero is working on right now: the bridge's hook saves
  the latest prompt (or, for a resumed session, Kimi's session title) and the
  relay sets it as the terminal title, which the board already prefers over
  "Quest N". Named quests keep their names.
- **+ Kimi buttons.** Every district card in the left column has a `+ Kimi`
  button: it runs `tab.new {space, argv: ["kimi"]}` — a new Kimi Code tab in
  that district, hero included.
- **The notice board.** The village notice board (between the forge and the
  well) is clickable. It opens a parchment dialog listing every district with
  its banner, name, folder path, state gem and hero count — and, under
  *Recently closed*, Herdr's recently closed spaces as quick links. A live row
  jumps to the district; a quick link reopens it at its path with a fresh Kimi
  hero (`space.new {name, folder, argv: ["kimi"]}`).
- **The Mana plaque.** The top bar gains a moon plaque after Gold and Wood:
  today's token use across every Kimi Code session. The tooltip breaks down
  in/out tokens, shows a 7-day sparkline with the week's total, and adds the
  **plan limits** — the rolling 5-hour window and the monthly total, percent
  used with reset times — scraped from a throwaway CLI session's local `/usage`
  panel every 45 minutes (Kimi removed the weekly quota; the plaque turns red
  at 80% of the 5-hour window). Optional — it only appears once the bridge has
  written data.

## How it behaves

- **Class mapping** is the original's, except `kimi*` programs play the
  mooncaller. Sprite folders, portraits and the unit card fall back to the
  priest's art; the class name in tooltips, pane headers and the unit card is
  "mooncaller" / "lunaire".
- **Moon sigil and familiars** animate only when the « Animations » toggle is
  on; off, they stand still with everything else.
- **The notice board overlay** reads the recent list from Herdr's `view.json`
  fresh on every open. A named quick link hides while a live district has the
  same name, an unnamed one while the folder matches a live district. Esc or an
  outside click closes it.
- **Mana** resets at midnight (the bridge keys the file by local date). The
  number counts tokens processed — input, cache reads and creation, output —
  which is how billing counts them. Kimi web/app usage is not included; that
  data only exists server-side.
- All original behaviors are unchanged: the chronicle, the activity scenes,
  the immersive mode (ctrl-shift-i), the village and column toggles
  (ctrl-shift-j / ctrl-shift-b), French/English detection.

## Built from

- **Layout tree:** the original's, renamed `World-of-Codecraft-Mooncaller`
  with its own theme `World-of-Codecraft-Mooncaller` (same colors).
- **The mod** is `mods/world-of-codecraft`, the original mod with these
  changes:
  - `kit.js` — `lunaire` class in `CLASSES`, `classOf()` maps `kimi*` to it,
    the hero portrait sprite falls back to the priest's; `readMana()`,
    `dayKey()` and `tok()` helpers for the Mana plaque, `readKimiPlan()` for
    the plan-limits lines.
  - `ui.js` — `portrait()` / `portraitCard()` fall back to the priest's art
    for mooncallers.
  - `moisson.js` — new: the Fields of Load. `sampleLoad()` reads CPU, memory
    and disk C: via one local PowerShell call; `fields()` draws the wheat rows
    (`art/ble.svg`), the scarecrow (`art/epouvantail[-las].svg`) and the
    tooltip hit area.
  - `place.js` — `WORK.lunaire = "lune"` and a `RECRUIT.lune` entry (the
    temple's double-click recruits Gemini again); `spriteKey()` falls back to the
    priest sprite folder; the phase-aware moon sigil and night halo; familiars
    counted from `terminals()` parent links plus the activity files' `subs`;
    the notice board's click opens the `panneau` overlay via `openOverlay`.
  - `panneau.js` — new role: the notice board overlay (live districts +
    recently closed quick links).
  - `tableau.js` — the `+ Kimi` button row at the bottom of each district card.
  - `fronton.js` — the Mana plaque (moon icon, daily total, sparkline +
    plan-limits tooltip) and the 45-minute plan-usage poll.
  - `activite.js` — `HOME.lunaire = "lune"` and `DISTRICT.lune` (spectre
    fights), a `subs()` accessor for the bridge's subagent counter.
  - `lieux.js` — the Moonspire's building box, hero spots, scout spots and
    night window glow.
  - `monde-data.js` + `art/monde/` — a `moonspire` front cut-out and the
    Moonspire baked into the day and night world tiles (`avant-moonspire-*.png`
    is a palette swap of the mage tower's: the purples shifted to moonlit
    steel blue, the gold orb finial kept as a little moon). Hand-edited — the
    original bake script is not published.
  - `i18n.js` — `cls.lunaire`, `building.temple` back to "Temple of Dawn" /
    "Temple de l'Aube", new `building.lune` = "The Moonspire" /
    "La Flèche de Lune", and the `recruitKimi*` / `board*` / `mana*` strings,
    in English and French.
- **The Kimi Code bridge** (`integrations/kimi-code/`, optional): a
  `wocc-kimi.py` hook (activity scenes, `mana.json` accumulation from `Stop`
  events, and the current task from `UserPromptSubmit`), a `wocc-relay.py`
  OSC 7501 relay (which also sets the terminal title to the current task, so
  quest lines name it), a `wocc-quota.py` plan-usage poller (`quota.json`
  from a throwaway session's `/usage` panel; `fronton.js` runs it every
  45 minutes), and a `kimi-wocc.ps1` launcher.
  See its README for the `config.toml` and `programs.json` setup. Without it,
  Kimi sessions are plain terminals and the Mana plaque stays hidden.
- **Files read:** `~/.local/state/world-of-codecraft/*.json` (activity, mana,
  mana history and plan quota, written by the bridge), `~/.local/state/claude-duo/quota-{A,B}.json`
  (cduo, as in the original), and `~/.config/herdr-app/view.json` (recent
  spaces). No network calls.

## Watch out

- **It replaces the original mod.** The mod folder keeps the name
  `world-of-codecraft` (the art paths are baked in), so installing this
  expansion overwrites kevinpardo's mod. Reinstall the original to go back.
  The layout and theme have their own names and coexist with the original
  layout.
- **Updating the original repo** overwrites the expansion's patches if you
  pull them into the same folders — they are the files listed in Built from.
- **The bridge is Windows-flavored** (`pwsh` wrapper, PowerShell profile
  function). The hook itself is portable Python; on macOS/Linux, wire the
  relay into your own shell launcher instead.
- **Mana is final-step turn usage** accumulated from `Stop` hook events and
  resets at midnight; it is not your account quota. The plan limits in its
  tooltip are the real account numbers, but scraped: every 45 minutes a
  throwaway Kimi session opens, runs the local `/usage` panel and closes.
  Kimi exposes quota only in the Console web UI and that panel.
- **Familiars count Herdr sub-agents** (`hc run` children). Kimi's internal
  subagents are not Herdr terminals; for them the bridge's `subs` counter
  drives the original scene wisps.
- Demo mode (`props.demo`) hides the notice board overlay's click and shows
  generic districts, so previews never show anyone's projects — take preview
  screenshots that way.

## Done when

- `herdr-app check mods/world-of-codecraft` passes and `herdr-app status`
  shows no errors.
- A Kimi Code session (started with the bridge) appears as a mooncaller at the
  Moonspire with a moon sigil, and the pane header reads "mooncaller".
- An unnamed quest in the left column shows the session's current task once
  the first prompt is submitted.
- `+ Kimi` on a district card opens a Kimi tab in that district.
- Clicking the notice board lists live districts and the recently closed one;
  clicking the closed one reopens it with a Kimi hero.
- The Mana plaque shows today's tokens and grows after each finished turn.
- `ctrl-shift-i` still swaps the immersive mode; French systems get the
  expansion's strings in French.
