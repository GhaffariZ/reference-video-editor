# Audio Mastering, Single-Channel Mono Conversion & SFX Workflow

## 1. Camera Mic Channel Check & Centered Mono Conversion
Wireless receivers on cameras (`C0xxx.MP4`) frequently record speech on Left (`ch0`) while Right (`ch1`) stays dead silent (`-80 dBFS`).
- Check `audio_l_rms_db` vs `audio_r_rms_db` from `rushes_stats.json` (or `soundfile`).
- Whenever `abs(L - R) > 18 dB`, **never sum `L+R`** (which drops level `-6 dB` or adds room noise); extract ONLY the active channel (`pan=mono|c0=c0` or `c0=c1`) and output centered dual-mono (`pan=stereo|c0=c0|c1=c0`, `corr = +1.0`) inside the stereo mix:
```text
pan=mono|c0=c0,adeclick,highpass=f=100,lowpass=f=13500,afftdn=nf=-24:tn=1,
equalizer=f=280:t=q:w=1.1:g=-3.0,equalizer=f=480:t=q:w=1.2:g=-1.5,
equalizer=f=2400:t=q:w=1.0:g=2.5,equalizer=f=5200:t=q:w=0.9:g=3.0,
acompressor=threshold=-21dB:ratio=3.2:attack=8:release=110:makeup=3.5dB,
loudnorm=I=-14.5:TP=-1.5:LRA=4.0,pan=stereo|c0=c0|c1=c0
```

## 2. Whisper Discovery + 50ms RMS Silence-Pocket Trimming
Whisper timestamps (`faster-whisper`, fallback `device="cpu", compute_type="int8"` if CUDA `cublas` is unavailable) can drift `0.3–1.0s`. Never cut straight on raw Whisper boundaries:
1. Scan 50ms RMS across `[cand - 3s, cand + 3s]` via `soundfile` to locate true silence pockets (`RMS < 0.003` on clean board audio, `< 0.020` on room mics).
2. Add clean micro edge fades (`0.06s` in, `0.08–0.30s` out).
3. **Cover every speech splice visually under B-roll** so stitched voice segments never cause a jump cut on the speaker's face, while keeping visible interview shots mathematically lip-synced (`src_in = slice_src_in + (tl_in - slice_tl_in)` at `speed=1.0`).

## 3. Music Drops, Dynamic Ducking & Beat-Locked SFX
- **Act Transition Scoring:** Extract exact `librosa` beat/onset timestamps and low-energy dips on driving trailer tracks so bursts and `#000000` black drops snap within `<= 0.02s` (<1 frame) of real transients. Use `0.50–1.20s` equal-power cosine crossfades (`cos`/`sin`) when joining Suno/score stems.
- **Voice Ducking:** Use smooth `ffmpeg` `sidechaincompress` (e.g., `threshold=0.028:ratio=3.2:attack=35:release=380:knee=4:mix=0.72`) or smoothed attack/release envelope gain rather than stepped AE audio keyframes. Boost outro music smoothly only after final dialogue ends.
- **SFX Placement:** Scan local packs (`peak_sec = argmax(|y|) / sr`) and align `t_start = cut_time - peak_sec` ONLY on blackouts, risers (`RISE_*`), act drops, or explicit `gentle_glide_*` sweeps. Never add harsh whips to straight cuts or soft dissolves.
- **Mandatory Pre-Video Audio Audit:** Master `master_mix.wav` (`loudnorm=I=-14.0:TP=-1.0:LRA=7.5`) and listen directly to key segments (intro transition, speech splices, outro fade) via `read_file` **before** committing to AE timelines.
