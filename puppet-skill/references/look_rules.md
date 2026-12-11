# Our look, in numbers

A puppet theatre seen from the front row: a dark room, a warm backlit stage, flat paper puppets with pins and rods,
props hung on strings. These are OUR numbers (from our own 2D test of 2026-12-03 and the engine's `engine/js/core.js`).
`qa_score.py` checks the measurable ones on the final MP4.

## Frame
| | 9:16 | 16:9 |
|---|---|---|
| size | 1080 x 1920 | 1920 x 1080 |
| unit scale (puppet size) | 1.0 | 0.74 |
| floor line | 71 % of the height | 71 % of the height |
| stage span (wings included) | -0.42 to 1.42 of the width | same |
| fps | 30 | 30 |

Keep heads and captions inside the safe area: 9:16 top 12 % and bottom 18 % are for platform buttons, so caption cards sit
between 15 % and 80 % of the height.

## Palette (one gold accent; everything else earth and cloth)
| name | hex | use |
|---|---|---|
| ink | #2a2018 | contours, deepest shadow |
| brown | #3d3025 | stage floor, dark wood |
| ivory | #eadbb7 | paper, said caption words |
| gold | #d8a443 | the one accent: crowns, pins, the spoken caption word |
| gold light | #f3cd7a | glow, highlights |
| oxblood | #7a2a22 | royal cloth, curtain |
| indigo | #2c3a62 | royal cloth, night |
| teal | #4a6e6a | water, cool cloth |
| sage | #777e5b | plants, village cloth |
| ochre | #936e47 | earth, dunes |
| cream | #a79d7e | unspoken caption words, haze |

Skies: `amber` (day, the default warm stage), `dusk` (arrival, endings), `night` (secrecy, storms), `ember` (battle, fire),
`teal_sea` (water stories), `void` (one dramatic beat: the slit reveal or the lesson). Use `void` once or twice a film.

## Puppets and props
- Every piece is a cut-out card: a 7 px cream card edge (#cdb78a), a 3.2 px ink contour, paper grain on top.
- Each piece casts a soft baked shadow onto what is behind it: offset 5 px right, 7 px down, blur 3, opacity 0.4.
- Joints are brass split pins, radius about 9 px. Hung props hang on two thin strings (#e8d4a6, 1.6 px).
- Fabric is block-print: buti, lozenge, stripes, checks, leaf, scale or dots on the cloth colours above.
- Characters keep their look across shots: same `id`, same `opts` (change `held` only for a reason, e.g. disarmed).

## Light
- Mean frame brightness (8-bit luma): 38-105. A lit stage in a dark room, never a flat bright page.
- Vignette: the corners at 0.80 or less of the centre's brightness.
- Warm backlight glow behind the action, a little below the middle of the frame.
- No black stretch over 0.5 s inside the film (curtains excepted).

## Motion
- Camera: one move per shot. push 0.03-0.05, pans 0.04-0.06, rise / sink 0.04-0.05. Slow and steady, never a whip.
- Puppets move like puppets: limbs swing on pins with a little overshoot, bodies bob on walks, nothing slides without a step.
- A visual change about every 2.6 s; never 7 s without one (QA fails a frozen picture over 7 s).
- Dissolves 12 frames (0.4 s). One slit reveal per film (35 frames, 1.17 s). Curtain opens over 1.25 s at the start;
  at the end it closes over 1.4 s and the CTA holds 1.0 s, so the close starts 2.4 s before the end (or at `end.at`).
- Engine camera defaults: pans about 110 px/s, push about 2.3 % a second.

## Captions
- 2-5 words a card; the spoken word gold #f2be55 with a glow, said words ivory #f3e4c0, upcoming words ivory at 40 %.
  Small caps 66 px (9:16) / 54 px (16:9); Urdu Nastaliq 76 px / 64 px. Font per mode: `caption_modes.md`.
- Cards sit low (78 % of the height) or high (16 %), wherever no face is; they never run into the closing curtain.
- Hindi (`hindi` mode): smaller cards inside the picture, Tiro Devanagari Hindi 58 px (9:16) / 46 px (16:9), 2-4 words,
  one gold accent word #f2be55 with a glow, on a soft dark oval. The engine picks the band per card: low 65.5 %, top
  18.5 %, foot 76.5 % or high 43 % of the height, whichever crosses no puppet or hung piece (a title plate owns the top).

## Title plate
- On the first shot at a new place: the place name in Urdu Nastaliq (large) and one English small-caps line under it
  (`JHELUM · 326 BC`). Nastaliq must be shaped (joined letters); check it on the storyboard.
- Hindi films: the place in Devanagari (`"title": {"hindi": "कैलाश"}`) in Yatra One, gold, on a stepped toran-top plate
  (`"font": "sans"` = Poppins Devanagari Bold). Keep hung moons and flying birds out of its way.

## Mythology look
- Gods are drawn calm and dignified: steady eyes, no comic faces, gold used for crowns, weapons and halos only.
- Darshan: the one front-facing hero frame (Vishnu, Shiva or Krishna), centred, never mirrored, nothing in front of it.
- Exile: for the forest years and the Lanka war, prefer the exile look (`ram_exile`, `lakshman_exile`: jata, bark
  cloth, no crown; the Sanjeevani film used it); the crowned look is for Ayodhya, the court and the return.
  Keep one look per character through a film.

## Encoding (engine/render.mjs)
- H.264 (x264 preset medium), CRF 21, **capped at 4 Mbit/s** (bufsize 1x), yuv420p, BT.709 colour tags on the frames.
- Why 4M: the paper grain alone costs about 15 Mbit/s uncapped, so the cap sets the size. 4 Mbit/s gives about 28 MB of
  video for a 54 s film (tested on a dark night segment: grain a little softer at 100 % in dark skies, no banding).
  Uncapped, the same film is several times bigger for grain few viewers see on a phone. `--maxrate 6M` keeps more grain (~42 MB),
  `--maxrate 0` removes the cap, `--crf` and `--preset` change the rest.

## Sound
| | target |
|---|---|
| integrated loudness (MP4) | -14 LUFS (QA range -15 to -13) |
| true peak (MP4) | -1.0 dBTP or lower (we master to -1.5 before AAC) |
| music under the voice while it speaks | 20-26 dB (we aim at 23); never closer than 20 dB on any speech frame (within 10 dB of the voice's own level) |
| music between lines | rises by about 6 dB (ducking), still well under the voice |
| SFX | real recordings only, below the voice; the loudest are the slit, the title hit and the battle |
