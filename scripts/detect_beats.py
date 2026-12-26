"""Detect strong instrumental/piano/drum onset peaks using FFmpeg + NumPy RMS energy.

Usage:
    python detect_beats.py <audio_file> [--ss 107.0] [--dur 14.0] [--min-gap 0.35] [--pct 88] [--out beats.json]
"""
import argparse
import json
import subprocess
import numpy as np


def detect_onsets(audio_path: str, start_s: float = 0.0, dur_s: float | None = None,
                  min_gap_s: float = 0.35, percentile: float = 88.0) -> list[dict]:
    cmd = ["ffmpeg", "-v", "error"]
    if start_s > 0:
        cmd += ["-ss", f"{start_s:.3f}"]
    if dur_s is not None:
        cmd += ["-t", f"{dur_s:.3f}"]
    cmd += ["-i", audio_path, "-ac", "1", "-ar", "22050", "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    y = np.frombuffer(raw, dtype=np.float32)

    hop = 220  # 10 ms frame step
    n = len(y) // hop
    if n < 3:
        return []
    rms = np.array([float(np.sqrt(np.mean(y[i * hop:(i + 1) * hop] ** 2))) for i in range(n)])
    diff = np.maximum(0.0, np.diff(rms, prepend=rms[0]))
    thr = float(np.percentile(diff, percentile))
    min_gap_frames = max(1, int(round(min_gap_s * 100)))

    peaks = []
    last = -min_gap_frames
    for i in range(1, n - 1):
        if diff[i] > thr and diff[i] >= diff[i - 1] and diff[i] >= diff[i + 1]:
            if i - last >= min_gap_frames:
                peaks.append({
                    "t": round(start_s + i * 0.01, 3),
                    "onset": round(float(diff[i]), 4),
                    "rms": round(float(rms[i]), 4),
                })
                last = i
    return peaks


def main() -> None:
    ap = argparse.ArgumentParser(description="Detect strong beat/piano onset timestamps.")
    ap.add_argument("audio", help="Input MP3/WAV file")
    ap.add_argument("--ss", type=float, default=0.0, help="Start offset in seconds")
    ap.add_argument("--dur", type=float, default=None, help="Window duration in seconds")
    ap.add_argument("--min-gap", type=float, default=0.35, help="Minimum gap between peaks (s)")
    ap.add_argument("--pct", type=float, default=88.0, help="Onset percentile threshold")
    ap.add_argument("--out", default=None, help="Optional JSON output path")
    args = ap.parse_args()

    peaks = detect_onsets(args.audio, args.ss, args.dur, args.min_gap, args.pct)
    for p in peaks:
        print(f"t={p['t']:7.3f}s  onset={p['onset']:.4f}  rms={p['rms']:.4f}")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(peaks, fh, indent=2)
        print(f"Saved {len(peaks)} peaks -> {args.out}")


if __name__ == "__main__":
    main()
