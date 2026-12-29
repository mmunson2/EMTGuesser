# Scenery — pixel art scene engine

The notecards page (`cards.html`) stands in front of a side-scrolling town:
`js/scene.js` draws it on a fixed canvas (`#scene`) behind the cards. All art
is a swappable *level*: its own 32-colour palette (`PALETTES` in
`tools/palette.py`), sprites, sky sprites and a `LOOK` (sky ramp, stars, sun,
mountain ranges, road, verge, sidewalk, shore and water colours, wire and smoke
colours, and which `tree` stands between lamps).

## Building

`make scenery` (`.venv/bin/python`) builds every level into `js/scenery.js`
(`SCENERY_LEVELS`), failing on an off-palette colour or missing engine sprite
(`NEEDED`, plus a `house_*` for pickups). `make icons` builds `js/icons.js`
(per-level buttons and logo). `make check` runs the scene test once per level.

## Street layout

The road runs through zones dealt from a fixed seed (`dealTo`, `ZONE_LEN`):
**open country** (dusty verge, cacti, rocks, shrubs, billboards, road signs,
power poles every `POLE_EVERY` with sagging wires; roadside things never
overlap, `COUNTRY_GAP` apart, big ones `WIDE` with `WIDE_ROOM` more, kept
clear of poles), then a **town** or (`CITY_SHARE`) a **city**, then country
again. Towns are low-rise only (role `town`), cities high-rise only (`city`),
never mixed. Both have a sidewalk with lamps every `BEAT`, street things in the
gaps and cars parked in the far lane — none of them (lamps, trees, parked cars)
in front of a `grand` building. `EMT_SCENE.street` / `dealTo` let `make check`
assert this.

A street thing that would stand in a beat lamp or street tree is dropped
(`settle`; `make check` asserts none does). A level's `look.forest` fills the
country with stands of trees on slow noise, never over a sign, stand or rock.

**Cars and wrecks:** each level has its own parked cars. `crashed(draw, flip)`
in `tools/scenery.py` turns any car into a crash (nose pushed in, bonnet
sprung, glass cracked, front wheel off) or overturned on its roof;
`wrecks_of()` adds them as `wreck_<car>` / `wreck_<car>_roof`. `wreckName()`
in `js/scene.js` picks any wreck for a stop, never the same twice running.

## Ambulance modes

Three modes (`mode`): **cruise** at `CRUISE` whenever no quiz is running;
**trip**: starting a quiz and each answered card call `EMT_SCENE.drive()`,
which plans the next stop (`planStop`) and speeds up to `VMAX`, braking to stop
with its rear doors `STOP_PAST` art px past the spot; **scene**: stopped, the
street still, a rescue loops (`drawRescue`).

**Stops:** with nobody on board, a pickup at a house door (`HOUSE_SHARE` of
the time) or at a car wreck dealt past the right edge. With a patient, a
drop-off at the next hospital (every city) or clinic (every town). `door` in
`tools/scenery.py` gives each building's door x; parked cars keep `DOOR_CLEAR`
from doors and clear of wrecks.

**Rescue loop:** rear door opens, two medics wheel the stretcher to the door or
wreck, hold for handover, wheel back, rest, repeat (`OPEN_S`, `HOLD_S`,
`REST_S`). Leaving a pickup sets `loaded`, leaving a drop-off clears it.
`EMT_SCENE.arrive()` / `rescueAt(t)` jump there for tests and screenshots.

## Helicopter

Every hospital has a helipad on its roof, a helicopter parked on
`PAD_HELI_SHARE` of them, and an ambulance in its bay (`BAY_AT`). **Once per
quiz round** (`EMT_SCENE.round(n)`), the ambulance calls in the helicopter:
leaving its `callAt`-th pickup with the patient, it stays parked while the
helicopter flies in from behind and overhead (`airlift()`), then to a roof.
After `HELI_RUNS` drop-offs, the next drive() from a hospital drop-off changes
to the bay ambulance (`pull`, `PULL_LEN`; mode `switch`).

The helicopter (`planFlight`) flies to a wreck in open country, then to the
next hospital's helipad. It spins up, lifts `LIFT_CLEAR`, climbs to `ALT`,
flies at up to `HVMAX`, settles straight down. The camera rises `CAM_K` per
art px (`camAlt`): each layer drops by its own share (`lift(share)` in `draw`),
so the street sinks and mountains fill the screen. Rotors turn with `spin`.
`EMT_SCENE.fly()` jumps into the air; `changeNext()` makes the next drop-off
switch vehicles.

