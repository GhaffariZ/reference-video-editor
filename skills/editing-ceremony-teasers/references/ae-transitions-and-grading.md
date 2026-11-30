# After Effects ES3 Transitions, Grading & Rendering Reference

## 1. Non-Destructive Audit & Build When AE GUI Is Open
- Copy the user's `.aep` first (`Project_user_backup.aep`), then pass the backup path to a headless second AE instance (`-m` multi-instance flag):
  ```powershell
  $aeExe = Get-ChildItem "C:\Program Files\Adobe" -Recurse -Filter "AfterFX.exe" | Select-Object -First 1 -ExpandProperty FullName
  Start-Process -FilePath $aeExe `
    -ArgumentList @("-m", "-noui", "-r", "<path-to>\audit_aep_layers.jsx") -Wait
  ```
  *(On macOS: `/Applications/Adobe After Effects <version>/Adobe After Effects <version>.app/Contents/MacOS/After Effects` `-m -noui -r ...`.)*
- Compare layer `ADBE Lumetri` sliders, `Scale`, `Position`, and `inPoint`/`outPoint` against your prior build log. Encode any user tweaks into `USER_AEP_LUMETRI_OVERRIDES` so rebuilt timelines keep them intact.
- Write the rebuilt project to `<Project>_updated.aep` rather than fighting the open GUI lock.

## 2. ExtendScript Easing & Anti-Boomerang Invariants
In AE ExtendScript (ES3 strictly: zero `const`, `let`, or `=>`):
- **`PropertyValueType` determines `setTemporalEaseAtKey` array width:**
  - `PropertyValueType.ThreeD` (`ADBE Scale`): `[ease, ease, ease]`
  - `PropertyValueType.TwoD`: `[ease, ease]`
  - `PropertyValueType.OneD`, `TwoD_SPATIAL`, `ThreeD_SPATIAL` (`Position`, `Opacity`, `Exposure`, Blur): `[ease]`
- **Always clamp spatial tangents on `ADBE Position`:** Two consecutive identical rest keys with default Auto-Bezier cause AE to drift off-center mid-shot. Run:
  ```javascript
  for (pk = 1; pk <= pProp.numKeys; pk++) {
      try { pProp.setSpatialContinuousAtKey(pk, false); } catch (e0) {}
      try { pProp.setSpatialTangentsAtKey(pk, [0, 0], [0, 0]); } catch (e1) {}
  }
  ```
- **Never allow `Scale < baseScale` (`100%`) or `Position` shift without overscale:** Any `110px` glide must lock `holdScale = baseScale * 1.13` so zero black frame edges appear.

## 3. Silky Cinema Transitions Palette

| Transition Name | Half Overlap | Motion / Curve | Effects Cap | Use Case |
|---|---|---|---|---|
| `cut` | `0.00s` | Static or subtle lens drift | None (`0` artificial blur) | ~50% of beat cuts & angle changes |
| `soft_dissolve` / `match_cut_dissolve` | `0.24s` | `104% -> 100%` ease (`85%`), `0->100` opacity (`72%`) | None | Emotional portraits, minbar match cuts |
| `smooth_dolly_in` / `smooth_dolly_out` | `0.22s` | `100% -> 111%` out, `107%/111% -> 100%` in (`85%` ease) | `CC Radial Fast Blur <= 14` | Emphasis pushes without black edges |
| `gentle_glide_left/right/up/down` | `0.20s` | `+/- 110px` at `113%` scale (`86%` ease + `0.32s` opacity) | `ADBE Motion Blur <= 26` | Matches real `اسمو` gimbal pan/tilt direction |
| `warm_veil_morph` | `0.24s` | `106% -> 100%` ease + `0.40s` dissolve | `ADBE Exposure2 <= +0.42 EV`, `Radial Blur <= 12` | Candlelit emotional bridges & act drops (no white strobes) |
| `opening_horizontal_open` | N/A | Top/Bottom matte solids `[0, 1.35s]` linear spatial + `86%` temporal | `109% -> 100%` zoom settle | Theatrical `2.26:1` cinema slit reveal |
| `arch_portal` | `0.00s` | Animated Bezier dome mask expansion `[-400 -> 900]` over `0.72s` (`84%` ease) | `ADBE Glo2` (`0.85 -> 0.25`) + optional `CC Kaleida` | Mosque dome / threshold reveal |
| `rgb_glitch` | `0.00s` | Hard cut | `Mettle SkyBox Digital Glitch` (`<= 36`, `0.16s`) | Max 1-2 kinetic chorus switches |

- **Archival `4:3` Frame Matte Sync:** If overlaying `Vintage_4x3_Frame`, fade its Opacity from `vintageMinStart - 0.24` (`0 -> 100`) and `vintageMaxEnd + 0.22` (`100 -> 0`) so black matte edges dissolve synchronously with the underlying clips.
- **Watermark-Free Native Effects Only:** Never insert `S_*` Sapphire or unlicensed `Impact-*` plugins without license verification. Prefer `ADBE Lumetri`, `ADBE Glo2`, `ADBE Motion Blur`, `CC Radial Fast Blur`, `ADBE Exposure2`, `CC Kaleida`, `ADBE Optics Compensation`, `ADBE Tint`, `ADBE Echo`, and `Mettle SkyBox Digital Glitch`.

## 4. Ceremony Dark-Interior Lumetri Recovery
Measure 5 evenly spaced frames inside `[s_in, s_out]` for mean `Y`, `p5`, and `p95`:
- **Bright / overexposed (`Y >= 48` or `p95 >= 145`):** pull `Exposure -0.22..-0.66`, recover `Highlights -28..-72`, `Whites -14..-38`, anchor `Blacks -5`, lift `Shadows +22` only if `p5 < 6`.
- **Mid-dark (`21 <= Y < 48`):** gentle `Exposure +0.08..+0.44`, `Shadows +16..+34`, `Highlights -20`, `Blacks -4`.
- **Deep underexposed (`Y < 21`):** lift `Exposure +0.45..+1.07` and `Shadows +30..+50`, while pulling `Blacks -4..-8` negative and `Contrast +14..+20` so dark clothes never wash milky grey.
- Apply manual user AE overrides (`USER_AEP_LUMETRI_OVERRIDES`) AFTER the curve calculation.

## 5. Rendering & Pipeline Integration
- Optional Python pipeline helpers live in `majara_editor` (`src/majara_editor/{ae_jsx,premiere_xml,director,cli}.py`). Re-run `pytest -v tests` whenever modifying package source.
- **Spot-check before full render:** Render 4 short 11-frame bursts around key transitions (`aerender.exe -s X -e X+10 -RStemplate "Best Settings" -OMtemplate "TIFF Sequence with Alpha"`) and inspect every 2nd frame (`0.08s` intervals) to verify zero edge voids or flash frames.
- **Final 1080p MP4 Render + Audio Mux:**
  ```powershell
  $aer = Get-ChildItem "C:\Program Files\Adobe" -Recurse -Filter "aerender.exe" | Select-Object -First 1 -ExpandProperty FullName
  & $aer -project "$aep" -comp "CompName" -RStemplate "Best Settings" `
    -OMtemplate "H.264 - Match Render Settings - 15 Mbps" -output "$rawVid"
  ffmpeg -y -i "$rawVid" -i "$masterWav" -map 0:v:0 -map 1:a:0 `
    -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest "$finalMp4"
  ```
- Generate a 16-frame sheet directly from `$finalMp4` + extract key audio segments to `.wav`, inspecting both via `read_file` before final delivery.
