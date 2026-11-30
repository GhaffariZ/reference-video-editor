"""Fast keyframe-seek contact sheet, exposure, and optical-flow analyzer for event rushes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import av
import cv2
import numpy as np
from PIL import Image, ImageDraw

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".m4v", ".mts"}


def sample_clip(path: Path, n_frames: int = 5, max_window_sec: float | None = 30.0) -> tuple[dict, Image.Image | None]:
    c = av.open(str(path))
    vs = c.streams.video[0]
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
        ImageDraw.Draw(im).text((6, 4), f"{path.name[-14:-4]} @{t:.1f}s (d={dur:.0f}s)", fill=(255, 230, 120))
        cells.append(im)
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
        "duration_sec": round(dur, 2),
        "y_mean": round(float(np.mean(y_means)), 1) if y_means else 0.0,
        "p5": round(float(np.mean(p5s)), 1) if p5s else 0.0,
        "p95": round(float(np.mean(p95s)), 1) if p95s else 0.0,
        "flow_x": flow_x,
        "flow_y": flow_y,
    }
    return stats, row_img


def main() -> int:
    parser = argparse.ArgumentParser(description="Seek-sample raw footage for luma, motion, and visual sheets")
    parser.add_argument("--root", type=Path, required=True, help="Root directory containing camera rushes")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for sheets and rushes_stats.json")
    parser.add_argument("--rows-per-page", type=int, default=12, help="Clips stacked per contact sheet image")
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
        st, row = sample_clip(clip_path)
        all_stats.append(st)
        if row is not None:
            page_rows.append(row)
            if len(page_rows) >= args.rows_per_page:
                flush_page()
    flush_page()

    stats_path = args.out / "rushes_stats.json"
    stats_path.write_text(json.dumps(all_stats, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Scanned {len(all_stats)} clips -> {stats_path} ({page_idx - 1} sheets)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
