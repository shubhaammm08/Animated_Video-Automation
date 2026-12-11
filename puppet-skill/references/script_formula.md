# Script formula

A puppet story film is one breath long: 30-60 seconds. Five beats, in this order.

| beat | where | what it does | test |
|---|---|---|---|
| 1. Hook | 0-4 s | a surprising line that makes the viewer ask "how?" or "why?" | under 4 s spoken (about 8 words); no greeting, no "in this video" |
| 2. Fast story | to ~60 % | who, where, what happened, one fact per line | each line is one picture; no line over ~12 words |
| 3. The "but" | 60-80 % | the turn: the thing nobody expected | starts with But / Lekin / Magar or is plainly the turn |
| 4. Lesson | after the turn | one line the viewer can repeat | one sentence, under 10 words |
| 5. CTA | last line or the curtain | follow / comment ask, or just the handle on the curtain | the handle is the user's own |

**Length:** words = seconds x 2.1 (a calm narrator, about 126 words a minute). 45 s is about 95 words; leave room for
pauses: a held beat before the "but" line and before the lesson.

**Lines:** write one spoken line per text line in `script.txt`. Each line becomes a voice part, and usually a shot.
`{pause 0.6}` inside a line adds 0.6 s of silence (not spoken, not captioned).

## Story types
- **History:** every claim goes through the FACT CHECK (SKILL.md step 3) against a named source you have read
  (Arrian, Plutarch, Ibn Battuta, Babur's own memoir, a university or museum page). Dates and numbers come from the source.
- **Sufi tales:** name where the tale comes from (Rumi's Masnavi, Attar's Conference of the Birds, a saint's tazkira) and
  keep its point. Retell in your own words.
- **Folk stories:** name the region and the version (Heer Ranjha in Waris Shah's telling, a Sindhi or Pashto tale).
- **Mythology:** only when the user asks. Respectful, no jokes about sacred figures, and the same source check as history.

## Language
- **Urdu:** simple spoken Urdu, not literary. Keep tech or English words the audience uses in English.
  Write numbers as digits (326, 200); the voice reads them, and the caption shows digits.
- **Hindi:** the same rules, Devanagari or Roman as the user wants; captions follow `caption_modes.md`.
- **English:** short words, present-tense energy, no filler.

## Checklist before showing the script
- [ ] Hook under 4 s and it raises a question.
- [ ] The "but" lands between 60 % and 80 % of the running time.
- [ ] One-line lesson; the CTA is the user's.
- [ ] Word count within 10 % of seconds x 2.1.
- [ ] Every factual line has a row in `factcheck.md`.
- [ ] Nothing a puppet would have to do that the library cannot show (see `plan_rules.md`).

## Example (the test film, 79 words, 42.5 s voiced)
```
The man who conquered half the world stopped at one river.        <- hook, 3.4 s
Jhelum. {pause 0.45} 326 BC.
On the far bank stood King Porus, with two hundred war elephants.
Alexander crossed at night, in a storm.
The battle lasted for hours.
Porus was wounded. {pause 0.7} But he would not kneel.             <- the "but" (at 54 %; a later turn
They brought him to Alexander.                                         comes with "gave him back")
Alexander asked, how should I treat you?
Porus said, like a king treats a king.
And Alexander gave him back his kingdom.
{pause 0.5} Sometimes respect wins what swords cannot.             <- lesson
```
(CTA is the handle on the closing curtain.)
