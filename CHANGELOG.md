# Changelog

## [2.0.0] - 2026-12-01

Major evolution & repository rename from `editing-ceremony-teasers` to **`reference-video-editor`** — a universal, gate-enforced Reference-First video editing skill covering vertical `9:16` Reels, interviews, events, documentaries, and `#ماجرا` horizontal ceremony teasers.

### Added
- **Reference Forensic Analyzer (`scripts/analyze_reference.py`):** Extracts geometry/letterbox state, shot boundaries, blackout windows, median cut cadence, labeled contact sheet (`ref_frames_grid.jpg`), `ebur128` LUFS/LRA, and `librosa` BPM/beats into `reference_blueprint.json`.
- **Mandatory 4-Gate Workflow (`SKILL.md` & `references/reference-analysis-workflow.md`):** Analyze Reference/Brief -> **Hard Stop Blueprint Pitch & Resource Confirmation** (speaker allowlist, mic layout, music/SFX, overlays, `.aep` preservation, Render vs AE-only) -> Catalog & Master Audio -> Non-Destructive AE Patch & Spot-Check.
- **Cross-Aspect Framing & Single-Channel Mic Fixes (`inspect_rushes.py --xruler`):** Automated `>18 dB` L/R mic channel asymmetry detection, centered dual-mono dialogue cleanup, `[0.2..0.8]` fractional subject rulers (`x_center`), and `50fps -> 25fps` `0.50x` slowmo tagging.
- **In-Place AE Patching, Split-Tone Grading & Zero-Duplicate Enforcement (`references/ae-transitions-and-grading.md`):** Strict `<= 1x` B-roll assignment rule, speech-splice B-roll cover rule, `ADBE Color Balance 2` split-toning + optical vignette, `Outro_Backdrop` typography framing, and `aerender.exe -s F -e F` `.mp4` headless spot-checking.
- **Modular Style Presets (`references/presets/`):** `vertical-interview-reels.md` (`9:16` staccato/interview) and `ceremony-teaser-majara.md` (`2.26:1` `#ماجرا` horizontal ceremony teasers).

### Changed
- Renamed skill directory and plugin manifests (`plugin.json`, `.claude-plugin`, `.codex-plugin`, `.cursor-plugin`, `gemini-extension.json`, `install.ps1`, `install.sh`) to **`reference-video-editor`**, automatically cleaning up legacy v1 `editing-ceremony-teasers` directories on upgrade.

## [1.0.0] - 2026-11-30

Initial public release of `editing-ceremony-teasers` — cross-agent workflow skill for multi-camera ceremony, Hey'at, and `#ماجرا` cinematic event teasers.
