"""Forensic reference video analyzer for cut cadence, blackouts, framing, color, LUFS, and BPM."""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import av
import cv2
import numpy as np
from PIL import Image, ImageDraw


def _analyze_video_frames(video_path: Path) -> tuple[dict, list[dict], np.ndarray | None]:
    container = av.open(str(video_path))
    vs = container.streams.video[0]
    w = int(vs.width)
    h = int(vs.height)
    fps = float(vs.average_rate) if vs.average_rate else 25.0
    dur = float(vs.duration * vs.time_base) if vs.duration else float(container.duration / 1e6)

    prev_hist: np.ndarray | None = None
    cut_times: list[float] = [0.0]
    frame_y_samples: list[tuple[float, float, float, bool]] = []
    letterbox_votes = 0
    bright_count = 0

    frame_idx = 0
    for frame in container.decode(video=0):
        t = float(frame.pts * vs.time_base) if frame.pts is not None else frame_idx / max(fps, 1.0)
        frame_idx += 1
        # Downsample very fast via numpy stride or cv2
        bgr = frame.to_ndarray(format="bgr24")
        small = cv2.resize(bgr, (160, max(90, int(round(160 * h / max(w, 1))))), interpolation=cv2.INTER_AREA)
        yc = cv2.cvtColor(small, cv2.COLOR_BGR2YCrCb)[:, :, 0].astype(np.float32)
        y_mean = float(np.mean(yc))
        y_p95 = float(np.percentile(yc, 95))
        is_black = y_mean < 6.0 and y_p95 < 16.0

        # Detect horizontal letterbox bars on non-black frames
        if not is_black and y_mean > 22.0:
            bright_count += 1
            sh = yc.shape[0]
            top_bar = float(np.mean(yc[: max(4, int(sh * 0.10)), :]))
            bot_bar = float(np.mean(yc[-max(4, int(sh * 0.10)) :, :]))
            mid_y = float(np.mean(yc[int(sh * 0.25) : int(sh * 0.75), :]))
            if top_bar < 6.0 and bot_bar < 6.0 and mid_y > 24.0:
                letterbox_votes += 1

        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [16, 8], [0, 180, 0, 256])
        cv2.normalize(hist, hist)

        if prev_hist is not None:
            bhatt = float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA))
            prev_black = frame_y_samples[-1][3] if frame_y_samples else False
            if (bhatt > 0.34 or (is_black != prev_black)) and (t - cut_times[-1]) >= 0.22:
                cut_times.append(round(t, 3))

        prev_hist = hist
        frame_y_samples.append((t, y_mean, y_p95, is_black))

    container.close()

    if dur - cut_times[-1] > 0.15:
        cut_times.append(round(dur, 3))
    else:
        cut_times[-1] = round(dur, 3)

    shots: list[dict] = []
    blackouts: list[list[float]] = []
    for idx in range(len(cut_times) - 1):
        s0, s1 = cut_times[idx], cut_times[idx + 1]
        in_win = [y for (t, y, _, _) in frame_y_samples if s0 <= t < s1]
        blk_frac = (
            sum(1 for (t, _, _, b) in frame_y_samples if s0 <= t < s1 and b) / max(len(in_win), 1)
        )
        ym = round(float(np.mean(in_win)), 1) if in_win else 0.0
        is_blk = blk_frac > 0.65
        if is_blk and (s1 - s0) >= 0.20:
            blackouts.append([round(s0, 3), round(s1, 3)])
        shots.append({
            "shot_id": idx + 1,
            "start_sec": round(s0, 3),
            "end_sec": round(s1, 3),
            "dur_sec": round(s1 - s0, 3),
            "is_blackout": is_blk,
            "y_mean": ym,
        })

    non_blk_y = [s["y_mean"] for s in shots if not s["is_blackout"]]
    meta = {
        "file": video_path.name,
        "width": w,
        "height": h,
        "aspect_ratio": f"{w}:{h}" if w == h else ("9:16" if abs((w / max(h, 1)) - 9 / 16) < 0.04 else ("16:9" if abs((w / max(h, 1)) - 16 / 9) < 0.04 else f"{round(w / max(h, 1), 2)}:1")),
        "fps": round(fps, 3),
        "duration_sec": round(dur, 3),
        "has_letterbox": (bright_count > 10 and (letterbox_votes / max(bright_count, 1)) > 0.60),
        "total_shots": len(shots),
        "blackout_count": len(blackouts),
        "blackouts_sec": blackouts,
        "median_shot_dur_sec": round(float(np.median([s["dur_sec"] for s in shots if not s["is_blackout"]])), 3) if non_blk_y else 0.0,
        "luma_y_mean": round(float(np.mean(non_blk_y)), 1) if non_blk_y else 0.0,
    }
    return meta, shots, None


