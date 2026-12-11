# puppet-stage engine

Flat jointed-puppet shadow-box theatre, drawn in code. A plan (JSON) goes in; a silent H.264 MP4 and/or
storyboard stills come out. Every frame is a pure function of time, so workers can render any range.

```
engine/
  render.mjs          CLI (Node 18+, playwright-core, ffmpeg)
  stage.html          page the renderer opens (fonts + scripts)
  js/core.js          stage geometry, textures, palette, SVG defs, rig + sprite baking
  js/stage.js         plan -> shots -> frames: cast, actions, camera, light passes, captions, curtains, CTA
  plan.schema.json    the plan contract (JSON Schema, with an example)
  package.json        npm install here = playwright-core 1.49.1
  lib/                the mythology pack, loaded after the library (adds names, replaces none):
                      myth.js, myth_sets.js, myth_war.js (pack 1: the Ramayana, the Lanka war, Sanjeevani),
                      myth2.js, myth2_rigs.js, myth2_sets.js (pack 2: Vishnu, Shiva, Krishna and the wider cast),
                      myth.manifest.json (the catalogue + the machine-readable names check_plan.py reads)
  fonts/              Cormorant Garamond, Cinzel Black, Noto Nastaliq Urdu, Tiro Devanagari Hindi, Yatra One,
                      Poppins Devanagari Bold (all SIL OFL, licences beside them)
  examples/           alexander.plan.json, library_sheet.plan.json; mythology test plans (lineup, lineup2, darshan,
                      scenes, scenes2, motion, motion2, respect_test, respect2, deva_test) and their builders
                      make_myth_plans.py / make_myth2_plans.py; out/ holds small example stills
library/
  people.js           jointed people (10 joints + held/jaw/crest/veil/cloak/skirt)
  animals.js          horse, elephant, camel, lion, eagle, snake
  props.js            skies + set pieces
```

## Setup

```
cd engine
npm install                       # playwright-core only, no browser download
npx playwright-core install chromium   # ONLY if there is no Google Chrome on the machine
```

`render.mjs` looks for Playwright in this order: `PUPPET_STAGE_NODE_MODULES`, `engine/node_modules`,
normal Node resolution, then the global npm root. It launches Google Chrome if installed, else the newest
`ms-playwright/chromium-*`. It needs nothing from any other project folder.

Env vars: `PUPPET_STAGE_NODE_MODULES` (a node_modules that has playwright-core), `PUPPET_STAGE_CHROME`
(chrome.exe path), `FFMPEG` (ffmpeg path).

## render.mjs

```
node render.mjs plan.json --out film_silent.mp4 [--size 9x16|16x9] [--workers 3]
node render.mjs plan.json --stills [N] --no-video --out out/x.mp4   # N stills per shot + out/storyboard.jpg
node render.mjs plan.json --shot s12 --size 16x9 --out out/still.png  # one still: out/still_s12_16x9.png
node render.mjs plan.json --from 13 --to 23 --out sample.mp4          # a time range only
node render.mjs plan.json --stills --no-video --sheet-png --cols 7 --thumb 270 --out out/x.mp4   # a PNG contact sheet
node render.mjs plan.json --out film.mp4 --maxrate 6M --crf 20 --preset slow                    # encoder overrides
```

- Video: H.264 (x264 preset medium), CRF 21 **capped at 4 Mbit/s** (bufsize 1x), yuv420p, limited range,
  BT.709 range/matrix/primaries/transfer set on the frames (`setparams`; ffmpeg drops output-only tags),
  +faststart. Why the cap: the paper grain alone costs about 15 Mbit/s uncapped, so the cap sets the size, about
  28 MB of video for a 54 s film; tested on a dark night segment, the grain is a little softer at 100 % in dark
  skies, with no banding. `--maxrate 6M` keeps more grain (~42 MB), `--maxrate 0` removes the cap; `--crf` and
  `--preset` change the rest. K workers each own a browser and an ffmpeg, then the parts are joined with stream copy.
