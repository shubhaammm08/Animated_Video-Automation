# plan.json: the engine's input

The schema is fixed and shared with the render engine (`engine/render.mjs`). Use only the names listed here.
`scripts/check_plan.py` checks all of it.

## Shape
```json
{
  "title": "Alexander and Porus at the Jhelum",
  "format": "9x16",            // "9x16" | "16x9" | "both"
  "fps": 30,
  "duration": 45.5,            // seconds; the last shot ends here
  "captions": {"mode": "en_smallcaps", "cards": [
    {"start": 0.36, "end": 1.58, "words": [{"w": "The", "start": 0.36, "end": 0.52}]}]},
  "shots": [{
    "id": "s01", "start": 0.0, "end": 4.32, "sky": "amber",
    "set": [{"piece": "dunes", "layer": 0, "x": 0.5},
            {"piece": "sun", "hang": true, "x": 0.74, "y": 0.15}],
    "cast": [{"id": "alexander", "type": "king", "rides": "horse", "x": 0.32, "facing": "right",
              "opts": {"headwear": "helmet_plume", "held": "sword"},
              "actions": [{"t": 1.08, "do": "raise_arm", "side": "front"},
                          {"t": 0.5, "do": "walk", "to": 0.5}]}],
    "camera": {"move": "push", "amount": 0.04},
    "transition_in": "curtain_open",
    "title": {"urdu": "جہلم", "en": "JHELUM · 326 BC"}
  }],
  "end": {"type": "curtain_close", "cta": "your_handle"}
}
```
- `x` is across the stage (0 = left edge, 1 = right edge). `y` (hung pieces) is down from the top.
- `layer` for set pieces: 0 = back, 1 = middle, 2 = front.
- Action `t` is **seconds from the shot's start** (check_plan.py `--action-clock shot`, the default).
- `title` is optional: a plate with an Urdu line (Nastaliq) and an English line, for the first shot at a new place.
- Keep the same `id` for the same character in every shot.
- **A character keeps the mount, type and opts of its FIRST shot.** Once `porus` rides an elephant, every later shot
  shows him on it unless that cast entry says `"rides": null`. Write `"rides": null` on every on-foot shot of a
  character who rode earlier, and look for it on the storyboard.
- Room on a 9:16 stage is tight: a horse is about half the width, an elephant about 0.6. Two big animals or three
  riders: put the back ones on cast `"layer": 1` (smaller, higher, behind) or give them `"scale"` 0.6-0.85, and keep
  standing people about 0.2 apart. The title plate takes `"x"`, `"y"` and `"scale"` (centre it with x 0.5, y 0.11,
  scale 1.2 and keep hung pieces and flying animals out of its way).

## Names the engine knows
The full, current list is `engine/README.md` and `engine/plan.schema.json` (check_plan.py reads both, plus the piece
names in `library/props.js` and the `names` block of every `engine/lib/*.manifest.json`: the mythology pack below).
The core set:

| field | values |
|---|---|
| sky | amber, night, sea, dusk, ember, void (aliases: day, storm, teal, sunset, fire, battle, black, dark) |
| people (`type`) | king, warrior, queen, sage, child, villager, messenger, indian_warrior, macedonian |
| animals (`type` or `rides`) | horse, elephant, camel, lion, eagle, snake (riding: horse, elephant, camel) |
| set `piece` | sun, moon, star(s), cloud(s), river, reeds, palm, tree, mountain(s), hills, dunes, tent, hut, palace, city_gate, arch, banner, torch, fire, ship, throne, chains, lamp, camp, army, smoke, rain, storm, lightning, ground_mist |
| actions (`do`) | raise_arm, lower_arm, point, bow, kneel, stand, walk (`to`), turn, nod, strike, fall, trunk_swing, rear, enter_rise, enter_drop, enter_fade, exit_fade, speak, roar, flap, idle |
| camera `move` | push, pull, pan_left, pan_right, rise, sink (`amount` 0.02-0.06) |
| `transition_in` | curtain_open (first shot only), cut, dissolve, slit |

