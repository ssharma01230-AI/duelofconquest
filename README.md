# Duel of Conquest — duel client prototype

A playable, single-file duel client for **Duel of Conquest**, a 1v1 trading card
game. Rendered in the fantasy world of *Aetherfall* ("The Clashfield") over a
painted arena backdrop, with animated summons, combat, and effects.

Everything ships as **one self-contained HTML file** — no build server, no CDN,
no external requests at runtime.

---

## Quick start

```bash
python3 build.py                 # src/ + assets/  ->  dist/duel.html
open dist/duel.html              # or serve it, see below
```

To iterate with a browser that can hot-reload:

```bash
python3 -m http.server 8756
# then open http://localhost:8756/dist/duel.html
```

**Edit `src/duel.html`, never `dist/duel.html`.** `dist/` is generated output
and is overwritten on every build.

---

## Repository layout

```
src/duel.html        THE SOURCE OF TRUTH. All markup, CSS, and game logic.
                     Contains __PLACEHOLDER__ tokens where assets get inlined.
build.py             Inlines every asset as base64 and writes dist/duel.html.
dist/duel.html       Generated. Self-contained, ~1.6 MB, open it directly.

assets/arena.jpg     Battlefield backdrop (derived from design/App background.png).
assets/fonts/        Grenze Gotisch (display) + Spectral (body), woff2 subsets.
assets/sprites/      Kenney Particle Pack (CC0) — VFX sprites, tinted at runtime.
assets/ui/           Stone UI frames extracted from the Illustrator/Canva exports.

design/              Original artwork as supplied by the designer (source of truth
                     for art). SVG exports here wrap two rasters — a colour layer
                     and a separate luminance mask — which must be composited into
                     RGBA before use. See "Working with design exports" below.

extras/codex.html    An earlier, separate prototype: a card-browser / deck-builder
                     for the original Aetherfall card set. Uses the OLD card schema
                     and is NOT wired to the Duel of Conquest rules. Kept for
                     reference only — do not treat it as current.
```

### Placeholders resolved by `build.py`

| Token | Asset |
|---|---|
| `__DISPLAY__` | Grenze Gotisch woff2 (variable, 400–800) |
| `__BODY__` `__BODY_M__` `__BODY_SB__` `__BODY_IT__` | Spectral 400 / 500 / 600 / italic |
| `__ARENA__` | `assets/arena.jpg` |
| `__ART_UPPER__` `__ART_LOWER__` `__ART_METERS__` `__ART_RZONE__` | stone UI frames |
| `__SPRITES__` | JSON map of all particle sprites |

---

## Architecture of `src/duel.html`

One file, read top to bottom:

1. **`<style>`** — design tokens, the fixed-stage layout, stone UI panels,
   card styling, VFX layers, overlays.
2. **`<body>`** — a fixed **1440×810 stage** scaled to fit the viewport by
   `fit()`. All positioning is absolute within that stage, so layout is stable
   at any window size. Left column = opponent panels + card inspector + log;
   right column = turn control, phases, your panels, dice.
3. **`<script>`**, in order:
   - **Card data** (`CARDS`) — beasts, rituals, magic tokens.
   - **Procedural art** — every card's illustration is generated on a canvas,
     seeded from the card id, so no external art is required.
   - **VFX engine** — additive sprite particles, card shatter, procedural
     lightning, perspective ground rings, light shafts, hit-stop, screen shake.
   - **Game state** — `you` / `rival` side objects.
   - **Render layer** — `renderAll()` and its parts.
   - **Rules + actions** — summoning, rituals, combat, damage.
   - **Turn flow** — `startTurn()` → roll → draw → standby → action → end.
   - **AI** — drives the rival, and your side in auto/spectate mode.

### Conventions worth knowing

- `localRect(el)` converts a DOM element to **stage coordinates** (the 1440×810
  space). All VFX positioning uses it. It divides by the stage scale, so it
  returns `NaN` if the stage has zero size — the FX helpers guard against this.