- `--stills` with no N picks one frame per shot near 62% of the shot, and avoids moments when a puppet is
  mid-turn, mid-entrance or faded. The stills go to `<out dir>/storyboard/<shot id>.png`.
- Speed on this laptop (1080x1920): about 10 ms to draw a frame and about 250 ms per frame per worker with the
  GPU flush and JPEG. That is about 108 ms per frame effective with 3 workers, or about 3.6x real time.
- It prints warnings (unknown keys, unknown pieces) and a TIMING line.

## Plan rules (what the engine assumes)

- **Times are seconds.** `actions[].t` counts from the **shot start**, not the film start. `dur` is optional
  on every action.
- **x and y are fractions of the frame** at camera rest. Pans run symmetrically about the rest position. The
  feet line defaults to the floor at 0.71 H. Layer-1 cast stand a little higher and smaller, like a back row.
- **Cast ids persist.** The first time an id appears fixes its `type`, `opts` and `rides`. Later shots
  inherit them, and any `opts` given later are merged in. `rides` puts the person on a mount, and the mount
  moves with the rider (walk, rear, trunk_swing all work on the pair).
- **camera.amount** is the **total over the shot**: a zoom fraction for push/pull, or a frame-width or
  frame-height fraction for pans and rise/sink. Leave it out to get the measured rates (110 px/s pan,
  2.3%/s zoom). The camera is never fully still; a gentle rise and sink always runs.
- **End.** By default the red curtain starts closing at `duration - 2.4` s (or `end.at`) and takes 1.4 s,
  then the CTA card holds for 1 s, all inside `duration`. `end: {type: "none"}` turns it off.
- **Transitions.** The first shot opens with `curtain_open` unless another is set. `dissolve` lasts 12
  frames, `slit` about 35, and `cut` is instant.
- **Unknown keys never crash the engine.** They are warned about and skipped, and keys starting with `_` stay
  silent. An unknown piece, type or action is skipped with a warning.
- **Optional keys.**
  - card `pos`: high or low (hindi mode also top or foot); a word's `accent` (hindi).
  - cast: `y`, `scale`, `layer` (1-3), `rods` (tan control rods), `z`, `mount_opts`.
  - set: `layer`, `hang`, `scale`, plus the per-piece options listed below.
  - `captions.font`: `cinzel` (default is Cormorant small caps); `sans` in hindi mode (Poppins Devanagari).
  - `captions.size`.
  - `end.cta_line`.
  - `camera.focus`: [x, y].
  - title: `x`, `y`, `scale`; `hindi` (a Devanagari plate in Yatra One), `font` (`sans`), `shape` (`arch` | `toran`).
  - shot: `label` (printed on contact sheets), `board` (the second of the shot its storyboard still shows),
    `sfx` (written sound cues for scripts/sfx_cues.py; the engine ignores them).

## Captions

- `en_smallcaps` and `roman_urdu`: serif small caps, 2-5 words a card. The spoken word is gold, said words are
  cream, and words still to come are dim.
- `urdu`: Noto Nastaliq, right to left, with letters joined by the browser shaper. Each word is drawn as a
  whole, so joins inside a word are always correct.
- Cards sit low (0.78 H) or high (0.16 H) on 9:16, and the engine picks the side away from faces.
- `hindi`: Devanagari in Tiro Devanagari Hindi (58 px at 9:16, 46 at 16:9), 2-4 words, one gold accent word
  (`words[i].accent`), the word being said a touch brighter, on a soft dark oval inside the picture. Each card is
  tested against every puppet part and hung piece at five moments and goes low (0.655 H), top (0.185 H), foot
  (0.765 H) or, last, high (0.43 H), whichever crosses nothing; a shot with a title plate keeps cards out of the top.
- Shot `title` gives an optional plate that drops in on strings. Example:
  `{"urdu": "جہلم", "en": "JHELUM · 326 BC"}`.

## Library catalogue

### People (`type`)