## Answer reactions

`react` (called from `finish` with right / partial / wrong): for `FX_MS` round
the ambulance — right: a heart rises + 8 sparkles; partly right: a half-grey
heart + 4 sparkles; wrong: a broken heart sinks + 4 red crosses. Sprites
role `fx`; `reactAt(t)` for tests.

## Day and night

Levels with `phases` (Seattle, Alpine, Soviet, Medieval, Murica): the light
follows the player's clock (`clockPhase`): sunrise/sunset for 47.6N on today's
date. By the hours of sun left it is day or the phase with the smallest `up`:
`late` (2h), `golden` (0.9h), `dusk` (-0.1h), `night` (-0.75h). The sun's arc
(`clockSun`, sin^0.5) keeps it high until near the ends.

Each phase is built by `PHASES` in the level's tool file: a `map` (palette
colour → palette colour) that recolours every sprite and the look, plus its own
sky ramp, sun and range colours, so every pixel stays on the palette (no
multiply tint). With `lights`, each sprite's `lit` pixels keep their day
colours. `usePhase` switches canvases: each phase+weather's sprites and range
tiles are built once (`buildScene`) and kept (`scenes`, newest `SCENES_KEPT`);
the next scene is built while idle (`prepare`, `PREPARE_MS` ahead).

After dark (`light` in a phase's look) headlamps throw a pool on the road
(`beamArt`): road colour lifted one to three steps up `LIGHT_MAP`, dithered,
baked once per level and phase. **Never read the canvas back (`getImageData`)
per frame.**

A night look's `meteor` is a shooting star on a clear night: `meteorOn` hashes
the real clock's hour (METEOR_ODDS 0.25) for at most one per hour.
`EMT_SCENE.setHour(h)` pins the hour (null: the clock); `EMT_SCENE.phase`
reads it; `EMT_SCENE.meteor()` sends one; `EMT_SCENE.swap()` changes vehicles.

A phase's look may hide sky sprites (`sky_hide`) or swap one (`sky_swap`; swap
targets are never dealt as sky sprites themselves). When a weather fade hides
one, it flies off in the fade's first quarter rather than fading out.

## Weather

Levels with `weather` (Seattle, Alpine, Soviet, Medieval, Murica): from the
real clock, every `WEATHER_MIN` (5) minutes slow noise picks one by
`WEATHER_ODDS` (`weatherAt`). Each weather has a scene for `day` and `night`
only, so sunset/dusk are always clear. A weather scene is built like a phase:
its own look over that phase's, `map` for sprites, `sky_map` for clouds,
`lights`.

**Rain** (`look.rain`): drawn by `drawRain` on `#scene-rain` over the street,
every animation frame. Drops fall at their own speed, pushed left by wind
(`slant`) plus camera speed; streaks are staircases of art pixels baked per
colour and slope (`streak`, to 1/`RAIN_SLOPES`), drawn at device-pixel
positions. Splashes pop on the pavement at a street x. Snow (`flake`): dots
swaying as they fall, a share 2px, no splashes. Dust (`dust`): short dashes
streaming sideways.

**Fading:** weather changes fade over `FADE_MS` (40 s): old scene drawn then
new over it at rising opacity (offscreen canvas, so two draws per frame during
fade). A new phase, level or pinned hour snaps.

`EMT_SCENE.setWeather(w, ease)` pins it (null: the clock; `ease`: fades as the
clock would).

## Painted ranges

A range with `style` is drawn per pixel into cached 1x tiles (`rangeTile` in
`js/scene.js`, `RANGE_TILE` wide, cleared on level change or `far` sprite
edit). Two steps: shape (`rangeShape`: which colour role each pixel takes, plus
far buildings; keyed by settings bar colours, shared across phase/weather) then
the scene's colours. A tile is drawn only from its first painted row (`top`)
down to where the nearer range's solid fill starts.

Styles:
- `massif`: overlapping pyramid peaks, arete from each summit, rock ribs, snow
  above `snowline` and in gullies, dithered `foot` mist over `mist`.
- `forest`: snowy hill with rows of small firs, clearings, and every
  `LANDMARK_EVERY` px a chance of a distant building (`far` sprites, or only
  those in `landmarks.names`) on a levelled knoll.