People `opts` (from `library/people.js`; anything left out takes the type's default):
`headwear` crown / helmet_plume / turban / veil / cap / none, `held` sword / spear / bow / staff / scroll / lamp / none,
`beard` full / short / none, `costume` robe / armor / dress / tunic / dhoti, `color` indigo / oxblood / terracotta / teal /
sage / ochre / cream / brown / black / white, `pattern` buti / lozenge / stripes / checks / leaf / scale / dots / plain,
`skin` light / fair / medium / olive / brown / dark.

**Armies:** a `warrior` is Macedonian (bronze helmet, plume) by default. For Indian soldiers set
`"opts": {"side": "indian"}` (turban, dhoti, bow, no plume; add `"held": "spear"` for a spear). Dress each army the
same way in every shot; the first shot fixes it.

**Weather:** `{"piece": "rain", "heavy": true, "lightning": [0.7, 2.1]}` draws paper rain on strings, and a bolt and a
sky flash at those shot-local seconds (`true` = 0.5 and 2.0 s). `{"piece": "storm"}` is heavy rain with lightning. Pair it
with the `night` sky and two or three hung clouds (`"dark": true`). The sound pass adds a rain bed, storm wind and a
thunder 0.3 s after every flash.

**Palace** is an ancient pillared hall (no domes, no spires), standing back at the horizon.

## Mythology cast (only when the user asks for a mythology story)
Loaded from `engine/lib/` (catalogue: `engine/lib/myth.manifest.json`). Use the ids; the aliases in brackets also work.
Every person here takes the people `opts` above plus the myth opts below.

**Ramayana (pack 1)**
| `type` | look and options |
|---|---|
| `ram` (rama, raam) | blue skin, tall gold mukut, dhanush with a live string, quiver, yellow dhoti, calm face; actions `draw_bow`, `release` |
| `lakshman` (laxman, lakshmana) | like Ram, fairer skin, smaller crown |
| `sita` (seeta) | sari with the pallu over the head, jewellery |
| `hanuman` (hanumaan) | dignified monkey face, gada back on the shoulder, jointed tail; `pose`: stand / lift (the mountain overhead, `held: "mountain"`) / fly (horizontal, use the `fly` action) |
| `ravan` (ravana, raavan) | 10 heads on their own pins (they sway; the fan widens by itself when he is small), gold crown, dark armour, 6 extra arms with weapons, chandrahas; `pose: "sit"` on `lanka_throne` |
| `rakshasa` (demon, rakshas) | demon soldier: green-grey skin, wild hair, axe (`held: "spear"` works) |
| `vanara` (monkey_soldier, vanar) | monkey soldier with a boulder overhead (`held: "none"` walks empty-handed) |
| `ram_exile` (ram_vanvas, rama_exile) | **the exile look:** jata top-knot with rudraksha beads, bark-cloth (valkala) dhoti, bow and quiver, a mala, no crown; same opts as ram. Prefer it for the forest years and the Lanka war; a character keeps one look through a film |
| `lakshman_exile` (lakshman_vanvas, laxman_exile) | as ram_exile, fairer skin, teal sash |
| `sushena` (sushen, vaidya) | the old vaidya: white beard, robe, herb pouch (`held: "herb_pouch"`) |
| `meghnad` (meghnath, indrajit, indrajeet) | rakshasa prince, dark armour, Ravan-style crown, the shakti spear (`held: "shakti"`; the `throw` action lets it go) |
Animal: `golden_deer` (deer, maricha): gold coat, silver spots, jewelled antlers, four-leg walk.

**Gods and the wider cast (pack 2)**
| `type` | look and options |
|---|---|
| `vishnu` (narayan, narayana, vishnuji) | blue skin, kirita, four arms: shankh, sudarshan chakra (spins), gada, padma; vanamala, yellow pitambar; `pose`: stand / darshan / recline (on Sheshnag's coils) |
| `lakshmi` (laxmi, laxmiji) | red sari with a gold border, crown, lotus; `pose`: stand / sitg (seated at Vishnu's feet) |
| `garuda` (garud) | eagle-man: beaked golden face, crown, wings on their own pins, hands in namaskar; `opts.flap: true` = full wing beats (flight) |
| `yama` (yamraj, yamaraj, yamaraja) | dark green-black skin, crown, red garments, gada and noose (pasha); `"rides": "buffalo"` |
| `urmila` | princess in a teal and gold sari, hair in a bun with flowers |
| `nidra` (nidra_devi, yoganidra) | Nidra Devi: deep indigo sari, crescent ornaments, half-closed eyes |
| `mohini` | rose sari, jewellery, the glowing pot of amrit (kalash) |
| `luv` (lav, lava), `kush` (kusha) | twin boys with topknots, small bows and quivers, different colours |
| `valmiki` (valmiki_rishi) | sage: saffron robe, low matted bun, long white beard, palm-leaf manuscript |
| `shani` (shanidev, shani_dev) | dark blue-black skin, crown, blue garments, sword resting point-down by the leg, calm face; his crow is the `crow` animal |
| `shiva` (mahadev, shankar, bholenath) | ash-blue skin, jata bun with the crescent and Ganga's stream, third eye, tripundra, snake at the neck, rudraksha, tiger skin, trishul with damru; `pose`: stand / darshan / meditate (padmasana on a tiger skin, eyes half closed) |
| `parvati` (parvathi, uma) | green and gold sari, crown, lotus |
| `ganesha` (ganesh, ganpati, ganapati, vinayak) | elephant head with ONE broken tusk, swaying trunk and ear, round belly, red dhoti, modak; his vahana is the `mouse` |
| `krishna` (kanha, krishn) | blue skin, crown with a peacock feather, flute at the lips, yellow dhoti, vanamala; `pose`: stand / darshan (flute held across) |
| `ketu` | a crowned body with a serpent's head; calm, never gory |
Animals (`type`): `sheshnag` (sesh, shesha, sheshnaga; seven hoods that sway, `opts.hoodScale` default 1.8), `sheshnag5`
(five hoods), `vasuki` (crowned serpent, long enough to wrap), `rahu` (a crowned head on a serpent's body; calm, never
gory), `buffalo` (mahisha; rideable, Yama's mount), `bull`, `nandi` (Shiva's bull, seated, garland and bell), `mouse`
(mushika, mushak; holds a modak), `crow` (kaka; `opts.pose: "fly"` beats the wings), `jatayu` (vulture; `pose: "fly"`
for flight), `crocodile` (makara; `opts.bite: true` = the grip on Gajendra's leg, no blood), `gajendra` (gaja; raises
a lotus in his trunk).

**Myth opts** (on top of the people opts): `pose` stand / sit / sitg (on the ground) / lie (on the back; `lieAngle`,
`lieDy`) / lift / fly (`flyAngle`) / darshan / meditate / recline; `held` dhanush, gada, mountain, rock, chandrahas, axe,
shield, bow_x, shakti, herb_pouch, herb, shankh, chakra, padma (lotus), modak, kalash (amrit), pasha (noose), manuscript
(palm_leaf), trishul, damru, plus the library items; `heldBack` (an item in the far hand); `eyes` open / closed / half
(live eyelids; the `open_eyes` / `close_eyes` actions need it); `tilak` (true or "u"); `headwear` adds jata (the exile
top-knot), jata_bun (Shiva's matted bun; `jataLow` flattens it for a sage), peacock, bun, crescent, topknot.
Leave the rest (fourArms, wings, thirdEye, swordDown, heads, noFlip ...) to the type: each type sets its own.

**Darshan** (`"opts": {"pose": "darshan"}` on vishnu, shiva or krishna): the figure turns to face the viewer, arms on
their own pins (Vishnu's four arms with shankh, chakra, gada and padma; Shiva's abhaya hand and trishul; Krishna's flute
held across). A front-facing figure is never mirrored: `facing` is ignored. Use it for the one reverent hero frame of a
film (a blessing, an appearance), centred, with nothing crossing in front.

**Myth actions:** `fly` `{t, do, to, y, dur}` (a glide with a gentle bob; any actor), `draw_bow` `{t, dur}`, `release`,
`throw` (the held item leaves the hand), `sit_up` `{t, dur}` (from lying to sitting), `open_eyes` / `close_eyes` `{t, dur}`.

**Myth skies:** dawn (sunrise, first_light), predawn (before_dawn), moonlit (moonlight, moon), kshir (kshir_sagar, milk,
vaikuntha), kailash (himalaya_night, snow), lotus (lake).

**Myth set pieces:** `lanka` (golden city on a three-peaked hill; x, y, scale), `lanka_hall` (throne-room wall and floor;
columns, frieze), `lanka_throne` (x, seat, stool), `parnakuti` (ashram, leaf_hut, panchavati), `banyan`, `flowers`
(count, x0, x1), `setu` (ram_setu, bridge; y = walking surface), `pushpak` (vimana; hangs and bobs), `himalaya`,
`dronagiri` (herbs, herbScale, glow), `herbs` (herb_field, sanjeevani), `herb`, `foreground` (fg, front; kind grass /
rocks / snow / shore / clouds / battle; replaces the stage lip), `shakti_bolt` (a glowing javelin flying between shot
seconds t0 and t1), `sunrise` (rising_sun; x, y, r), `big_moon` (full_moon), `birds` (count, x0, x1, y),
`shadow_ground` (for silhouettes), `milk_ocean` (kshir_sagar; y = first wave row, `lotus: false`), `kailash` (kailasa;
x, y = summit), `palace_door` (ram_door, door, dwar; x, scale), `lotus_lake` (lake, sarovar, pond; y = water line).

**Respect rules (the engine and check_plan.py enforce them).** Deities, sages, divine serpents and vahanas (every type in
`respect.types` and `respect.animal_types` of the manifest: Ram, Lakshman, Sita, Hanuman and their exile looks, Vishnu,
Lakshmi, Garuda, Yama, Urmila, Nidra, Mohini, Luv, Kush, Valmiki, Shani, Shiva, Parvati, Ganesha, Krishna, Ketu,
Sheshnag, Vasuki, Rahu, Nandi, the mouse, the crow, Jatayu, Gajendra) never `fall` or `trip`: check_plan.py FAILS the plan
and the engine skips the action with a warning. No comic beats, no mocking faces, nothing gory: Rahu's beheading is
told as the chakra flashing and a cut to Rahu and Ketu, never a wound. A god is never shown losing in a mocking way, and
a story is told from one named telling (see the GRANTH CHECK in SKILL.md).

**Hindi films:** `captions.mode "hindi"` (Tiro Devanagari cards, automatic band placement, `caption_modes.md`) and title
plates with `"title": {"hindi": "संजीवनी", "en": "...", "x": 0.5, "y": 0.08, "scale": 0.8}` (Yatra One on a toran
plate; `"font": "sans"` = Poppins Devanagari, `"shape": "arch"` = the plain arch).

Optional keys the engine also reads (leave them out unless needed): `end.at` (when the curtain starts closing; default
duration - 2.4 s), `captions.font` (`"cinzel"`; `"sans"` in hindi mode), a card's `pos` (`"high"` / `"low"`; hindi
also `"top"` / `"foot"`), a word's `accent` (hindi), an action's `dur`, a cast member's `y`, `scale`, `layer` (1 back row
at 0.72 size, 2 default, 3 front), `mount_opts`; a title's `x`, `y`, `scale` (`hindi`, `font`, `shape` for Devanagari
plates); a shot's `label` (a name printed on contact sheets), `board` (the second of the shot its storyboard still
shows) and `sfx` (written sound cues, below). Unknown keys are
ignored with a warning.

