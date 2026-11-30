---
name: editing-ceremony-teasers
description: Use when planning, editing, color-matching, scoring, or rendering multi-camera ceremony, Hey'at, or #ماجرا cinematic event teasers with After Effects, Premiere XML, Suno tracks, board mixer WAVs (ZOOM), or local/AI SFX packs.
---

# Editing Ceremony Teasers (#ماجرا Pipeline)

## Overview
Build beat-synced multi-camera event teasers by auditing open AE work non-destructively, seek-sampling rushes, trimming board audio on RMS silence pockets, and replacing fatiguing cuts with Bezier-eased optical motion.

## Pipeline Workflow

1. **Preserve open After Effects work:** Configure `AEP_SRC`/`AEP_BAK`/`LOG_OUT` in [audit_aep_layers.jsx](./scripts/audit_aep_layers.jsx) (copies to backup before opening) and run via a second worker instance (`AfterFX.exe -m -noui -r`) instead of trusting AE MCP if `[NO_INSTANCE]` or GUI locks occur. Save manual tweaks into an override table and write rebuilt builds to a new versioned `.aep`.
2. **Catalog rushes by seek-sampling:** Run [inspect_rushes.py](./scripts/inspect_rushes.py) on camera folders (e.g., `اسمو`, `اینزرتی`, `واید`, `سه رخ`) to extract keyframe-seeked contact sheets, `p5`/`p95`/mean luma, and optical flow. Match speakers visually and enforce handle margins (`s_in >= 0.25s`, `s_out <= dur - 0.16s`).
3. **Transcribe and trim board WAVs cleanly:** Follow [audio-suno-and-sfx.md](./references/audio-suno-and-sfx.md) (`faster-whisper` -> 50ms RMS `< 0.003` breath pockets -> `read_file` audio listen). Pair each speaker with genuine voice/video.
4. **Score with Suno stems, envelope ducking, and restrained SFX:** Align Suno swells/drops via cosine crossfades, duck `-5..-7 dB` smoothly, and place `peak_sec`-synced local SFX (or `majara` TangoFlux/MMAudio fallback) on glides and act shifts only.
5. **Pace calmly and normalize dark-interior Lumetri:** Keep `~50%` clean cuts (`cut`) plus `~15%` soft dissolves; balance underexposed/hot clips while re-applying manual user AE overrides.
6. **Export ES3-safe AE JSX and Premiere XML:** Apply [ae-transitions-and-grading.md](./references/ae-transitions-and-grading.md) rules (`ThreeD` Scale `[e,e,e]`, spatial tangents `[0,0]`, `113%` glide overscale, `+0.42 EV` veil cap, native watermark-free FX, and optional `majara-editor` pipeline integration).
7. **Verify transitions and muxed MP4:** Run `pytest` if editing `majara_editor`, render 11-frame transition bursts (sampled every 2 frames) via `aerender.exe`, mux final H.264 + 256k AAC via `ffmpeg`, and check both final MP4 contact sheet and extracted WAV segments via `read_file`.

## Red Flags - Stop and Fix

| Rationalization / Shortcut | Failure | Fix |
|---|---|---|
| "Overwrite open `.aep` or trust MCP" | Clobbers user tweaks / hits `[NO_INSTANCE]` | Backup `.aep`; `-m -noui -r` audit + versioned `.aep` |
| "`ffmpeg -vf select=eq(pict_type,I)`" | 30-min clips stall 45+ min decoding | Use `PyAV` `seek()` via `inspect_rushes.py` |
| "Cut directly on Whisper timestamps" | `0.3-1.0s` drift clips syllables | Snap to 50ms RMS `< 0.003` pockets + listen via `read_file` |
| "1920px whips / +1.9 EV flashes / <100% zoom" | Black voids & eye fatigue | Cap glides `<= 110px` @ `113%` scale, `[0,0]` tangents, `<= +0.42 EV` |
| "`Scale` ease `setTemporalEaseAtKey(k,[e],[e])`" | Crashes ExtendScript (`ThreeD` property) | Pass `[e, e, e]` for `ThreeD`, `[e]` for `OneD`/Spatial |
| "Skip checking final MP4 frames/audio" | Silent tracks, black bars, or snap cuts | Inspect MP4 sheet and extracted audio with `read_file` |
