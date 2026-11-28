# AGENTS.md

PICO-8 endless top-down racer. One cart is the whole project: `race.p8` (source + artifact). No
package manager, build step, tests, or CI.

## Run / verify

PICO-8 lives at `C:\Util\pico-8\pico8.exe` (not on PATH). Its cart root is
`%APPDATA%\pico-8\carts\`, i.e. this repo's parent — this working copy is the live cart.

- Play: start `pico8.exe`, then `cd race`, `load race`, `run`. Ctrl+R restarts.
- Headless check: `C:\Util\pico-8\pico8.exe -x race.p8`. Syntax/runtime errors print to **stderr**
  (`syntax error line N`, `runtime error ...`), the exit code stays `0`, and a cart with `_update`
  never returns — kill it after a few seconds. Syntax errors hang instead of exiting.
- `printh()` also goes to stderr (`INFO: ...`) and works headless; `pget` returns real pixels, so a
  cart can dump the screen row by row for a screenshot check.

## Code map (`__lua__`)

- `nd[]` is the track centerline: one node every `step=8` px, 8 compass headings (`dirs`).
  `gen()` builds ~36 nodes (288 px) ahead of `c1.ci`; past 380 nodes the oldest are dropped and
  both cars' `ci` are corrected. Anything stored by node index breaks on that trim.
- Two cars, same physics: `c1` (sprites 64–71) and `c2` (96–103), both in `cars[]`, both built by
  `newcar()` and stepped by `upd(car,ax,ay)`. `c2` is only stepped once player 2 has touched a
  button (`p2on`, sticky) so solo play costs nothing.
- `car.ci` is the car's nearest node index (local ±5 search each frame). `roadq(qx,qy,ci)` returns
  distance to the road plus the nearest centerline point, used for grass detection and the return
  arrow.
- Camera: follows `c1` alone until `p2on`, then the midpoint of the two cars. Once `p2on`, the
  trailing car (lower `ci`) is pulled toward the leader so they stay within 80 px — only the
  trailing car moves, otherwise two cars pulling apart would both stall. On the first `p2on` the
  follower is re-acquired: `ci` is synced, or it is teleported 3 nodes behind if it was left >160 px
  away.
- Rendering is immediate-mode, not `map()`: `seg()` scanline-fills each segment's mitered quad,
  `miter()` builds the corner points. The 2-row fill step is deliberate (see Perf). The drawn
  node range is still centred on `c1.ci` (±16/+24 nodes); 80 px of tether keeps `c2` inside it.
- The white edges and the centre dashes are **sprites**, stamped with `spr` along the path:
  72–79 edge tiles and 80–87 dash tiles, one set per of the 8 directions. `diridx()` maps a
  heading vector to 0–7. Edges are stamped twice per segment side (t=.3 and .7); a single stamp
  leaves gaps where the outer edge stretches to >8 px at a corner.
- Physics is 8-way acceleration (`btn` 0–3) with friction `.955` on asphalt, `.90` on grass. The
  car's facing (`fa`) lerps toward the pressed direction, so it visibly slides; `slip` above `.02`
  turns on asphalt drops skid marks, grass adds dust and screen shake.
- Skid marks (`marks`) are short `line()` segments between last frame's and this frame's rear-wheel
  positions — `pw[1..2]` holds the previous wheel points and is cleared whenever the car stops
  sliding, so a new slide never draws a line across the map. Each wheel gets two strands offset by
  ±0.85 px perpendicular, the outer one with half the life, which tapers the trail. Cap ~240
  segments shared by both cars; `line()` per segment costs ~2–3% CPU at full trail.
- Cones come in clusters: every 6–17 generated nodes, 2–5 cones are dropped on consecutive nodes
  along the road ahead, ±4.5 px off the centerline, with a 30% chance of a mirrored partner. They
  are knocked flying on contact and cut speed to ~78%. **The cull radius (520 px, Manhattan) must
  stay above the 288 px generation lead**, otherwise every cone is deleted on the frame it spawns
  and the road looks empty — that bug is why the road had almost no cones.

## PICO-8 / Lua gotchas that cost time here

- 8192 tokens / 65535 chars; no `math`, `require`, file I/O. Numbers are 16:16 fixed point
  (±32768) — a sentinel like `99999` wraps **negative** and silently breaks min/max searches;
  this code uses `30000`.
- `0` is truthy in Lua. Test flags with `==1`; `if n.j then` is true for `j=0`.
- `del(t,v)` deletes by value, `deli(t,i)` by index. Using `del` in a `while #t>n` loop hangs the
  cart (it never removes anything).
- Entry points must be `function _update()` / `function _draw()`; the `_update() ... end`
  shorthand is a syntax error.
- **`sin`, `cos` and `atan2` work in turns (0..1), not radians** — and `atan2(dx,dy)` is 0 at +x,
  `.25` at up. Treating them as radians made the car use only 1–2 of its 8 sprites. Current
  convention: `fa` in 0..1 turns with 0 = up, `diridx` maps to sprite 0–7.
- No `pi` global; only `.25`/`.5` turn constants are used.
- `sub(s,i,j)` needs `j>=i`; one char is `sub(s,i,i)`.
- Squaring distances overflows: keep operands ≤120 before `ddx*ddx+ddy*ddy`, or compare
  `abs(dx)+abs(dy)`.
- Sprites 128–255 share memory with map rows 32–63.

## File format

- `__gfx__`: 128 rows × 128 chars, one hex digit per pixel; 16 sprites per row, 8 rows per sprite
  band. The file has 56 rows: sprites 64–71 car 1, 72–79 road edge tiles (right half of rows
  32–39), 80–87 centre dashes (left half of rows 40–47), 88–95 empty, 96–103 car 2. **Both cars are
  hand-drawn in PICO-8** — never regenerate them; `python tools/gen_sprites.py` only rewrites the
  edge/dash sprites 72–87 and is byte-identical when nothing changed. Direction order is 0 = up,
  clockwise, for both cars.
- `__map__`: 32 rows × 256 chars, **two** hex digits per tile. Nothing reads it — it and gfx rows
  0–31 hold the old mock art.
- Keep LF endings and the trailing newline; a CRLF rewrite makes every line a diff.
- PICO-8 rewrites the file on save, so reload the cart after external edits.

## Perf

`seg()` is the hot path: a 1-row fill cost ~60% CPU, the current 2-row step plus cached edge slopes
keeps it at ~30–35%; the edge/dash sprite stamps add ~5% more. Check `stat(1)` before adding
per-frame per-pixel work; drawing at 1-row resolution or widening the drawn node range is what
pushes it over.
