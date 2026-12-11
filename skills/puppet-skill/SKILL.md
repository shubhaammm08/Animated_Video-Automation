---
name: puppet
description: >-
  Makes a short story film in a 2D flat jointed-puppet style: cut-out paper puppets with brass pins,
  props hung on strings, a warm backlit stage and a curtain that opens and closes, all drawn in code.
  Urdu-first: voice in Urdu, Hindi or English; captions in English small caps, Roman Urdu, Urdu
  Nastaliq, Hindi Devanagari or none. Any story: history, Sufi tales, folk stories, and mythology when
  the user asks (a respectful Ramayana and gods cast: Ram, Hanuman, Vishnu, Shiva, Krishna and more,
  with CC0 Indian instruments). Writes the script, fact-checks every claim (and names the scripture
  telling for mythology), voices it (the user's own recording, ElevenLabs after a
  yes, or a free edge-tts test voice), times every word, plans the shots, shows a storyboard and STOPS,
  then renders, adds real sound effects and music, masters to -14 LUFS and scores the final MP4.
  9:16, 16:9 or both. Windows 11 first; works in Claude Code and Google Antigravity.
  Use for "make a puppet story about ...", "puppet stage film", "shadow-box puppet video",
  "kathputli style story", "jointed puppet animation", or a story the user wants in this look.
---

# puppet

