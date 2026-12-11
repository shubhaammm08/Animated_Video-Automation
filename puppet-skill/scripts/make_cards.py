"""Turn word timings into caption cards for plan.json.

    python -I -X utf8 make_cards.py --words voice/words.json --script script.txt --mode en_smallcaps --out captions.json

The SCRIPT gives the text (spelling, punctuation, Urdu letters). The timings come from words.json (edge-tts
word boundaries or faster-whisper). Script words are matched to timed words; where they do not match
(numbers read out, whisper's rough Urdu, Roman Urdu script against Urdu-letter whisper output) the times are
shared out by letter count inside the matching stretch of speech.

Cards: 2-5 words, a new card after punctuation (. , ? ! ; : and Urdu ۔ ، ؟), after a pause of more than
--pause-break seconds, at the end of a script line, and at 5 words. A one-word card is merged into a
neighbour when that keeps the card at 5 words or fewer.

--mode   en_smallcaps | roman_urdu | urdu | hindi | none   (none writes an empty card list)
--offset seconds added to every time (use it when the voice does not start at 0 in the film)

hindi (Devanagari, drawn in Tiro Devanagari Hindi): cards split only on spaces, 2-4 words, never across a script
line; a phrase ends at । ? , !; a card never starts with a postposition or helper verb (को, ने, में, थी, पड़े ...)
and never ends on a word that needs the next one (तो, और, एक, के ...); the danda and commas are dropped, "?" is kept;
one gold accent word per card ("accent": true): the first word of --accent "राम हनुमान ..." found in the card, else
its longest content word; a card stays up through a short pause until 0.2 s before the next (at most --hold 0.8 s).

Output: {"mode": ..., "cards": [{"start", "end", "words": [{"w", "start", "end"(, "accent")}]}]}
Paste it into plan.json as "captions", or let the plan writer read it.
"""
import argparse
import difflib
import json
import re
import sys
import unicodedata

PAUSE_RE = re.compile(r"\{pause\s+[0-9.]+\}", re.I)
BREAK_PUNCT = tuple(".,?!;:—…۔،؟")  # . , ? ! ; : em dash ellipsis, Urdu full stop, comma, question
ARABIC_MAP = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ه": "ہ",
                            "ة": "ہ", "ۀ": "ہ", "أ": "ا", "إ": "ا", "آ": "ا"})
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def norm(tok):
    t = unicodedata.normalize("NFKC", tok).translate(ARABIC_MAP).translate(DIGITS).lower()
    t = "".join(ch for ch in t if unicodedata.category(ch)[0] in "LN")  # drops punctuation, harakat (Mn), ZWJ/ZWNJ, tatweel
    return t


def read_script(path):
    toks = []
    with open(path, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]
    for li, line in enumerate(lines, 1):
        parts = PAUSE_RE.sub(" ", line).split()
        for k, p in enumerate(parts):
            toks.append({"w": p, "n": norm(p), "line": li, "line_end": k == len(parts) - 1})
    return toks


def speech_runs(words, gap):
    runs = []
    for w in words:
        if runs and w["start"] - runs[-1][1] <= gap:
            runs[-1][1] = max(runs[-1][1], w["end"])
        else:
            runs.append([w["start"], w["end"]])
    return runs


def spread(tokens, t0, t1, runs=None):
    """Share [t0, t1] among tokens by letter count, skipping silent gaps when runs are given."""
    if not tokens:
        return
    pieces = [r for r in (runs or [[t0, t1]]) if r[1] > t0 and r[0] < t1]
    pieces = [[max(r[0], t0), min(r[1], t1)] for r in pieces] or [[t0, t1]]
    total = sum(b - a for a, b in pieces) or 1e-6
    weights = [max(1, len(t["n"]) or len(t["w"])) for t in tokens]
    wsum = float(sum(weights))

    def at(x):  # x in [0, total] speech-seconds -> clock time
        for a, b in pieces:
            if x <= b - a:
                return a + x
            x -= b - a
        return pieces[-1][1]

    acc = 0.0
    for t, w in zip(tokens, weights):
        s = at(acc * total / wsum)
        acc += w
        e = at(acc * total / wsum)
        t["start"], t["end"] = round(s, 3), round(max(e, s + 0.05), 3)