def _build_contact_sheet(video_path: Path, shots: list[dict], out_img: Path, n_panels: int = 24) -> None:
    container = av.open(str(video_path))
    vs = container.streams.video[0]
    w, h = int(vs.width), int(vs.height)
    dur = float(vs.duration * vs.time_base) if vs.duration else float(container.duration / 1e6)

    # Pick midpoints of key shots + evenly spaced anchors up to n_panels
    mids = [round((s["start_sec"] + s["end_sec"]) * 0.5, 2) for s in shots if not s["is_blackout"]]
    even = list(np.linspace(0.2, max(0.3, dur - 0.2), n_panels))
    if len(mids) >= n_panels:
        step = np.linspace(0, len(mids) - 1, n_panels, dtype=int)
        sample_ts = [mids[i] for i in step]
    else:
        sample_ts = sorted({round(float(x), 2) for x in even})[:n_panels]

    cols = 4 if h > w else 4
    tw = 270 if h > w else 360
    th = int(round(tw * h / max(w, 1)))
    rows = int(np.ceil(len(sample_ts) / cols))
    canvas = Image.new("RGB", (tw * cols, th * rows), (16, 16, 20))
    draw = ImageDraw.Draw(canvas)

    for idx, t in enumerate(sample_ts):
        container.seek(int(t / vs.time_base), stream=vs, any_frame=False, backward=True)
        arr = None
        for fr in container.decode(video=0):
            ft = float(fr.pts * vs.time_base) if fr.pts is not None else t
            arr = fr.to_ndarray(format="bgr24")
            if ft >= t - 0.1:
                break
        if arr is None:
            continue
        im = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)).resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        x0, y0 = c * tw, r * th
        canvas.paste(im, (x0, y0))
        draw.rectangle([x0 + 4, y0 + 4, x0 + 110, y0 + 26], fill=(0, 0, 0))
        draw.text((x0 + 8, y0 + 8), f"@{t:.2f}s", fill=(255, 230, 120))

    container.close()
    canvas.save(str(out_img), quality=90)


def _analyze_audio(video_path: Path) -> dict:
    info: dict = {"has_audio": False}
    try:
        eb = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(video_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
            capture_output=True, text=True, check=False,
        )
        lines = eb.stderr.splitlines()
        lufs = [ln for ln in lines if "I:" in ln and "LUFS" in ln]
        lra = [ln for ln in lines if "LRA:" in ln and "LU" in ln]
        peak = [ln for ln in lines if "Peak:" in ln and "dBFS" in ln]
        if lufs:
            info["has_audio"] = True
            info["integrated_lufs"] = " ".join(lufs[-1].split())
        if lra:
            info["lra"] = " ".join(lra[-1].split())
        if peak:
            info["true_peak"] = " ".join(peak[-1].split())
    except FileNotFoundError:
        pass

    try:
        import librosa  # type: ignore
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            wav_tmp = Path(tf.name)
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-y", "-i", str(video_path), "-vn", "-ar", "22050", str(wav_tmp)],
            capture_output=True, check=False,
        )
        if wav_tmp.exists() and wav_tmp.stat().st_size > 1000:
            import soundfile as sf  # type: ignore
            data, sr = sf.read(str(wav_tmp))
            info["has_audio"] = True
            if data.ndim == 2:
                l_db = float(20 * np.log10(np.sqrt(np.mean(data[:, 0] ** 2)) + 1e-9))
                r_db = float(20 * np.log10(np.sqrt(np.mean(data[:, 1] ** 2)) + 1e-9))
                info["left_rms_db"] = round(l_db, 1)
                info["right_rms_db"] = round(r_db, 1)
                mono = np.mean(data, axis=1).astype(np.float32)
            else:
                mono = data.astype(np.float32)
            tempo, beats = librosa.beat.beat_track(y=mono, sr=sr, units="time")
            onsets = librosa.onset.onset_detect(y=mono, sr=sr, units="time")
            info["estimated_bpm"] = round(float(np.atleast_1d(tempo)[0]), 1)
            info["beats_sec"] = [round(float(b), 3) for b in beats[:60]]
            info["onsets_count"] = len(onsets)
        wav_tmp.unlink(missing_ok=True)
    except Exception as exc:
        info["audio_detail_note"] = str(exc)
    return info


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze reference video framing, cuts, luma, LUFS, and BPM")
    parser.add_argument("--video", type=Path, required=True, help="Path to reference video")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for JSON and frame sheet")
    parser.add_argument("--panels", type=int, default=24, help="Max panels on contact sheet")
    args = parser.parse_args()

    if not args.video.exists():
        raise FileNotFoundError(f"Reference video not found: {args.video}")
    args.out.mkdir(parents=True, exist_ok=True)

    meta, shots, _ = _analyze_video_frames(args.video)
    sheet_path = args.out / "ref_frames_grid.jpg"
    _build_contact_sheet(args.video, shots, sheet_path, n_panels=args.panels)
    audio_info = _analyze_audio(args.video)

    # Identify pacing windows cleanly (rapid bursts vs slow/dialogue stretches)
    windows = []
    for s in shots:
        kind = "blackout" if s["is_blackout"] else ("fast_cut" if s["dur_sec"] < 0.85 else ("medium_cut" if s["dur_sec"] < 2.5 else "hold_or_dialogue"))
        if windows and windows[-1]["kind"] == kind:
            windows[-1]["end_sec"] = s["end_sec"]
            windows[-1]["shot_count"] += 1
        else:
            windows.append({"kind": kind, "start_sec": s["start_sec"], "end_sec": s["end_sec"], "shot_count": 1})

    blueprint = {
        "reference": meta,
        "audio": audio_info,
        "pacing_windows": windows,
        "shots": shots,
        "visual_sheet": str(sheet_path),
    }
    bp_path = args.out / "reference_blueprint.json"
    bp_path.write_text(json.dumps(blueprint, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Analyzed: {meta['file']} ({meta['width']}x{meta['height']} {meta['aspect_ratio']} @ {meta['fps']}fps, {meta['duration_sec']}s)")
    print(f"Shots: {meta['total_shots']} | Blackouts: {meta['blackouts_sec']} | Median dur: {meta['median_shot_dur_sec']}s | Letterbox: {meta['has_letterbox']}")
    print(f"Audio: LUFS={audio_info.get('integrated_lufs', 'N/A')} | BPM={audio_info.get('estimated_bpm', 'N/A')}")
    print(f"Wrote: {bp_path} & {sheet_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
