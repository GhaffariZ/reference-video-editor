"""Fast keyframe-seek contact sheet, exposure, subject x/y ruler, L/R mic check, and optical-flow analyzer."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import av
import cv2
import numpy as np
from PIL import Image, ImageDraw

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".m4v", ".mts"}


def _probe_audio_lr(container: av.container.InputContainer) -> dict:
    if not container.streams.audio:
        return {"has_audio": False}
    stream = container.streams.audio[0]
    n_ch = int(stream.channels or 1)
    chunks: list[np.ndarray] = []
    total_samples = 0
    sr = int(stream.rate or 48000)
    try:
        container.seek(0)
        for fr in container.decode(stream):
            raw = fr.to_ndarray()
            scale = float(np.iinfo(raw.dtype).max) if np.issubdtype(raw.dtype, np.integer) else 1.0
            arr = raw.astype(np.float32) / scale
            if arr.ndim == 2:
                if arr.shape[0] == 1 and n_ch >= 2:
                    arr = arr.reshape(-1, n_ch).T
                elif arr.shape[0] > arr.shape[1] and arr.shape[1] in (1, 2, 4, 6, 8):
                    arr = arr.T
                chunks.append(arr)
                total_samples += arr.shape[1]
            if total_samples >= sr * 5:
                break
    except Exception:
        pass
    if not chunks:
        return {"has_audio": True}
    merged = np.concatenate(chunks, axis=1)
    if merged.shape[0] >= 2:
        l_db = float(20 * np.log10(np.sqrt(np.mean(merged[0] ** 2)) + 1e-9))
        r_db = float(20 * np.log10(np.sqrt(np.mean(merged[1] ** 2)) + 1e-9))
        diff = round(abs(l_db - r_db), 1)
        return {
            "has_audio": True,
            "audio_l_rms_db": round(l_db, 1),
            "audio_r_rms_db": round(r_db, 1),
            "single_channel_mic_warning": diff > 18.0,
        }
    m_db = float(20 * np.log10(np.sqrt(np.mean(merged[0] ** 2)) + 1e-9))
    return {"has_audio": True, "audio_mono_rms_db": round(m_db, 1), "single_channel_mic_warning": False}


def sample_clip(
    path: Path, n_frames: int = 5, max_window_sec: float | None = 30.0, draw_ruler: bool = False
) -> tuple[dict, Image.Image | None]:
    c = av.open(str(path))
    vs = c.streams.video[0]
    w = int(vs.width)
    h = int(vs.height)
    fps = float(vs.average_rate) if vs.average_rate else 25.0
    dur = float(vs.duration * vs.time_base) if vs.duration else float(c.duration / 1e6)
    end_t = min(dur - 0.3, max_window_sec) if (max_window_sec and dur > max_window_sec * 1.5) else max(0.6, dur - 0.3)
    ts = np.linspace(min(0.5, end_t * 0.2), end_t, n_frames)

    cells: list[Image.Image] = []
    grays: list[np.ndarray] = []
    y_means, p5s, p95s = [], [], []
    for t in ts:
        c.seek(int(t / vs.time_base), stream=vs, any_frame=False, backward=True)
        arr = None
        for fr in c.decode(video=0):
            ft = float(fr.pts * vs.time_base)
            arr = fr.to_ndarray(format="bgr24")
            if ft >= t - 0.1:
                break
        if arr is None:
            continue
        yc = cv2.cvtColor(arr, cv2.COLOR_BGR2YCrCb)[:, :, 0].astype(np.float32)
        y_means.append(float(np.mean(yc)))
        p5s.append(float(np.percentile(yc, 5)))
        p95s.append(float(np.percentile(yc, 95)))
        grays.append(cv2.cvtColor(cv2.resize(arr, (160, 90)), cv2.COLOR_BGR2GRAY))
        im = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)).resize((320, 180))
        d = ImageDraw.Draw(im)
        d.rectangle([2, 2, 165, 18], fill=(0, 0, 0))
        d.text((6, 4), f"{path.name[-14:-4]} @{t:.1f}s (d={dur:.0f}s)", fill=(255, 230, 120))
        if draw_ruler:
            for frac in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
                rx = int(frac * 320)
                d.line([(rx, 164), (rx, 180)], fill=(255, 80, 80), width=1)
                if frac in (0.3, 0.5, 0.7):
                    d.text((rx - 8, 152), f"{frac:.1f}", fill=(255, 130, 130))
        cells.append(im)

    audio_meta = _probe_audio_lr(c)
    c.close()

    flow_x, flow_y = 0.0, 0.0
    if len(grays) >= 2:
        fx_all, fy_all = [], []
        for g0, g1 in zip(grays[:-1], grays[1:]):
            flow = cv2.calcOpticalFlowFarneback(g0, g1, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            fx_all.append(float(np.median(flow[..., 0])))
            fy_all.append(float(np.median(flow[..., 1])))
        flow_x = round(float(np.mean(fx_all)), 2)
        flow_y = round(float(np.mean(fy_all)), 2)

    row_img = None
    if cells:
        row_img = Image.new("RGB", (320 * len(cells), 180))
        for i, im in enumerate(cells):
            row_img.paste(im, (320 * i, 0))

    stats = {
        "folder": path.parent.name,
        "file": path.name,
        "path": str(path),
        "width": w,
        "height": h,
        "fps": round(fps, 3),
        "native_half_slowmo_25fps": fps >= 48.0,
        "duration_sec": round(dur, 2),
        "y_mean": round(float(np.mean(y_means)), 1) if y_means else 0.0,
        "p5": round(float(np.mean(p5s)), 1) if p5s else 0.0,
        "p95": round(float(np.mean(p95s)), 1) if p95s else 0.0,
        "flow_x": flow_x,
        "flow_y": flow_y,
        **audio_meta,
    }
    return stats, row_img


def main() -> int:
    parser = argparse.ArgumentParser(description="Seek-sample raw footage for luma, motion, L/R mic check, and visual sheets")
    parser.add_argument("--root", type=Path, required=True, help="Root directory containing camera rushes")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for sheets and rushes_stats.json")
    parser.add_argument("--rows-per-page", type=int, default=12, help="Clips stacked per contact sheet image")
    parser.add_argument("--xruler", action="store_true", help="Draw fractional x_center subject ruler [0.2..0.8] for cross-aspect crops")
    args = parser.parse_args()

    clips = sorted([p for p in args.root.rglob("*") if p.is_file() and p.suffix.lower() in VIDEO_EXTS])
    args.out.mkdir(parents=True, exist_ok=True)
    all_stats: list[dict] = []
    page_rows: list[Image.Image] = []
    page_idx = 1

    def flush_page() -> None:
        nonlocal page_idx, page_rows
        if not page_rows:
            return
        w = max(r.width for r in page_rows)
        sheet = Image.new("RGB", (w, 180 * len(page_rows)))
        for idx, r in enumerate(page_rows):
            sheet.paste(r, (0, 180 * idx))
        sheet.save(str(args.out / f"rushes_sheet_{page_idx:02d}.jpg"), quality=88)
        page_idx += 1
        page_rows = []

    for clip_path in clips:
        st, row = sample_clip(clip_path, draw_ruler=args.xruler)
        all_stats.append(st)
        if row is not None:
            page_rows.append(row)
            if len(page_rows) >= args.rows_per_page:
                flush_page()
    flush_page()

    stats_path = args.out / "rushes_stats.json"
    stats_path.write_text(json.dumps(all_stats, indent=2, ensure_ascii=False), encoding="utf-8")
    warn_clips = [s["file"] for s in all_stats if s.get("single_channel_mic_warning")]
    print(f"Scanned {len(all_stats)} clips -> {stats_path} ({page_idx - 1} sheets)")
    if warn_clips:
        print(f"WARNING single-channel mic detected (>18dB L/R diff): {', '.join(warn_clips)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
