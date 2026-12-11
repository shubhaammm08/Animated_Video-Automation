# Sound pass

Plan: C:\Users\admin\Desktop\Video\puppet-sanjeevani\plan.json
Output: C:\Users\admin\Desktop\Video\puppet-sanjeevani\out\hanuman_sanjeevani_9x16.mp4

## Loudness (measured on the exported MP4)
- Integrated: -14.0 LUFS (target -14.0)
- True peak: -1.8 dBTP (ceiling -1.0)
- Loudness range: 5.0 LU
- Mono fold-down: -14.0 LUFS, true peak -1.8 dBTP
- Master: loudnorm linear mode; voice limiter took 0.7 dB off the peaks (peak-to-loudness 12.0 -> 11.3 dB, max 11.5); mix limiter 1.2 dB; final linear trim -0.02 dB
- Music under the voice while it speaks: median 24.5 dB, closest 20.9 dB on a speech frame (400 ms frames within 10 dB of the voice's own level; floor 20.0; p10 21.5, p90 28.0; target 20-26)
- Extra dips under swells in the track: up to 8.7 dB
- Between lines the music rises by up to 6.0 dB (ducking)

## Music
- File: c:\Users\admin\Desktop\Video\puppet-skill\assets\indian\drone_tanpura_a.ogg from 0.0 s
- Source: tanpura drone, assets/indian (CC0)
- Licence: CC0 1.0

## Cues
| t (s) | kind | what | sound |
|---|---|---|---|
| 0.00 | curtain | s01a curtain opens | curtain_swoosh.ogg |
| 0.12 | title | s01a title plate  | hit_low.ogg |
| 0.25 | rope_creak | s01a hung big_moon | clack_ceramic.ogg (stand-in: clack) |
| 4.00 | cut | s01b cut | whoosh_cut.ogg |
| 4.25 | rope_creak | s01b hung big_moon | clack_ceramic.ogg (stand-in: clack) |
| 8.14 | cut | s02a cut | whoosh_cut.ogg |
| 11.84 | cut | s02b cut | whoosh_cut.ogg |
| 12.09 | rope_creak | s02b hung herb | clack_ceramic.ogg (stand-in: clack) |
| 15.65 | dissolve | s03 dissolve | swish_soft.ogg |
| 15.77 | title | s03 title plate  | hit_low.ogg |
| 15.90 | rope_creak | s03 hung big_moon | clack_ceramic.ogg (stand-in: clack) |
| 22.52 | slit_riser | s04a swell into the slit | riser_soft.ogg |
| 22.52 | slit | s04a slit reveal | whoosh_slit.ogg |
| 26.32 | cut | s04b cut | whoosh_cut.ogg |
| 30.60 | dissolve | s05 dissolve | swish_soft.ogg |
| 34.40 | wood_clack | s05/hanuman nod | clack_ceramic.ogg (stand-in: clack) |
| 38.01 | cut | s06 cut | whoosh_cut.ogg |
| 38.16 | lesson | s06 lesson line | gong.ogg |
| 39.20 | wood_clack | s06/hanuman nod | clack_ceramic.ogg (stand-in: clack) |
| 43.84 | curtain | curtain closes | curtain_swoosh.ogg |

## Silent cues: 0
- none: every cue plays a sound

## Stand-ins (a kind with no file of its own plays another kind)
- rope_creak plays clack: add a real rope_creak file to replace it
- wood_clack plays clack: add a real wood_clack file to replace it

## Sounds used and their licences (per file: a stand-in shows the licence of the file it plays)
- clack_ceramic.ogg (rope_creak, wood_clack): CC0 1.0 (bundled, see assets/sfx/CREDITS.txt)
- curtain_swoosh.ogg (curtain): CC0 1.0 (bundled, see assets/sfx/CREDITS.txt)
- gong.ogg (lesson): CC0 1.0 (bundled, see assets/sfx/CREDITS.txt)
- hit_low.ogg (title): CC0 1.0 (bundled, see assets/sfx/CREDITS.txt)
- riser_soft.ogg (slit_riser): CC0 1.0 (bundled, see assets/sfx/CREDITS.txt)
- swish_soft.ogg (dissolve): CC0 1.0 (bundled, see assets/sfx/CREDITS.txt)
- whoosh_cut.ogg (cut): CC0 1.0 (bundled, see assets/sfx/CREDITS.txt)
- whoosh_slit.ogg (slit): CC0 1.0 (bundled, see assets/sfx/CREDITS.txt)

## Check these 5 moments with headphones (Claude cannot listen)
- 0.00 s: curtain (s01a curtain opens)
- 0.12 s: title (s01a title plate )
- 15.77 s: title (s03 title plate )
- 22.52 s: slit (s04a slit reveal)
- 38.16 s: lesson (s06 lesson line)