| type | look |
|---|---|
| `king` | robe, crown, full beard, staff |
| `warrior` | Macedonian by default; set `opts.side` to change |
| `queen` | dress, veil + tiara |
| `sage` | white robe, turban, white beard, staff, stoops |
| `child` | |
| `villager` | tunic, turban, short beard |
| `messenger` | tunic, cap, scroll |
| `indian_warrior` | the Indian preset |
| `macedonian` | the Macedonian preset |

Aliases: `soldier`, `woman`, `oldman`, `man`, `boy`, `girl`, `archer` (= indian_warrior), `hoplite` (= macedonian).

**Warrior sides (`opts.side`).** This is the easy switch per army. Any other opt still overrides the preset.

| side | look |
|---|---|
| `indian` | turban (`turbanColor`, default terracotta), bare chest with a red sash and gold collar, white `dhoti` with a red border (`border`), gold armlets, sandals, long `bow` (or set `held: "spear"`/`"sword"`), short beard, brown skin, **no plume** |
| `macedonian` (or `greek`) | bronze helmet with red crest and white plume, linen and scale armour, greaves, spear |

```json
{"id": "a1", "type": "warrior", "opts": {"side": "indian"}}
{"id": "a2", "type": "warrior", "opts": {"side": "indian", "held": "spear", "turbanColor": "white"}}
{"id": "g1", "type": "warrior", "opts": {"side": "macedonian", "held": "sword", "cloak": true}}
{"id": "r1", "type": "warrior", "opts": {"side": "indian", "held": "spear"}, "rides": "elephant"}
```

**Person opts:**

- `skin`: light | fair | medium | olive | brown | dark
- `costume`: robe | armor | dress | tunic | dhoti
- `pattern`: buti | lozenge | stripes | checks | leaf | scale | dots | plain
- `color`: indigo | oxblood | terracotta | teal | sage | ochre | cream | brown | black | white
- `headwear`: helmet_plume | turban | crown | veil | cap | none
- `beard`: none | short | full
- `held`: sword | spear | bow | staff | scroll | lamp | none
- extras: `cloak`, `sash`, `shawl`, `turbanColor`, `veilColor`, `crestColor`, `beardColor`, `royal`, `tiara`, `scale`

A staff or lamp always stays upright. A spear or bow stays upright through a bow but follows arm moves.

### Animals (`type`, or `rides` for horse/elephant/camel)

All have jointed legs, head and tail.

| animal | notes | mount_opts |
|---|---|---|
| `horse` | shaped legs: knee pin, cannon, fetlock, hoof | `coat` (black, bay, chestnut, grey, white, dun), `caparison` |
| `elephant` | tapered legs with gold bands and toenails, trunk in 6 joints | `howdah` (false = bareback), `parasol`, `armor` |
| `camel` | | |
| `lion` | | `mane` |
| `eagle` | flies at `y` | |
| `snake` | | |

### Actions (`do`)

| action | what it does |
|---|---|
| `raise_arm` / `lower_arm` | `side` front or back |
| `point` | |
| `bow` | |
| `kneel` / `stand` | |
| `walk` | `to` an x; turns automatically if needed |
| `turn` | a quick 0.26 s flip |
| `nod` | `times` |
| `speak` | |
| `strike` | |
| `fall` | |
| `trunk_swing` | elephant |
| `rear` | horse, camel, lion |
| `roar` | |
| `flap` | |
| `enter_rise` | through a trap in the floor |
| `enter_drop` | on strings |
| `enter_fade` / `exit_fade` | |
| `idle` | |

Idle sway (arms ±3°, head ±1°, 2.4-3.7 s) runs all the time.

### Skies (`sky`)

`amber`, `night` (indigo-black with stars and a cool grade), `sea`, `dusk`, `ember` (adds smoke), `void`.

Aliases: day, storm, teal, sunset, fire, battle, black, dark.

### Set pieces (`piece`) and their options

Every piece also takes `x`, `y`, `scale`, `layer` and `hang`.

**Sky**

| piece | options |
|---|---|
| `sun` | |
| `moon` | `phase` full or crescent |
| `star` | `size` |
| `stars` | `count`, `spread` |
| `cloud` | `w`, `h`, `dark`, `tone` |
| `clouds` | `count`, `dark` |

