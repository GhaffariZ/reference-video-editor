<div align="center">

# Reference Video Editor (`reference-video-editor`)

**Cross-agent AI video editing skill for After Effects, Premiere Pro XML, and FFmpeg audio mastering**  
Forensic reference breakdown · Interactive asset gate · `--xruler` vertical/horizontal smart framing · Single-channel mic mono clarification · Zero-duplicate B-roll curation · In-place `.aep` preservation

[![Release](https://img.shields.io/github/v/release/GhaffariZ/reference-video-editor?color=amber)](https://github.com/GhaffariZ/reference-video-editor/releases)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-Open_Standard-blue)](https://agentskills.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[English Documentation](README.md) · [راهنمای فارسی (Persian Guide)](README.fa.md)

</div>

---

## What Changed in v2.0.0

Previously `editing-ceremony-teasers`, **`reference-video-editor` v2.0.0** generalizes the workflow from a single ceremony preset into a universal **4-Gate Reference-First Pipeline** while keeping `#ماجرا` ceremony teasers and vertical interview Reels built in as loadable style presets.

| Production Failure Solved | Enforced Guardrail in `reference-video-editor` |
|---|---|
| Guessing pacing/speakers or rendering an unwanted MP4 before asking | **Gate 1 + Gate 2 HARD STOP:** Runs `analyze_reference.py` (cuts, blackouts, LUFS, BPM, 24-frame grid), explains the discovered blueprint, and confirms speaker allowlists, music/SFX, `.aep` edits, and **Render vs AE-only** before touching timelines. |
| Left-only wireless camera mics sounding silent in one ear | **`inspect_rushes.py` L/R check (`>18 dB` diff):** Flags single-channel mics automatically and converts to centered dual-mono (`corr = +1.0`) with boxy-room EQ & clarity boosts. |
| Center-cropping off-center subjects in `16:9 → 9:16` (`1080×1920`) | **`inspect_rushes.py --xruler`:** Renders `[0.2..0.8]` x-ruler ticks to extract per-clip `x_center` + clamped `maxShiftX` positioning and native `0.50x` (`50fps → 25fps`) `PIXEL_MOTION` slow-mo. |
| Repeating B-roll shots across fast cuts (`3x` same actor) | **Zero-Duplicate Lock:** Enforces `Counter(broll) <= 1` across the timeline and hides interview audio splices cleanly underneath B-roll cutaways. |
| Wiping user `.aep` tweaks or failing `saveFrameToPng` under `-noui` | **In-Place AE Patcher + `aerender -s/-e` Spots:** Uses `AfterFX.exe -m -noui -r`, updates `TimeRemap` + clamped `Position` + `Lumetri`/`Color Balance 2` alongside `replaceSource`, and spot-checks single frames with `aerender.exe -s F -e F`. |

---

## 4-Gate Workflow Overview

```mermaid
flowchart LR
    A["Gate 1: Analyze Reference Video\n(analyze_reference.py)\nor Text Style Spec"] --> B["Gate 2 HARD STOP:\nExplain Blueprint & Collect\nAllowlist, Audio, Music & Mode"]
    B --> C["Gate 3: Inspect Rushes (--xruler),\nMono Clarify Audio & Listen,\nZero-Duplicate Plan"]
    C --> D["Gate 4: Patch/Build .aep + .xml,\naerender -s/-e Spot-Checks\n& Deliver Per User Mode"]
```

---

## Universal Installation (All Major AI Coding Agents)

This repository follows the open **[Agent Skills](https://agentskills.io)** specification (`skills/reference-video-editor/SKILL.md`) plus native manifests for every major agent ecosystem.

### 1. Universal One-Liner (`npx skills` CLI — Recommended)

Works across **Antigravity**, **Claude Code**, **OpenAI Codex**, **Gemini CLI**, **Cursor**, **Windsurf**, **GitHub Copilot CLI**, **Cline**, **Zed**, and **OpenCode**:

```bash
npx skills add GhaffariZ/reference-video-editor -g -y
```

### 2. Per-Agent Native Installers (Removes legacy v1 automatically)

<details>
<summary><strong>Windows PowerShell (`install.ps1`)</strong></summary>

```powershell
git clone https://github.com/GhaffariZ/reference-video-editor.git
cd reference-video-editor
.\install.ps1 -Target all
# Or target individually: antigravity, claude, codex, gemini, cursor, windsurf, project
```

</details>

<details>
<summary><strong>macOS / Linux (`install.sh`)</strong></summary>

```bash
git clone https://github.com/GhaffariZ/reference-video-editor.git
cd reference-video-editor
./install.sh all
```

</details>

<details>
<summary><strong>Claude Code Plugin Marketplace & Gemini CLI Extension</strong></summary>

Inside Claude Code:
```text
/plugin marketplace add GhaffariZ/reference-video-editor
/plugin install reference-video-editor@ghaffariz-skills
```
Gemini CLI:
```bash
gemini extensions install https://github.com/GhaffariZ/reference-video-editor
```

</details>

---

## Standalone Python Helper CLI

```bash
pip install -r requirements.txt

# 1. Forensic analysis of ANY reference video
python skills/reference-video-editor/scripts/analyze_reference.py --video "ref.mp4" --out "./ref_audit"

# 2. Fast rush cataloging with vertical x-ruler & L/R mic check
python skills/reference-video-editor/scripts/inspect_rushes.py --root "./rushes" --out "./rushes_audit" --xruler
```

---

## Repository Structure

```text
reference-video-editor/
├── skills/reference-video-editor/
│   ├── SKILL.md                                  # Concise 4-gate core skill (<500 words) & Red Flags
│   ├── references/
│   │   ├── reference-analysis-workflow.md        # Reference breakdown & Gate 2 resource checklist
│   │   ├── ae-transitions-and-grading.md         # Cross-aspect framing, ES3 easing, Split-Tone & spot-checks
│   │   ├── audio-mastering-and-sfx.md            # Single-channel mono fix, Whisper+RMS, ducking & SFX
│   │   └── presets/
│   │       ├── vertical-interview-reels.md       # 9:16 staccato hook + synced interview + slowmo preset
│   │       └── ceremony-teaser-majara.md         # Horizontal 2.26:1 #ماجرا multi-cam ceremony preset
│   ├── scripts/
│   │   ├── analyze_reference.py                  # Cut/blackout/luma/LUFS/BPM reference analyzer
│   │   ├── inspect_rushes.py                     # PyAV seek sheet + --xruler + L/R mic & optical flow
│   │   └── audit_aep_layers.jsx                  # Non-destructive -m headless AE backup & auditor
│   └── examples/
│       └── blueprint_schema.json                 # Universal 3-act/multi-format project blueprint schema
├── .claude-plugin/ / .codex-plugin/ / .cursor-plugin/
├── plugin.json / gemini-extension.json
├── AGENTS.md / CLAUDE.md / GEMINI.md
├── install.ps1 / install.sh
└── CHANGELOG.md / LICENSE
```

## Author & License

Maintained by **Ghaffari** ([@GhaffariZ](https://github.com/GhaffariZ)) · [MIT License](LICENSE).
