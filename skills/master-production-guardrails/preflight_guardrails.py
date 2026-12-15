"""
Permanent Pre-Flight Guardrails & Phonetic Hinglish Validator for Antigravity Reels.
Enforces the 7 Zero-Mistake Guardrails before audio synthesis and video rendering.
"""
import re

RUNTIME_MIN_S = 32.0
RUNTIME_MAX_S = 42.0
PIPER_LENGTH_SCALE = 0.82
INTER_TURN_GAP_MS = 160
DEADPAN_GAP_MS = 380
TRAILING_SILENCE_MS = 0

UI_BOUNDING_BOXES = {
    "top_right_badge": {"x1": 640, "x2": 1020, "y1": 85, "y2": 145},
    "chalkboard_card": {"x1": 60, "x2": 1020, "y1": 180, "y2": 510},
    "pip_sticker": {"y1": 540, "y2": 820},
    "character_stage": {"y1": 640, "y2": 1360},
    "caption_y": 1510,
    "ig_safe_zone_y": 1660,
}

BACKSTORY_HOOK_TEMPLATES = {
    "alien_local": {
        "card": "ALIEN LOG #408: EARTH DECODED",
        "hook_template": "Main 400 light-years door se Earth samajhne aaya hoon—{headline}",
    },
    "time_travel_intern": {
        "card": "TIME-TRAVEL INTERNSHIP: DAY 12",
        "hook_template": "2026 se history ke ghost ko aaj ki news samjhane aaya hoon—{headline}",
    },
    "conspiracy_pigeon_statue": {
        "card": "PARK BENCH INTEL: CLASSIFIED",
        "hook_template": "Main is park ke har secret pe nazar rakhta hoon—{headline}",
    },
    "wall_street_bodega_cat": {
        "card": "MARKET PANIC VS. CHILL",
        "hook_template": "Mera portfolio kal phir crash hua—{headline}",
    },
}

GLOBAL_PHONETIC_MAP = {
    r"\bfraud\b": "फ़्रॉड",
    r"\blaw and order\b": "लॉ एंड ऑर्डर",
    r"\bexempt\b": "एग्ज़ेम्प्ट",
    r"\badoption\b": "अडॉप्शन",
    r"\bsafety\b": "सेफ़्टी",
    r"\bprivacy\b": "प्राइवेसी",
    r"\buniform civil code\b": "यूनिफ़ॉर्म सिविल कोड",
    r"\bucc\b": "यू-सी-सी",
    r"\bwalkout\b": "वॉक-आउट",
    r"\bregistrar\b": "रजिस्ट्रार",
    r"\bmaintenance\b": "मेंटेनेंस",
    r"\bterms and conditions\b": "टर्म्स एंड कंडीशंस",
    r"\bcomments\b": "कमेंट्स",
    r"\bcloud\b": "क्लाउड",
    r"\boutage\b": "आउटेज",
    r"\bverdict\b": "वर्डिक्ट",
    r"हैं\b": "है",
}


def sanitize_tts_script(devanagari_text: str) -> str:
    """Apply global phonetic fixes so Piper TTS never mispronounces English loanwords."""
    cleaned = devanagari_text
    for pattern, replacement in GLOBAL_PHONETIC_MAP.items():
        cleaned = re.sub(pattern, replacement, cleaned, flags=re.IGNORECASE)
    return cleaned


def validate_episode_blueprint(episode_data: dict) -> list[str]:
    """
    Run automated quality checks before video rendering.
    Returns a list of warnings/errors; auto-injects 7s camera punch-ins where needed.
    """
    errors = []
    lines = episode_data.get("lines") or episode_data.get("scenes") or []

    if not lines:
        return ["CRITICAL: Episode has 0 script lines."]

    # Check 1: First line must contain a punchy backstory + hook (<= 20 words)
    first = lines[0]
    first_hinglish = first.get("hinglish_text") or " ".join(
        first.get("phrases", [{}])[0].get("words", [])
    )
    first_line_words = len(first_hinglish.split())
    if first_line_words > 20:
        errors.append(
            f"HOOK_TOO_LONG: Opening backstory/hook is {first_line_words} words (max 20 words / 3.2s)."
        )

    # Check 2: Ensure Hinglish caption text exists for every Devanagari TTS line
    for idx, line in enumerate(lines):
        hinglish = line.get("hinglish_text") or " ".join(
            line.get("phrases", [{}])[0].get("words", [])
        )
        tts_txt = line.get("tts_text") or line.get("phrases", [{}])[0].get("text", "")
        if not hinglish:
            errors.append(f"MISSING_HINGLISH_CAPTION: Line {idx} lacks Romanized Hinglish caption text.")
        elif tts_txt and tts_txt == hinglish:
            errors.append(
                f"SCRIPT_MISMATCH: Line {idx} uses identical text for TTS and captions; separate Devanagari TTS from Romanized Hinglish."
            )

    # Check 3: Ensure at least one visual change (card_change, pip_prop, or punch_in) every 7 seconds
    last_visual_change_s = 0.0
    for line in lines:
        t_start = line.get("start_s", line.get("scene_start", 0.0))
        has_visual = (
            line.get("card_change")
            or line.get("pip_prop")
            or line.get("visual_prop")
            or line.get("shot_mode", "WIDE") != "WIDE"
        )
        if has_visual:
            last_visual_change_s = t_start
        elif (t_start - last_visual_change_s) > 7.0:
            line["shot_mode"] = "PUNCH_LEFT" if line.get("speaker") == "CHAR_A" else "PUNCH_RIGHT"
            last_visual_change_s = t_start

    # Check 4: Runtime cap warning (32s - 42s)
    total_dur = episode_data.get("total_duration")
    if total_dur is not None and not (RUNTIME_MIN_S <= total_dur <= RUNTIME_MAX_S):
        errors.append(
            f"RUNTIME_OUT_OF_RANGE: {total_dur:.2f}s (target {RUNTIME_MIN_S:.0f}s–{RUNTIME_MAX_S:.0f}s)."
        )

    return errors
