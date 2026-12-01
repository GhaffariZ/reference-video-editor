# Reference Video Analysis & Gate 2 Resource Workflow

## Mode A: Video Reference Analysis (`analyze_reference.py`)
Run before proposing edits or requesting raw clips:
```powershell
python skills/reference-video-editor/scripts/analyze_reference.py --video "C:\path\ref.mp4" --out ".\ref_audit"
```
1. Inspect `ref_audit/ref_frames_grid.jpg` via `read_file` to observe shot sizes (MCU/Wide/Detail), color palette, letterbox vs full-bleed framing, title cards, and typography style.
2. Listen to an extracted 20–30s audio sample (or `ffmpeg` chunks) via `read_file` to judge music intensity, voice dominance, and SFX texture.
3. Read `ref_audit/reference_blueprint.json` for exact resolution, aspect ratio, FPS, shot count, blackout intervals (`[start, end]`), `median_shot_dur_sec`, `luma_y_mean`, `integrated_lufs`, `estimated_bpm`, and `beats_sec`.

## Mode B: Text Style Brief (No Video Reference)
When no reference video is supplied, capture user constraints cleanly into a `reference_blueprint.json` equivalent:
- Aspect & resolution (`1080x1920` 9:16 vertical, `1920x1080` landscape, `2.26:1` letterboxed scope, or `1:1`)
- Target duration, act breakdown, and pacing tempo (e.g., staccato opener -> narrative mid -> title outro)
- Color look (moody theatrical vs warm documentary), voiceover/interview style, music/SFX energy

## Mandatory Gate 2 Blueprint Pitch & Resource Checklist (STOP Here Before Editing)
Present the discovered structure clearly to the user, then ask for ALL required assets cleanly before generating an edit plan:
1. **Raw Footage & Speaker Allowlist:** Video folder path + confirm **which speaker/interview clip(s) belong in the final cut** and which backstage/extra speakers must stay strictly excluded.
2. **Primary Audio / Dialogue:** Board mixer WAVs or camera mic files; verify whether a wireless mic sits on a single stereo channel (`L-only`/`R-only`) requiring centered mono conversion.
3. **Music & SFX Packs:** Specific tracks or music directory path (offer to audition 2–3 `BPM`/mood-matched tracks first) + studio SFX packs.
4. **Branding / Typography / Graphics:** Logo or title PNGs (check orientation & alpha legibility over dark vs bright frames) and outro copy.
5. **AE Preservation & Delivery Mode:** Check if an existing `.aep` has manual user edits to preserve in place, and confirm whether the user wants a **full MP4 render** or **ready AE/Premiere project files only (no full render)**.
