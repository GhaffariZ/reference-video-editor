# Style Preset: Vertical Interview & Staccato Teaser (9:16 Full-Bleed)

Load this preset when building `1080x1920 @ 25fps` Reels/Shorts interview-driven event teasers (staccato trailer hook -> clean-cut documentary interview & slow-motion stage/audience B-roll -> calligraphy/logo outro).

## Structure (3 Acts, `~100–120s`, Zero Letterbox)
1. **Act 1 — Staccato Trailer Hook (`0.00 -> ~17.5s`):**
   - `3–4` dramatic `#000000` blackouts (`~0.9–1.6s` each) anchored by deep trailer sub booms (`LOW-HIT`, `Deep Rift`) and breaths (`Soft Whoosh`).
   - Between blackouts: 4-shot rapid staccato bursts (`0.32–0.44s` hard `cut`s) transitioning into `~0.65–1.3s` kinetic highlight hits on `librosa` main beat drops (`0.02s` lock), using distinct atmosphere/booth/arch/stage clips never repeated later.
2. **Act 2 — Interview + Unique `0.50x` B-Roll (`~17.5 -> 115s`):**
   - Clean straight `cut`s (`slow_push` `100 -> 105%` continuous scale) on the approved interviewee (`C0xxx.MP4`) using frame-exact lip-sync (`src_in = slice_src_in + (tl_in - slice_tl_in)` at `1.0x`), strictly excluding other crew/backstage speakers.
   - Convert single-channel (`L-only`/`R-only`) wireless mics to centered dual-mono with boxy-room cuts (`280/480Hz`) and clarity shelf (`2.4/5.2kHz`), scored softly underneath (`sidechaincompress` ducked gentle underscore).
   - Intercut `3.5–6.0s` `0.50x` slowmo B-roll portraits (`50fps -> 25fps`), enforcing **zero repeated B-roll files (`1x` each)**, hiding audio splices underneath B-roll, and calculating `x_center` via `--xruler` (`maxShiftX` clamped).
3. **Outro (`~4.0–5.0s`):** Smooth dark `Outro_Backdrop` solid (`0 -> 96%` opacity) revealing centered calligraphy/logo (`Outro_Title_Card`, subtle `ADBE Glo2` halo) as final music chords ring out cleanly (`fade out`).