def align(tokens, words, pause_gap):
    sn = [t["n"] for t in tokens]
    wn = [norm(w["w"]) for w in words]
    sm = difflib.SequenceMatcher(None, sn, wn, autojunk=False)
    blocks = sm.get_matching_blocks()
    matched = sum(b.size for b in blocks)
    ratio = matched / max(1, len(tokens))
    runs = speech_runs(words, pause_gap)
    if ratio < 0.5:
        # No word-for-word match (e.g. Roman Urdu script, Urdu-letter whisper). Split the timed words at the
        # (lines - 1) widest pauses so each script line starts where the speaker paused, then share each line's
        # stretch out by letter count.
        nlines = len({t["line"] for t in tokens})

        def boundary_score(k):  # a pause, or sentence punctuation in whisper's own text, marks a line end
            prev = str(words[k - 1]["w"]).strip()
            s = words[k]["start"] - words[k - 1]["end"]
            if prev.endswith((".", "?", "!", "۔", "؟")):
                s += 0.3
            elif prev.endswith((",", "،")):
                s += 0.1
            return s
        ranked = sorted(range(1, len(words)), key=boundary_score, reverse=True)[:max(0, nlines - 1)]
        cuts = [0] + sorted(ranked) + [len(words)]
        groups = [words[cuts[k]:cuts[k + 1]] for k in range(len(cuts) - 1)]
        lines = sorted({t["line"] for t in tokens})
        if len(groups) == len(lines) and all(groups) and all(boundary_score(k) >= 0.12 for k in ranked):
            for ln, g in zip(lines, groups):
                spread([t for t in tokens if t["line"] == ln], g[0]["start"], g[-1]["end"], runs)
            return ratio, "spread by line (script and timings do not match word for word)"
        spread(tokens, words[0]["start"], words[-1]["end"], runs)
        return ratio, "spread (script and timings do not match word for word)"
    si = wi = 0
    for b in blocks:  # last block is the (len, len, 0) sentinel
        gap_tokens = tokens[si:b.a]
        if gap_tokens:
            if b.b > wi:  # the unmatched timed words of this stretch give its span
                t0, t1 = words[wi]["start"], words[b.b - 1]["end"]
            else:
                t0 = words[wi - 1]["end"] if wi > 0 else max(0.0, words[0]["start"] - 0.3)
                t1 = words[b.b]["start"] if b.b < len(words) else words[-1]["end"] + 0.3
            spread(gap_tokens, t0, t1, runs)
        for k in range(b.size):
            tokens[b.a + k]["start"] = words[b.b + k]["start"]
            tokens[b.a + k]["end"] = words[b.b + k]["end"]
        si, wi = b.a + b.size, b.b + b.size
    return ratio, "matched"