## Timing and pacing
- Anchor to the voice: a shot cut lands ~0.2 s before the first word of its line; an action lands on the word it
  illustrates ("stopped" -> `rear`, "elephants" -> `trunk_swing`).
- A visual change about every 2.6 s (a new shot, a big action or a camera beat). Never more than 7 s without one.
- Shots of 2-4.5 s; one camera move per shot.
- Joins: mostly cuts, about 1 in 3 a dissolve, **exactly one `slit`** (the reveal, usually on the "but" twist),
  `curtain_open` on the first shot, `end.curtain_close` at the end (it starts 2.4 s before the end, then the CTA).
- All caption cards end before the closing curtain starts.
- Act out only what the line says. If the story says someone never kneels, never give them `kneel`
  (`check_plan.py --forbid id:kneel`).

## How the sound pass reads the plan
`sfx_cues.py` turns the plan into sound cues, so a good plan also sounds right:
curtain_open / curtain_close -> curtain swoosh; cut -> short whoosh 2 frames early; dissolve -> very soft swish;
slit -> a swell that ends on the reveal + whoosh; a title plate -> deep hit; raise_arm / point / bow -> small swish;
strike -> air chop (+ sword if the user has one); rear on a horse -> whinny + hooves; trunk_swing -> elephant trumpet;
fall / enter_drop -> thud; hung pieces -> rope creak; a rain or storm piece -> rain bed (+ storm wind when heavy or
at night) and thunder 0.3 s after each lightning flash (without one: night + 2 hung clouds -> storm beds + thunder);
fire or torch -> crackle bed; 2+ strikes in one shot -> battle boom; 3+ riders -> war horn; the last shot -> soft gong.
A kind with no file plays its `fallback` from `assets/sfx/sfx_map.json` (marked as a stand-in). A cue with nothing to
play is SILENT, and qa_score.py fails the film, so run `sfx_cues.py ... --plan-only` at the storyboard and get 0 SILENT.

