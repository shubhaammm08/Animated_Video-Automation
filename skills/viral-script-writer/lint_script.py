"""
Automated Script Linter for viral-script-writer (script.json).
Validates 3-hook selection, word limits, emotion arc transitions,
dialogue ratio, and climax silence-drop presence before TTS/render.
"""
import json
import sys


def lint_script(path: str) -> list[str]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    errors = []
    warnings = []

    hooks = data.get("hook_candidates", [])
    if len(hooks) < 3:
        errors.append(f"Expected >= 3 hook_candidates, found {len(hooks)}.")
    if not data.get("selected_hook"):
        errors.append("Missing 'selected_hook' field.")

    open_loops = data.get("open_loops", [])
    if len(open_loops) < 2:
        errors.append(f"Expected >= 2 stacked 'open_loops', found {len(open_loops)}.")

    scenes = data.get("scenes", [])
    if len(scenes) < 4:
        errors.append(f"Expected >= 4 scenes, found {len(scenes)}.")

    if "climax_silence_drop_scene" not in data:
        errors.append("Missing 'climax_silence_drop_scene' field.")

    prev_emotion = None
    non_narrator = 0
    for sc in scenes:
        sid = sc.get("id", "?")
        emo = sc.get("emotion")
        if not emo:
            errors.append(f"Scene {sid} missing 'emotion' tag.")
        elif emo == prev_emotion:
            warnings.append(f"Scene {sid} repeats emotion '{emo}' back-to-back.")
        prev_emotion = emo

        if sc.get("speaker", "narrator") != "narrator":
            non_narrator += 1

        phrases = sc.get("phrases", [])
        if not phrases:
            errors.append(f"Scene {sid} has no phrases.")
        total_scene_words = 0
        for pidx, ph in enumerate(phrases):
            w_cnt = len(ph.get("text", "").split())
            total_scene_words += w_cnt
            if w_cnt > 14:
                errors.append(f"Scene {sid} phrase {pidx} has {w_cnt} words (max 14).")
            cap_words = ph.get("words", [])
            if len(cap_words) == 0:
                errors.append(f"Scene {sid} phrase {pidx} missing caption 'words'.")
        if sid == 1 and total_scene_words > 14:
            warnings.append(f"Scene 1 hook has {total_scene_words} words (target <= 12 for <3.2s hook).")

    if data.get("has_dialogue") and scenes:
        ratio = non_narrator / len(scenes)
        if ratio < 0.30:
            errors.append(f"Dialogue ratio is {ratio:.0%} (< 30% minimum when has_dialogue=true).")

    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[FAIL] {e}")

    if not errors:
        print(f"[PASS] {path} ({len(scenes)} scenes, {len(hooks)} hooks, dialogue={non_narrator}/{len(scenes)})")
    return errors


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python lint_script.py <path/to/script.json>")
        sys.exit(2)
    errs = lint_script(sys.argv[1])
    sys.exit(1 if errs else 0)
