---
name: reference-video-editor
description: Use when analyzing a reference video or planning, editing, color-grading, scoring, updating an After Effects project in place, or rendering any vertical, horizontal, interview, teaser, or event video with After Effects, Premiere XML, or FFmpeg audio mastering.
---

# Reference-Driven Video Editor

**Violating letter of these gates violates spirit.** Never build timelines before Gate 1 (analysis) and Gate 2 (pitch and asset confirmation).

```dot
digraph gates {
    q_ref [label="Reference video?" shape=diamond];
    g1a [label="Gate 1A: analyze_reference.py" shape=box];
    g1b [label="Gate 1B: Capture brief" shape=box];
    g2 [label="Gate 2 STOP:\nPitch & confirm resources" shape=box];
    q_aep [label="User .aep?" shape=diamond];
    g3a [label="Gate 3-4: Patch .aep in place" shape=box];
    g3b [label="Gate 3-4: Build .aep + .xml" shape=box];
    q_ren [label="AE-only?" shape=diamond];
    ok_ae [label="aerender -s/-e spots" shape=doublecircle];
    ok_mp4 [label="Full render + MP4/WAV audit" shape=doublecircle];
    q_ref -> g1a [label="yes"];
    q_ref -> g1b [label="no"];
    g1a -> g2; g1b -> g2; g2 -> q_aep;
    q_aep -> g3a [label="yes"];
    q_aep -> g3b [label="no"];
    g3a -> q_ren; g3b -> q_ren;
    q_ren -> ok_ae [label="yes"];
    q_ren -> ok_mp4 [label="no"];
}
```

## Four-Gate Pipeline

1. **Gate 1 — Analyze Style Source:** For videos, follow [reference-analysis-workflow.md](./references/reference-analysis-workflow.md) via [analyze_reference.py](./scripts/analyze_reference.py); inspect `ref_frames_grid.jpg` and listen via `read_file`. Load presets ([ceremony-teaser-majara.md](./references/presets/ceremony-teaser-majara.md), [vertical-interview-reels.md](./references/presets/vertical-interview-reels.md)) or fill [blueprint_schema.json](./examples/blueprint_schema.json).
2. **Gate 2 — Pitch Blueprint & Confirm Assets (HARD STOP):** Summarize acts, rhythm, look, and audio balance. Stop until user confirms: raw footage + **allowed/excluded speaker files**, voice audio, music/SFX paths, typography PNGs, `.aep` edits to preserve, and **Render MP4 vs AE-only**.
3. **Gate 3 — Catalog Rushes & Master Audio:** Run [inspect_rushes.py](./scripts/inspect_rushes.py) (`--xruler` for cross-aspect crops, `fps>=48` slowmo, `L/R` RMS). Follow [audio-mastering-and-sfx.md](./references/audio-mastering-and-sfx.md): isolate single-channel L/R mics (`>18dB` diff) into centered dual-mono, snap Whisper to `50ms` RMS pockets, cover speech splices under B-roll, duck dynamically, listen via `read_file` first, and enforce `<=1x` per B-roll file (`0` repeats).
4. **Gate 4 — Patch/Build AE & Spot-Check:** Follow [ae-transitions-and-grading.md](./references/ae-transitions-and-grading.md): run `AfterFX.exe -m -noui -r` ([audit_aep_layers.jsx](./scripts/audit_aep_layers.jsx)); patch existing `.aep` in place (updating `TimeRemap`, clamped `x_center` `Position`, and `Lumetri`+`Color Balance 2` with `replaceSource`); verify `aerender -s F -e F` `.mp4` spots (never `saveFrameToPng` under `-noui`); full render + MP4/WAV audit only if requested.

## Red Flags - STOP and Fix

| Rationalization | Failure | Counter |
|---|---|---|
| "Skip Gate 2; user wants speed" | Wrong speakers / unwanted render | Stop at Gate 2; confirm allowlist & mode |
| "Blind `L+R` sum or skip listen" | `-6dB` dead channel / clipped words | Isolate L/R -> dual-mono; `50ms` RMS + `read_file` |
| "Reuse clips across 30+ B-roll cuts" | Repeated scenes (`3x` actor) | Enforce `Counter(broll) <= 1`; fit slots |
| "Center `[cx,cy]` in `9:16` / raw PNG" | Cut faces / unreadable white text | Use `--xruler` `x_center`; add `Outro_Backdrop` |
| "Bare `replaceSource`, no `-m`, `saveFrameToPng`" | Wrong frame/luma / lock / empty PNG | Update `TimeRemap`+`Pos`+`Lumetri`; `-m`; `aerender -s/-e` |
| "Overwrite `.aep` / render when AE-only" | Wipes edits / wastes minutes | Patch in place; spot-check only & clear locks |