- `fields` (medieval, murica): patchwork of pasture/hay/wheat/plough with
  hedges and copses; fields shrink toward the crest (log-scale bands).
- `woods`: rows of round broadleaf crowns, lit upper right, fuzzy edges.
- `mesa` (murica): flat-topped blocks with caprock, banded walls, talus.
- `volcano` (seattle): broad round-topped cones, big ones with a `shoulder`.

Plain ranges (no `style`) are triangle-wave peaks with neon ridge, tiled the
same way.

## Levels

Each level is a Python file in `tools/` with its sprites, `LOOK`, `PHASES` and
`WEATHER`. Shared helpers (`ramp_map`, `recolour`, `look_over`, `ghost`,
`components`, `name_seed`, `crashed`, `wrecks_of`) live in `tools/scenery.py`.

**Vaporwave** (`tools/scenery.py`): permanent neon dusk (no day/night clock).
Purple-to-sunset sky, synthwave sun, neon-ridged ranges, shore with sea and
surf. Standard cars plus an 80s wedge, convertible and wood-sided minivan.

**Seattle** (`tools/seattle.py`): clear summer day. Volcano massif (Rainier),
snowy Cascades, wooded foothills, fir hills. Space Needle, Smith Tower, Public
Market, the Great Wheel (animated `frames`), glass towers, Craftsman
bungalows, St Rat's chapel. Douglas firs, cedars, ferns. Puget Sound. Box
ambulance with star of life; white-and-navy air ambulance; floatplane and gulls
as sky birds. `once` sprites: Space Needle, Smith Tower, Wheel, Public Market.
`grand` sprites: St Rat's, signed shops. 3x5 `FONT`/`text()` for signs.

**Alpine** (`tools/alpine.py`): winter day in the Austrian Alps. Snowy
everything: roofs, sills, cars, fences, verge, pavement, snowbank, frozen
river with `look.holes`. Tyrolean chalets, churches, Gasthaus, Dom. Sprinter
van ambulance, yellow helicopter, paraglider, choughs. Reuses vaporwave wheel,
stretcher, wreck, rotor, fx. Weather: cloudy, snowy, blizzard.

**Soviet** (`tools/soviet.py`): eastern-bloc 1970s, smoggy. Panel blocks,
polyclinic, Gastronom, house of culture; panel towers, brutalist ministry, slab
hotel, worker statue, space-rocket monument. Birches, concrete lamps, kiosks.
Boxy saloons. Far industry with `plumes` smoke drawn live. Forward-control van
ambulance, twin-engined helicopter. Rooks (`_f1/_f2`, gone at night/rain/snow).
Canal with concrete embankment. Ministry and monuments `once` a city. Theme:
concrete cards, condensed capitals (`--head-case`), banner red. Weather:
cloudy, rainy, snowy (rain turns to snow, `_then` chained maps; snow on verge,
pavement, hills, birch crowns).

**Medieval** (`tools/medieval.py`): storybook kingdom. Horse and covered cart
as "ambulance" (one big wooden `wheel`, horse's stride in flash frames,
`gait: true`); hot-air balloon as "helicopter" (rotor frames = burner flame,
tail rotor = pennant, door = basket gate; lands on hospice's battlemented
roof). Rope-fence posts as power poles. Thatched cottages, timber houses,
tavern, smithy; jettied town houses, guildhall, gatehouse, cathedral, keep.
Windmills (`frames`, `spinners()`), post mill's turning sails. Torch on
ambulance (`torch` anchor: small flickering pool via `beamArt`), wall torches
(`sconce`). Shared drawing helpers: `mwin`, `timber`, `tiles`, `thatch`,
`stone`, `door`, `arch`, `buttress`, `loop`, `ivy`, `bargeboard`, `shutters`,
`hsh()`. Cathedral/keep/gatehouse/guildhall 8 px taller (`O`). Ranges: snowy
massif, `fields` patchwork, two `woods` ranges, far `castle_far`/`village_far`.
Clouds (`cloud()`: keep PARCH in every `sky_map`), swallows. Parchment cards,
calligraphic heading, `--bar-text`.