- `sleep(ms)` respects `DUR`, which is reduced when the user prefers reduced
  motion.
- `busy` gates player input while an animation sequence runs. Always set it
  around any `await`-ing action and clear it after.
- Card flight uses the Web Animations API. **Its promises never resolve while
  the browser tab is hidden**, so an automated/background tab will appear to
  hang mid-deal. This is expected, not a bug.

---

## Implemented rules

Implements `duel_of_conquest_agent_rules_v1_2.json` (the designer's spec).

**Resources** — HP 100. Attack (cap 12) is spent to attack. Focus (cap 50) pays
for summons and activations. Defence (cap 20) absorbs damage before HP. All
persist between turns.

**Roll phase** — both players roll 8 six-sided dice; each face is Attack,
Defence, or Focus (2 of each), adding 1 to that meter per result.

**Phases** — Roll → Draw → Standby → Action → End, surfaced in the UI as
**Setup / Standby / Action**. Standby runs recurring upkeep.

**Summoning** — 1 Beast + 1 Magic Token per turn (normal summon). No summoning
sickness. Some beasts require Magic Tokens on the field. Magic Tokens are
summoned from a separate inventory into 4 active zones; a 5th zone is locked.

**Rituals** — *Instant* (resolve, then banished) and *Recurring* (occupies a
Ritual Zone, applies continuously). Rituals are never set face-down.

**Combat** — target priority is Beasts → Defence → HP.
Beast vs beast: higher ATK destroys and deals the difference as piercing;
equal ATK destroys both; lower ATK kills the attacker and pierces back.
Player direct attack spends the Attack meter; if the spend is lower than the
target's ATK the beast survives and the attacker takes the difference as
counter-damage.

**Loss** — HP reaching 0, or being required to draw from an empty deck.

### Deliberate simplifications

Not a full rules engine. There is **no stack, no priority windows, no
response/counter timing, and no APNAP ordering** — effects resolve immediately
in a fixed order. Continuous modifiers are computed on demand in `beastAtk()`
rather than through a layered effect system. Fine for a playable prototype;
would need rework for competitive play.

---

## Working with design exports

The SVGs in `design/` come out of Canva as a **wrapper around two full-canvas
PNGs**: one RGB colour layer and one greyscale luminance mask. Neither has an
alpha channel. To use them you must decode both and combine them —
`rgba = colour.rgb + mask.luminance as alpha` — then crop to the artwork's
bounding box. `assets/ui/` was produced this way.

**For new components, a plain transparent PNG is far preferable** — tightly
cropped, exported at 2× the intended display size. It skips the compositing step
entirely.

Frames should be supplied **empty**: the interactive parts (token sockets, meter
fills, dice faces, numbers) are generated as DOM so they can be tinted per
element, animated, and re-spaced. Baked-in sockets force pixel-matching and are
much harder to work with.

---

## Open work

- **Beast card template.** The card layout is being redesigned to match a
  master built in Adobe Illustrator (`design/Beast card master.png`). The
  intended anatomy is: name banner; a row of `Beast` / level stars / faction;
  art window; a fixed `Summon:` bar with per-card text; a fixed `Effect:` bar
  with per-card text; and an `ATK:` badge bottom-right. The current CSS
  recreation in `fullCardHTML()` is a placeholder and was rejected as not
  matching spatially or stylistically — it should be replaced by the real
  frame art (transparent PNG) with content positioned into it.
- **Card database.** Beast metadata and art are to be supplied as a dataset
  (`id, name, faction, level, atk, summonText, effectText, image`) so cards
  become data entries rather than code changes. `CARDS` in `src/duel.html`
  should be driven from that.
- **Right-hand column** still uses the older panel styling; the stone frames so
  far only cover the left column.

## Credits

Particle sprites: [Kenney Particle Pack](https://kenney.nl/assets/particle-pack) (CC0).
Fonts: Grenze Gotisch and Spectral (SIL Open Font License).
Arena backdrop, UI frames, and card master: supplied by the project owner.
