"""Scan one or more raw videos into timestamped contact sheets for hero shot picking.

Usage:
    python scan_clips.py <input_dir_or_video> <out_dir> [--fps 0.35] [--grid 7x7]
"""
import argparse
import glob
import os
import subprocess
import sys


def scan_video(video_path: str, out_jpg: str, fps: float, grid: str, start_s: float = 0.0, dur_s: float | None = None) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_jpg)), exist_ok=True)
    font = "C\\:/Windows/Fonts/arialbd.ttf" if os.name == "nt" else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if start_s > 0:
        ts_expr = f"%{{eif\\:t+{start_s:.1f}\\:d}}.%{{eif\\:mod(t*10,10)\\:d}}s"
    else:
        ts_expr = "%{pts\\:hms}"

    vf = (
        f"fps={fps},scale=320:180,"
        f"drawtext=fontfile='{font}':text='{ts_expr}':x=6:y=6:fontsize=18:"
        f"fontcolor=yellow:box=1:boxcolor=black@0.7,tile={grid}"
    )
    cmd = ["ffmpeg", "-y", "-v", "error"]
    if start_s > 0:
        cmd += ["-ss", f"{start_s:.3f}"]
    if dur_s is not None:
        cmd += ["-t", f"{dur_s:.3f}"]
    cmd += ["-i", video_path, "-vf", vf, "-frames:v", "1", out_jpg]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"scan_video failed for {video_path}:\n{res.stderr[-600:]}")
    print(f"Sheet -> {out_jpg}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate timestamped contact sheets from raw videos.")
    ap.add_argument("source", help="Video file or directory containing .mp4/.mov/.mkv files")
    ap.add_argument("out_dir", help="Output directory for contact sheet JPGs")
    ap.add_argument("--fps", type=float, default=0.35, help="Sampling rate (default 0.35 fps)")
    ap.add_argument("--grid", default="7x7", help="Tile grid layout (default 7x7)")
    ap.add_argument("--ss", type=float, default=0.0, help="Optional start time in seconds")
    ap.add_argument("--dur", type=float, default=None, help="Optional duration in seconds")
    args = ap.parse_args()

    if os.path.isdir(args.source):
        videos = sorted(
            p for ext in ("*.mp4", "*.mov", "*.mkv")
            for p in glob.glob(os.path.join(args.source, ext))
        )
    else:
        videos = [args.source]

    if not videos:
        sys.exit(f"No video files found at: {args.source}")

    os.makedirs(args.out_dir, exist_ok=True)
    for idx, vp in enumerate(videos, start=1):
        stem = os.path.splitext(os.path.basename(vp))[0][:32].replace(" ", "_")
        out_jpg = os.path.join(args.out_dir, f"clip_{idx:02d}_{stem}.jpg")
        scan_video(vp, out_jpg, args.fps, args.grid, args.ss, args.dur)


if __name__ == "__main__":
    main()