**Murica** (`tools/murica.py`): satire. Tank as "ambulance" (six road `wheels`,
flag on whip aerial, siren flash frames); olive-drab military helicopter; flag
blimp and bald eagle (sky sprites; eagle's `_f1`/`_f2` = flapping bird:
`FLAP`, `FLAP_FPS`, `FLY_SPEED`). 3x5 `FONT`/`text()` for signs. Ranges: far
pale-orange mesas/buttes (`mesa`, `scale` 1.3), red-rock mesas, the fruited
plain (`fields`), a `woods` ridge. Ranch houses, colonials, trailer, diner,
burger joint, gas station; glass towers, bank, domed capitol, mega mall,
stadium. Flagpoles, tube men, derricks, billboards, longhorns. Lifted pickups,
muscle cars, SUVs, limo, finned cruiser. Beach. Weather: clear or dusty only
(`dust`: sideways dashes, eagle/blimp hidden). Drawing helpers: `hip_roof`,
`gable_roof`, `siding`, `brick`, `bushes`, `door`, `tree_crown`. Animated
`frames`: flags, tube men, pump jack, windpumps. Capitol/stadium/eagle
statue/soda `once`. Navy cards edged red and white.

## Art demo

Console only: `EMT_SCENE.demo()`. `body.demo` (js/cards.js, on `emt-demo`)
hides everything but the street; a scripted tour plays each rescue loop once
then leaves. ←/→ change level; Esc or `demo(false)` goes back to what was
showing (a click doesn't: it's what moves the keys from the console to the
page). `demo.want` forces stop kind in `planStop`. `play_demo` in check.py.

## Dev art page

Hammer-and-sickle tile in header (`js/devart.js`): every sprite with size and
replacement file name, one level per tab. Full pixel editor (pencil, line,
rect, circle, fill, eyedropper, grid, undo/redo, zoom, resize, palette only).
"Use on the page" keeps override in localStorage (`emtguesser.art`) and applies
live (`EMT_SCENE.setArt`; `setArt(name, null)` on Revert or matching art).
"See it on the page" jumps the street (`EMT_SCENE.show`). Download gives 1x
PNG. When the user sends a sprite, replace the grid in the tool file (nearest
palette colours; keep auto-outline unless they drew their own) and rebuild.

Ids: vaporwave's are `logo`, `icon-<name>`, `scene-<name>`, `sky-<name>`;
other levels prefix `<level>-`. Dev art edits unlocked themes only: locked tabs
disabled, hidden ones absent.

## Performance and rendering

Motion is smooth: the street scrolls in device pixels (`snap`, `sxOf`); each
parallax layer keeps its shape fixed to its own columns and slides as a whole;
the sea's glints are in screen px. Ranges step together (`slides`): each moves
only when the one in front does, else it seems to shake against it (`make
check` asserts this); a `depth` 1/2 or 1/3 of the nearer range's steps evenly.
Beacons alternate every `FLASH_MS`; the body dips a pixel over a bump every
`BUMP_EVERY` art px. The canvas redraws only when the scroll or a beacon
changes (and at 25 fps while something animates). Art is 3x (2x under 700 px
wide).

Things drawn as many tiny rects are baked once: range tiles, power lines'
sagging wires (`wireSpan`), rain streaks. Each layer is painted only down to
where the next opaque one starts (`farTop`, `nearTop`, `streetTop`). `prune`
drops street things `PRUNE_BEHIND` behind the camera. With
prefers-reduced-motion: parked, beacons off, no rescues.

## Depth

Everything in front of buildings (props, wires, parked cars, wrecks, vehicles,
rear door, crew) is pushed with its foot row (`at(depth, fn)` in `draw`) and
drawn far to near, so crew passes behind lamps and trees. The helicopter on a
roof (`roofB`) is drawn right after that hospital so neighbours stand in front.

## Adding a new level

Copy `tools/alpine.py`, add its palette to `PALETTES` in `tools/palette.py`,
its entry in `main()` in `tools/scenery.py`, its `LEVELS` entry in
`tools/icons.py`, `level.<id>` in `i18n/en.js`, and a
`:root[data-level="<id>"]` token block in `css/styles.css`. The Scenery screen
(`#themes`, `js/cards.js`) calls `EMT_SCENE.setLevel`, kept in localStorage
(`emtguesser.level`); it redeals the street, sets `<html data-level>` and fires
`emt-level`. `js/level.js` (every page's head) sets `data-level` before paint
and follows a change from another page.