`SKILL_DIR` = the folder this file is in. On Windows (PowerShell) set once per session:
```powershell
$SKILL = "<SKILL_DIR>"
$PY = "$env:LOCALAPPDATA\puppet-stage\venv\Scripts\python.exe"   # made by setup.ps1
```
Run every Python script as `& $PY -I -X utf8 "$SKILL\scripts\<name>.py" ...`. Make one project folder per film
(for example `D:\Films\<story>\`) and keep every file of that film in it. Give the user full paths.
Tell the user which step they are on ("Step 3 of 10: voice") and what you need from them next.

## Hard rules
1. **One message with all the start questions.** Never drip questions one by one.
2. **No voicing before the FACT CHECK is done** for any story with real claims (history, a saint's life, a place, a date).
3. **Never spend ElevenLabs credits without a yes in chat** (say the character count first).
4. **STORYBOARD GATE: render stills, show them, STOP. No final render until the user says OK.**
5. **Ask before any install or download over ~500 MB** (whisper large-v3 ~3 GB, medium ~1.5 GB).
6. Sound is never synthesised: real recorded effects from `assets/sfx` and Indian instruments from `assets/indian` (all CC0) or the user's own files; music is a real track the user supplies (or a CC0 drone from `assets/indian`). Never code-made beeps or tones.
7. The CTA on the closing curtain is the user's own handle. Never name or imitate another channel.
8. Mythology only when the user asks for it, always respectful: gods, sages, divine serpents and vahanas never fall,
   trip, play comic beats or wear mocking faces, and nothing is gory (check_plan.py FAILS a fall on them). Every
   mythology line names the telling it follows (GRANTH CHECK, step 3).

## Step 0: setup (first time on a computer)
`powershell -ExecutionPolicy Bypass -File "$SKILL\scripts\setup.ps1"` prints READY / MISSING for Node, Playwright
(engine), Chrome, ffmpeg, Python, the venv, edge-tts, faster-whisper and the cached whisper models. Missing parts: say
the size (Python packages ~250 MB, engine `npm install` ~10 MB, Chromium ~150 MB only when there is no Chrome) and ask,
then run it again with `-Install`. Missing Node or ffmpeg: give the printed `winget` line and ask the user to run it.

## Step 1: the start questions (send exactly one message)
1. **Story:** a topic, your own script, or a voice recording you already have? (history, Sufi tale, folk story; mythology only if you want it)
2. **Voice language:** Urdu, Hindi or English?
3. **Captions:** English small caps, Roman Urdu, Urdu (Nastaliq), Hindi (Devanagari) or none? (`references/caption_modes.md`)
4. **Voice:** your own recording (recommended), ElevenLabs (uses your credits, I ask first), or a free test voice?
5. **Format:** 9:16, 16:9 or both?
6. **Length:** 30-60 s (default 45 s).
7. **Music:** send a calm track, or I suggest 2-3 to download (Mixkit). Music cannot ship inside the skill
   (for a mythology or Indian story, the bundled CC0 tanpura or harmonium drone can be the music bed).
8. **Your handle** for the closing curtain.

Anything skipped gets the default (Urdu voice, Roman Urdu captions, own recording, 9:16, 45 s); say which defaults you used.

## Step 2: script
Write it with `references/script_formula.md`: a surprising hook of 4 s or less, a fast story, a "but" twist at
60-80 %, a one-line lesson, a CTA. Words = seconds x 2.1. One spoken line per text line in `script.txt`;
`{pause 0.6}` adds a pause. Show it and **wait for the user's final wording** (they own the script).

## Step 3: FACT CHECK
For every claim write a row in `factcheck.md`: line | claim | named source (book + chapter, or a page you read) |
verdict keep / fix / drop. Read the source; do not answer from memory. A claim with no source is fixed or dropped,
never voiced as fact. Rhetoric ("half the world") is labelled rhetoric. Show the table and the changes.

**GRANTH CHECK (mythology).** Tellings differ (who brought the herb, how many heads, who said what), so for a
mythology story add a column naming the telling each line follows, for example "Valmiki Ramayana, Yuddha Kanda" or
"Ramcharitmanas, Lanka Kand", and keep one telling per film unless a line says otherwise ("in Tulsidas's telling ...").
A line that no named telling supports is fixed or dropped. (Idea credited to i-amraj/mytho-animator-skill, MIT.)

## Step 4: voice (one file per line, with the exact text)
- **Own recording:** ask for one file per script line (`parts/01.m4a` + the line's text), or one file for the whole script.
- **ElevenLabs:** count characters, ask "This uses about N credits. OK?", generate only after yes.
- **Free test voice:** `voice_edge.py script.txt --out voice\` (default `en-US-ChristopherNeural`, rate -12 %;
  Urdu `ur-PK-AsadNeural`, Hindi `hi-IN-MadhurNeural`). It writes `parts\NN.wav` + `NN.txt`, `voice.wav`, `voice.mp3`
  and `words.json` with word timings. Tell the user it is a test voice. A name it says wrongly gets a respelling for
  the voice only: `--say "Jhelum=Jay-lum"` (captions and words.json keep the script's spelling; `parts\NN.say.txt`
  shows what was voiced). Check place names and people's names this way before the storyboard.

## Step 5: word timing and captions
- edge-tts: `words.json` already has the timings.
- A recording: `transcribe.py voice.wav --lang ur --script script.txt --out voice\words.json`
  (Urdu/Hindi use the cached `large-v3-turbo`; `medium` or `large-v3` only after asking about the download).
- Cards: `make_cards.py --words voice\words.json --script script.txt --mode roman_urdu --out captions.json`.
  The script gives the text, the voice gives the times. 2-5 words a card, new card after punctuation.
- Hindi: `make_cards.py ... --mode hindi --accent "राम हनुमान संजीवनी"` (the names and key nouns, most important
  first): 2-4 word cards split only on spaces, no card starting on को/ने/में or ending on तो/और/के, the danda dropped,
  one gold accent word a card. Captions render in Tiro Devanagari Hindi and place themselves where no puppet is.

## Step 6: plan
Write `plan.json` with `references/plan_rules.md` (the fixed schema, library names, pacing). Anchor every shot cut and
action to a spoken word from `words.json`. Then: `check_plan.py plan.json` must print PASS
(`--forbid id:action` for things the story must never show, e.g. `porus:kneel`).
Mythology: the cast, poses and sets are in `plan_rules.md` ("Mythology cast"). Darshan (`"pose": "darshan"`, Vishnu,
Shiva or Krishna facing the viewer, never mirrored) is the one reverent hero frame of a film. For the exile years
prefer `ram_exile` / `lakshman_exile` (jata, bark cloth, no crown). Devanagari place names go on title plates
(`"title": {"hindi": "लंका"}`). Sounds the structure cannot guess (a conch on "dawn", a tanpura bed under a scene,
`"swap": {"title": "sitar"}`) are written into the plan's `sfx` (plan_rules.md, "Written cues").
(`check_plan.py --sheet` is only for test sheets such as a cast line-up: it skips the film-only rules.)

## Step 7: STORYBOARD GATE
`node "$SKILL\engine\render.mjs" plan.json --stills 1 --no-video --out out\film_silent.mp4 --size 9x16`
(`--stills N` = N stills per shot). It writes `out\storyboard.jpg` (contact sheet) and `out\storyboard\sNN.png`,
and prints engine warnings: fix every warning in plan.json. Look at the sheet yourself first: a rider who should be
on foot (add `"rides": null`), puppets on top of each other, a hung piece over the title plate. Then show the sheet and the shot list
(`check_plan.py plan.json --list` prints it: time, join, sky, who is on stage, the words said).
Ask: "OK to render, or what should change?" **Stop here. Do not render the film until the user says OK.**
Notes come back: edit plan.json, check it, make stills again (`--shot s05` redoes one shot).
Also run `sfx_cues.py plan.json --extra <map> --work sound\ --plan-only`: it must print **0 SILENT**. Every cue sounds,
or the user adds a file for that kind (fire has no bundled file or stand-in: drop it with the plan's
`"sfx": {"drop": ["fire_crackle"]}` or add a file).

## Step 8: render (only after OK)
`node "$SKILL\engine\render.mjs" plan.json --out out\film_silent_9x16.mp4 --size 9x16` (and again with
`--out out\film_silent_16x9.mp4 --size 16x9` for "both": the same plan, the engine re-lays the stage). Rendering takes a
few minutes; run it in the background. The encoder is H.264 CRF 21 **capped at 4 Mbit/s** with BT.709 colour tags: the
paper grain alone would cost about 15 Mbit/s, so the cap keeps a 54 s film near 28 MB with no visible banding.
`--maxrate 6M` keeps more grain (~42 MB); `--maxrate 0` removes the cap (`look_rules.md`, "Encoding").

## Step 9: sound
Pick music by measurement when the user has several tracks: `music_pick.py "<folder>\*.mp3" --min-length <film s>`.
Then:
```
sfx_cues.py plan.json --video film_silent.mp4 --voice voice\voice.wav --words voice\words.json
  --music <track> --music-start <s> --music-source "<title, artist, link>" --music-license "<licence>"
  --out <name>_9x16.mp4 --work sound\
```
It places real sounds on transitions, actions, weather (rain, thunder after each lightning flash) and shot starts, ducks
the music under the voice (20-26 dB under while speaking, aim 23, and never closer than 20 dB on any speech frame (within 10 dB of the voice's own level): a
swell in the track is dipped there only), masters to -14 LUFS / -1 dBTP and measures the exported MP4. A kind with no
file plays its fallback (a marked stand-in); a cue with nothing to play is SILENT, and `--strict` stops before mixing.
The user's own local sounds (e.g. Mixkit downloads) go in with `--extra map.json`; they are never copied into the skill.
Cues written in the plan's `sfx` play too; `--cues cues.json` adds more on the film clock, `--swap title=sitar` and
`--drop fire_crackle` change or leave out planned kinds (all listed in SOUND.md). Indian kinds (CC0, `assets/indian`):
beds `drone_tanpura`, `drone_harmonium`; music phrases `bansuri`, `sarangi`; moments `sitar`, `conch` (lands on its
cue), `conch_dark`, `bell`, `dhol`, `tabla`, `ghungroo`. A drone can be the whole film's music:
`--music "$SKILL\assets\indian\drone_tanpura_a.ogg" --music-source "tanpura drone, assets/indian (CC0)" --music-license "CC0 1.0"`.
The master limits the voice's peaks just enough that loudnorm stays LINEAR (one gain, no pumping) and lands on -14.0;
SOUND.md says the mode and how many dB the limiter took.
For "both", run it once per video (`--video out\film_silent_16x9.mp4 --out <name>_16x9.mp4 --work sound_16x9\`).

## Step 10: QA and hand-over
`qa_score.py <name>_9x16.mp4 --plan plan.json --sound sound\loudness.json`. Fix every FAIL and run it again. It FAILS on
any silent cue and on music closer than 20 dB to the voice on any speech frame, and WARNS on stand-in sounds.
Hand over: the MP4 path(s), the QA score, `SOUND.md` (loudness numbers, music licence, the 5 moments to check
with headphones) and `CREDITS.txt`. Never say "it sounds good": Claude cannot listen.

## Known limits (say them)
- The bundled CC0 library has no wood clack, rope creak, cloth swish, low war drum, war horn, sword or fire crackle
  yet. Most play a close real stand-in; fire has none, so drop it (`--drop fire_crackle` or the plan's `sfx.drop`) or
  add the user's file. `assets/sfx/CREDITS.txt` lists CC0 files on Freesound that fit each kind: download them only
  after the user says yes.
- Mythology tellings differ; the film follows the one named in the GRANTH CHECK, and the hand-over says which.
- edge-tts is a test voice; whisper's Urdu spelling is rough (the script supplies the caption text, so only timing depends on it).