**Written cues** add sounds the structure cannot guess (a conch on the word "dawn", a drone under a scene):
```json
"shots": [{"id": "s05", "...": "...", "sfx": [{"t": 0.06, "kind": "conch_dark"}, {"t": 0, "kind": "drone_tanpura", "end": 3.2}]}],
"sfx": {"cues": [{"t": 47.9, "kind": "conch", "desc": "Lakshman opens his eyes"}],
        "swap": {"title": "sitar", "lesson": "bell"}, "drop": ["fire_crackle"]}
```
A shot's `sfx` times are seconds from the shot start; `sfx.cues` are film seconds (anchor them to a word in words.json).
`end` stops a one-shot early or sets where a bed stops. `swap` makes planned cues of one kind play another, `drop`
leaves a planned kind out (listed in SOUND.md). Written cues play exactly the kind they name. check_plan.py checks every
kind and time. The same can be passed on the command line: `sfx_cues.py --cues cues.json --swap title=sitar --drop fire_crackle`.

**Indian instruments** (CC0, `assets/indian/`), for mythology and Indian stories; never placed automatically:
beds `drone_tanpura`, `drone_harmonium` (cue with an `end`; loops, dips under the voice); music phrases `bansuri`,
`sarangi` (up to 8 s with fades, dip under the voice; for a flight, night, grief, the moral line); moments `sitar` (a
title pluck), `conch` (a god arrives, dawn; it leads by 0.95 s so the call lands on the cue), `conch_dark` (an omen, a
demon), `bell` (a blessing, the lesson), `dhol` (a battle starts, 3 s), `tabla` (a journey, 4 s), `ghungroo` (a dance,
3 s). Beds and phrases dip 6 dB under the voice but are NOT held 20 dB under it like the music track, and QA's
music-under-voice check does not see them: put a bansuri or sarangi phrase between lines (or under a short line), not
under a long speech. A drone under the whole film can stand in for music: pass it as the music track (60 s long)
(`--music "$SKILL\assets\indian\drone_tanpura_a.ogg" --music-license "CC0 1.0"`).
