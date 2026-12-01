# After Effects ES3, Cross-Aspect Framing, Grading & Verification

## 1. Non-Destructive Audit & In-Place `.aep` Patching
- Never overwrite an open or manually adjusted `.aep` from a fresh script build, and never omit `-m` on Windows (`AfterFX.exe -m -noui -r ...`).
- Inspect first using a backup copy (`scripts/audit_aep_layers.jsx`) to capture user Lumetri sliders, Color Balance, transforms, `Outro_*` layers, and `RenderQueue`.
- When updating only specific B-roll layers (e.g., replacing duplicate scenes or fixing framing), patch the user's `.aep` **in place**: keep top grade layers, audio layers (relink via `source.replace(...)`), outro overlays, and interview layers intact.
- **Never call bare `layer.replaceSource(newItem, true)` alone** across B-roll swaps: you MUST also update `Time Remapping` keys (`[effStart->effSrcIn, effEnd->effSrcOut]` + `PIXEL_MOTION` for slowmo), recalculated `x_center`/`y_center` `Position`, and matched per-clip `ADBE Lumetri` + `ADBE Color Balance 2` values so dark/bright clips don't break.

## 2. Cross-Aspect Framing (`16:9` -> `9:16` / `1:1`) & ES3 Safety
Strictly ES3 (zero `const`, `let`, or `=>`):
- **Clamped Horizontal/Vertical Pan:** Compute `baseScale = Math.max((COMP_W / srcW) * 100.0, (COMP_H / srcH) * 100.0)`, measure subject `x_center`/`y_center` (`[0..1]`) via `inspect_rushes.py --xruler`, and clamp position so edges never leak black borders:
  ```javascript
  var maxShiftX = Math.max(0.0, (scaledW - COMP_W) * 0.49);
  var shiftCx = cx + Math.max(-maxShiftX, Math.min(maxShiftX, (0.5 - xCenter) * scaledW));
  ```
- **50fps Native Slow-Motion & `slow_push`:** Run `>= 48fps` footage at `speed = 0.50` inside `25fps` comps (`PIXEL_MOTION`). Apply linear `100% -> 105%` `slow_push` scales (skipping heavy Bezier easing on `slow_push` so motion glides steadily through the cut). Keep `[0,0]` spatial tangents on all `Position` keys and `[e,e,e]` on `ThreeD` `Scale`.
- **Clean Cut vs Accent Palette:** ~50% `cut`, ~15% `soft_dissolve` (`104->100%`, `0.24s`), `gentle_glide_*` (`<= 110px` @ `113%` overscale), `smooth_dolly` (`111%`, `CC Radial Fast Blur <= 14`), `warm_veil_morph` (`<= +0.42 EV`), optional `opening_horizontal_open` or `arch_portal`. Watermark-free native FX only (zero `S_*`).
- **Outro Typography Legibility:** When placing transparent white calligraphy/logos (`Type.png`), verify rendered text orientation and add a fading `Outro_Backdrop` solid (`[0.025, 0.02, 0.016]`) behind `Outro_Title_Card` + subtle `ADBE Glo2` glow (`0.35`).

## 3. Zero-Duplicate B-Roll Rule & Dual-Stage Cinema Color Grading
- **Uniqueness Lock:** Check `Counter(broll_files)` before writing `.jsx`/`.xml` — never place the same single-pose clip/shot twice (`<= 1x` per file across the timeline unless intentional creative motif approved by user).
- **Per-Clip Recovery + Split-Tone (`ADBE Lumetri` + `ADBE Color Balance 2`):**
  - **Underexposed dark blue/booth scenes (`Y < 24`):** lift `Exposure +0.34..+0.62`, `Shadows +18..+24`, keep `Blacks -8..-10` crisp.
  - **Bright/scroll/robe clips (`Y >= 48` or `p95 >= 145`):** protect whites (`Highlights -24..-38`, `Whites -12..-18`, `Exposure -0.02..-0.20`).
  - **Greenish fluorescent interview backdrops:** warm `Temperature +5..+7`, add magenta `Tint +4..+6`, `Contrast +14..+18`, `Blacks -11..-12`.
  - **Split-Tone (`ADBE Color Balance 2`, `Preserve Luminosity = 1`):** subtle cool emerald-teal shadows (`Shadow R -5, G +1.5, B +5.5`) + golden warm highlights (`High R +6, G +2.5, B -5.5`). Put soft **Optical Vignette** (`ADBE Lumetri-0050=1, -0051=-0.95, -0054=75`) and `Faded Film` cleanly so `#000000` blackouts remain `0,0,0` pure black!

## 4. Spot-Checks & Delivery Respect
- **Headless Spot-Check (CRITICAL):** `comp.saveFrameToPng()` silently produces missing files under `-noui` in AE 2026. Always spot-check individual timestamps using:
  ```powershell
  & $aer -project "$aep" -comp "CompName" -s $frame -e $frame -output "$tmpMp4"
  ffmpeg -y -i "$tmpMp4" -frames:v 1 "$tmpPng"
  ```
  (Note AE 2026's default Output Module `H.264 - Match Render Settings - 15 Mbps` writes `.mp4` even if another extension is given — pass `.mp4` directly!)
- Assemble rendered spot frames into a labeled contact sheet and verify via `read_file` (framing, zero banners, blacks, highlights, typography orientation).
- **Honor Render Mode:** If user said *"no render"*, stop after spot-checking `.aep` and verifying zero AE process locks remain (note any older `.mp4` on disk as stale). If full render requested, run `aerender.exe`, mux `-c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest`, and inspect final 16-frame MP4 sheet + extracted audio via `read_file`.
