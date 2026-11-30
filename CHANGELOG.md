# Changelog

## [1.0.0] - 2026-11-30

Initial public release of `editing-ceremony-teasers` — cross-agent workflow skill for multi-camera ceremony, Hey'at, and `#ماجرا` cinematic event teasers.

### Added
- **Core Skill (`skills/editing-ceremony-teasers/SKILL.md`):** 7-step production pipeline plus a red-flags safeguard table covering non-destructive AE inspection, PyAV keyframe-seek rush cataloging, 50ms RMS vocal breath-pocket trimming, Suno bed arrangement, calmed Bezier transitions, and final MP4 audio/video auditing.
- **After Effects Reference (`references/ae-transitions-and-grading.md`):** ExtendScript ES3 easing rules (`[e,e,e]` vs `[e]`), spatial tangent clamping (`[0,0]`), `113%` overscale glide margins, `+0.42 EV` warm veil caps, watermark-free native effects palette, and dark-interior Lumetri recovery formulas.
- **Audio, Suno & SFX Reference (`references/audio-suno-and-sfx.md`):** Whisper + 50ms RMS pocket workflow, equal-power cosine Suno transitions, smoothed voice envelope ducking, and local studio/AI SFX transient sync.
- **Cross-Platform Helpers (`scripts/`):** `audit_aep_layers.jsx` (AE `-m -noui -r` backup auditor) and `inspect_rushes.py` (PyAV seek contact sheets, luma stats, Farneback optical flow).
- **Universal Cross-Agent Packaging:** Native manifests and installers for Antigravity, Claude Code (`.claude-plugin`), OpenAI Codex (`.codex-plugin`), Cursor (`.cursor-plugin`), Gemini CLI (`gemini-extension.json`), Windsurf, Copilot CLI, and `npx skills add`.
