## Multi-Monitor Player

Controls the **Multi-Monitor Player** (multi-output media player for Windows, macOS and Linux) over its HTTP control API.

### What's new in 2.1.0 (player Release Candidate 2 — build v5.38.323 — or newer)
- **Composite input**: change the video or the audio source of a Composite input (an item number, a file path or a URL) — also while it is on air
- **Audio only / video only** of an item, and **Return to original audio / video** of an output (feedback «audio / video split», variable `outN_split`, preset buttons)
- **PiP**: show / hide a PiP without stopping it (with its fades; feedback «PiP is hidden»), and switch it between Fullscreen and Manual
- **LEDWALL** (NovaStar processors): brightness, picture, source, test pattern, presets, saved settings
- **Run any action of the player's Triggers window** (every action, with its target and value, as in the Triggers window)
- `outN_kind` also reports `composite_input`

### What's new in 2.0.0
- **Play** (resume a paused output / play its next item), **Play all**, **Stop all**
- **Seek**: go to a time, jump ± seconds or go to a % of the item
- **Loop** of the item on air (or of any item) with feedback and preset
- **Countdown**: start / pause / reset / restart / set / add time, count up / down — feedbacks «running» and «reached zero», variables `countdown`, `countdown_state`, `itemK_cd`
- **Virtual camera** per output (action, feedback, variable)
- Output colour as a feedback (the button takes the output's colour in the player)
- Variables `outN_loop`, `outN_vcam`, `outN_ndi`, `outN_pct`, `outN_kind`, `release`
- When a command does nothing, the player says why and the module logs it (e.g. «record» with Resolution / FPS on «Original»)
- The module identifies itself as «Companion» to the player (the Companion indicator in the player shows it)
- Every action, feedback and variable of 1.x keeps its name: existing buttons keep working

### What's new in 1.1.0
- Select next / previous item (the arrow-key selection), separate from Play next / previous item
- PiP 1–4: action, feedback, variables (`outN_pip1…4`) and preset buttons
- Any Shortcuts-window action can be triggered from a button
- `outN_engine` reports the renderer (`qt`, `dual`, or `classic`), depending on which interface owns the output

### Setup
1. Start the Multi-Monitor Player (Beta V0.39 — build v5.38.237 — or newer; the 2.1.0 actions need Release Candidate 2 — build v5.38.323). The control API starts with it on **port 47810**.
2. In this connection set **Player IP** (`127.0.0.1` if Companion runs on the same computer) and **Port** (47810).
3. Type the player's «Advanced Settings Password» here (Web server settings). It is required: without it the player's web interface and API stay off.

The host computer's firewall must allow incoming connections on port 47810 when Companion runs on another computer.

### Actions
- Play item (number in the playlist) · Select item · GO (play the selected item)
- Play / Pause · Stop · Play next item · Play previous item (per output)
- Select next / previous item (moves the selection, nothing plays)
- PiP: play an item in PiP 1–4 of an output, or stop it
- Run any action of the player's Shortcuts window
- Output window Turn On / Off
- Volume set · Volume up / down · Mute (an output or all) · Blackout
- Record (uses the settings last chosen in the player's Record window) · NDI Output
- Play the audio only / the video only of an item · Return to original audio / video (per output)
- Composite input: change its video / audio source
- PiP: show / hide · PiP: Fullscreen / Manual
- LEDWALL (NovaStar) of an output
- Run any action of the Triggers window

### Feedbacks
Output playing / paused / on / muted / recording / NDI on · audio / video split · PiP on · PiP hidden · item ending (last N seconds) · item on air · item selected · blackout · general mute

### Variables
`$(mmp:outN_name)`, `outN_state`, `outN_item`, `outN_item_index`, `outN_pos`, `outN_rem`, `outN_dur`, `outN_volume`, `outN_mute`, `outN_on`, `outN_rec`, `outN_engine`, `outN_split`, `outN_pip1` … `outN_pip4`,
`itemK_name`, `item_count`, `selected`, `selected_name`, `mute_all`, `blackout`, `connected`, `version`

### Presets
One page per output (play/pause with remaining time, stop, prev, next, on/off, mute, volume, record, NDI, time display), the items (play buttons with their names, red when on air) and general buttons (GO, Blackout, Mute all).

### HTTP API (for reference)
`GET /api/state` · `/api/play?item=N` · `/api/select?item=N` · `/api/go` · `/api/pause?output=N&state=toggle|1|0` · `/api/stop?output=N` · `/api/next?output=N` · `/api/prev?output=N` · `/api/output?output=N&state=…` · `/api/volume?output=N&value=0-100` or `&delta=±N` · `/api/mute?output=N|0&state=…` · `/api/blackout?state=…` · `/api/rec?output=N&state=…` · `/api/ndi?output=N&state=…` · `/api/select_next` · `/api/select_prev` · `/api/pip?output=N&pip=1-4&item=N&state=…` · `/api/action?name=<shortcut action>` · `/api/trigger?action=<Triggers window action>&target=…&value=…` (target: item number / output number, `1:p2` = PiP 2 of output 1; or `output=N&pip=1-4`)