def build_cards(tokens, max_words, pause_break):
    # 1) phrases: cut after punctuation, after a pause, and at the end of each script line
    phrases, cur = [], []
    for i, t in enumerate(tokens):
        cur.append(t)
        nxt = tokens[i + 1] if i + 1 < len(tokens) else None
        if nxt is None or t["line_end"] or t["w"].endswith(BREAK_PUNCT) or (nxt["start"] - t["end"]) > pause_break:
            phrases.append(cur); cur = []
    # 2) a one-word phrase joins a neighbour from the SAME script line when the result stays <= max_words
    merged = []
    i = 0
    while i < len(phrases):
        p = phrases[i]
        if len(p) == 1:
            nxt = phrases[i + 1] if i + 1 < len(phrases) else None
            if nxt and nxt[0]["line"] == p[0]["line"] and len(nxt) + 1 <= max_words:
                phrases[i + 1] = p + nxt; i += 1; continue
            if merged and merged[-1][-1]["line"] == p[0]["line"] and len(merged[-1]) + 1 <= max_words:
                merged[-1] = merged[-1] + p; i += 1; continue
        merged.append(p); i += 1
    # 3) long phrases are split into even chunks (11 words -> 4/4/3, 6 -> 3/3), never leaving one word alone
    cards = []
    for p in merged:
        n = len(p)
        k = -(-n // max_words)
        base, extra = divmod(n, k)
        pos = 0
        for j in range(k):
            size = base + (1 if j < extra else 0)
            cards.append(p[pos:pos + size]); pos += size
    return cards


# ---------------------------------------------------------------- hindi mode
HI_BAD_START = set("जी को का की के ने में पर से थी था थे है हैं हुई हुआ हुए पड़े पड़ा पड़ लिया लिए ली दीं दी दिया रहे रही रहा "
                   "लाए आए गए ही भी सी जैसी जाता जाती".split())
HI_BAD_END = set("तो और एक के की का वो हर उनका".split())
HI_GOOD_END = set("पर में से को ने".split())  # a break after a postposition reads naturally
HI_PHRASE_END = re.compile(r"[।॥?,!]$")


def hi_clean(w):
    return w.replace("।", "").replace("॥", "").replace(",", "").strip()


def hi_split(ws):
    """Best split of a phrase (tokens) into chunks of 2-4 words (1 only for a one-word phrase)."""
    n = len(ws)
    if n <= 4:
        return [ws]
    best = {0: (0.0, [])}
    for i in range(1, n + 1):
        opts = []
        for k in (2, 3, 4):
            j = i - k
            if j < 0 or j not in best:
                continue
            chunk = ws[j:i]
            c = best[j][0] + 1.0
            if hi_clean(chunk[0]["w"]) in HI_BAD_START:
                c += 10
            if hi_clean(chunk[-1]["w"]) in HI_BAD_END:
                c += 10
            if i < n and hi_clean(chunk[-1]["w"]) in HI_GOOD_END:
                c -= .4
            opts.append((c, best[j][1] + [chunk]))
        if opts:
            best[i] = min(opts, key=lambda o: (o[0], -len(o[1][0]) if o[1] else 0))
    return best[n][1] if n in best else [ws]


def hi_accent(shown, accent_list):
    for a in accent_list:
        for w in shown:
            if w.rstrip("?") == a:
                return w
    content = [w for w in shown if w.rstrip("?") not in HI_BAD_START | HI_BAD_END | HI_GOOD_END] or shown
    return max(content, key=len)


def hi_merge_punct(tokens):
    """A danda or comma typed as its own word ("है ।") joins the word before it."""
    out = []
    for t in tokens:
        if not hi_clean(t["w"]).rstrip("?!") and out:
            out[-1]["w"] += t["w"]
            out[-1]["line_end"] = out[-1]["line_end"] or t["line_end"]
            continue
        out.append(t)
    return out


def build_hindi_cards(tokens, hold, accent_list, offset):
    cards = []
    for line in sorted({t["line"] for t in tokens}):
        ws = [t for t in tokens if t["line"] == line]
        phrases, cur = [], []
        for t in ws:
            cur.append(t)
            if HI_PHRASE_END.search(t["w"]):
                phrases.append(cur); cur = []
        if cur:
            phrases.append(cur)
        merged = []  # a one-word phrase joins its neighbour when that stays within 4 words
        for ph in phrases:
            if merged and (len(ph) == 1 or len(merged[-1]) == 1) and len(merged[-1]) + len(ph) <= 4:
                merged[-1] = merged[-1] + ph
            else:
                merged.append(ph)
        for ph in merged:
            for chunk in hi_split(ph):
                shown = [hi_clean(t["w"]) for t in chunk]
                acc = hi_accent(shown, accent_list)
                words, used = [], False
                for t, w in zip(chunk, shown):
                    is_acc = (w == acc and not used)
                    used = used or is_acc
                    words.append({"w": w, "start": round(t["start"] + offset, 3), "end": round(t["end"] + offset, 3), "accent": is_acc})
                cards.append({"start": words[0]["start"], "end": words[-1]["end"], "words": words})
    for i, c in enumerate(cards):
        last = c["words"][-1]["end"]
        nxt = cards[i + 1]["start"] - .2 if i + 1 < len(cards) else last + hold
        c["end"] = round(max(last, min(last + hold, nxt)), 3)
    return cards


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--words", required=True)
    ap.add_argument("--script", required=True)
    ap.add_argument("--mode", default="en_smallcaps", choices=["en_smallcaps", "roman_urdu", "urdu", "hindi", "none"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-words", type=int, default=5)
    ap.add_argument("--pause-break", type=float, default=0.35)
    ap.add_argument("--hold", type=float, default=None, help="how long a card stays after its last word (0.35 s; hindi 0.8 s)")
    ap.add_argument("--offset", type=float, default=0.0)
    ap.add_argument("--strip-punct", action="store_true", help="drop , . ; : from the shown words (keeps ? and !)")
    ap.add_argument("--accent", default="", help='hindi: words that take the gold accent, in priority order ("राम हनुमान संजीवनी")')
    a = ap.parse_args()
    if a.hold is None:
        a.hold = 0.8 if a.mode == "hindi" else 0.35

    if a.mode == "none":
        res = {"mode": "none", "cards": []}
    elif a.mode == "hindi":
        with open(a.words, encoding="utf-8") as f:
            words = [w for w in json.load(f)["words"] if str(w.get("w", "")).strip()]
        if not words:
            sys.exit("no timed words in " + a.words)
        tokens = hi_merge_punct(read_script(a.script))
        ratio, how = align(tokens, words, a.pause_break)
        cards = build_hindi_cards(tokens, a.hold, a.accent.split(), a.offset)
        res = {"mode": "hindi", "cards": cards}
        sizes = [len(c["words"]) for c in cards]
        print(f"alignment: {how}, {ratio:.0%} of script words matched to timed words")
        print(f"{len(cards)} cards, words per card min {min(sizes)} max {max(sizes)}")
        for c in cards:
            print(f"  {c['start']:6.2f}-{c['end']:6.2f}  " + " ".join(("[" + w["w"] + "]") if w["accent"] else w["w"] for w in c["words"]))
    else:
        with open(a.words, encoding="utf-8") as f:
            words = [w for w in json.load(f)["words"] if str(w.get("w", "")).strip()]
        if not words:
            sys.exit("no timed words in " + a.words)
        tokens = read_script(a.script)
        ratio, how = align(tokens, words, a.pause_break)
        groups = build_cards(tokens, a.max_words, a.pause_break)
        cards = []
        for gi, g in enumerate(groups):
            nxt_start = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else None
            start = g[0]["start"]
            end = g[-1]["end"] + a.hold
            if nxt_start is not None:
                if nxt_start - g[-1]["end"] < 0.6:
                    end = nxt_start - 0.02  # close gaps between cards in running speech
                end = min(end, nxt_start - 0.02)
            ws = []
            for t in g:
                text = t["w"]
                if a.strip_punct:
                    text = text.rstrip(",.;:،۔") or text
                ws.append({"w": text, "start": round(t["start"] + a.offset, 3), "end": round(t["end"] + a.offset, 3)})
            cards.append({"start": round(start + a.offset, 3), "end": round(end + a.offset, 3), "words": ws})
        res = {"mode": a.mode, "cards": cards}
        sizes = [len(c["words"]) for c in cards]
        print(f"alignment: {how}, {ratio:.0%} of script words matched to timed words")
        print(f"{len(cards)} cards, words per card min {min(sizes)} max {max(sizes)}")
        for c in cards:
            print(f"  {c['start']:6.2f}-{c['end']:6.2f}  " + " ".join(w["w"] for w in c["words"]))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
