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
  (FR *lunaire*), living at the **Temple of the Moon** (the former Temple of
  Dawn — it also still houses Gemini's priests). A small glowing moon sigil
  floats beside a mooncaller's head — dim by day, bright at night — and where
  other heroes swap to darkened night sprites, mooncallers stay bright and gain
  a soft pulsing halo: they are lit by moonlight. Double-clicking the temple
  recruits a Kimi hero, like the tower, forge and barracks recruit theirs. In
  fight scenes mooncallers duel **spectres**, the temple's creature.
- **Familiars.** Up to three little moon-wisp minions hover beside any hero
  that has live sub-agents, softly pulsing — Herdr sub-agent terminals
  (`hc run` children; tooltip names them, a click runs `terminal.peek` to look
  inside) and Kimi's internal subagents, counted from the bridge's `subs`
  field in the activity files.
- **Real moon phases.** The mooncallers' sigil follows the actual lunar phase:
  its glow waxes and wanes, it shows a full disc near the full moon, and its
  tooltip names the phase (English and French).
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
  in/out tokens and shows a 7-day sparkline with the week's total, from a
  fortnight of daily totals the bridge keeps. Optional — it only appears once
  the bridge has written data.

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
    `dayKey()` and `tok()` helpers for the Mana plaque.
  - `ui.js` — `portrait()` / `portraitCard()` fall back to the priest's art
    for mooncallers.
  - `place.js` — `WORK.lunaire = "temple"`; `spriteKey()` falls back to the
    priest sprite folder; the phase-aware moon sigil and night halo; familiars
    counted from `terminals()` parent links plus the activity files' `subs`;
    the notice board's click opens the `panneau` overlay via `openOverlay`.
  - `panneau.js` — new role: the notice board overlay (live districts +
    recently closed quick links).
  - `tableau.js` — the `+ Kimi` button row at the bottom of each district card.
  - `fronton.js` — the Mana plaque (moon icon, daily total, sparkline tooltip).
  - `activite.js` — `HOME.lunaire = "temple"` (spectre fights), a `subs()`
    accessor for the bridge's subagent counter.
  - `i18n.js` — `cls.lunaire`, `building.temple` = "Temple of the Moon" /
    "Temple de la Lune", and the `recruitKimi*` / `board*` / `mana*` strings,
    in English and French.
- **The Kimi Code bridge** (`integrations/kimi-code/`, optional): a
  `wocc-kimi.py` hook (activity scenes + `mana.json` accumulation from `Stop`
  events), a `wocc-relay.py` OSC 7501 relay, and a `kimi-wocc.ps1` launcher.
  See its README for the `config.toml` and `programs.json` setup. Without it,
  Kimi sessions are plain terminals and the Mana plaque stays hidden.
- **Files read:** `~/.local/state/world-of-codecraft/*.json` (activity, mana
  and mana history, written by the bridge), `~/.local/state/claude-duo/quota-{A,B}.json`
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
  resets at midnight; it is not your account quota. Kimi exposes quota only in
  the Console web UI and the interactive `/usage` command.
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
  Temple of the Moon with a moon sigil, and the pane header reads "mooncaller".
- `+ Kimi` on a district card opens a Kimi tab in that district.
- Clicking the notice board lists live districts and the recently closed one;
  clicking the closed one reopens it with a Kimi hero.
- The Mana plaque shows today's tokens and grows after each finished turn.
- `ctrl-shift-i` still swaps the immersive mode; French systems get the
  expansion's strings in French.