All hang on strings.

**Land**

| piece | options |
|---|---|
| `hills` | `amp`, `tone` |
| `mountain` | `tone` |
| `mountains` | `count` |
| `dunes` | |
| `river` | 3 wave strips plus a bank; `bank` |
| `waves` / `sea` | |
| `bank` / `ground` | `tone` |
| `floor` | |

**Plants**

| piece | options |
|---|---|
| `reeds` | `count`, `h`, `dark` |
| `palm` | |
| `tree` | |

**Buildings**

| piece | options |
|---|---|
| `tent` | `pattern`, `color`, `flag` |
| `hut` | |
| `palace` | `color` (banners), `tone`, `banners: false` |
| `city_gate` | |
| `arch` | |

`palace` is an ancient pillared hall: stepped plinth, bull-capital columns, a rosette frieze, a stepped
parapet, a carved gate and two hanging banners. It has **no domes and no spires**. It stands back at the
horizon so people stand in front of it.

**Objects**

| piece | options |
|---|---|
| `banner` | `color`, `emblem` (star, elephant, none), `h` |
| `torch` / `brazier` | |
| `fire` | |
| `ship` / `boat` | `sail`; bobs on the water |
| `throne` | `color` |
| `chains` | `links` |
| `lamp` | |

**Background and weather**

| piece | options |
|---|---|
| `camp` | `elephants`, `tone`; tents with live fires |
| `army` / `spears` | |
| `smoke` | `count`, `color` |
| `rain` | see below |
| `storm` | heavy rain plus lightning |
| `lightning` | `at` [shot-local seconds]: a bolt on a string plus a sky flash |
| `ground_mist` | |

`rain` draws cut-paper drops on strings plus slanting paper strips at two depths. Its options are `count`,
`strips`, `slant` (degrees), `heavy`, and `lightning` (true, or a list of seconds such as `[0.9, 2.7]`).

Aliases: gate, flag, bonfire, campfire, mist, desert, hall, court, darbar and others; see `PROP_ALIAS` in
`props.js`.

No gods, no religious figures and no religious buildings are in the base library. The mythology pack in `lib/`
adds them, for stories the user asks for:

### Mythology pack (`lib/`)

The catalogue with every type, option, action, sky and piece is `lib/myth.manifest.json` (and, written for plan
writers, `references/plan_rules.md`). In short:
- people: ram, lakshman, sita, hanuman, ravan, rakshasa, vanara, ram_exile, lakshman_exile, sushena, meghnad (pack 1);
  vishnu, lakshmi, garuda, yama, urmila, nidra, mohini, luv, kush, valmiki, shani, shiva, parvati, ganesha, krishna,
  ketu (pack 2); aliases such as rama, laxman, ravana, mahadev, ganpati, kanha.
- animals: golden_deer, sheshnag, sheshnag5, vasuki, rahu, buffalo (rideable), bull, nandi, mouse, crow, jatayu,
  crocodile, gajendra.
- poses (`opts.pose`): sit, sitg, lie, lift, fly, darshan (front-facing, never mirrored), meditate, recline.
- actions: fly, draw_bow, release, throw, sit_up, open_eyes, close_eyes.
- skies: dawn, predawn, moonlit, kshir, kailash, lotus. Pieces: lanka, lanka_hall, lanka_throne, parnakuti, banyan,
  flowers, setu, pushpak, himalaya, dronagiri, herbs, herb, foreground, shakti_bolt, sunrise, big_moon, birds,
  shadow_ground, milk_ocean, kailash, palace_door, lotus_lake.
- respect: every deity, sage, divine serpent and vahana is `respect: true`; the engine skips `fall` and `trip` on
  them with a warning (check_plan.py fails the plan first).

## Look constants

The look constants are in `LOOK` in `js/stage.js`:

- parallax: back -8%, front +12%
- shadow: about 30% opacity, down-right
- rim: two cream passes
- haze: 10%
- vignette: corner about 0.2

The palette lives in `C`, `CLOTH` and `SKIN` in `js/core.js`.
