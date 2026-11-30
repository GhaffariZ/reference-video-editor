<div align="center">

# Editing Ceremony Teasers (`editing-ceremony-teasers`)

**Cross-agent AI editing skill for multi-camera ceremony, Hey'at, and `#ماجرا`-style cinematic event teasers**  
Non-destructive After Effects auditing · PyAV seek rush cataloging · Whisper + RMS breath-pocket vocal trimming · Suno beat-locking · Eye-friendly Bezier transitions

[![Release](https://img.shields.io/github/v/release/GhaffariZ/editing-ceremony-teasers?color=amber)](https://github.com/GhaffariZ/editing-ceremony-teasers/releases)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-Open_Standard-blue)](https://agentskills.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[English Documentation](README.md) · [راهنمای فارسی (Persian Guide)](README.fa.md)

</div>

---

## What This Skill Solves

Built from real multi-camera production workflows (250+ raw Sony/Osmo rushes, multi-track `ZOOM` mixer WAVs, Suno scores, studio SFX packs, and Adobe After Effects + Premiere Pro timelines), this skill prevents the classic failure modes of AI-assisted video editing:

| Common Failure | Enforced Fix in This Skill |
|---|---|
| Overwriting user's open GUI `.aep` or stalling on AE MCP `[NO_INSTANCE]` | Backs up `.aep` first and audits layers via isolated `AfterFX.exe -m -noui -r` (`audit_aep_layers.jsx`), preserving manual `ADBE Lumetri` overrides in a versioned `.aep`. |
| Decoding 30-minute camera files frame-by-frame (`ffmpeg -vf select`) | Uses `PyAV` `container.seek()` (`inspect_rushes.py`) to build 5-frame contact sheets, `y_mean`/`p5`/`p95` exposure curves, and Farneback optical flow in seconds. |
| Whisper timestamp drift (`0.3–1.0s`) clipping spoken/sung syllables | Snaps cuts onto true 50ms `RMS < 0.003` silence pockets and mandates listening directly via `read_file` before mixing. |
| Harsh `1920px` linear whips, `+1.9 EV` flash strobes & `Scale < 100%` black borders | Restrains edits (~50% clean cuts + ~15% soft dissolves), caps glides at `<= 110px` with `113%` overscale safety, `[0,0]` spatial tangents, `ThreeD` `[e,e,e]` Bezier easing, and `<= +0.42 EV` warm veils. |
| Blindly trusting `ffmpeg` exit codes without viewing/listening | Verifies 11-frame transition bursts (`0.08s` samples) plus final muxed 1080p MP4 sheets and extracted WAV stems. |

---

## Workflow Overview

```mermaid
flowchart LR
    A["1. Backup & Audit Open AE<br/>(-m -noui -r)"] --> B["2. Seek-Sample Rushes<br/>(inspect_rushes.py)"]
    B --> C["3. Whisper + 50ms RMS<br/>Vocal Trimming"]
    C --> D["4. Suno Crossfades<br/>& Envelope Ducking"]
    D --> E["5. Silky ES3 Transitions<br/>& Lumetri Recovery"]
    E --> F["6. 11-Frame Spotcheck<br/>& 1080p Mux Audit"]
```

---

## Universal Installation (All Major AI Coding Agents)

This repository follows the open **[Agent Skills](https://agentskills.io)** specification (`skills/<name>/SKILL.md`) plus native manifests for every major agent ecosystem.

### 1. Universal One-Liner (`npx skills` CLI — Recommended)

Works simultaneously across **Antigravity**, **Claude Code**, **OpenAI Codex**, **Gemini CLI**, **Cursor**, **Windsurf**, **GitHub Copilot CLI**, **Cline**, **Zed**, and **OpenCode**:

```bash
npx skills add GhaffariZ/editing-ceremony-teasers -g -y
```

*(Install only in the current workspace instead of globally by omitting `-g`.)*

### 2. Per-Agent Native Installation

<details>
<summary><strong>Antigravity</strong> (Global or Workspace)</summary>

- **Automatic via CLI:** `npx skills add GhaffariZ/editing-ceremony-teasers -g -y` (installs to `~/.agents/skills/editing-ceremony-teasers`)
- **PowerShell script:** `.\install.ps1 -Target antigravity` (or `-Target project` for repo-local `.agents/skills/`)
- **macOS / Linux script:** `./install.sh antigravity`

</details>

<details>
<summary><strong>Claude Code</strong> (Plugin Marketplace or Direct Skill)</summary>

Inside Claude Code:
```text
/plugin marketplace add GhaffariZ/editing-ceremony-teasers
/plugin install editing-ceremony-teasers@ghaffariz-skills
```
Or install as a standalone skill via `.\install.ps1 -Target claude` / `./install.sh claude` (`~/.claude/skills/editing-ceremony-teasers`).

</details>

<details>
<summary><strong>OpenAI Codex</strong> (Plugin or Global Skill)</summary>

Codex loads `~/.agents/skills/` and `~/.codex/skills/`, plus includes `.codex-plugin/plugin.json` and root `AGENTS.md`:
```powershell
.\install.ps1 -Target codex   # copies to ~/.codex/skills/editing-ceremony-teasers
# or universal: npx skills add GhaffariZ/editing-ceremony-teasers -g -y
```

</details>

<details>
<summary><strong>Gemini CLI</strong> (Extension or Skill)</summary>

```bash
gemini extensions install https://github.com/GhaffariZ/editing-ceremony-teasers
# or install just the skill: ./install.sh gemini
```

</details>

<details>
<summary><strong>Cursor, Windsurf, Copilot & Others</strong></summary>

Includes `.cursor-plugin/plugin.json` and root installer targets:
```powershell
.\install.ps1 -Target all   # Antigravity, Claude Code, Codex, Gemini, Cursor & Windsurf
```
```bash
./install.sh all
```

</details>

---

## Standalone Python Prerequisites (Optional Helper Scripts)

For running `scripts/inspect_rushes.py` and board-audio RMS analysis locally:

```bash
pip install -r requirements.txt
```

Quick rush inspection test:
```bash
python skills/editing-ceremony-teasers/scripts/inspect_rushes.py --root "E:/Event_Rushes" --out "./rushes_catalog"
```

Outputs `rushes_catalog/rushes_sheet_*.jpg` (12 clips × 5 keyframe-seeked frames per sheet) and `rushes_catalog/rushes_stats.json` containing clip duration, mean luma (`y_mean`), `p5`/`p95` percentiles, and Farneback optical flow vectors (`flow_x`, `flow_y`).

---

## How to Trigger the Skill in Any Agent

Once installed, simply prompt your agent naturally — e.g.:

> *"Use the `editing-ceremony-teasers` skill to analyze the rushes in `E:\Ceremony`, preserve my manual Lumetri edits in `Teaser.aep`, add clean shots & ZOOM board audio for the second speaker, smooth all jarring transitions, and render a 1080p MP4."*

Or load it explicitly before starting a multi-camera recap teaser, `#ماجرا` cut, or After Effects ExtendScript transition pass.

---

## Repository Structure

```text
editing-ceremony-teasers/
├── skills/editing-ceremony-teasers/
│   ├── SKILL.md                                  # Concise core runbook (<500 words) & Red Flags table
│   ├── references/
│   │   ├── ae-transitions-and-grading.md         # ES3 easing, smooth transition palette & Lumetri curves
│   │   └── audio-suno-and-sfx.md                 # Whisper + RMS pockets, Suno sync & SFX ducking
│   ├── scripts/
│   │   ├── audit_aep_layers.jsx                  # Non-destructive -m headless AE backup & layer auditor
│   │   └── inspect_rushes.py                     # Fast PyAV seek contact-sheet & optical-flow scanner
│   └── examples/
│       └── storyboard_schema.json                # 5-act reference pacing & transition distribution schema
├── .claude-plugin/                               # Claude Code plugin & marketplace manifests
├── .codex-plugin/                                # OpenAI Codex plugin manifest
├── .cursor-plugin/                               # Cursor plugin manifest
├── plugin.json                                   # Antigravity plugin manifest
├── gemini-extension.json                         # Gemini CLI extension manifest
├── AGENTS.md / CLAUDE.md / GEMINI.md             # Cross-agent root entry points
├── install.ps1 / install.sh                      # Zero-Node multi-agent installers (Win/macOS/Linux)
├── requirements.txt                              # Python dependencies for helper scripts
├── CHANGELOG.md
└── LICENSE
```

---

## Author & License

Maintained by **Ghaffari** ([@GhaffariZ](https://github.com/GhaffariZ)).  
Released under the [MIT License](LICENSE).
