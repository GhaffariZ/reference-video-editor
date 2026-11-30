# Board Audio, Suno Music Beds & Studio/AI SFX Workflow

## 1. Whisper Discovery + 50ms RMS Silence-Pocket Trimming
Whisper Persian timestamps (`faster-whisper`, GPU/int8) commonly drift `0.3-1.0s` on reverberant board recordings (`ZOOM*_Tr*.WAV`) and will clip sentence tails or breaths if used blindly.

1. Run `faster-whisper` (`language="fa"`, `vad_filter=True`) to locate candidate timestamps for each speaker / Maddah (`گفتار`, `زمینه`, `روضه`, `شور`).
2. Extract 50ms RMS energy across `[cand_start - 3s, cand_end + 3s]` via `soundfile`:
   ```python
   data, sr = sf.read(str(wav_path), start=int(a * sr), stop=int(b * sr), dtype="float32")
   mono = np.mean(np.abs(data), axis=1) if data.ndim > 1 else np.abs(data)
   step = int(0.05 * sr)
   pockets = [round(a + i / sr, 2) for i in range(0, len(mono) - step, step)
              if np.sqrt(np.mean(mono[i:i+step] ** 2)) < 0.003]
   ```
3. Lock cut `-ss` and `-t` onto true low-energy pockets (`RMS < 0.003`) before and after the target phrase, clean with highpass/denoiser/compressor/subtle room verb + `-15.5 LUFS` loudnorm and edge fades (`0.10-0.12s` in, `0.30-0.35s` out).
4. **Mandatory audit:** Call `read_file` on the trimmed `.wav` stems directly to listen for stray trailing words before mixing.
5. **Authentic speaker pairing:** Verify camera scratch audio against board segments before editing so each speaker/Maddah appears paired with their genuine voice and tone.

## 2. Arranging Suno Tracks onto Narrative Acts
- Analyze beat/structural swells of each Suno bed (e.g., main Persian strings/piano motif + secondary act track matching rawda melody).
- Align musical crescendos and drum/string drops **frame-accurately** to major timeline act boundaries using `0.50-1.20s` equal-power cosine crossfades (`cos(t)` / `sin(t)` over `linspace(0, pi/2, n)`).
- Export both modular split stems (`bed_suno_part*.wav` for Premiere Pro XML multi-track timelines) and a unified stereo master bed.

## 3. Envelope Sidechain Ducking & Restrained SFX
- **Smooth sidechain ducking (`-5` to `-7 dB`)** instead of stepped AE audio keyframes:
  - Convolve `abs(voice)` with an `80ms` boxcar, smooth with asymmetric attack (`0.10s`) / release (`0.42s`) follower, map linearly onto `[0.012 .. 0.067]`, and scale music by `(1.0 - 0.48 * norm_env)`.
- **Local Studio SFX (`index_sfx_directory` in `sfx_engine.py`):**
  - Scan studio packs (`sfx_index.json`) to detect each file's true acoustic `peak_sec`. Align `t_start = cut_time - peak_sec` ONLY on structural act shifts, portal reveals, or explicit `gentle_glide_*` sweeps (`-11` to `-6.5 dB`).
  - Omit repetitive sharp `whip` SFX on normal clean cuts or soft dissolves; excessive whip sounds intensify transition fatigue.
- **Local AI SFX Fallback (`TangoFlux` & `MMAudio` in `majara-editor`):**
  - When no studio SFX fits (e.g., custom atmospheric boom, riser, or video-synced impact), run from your `majara-editor` root directory to generate stereo 44.1 kHz `.wav` locally:
    ```powershell
    majara generate-sfx --prompt "Soft warm air breath transition" --duration 2.5 --out assets/sfx_generated/breath.wav
    majara generate-sfx --video clip.mp4 --prompt "Crowd chest beating room thump" --duration 3.0 --backend mmaudio --out assets/sfx_generated/sync.wav
    ```
- **Master Normalize:** Sum `voice + ducked_music + ambience + sfx`, apply gentle `tanh` soft clip if peak `> 0.90`, finish with `ffmpeg -af "loudnorm=I=-14.0:TP=-1.0:LRA=8.0"`, and listen to extracted chunks of the final `<Project>_Final.mp4` via `read_file`.
