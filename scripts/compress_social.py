"""Compress a high-bitrate rendered MP4 into a visually lossless social-ready MP4.

Targets Instagram Reels / Shorts / TikTok optimal bitrate (H.264 High, CRF 21,
preset slow, maxrate 7500k, +faststart, 48kHz stereo AAC 192k) — typically cutting
file size by 65-75% without visible quality degradation.

Usage:
    python compress_social.py <input.mp4> [output_compact.mp4] [--crf 21] [--maxrate 7500k]
"""
import argparse
import os
import subprocess


def compress_video(in_mp4: str, out_mp4: str, crf: int = 21, maxrate: str = "7500k") -> str:
    bufsize = f"{int(maxrate.rstrip('kK')) * 2}k" if maxrate.lower().endswith("k") else "15000k"
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", in_mp4,
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1",
        "-preset", "slow", "-crf", str(crf),
        "-maxrate", maxrate, "-bufsize", bufsize,
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        out_mp4,
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Compression failed:\n{res.stderr[-700:]}")

    in_mb = os.path.getsize(in_mp4) / (1024 * 1024)
    out_mb = os.path.getsize(out_mp4) / (1024 * 1024)
    pct = (1.0 - out_mb / max(0.01, in_mb)) * 100.0
    print(f"Compressed {os.path.basename(in_mp4)}: {in_mb:.1f} MB -> {out_mb:.1f} MB (-{pct:.0f}%)")
    return out_mp4


def main() -> None:
    ap = argparse.ArgumentParser(description="Compact H.264 High re-encode for social upload.")
    ap.add_argument("input", help="Source rendered MP4")
    ap.add_argument("output", nargs="?", default=None, help="Output MP4 path (default *_compact.mp4)")
    ap.add_argument("--crf", type=int, default=21, help="x264 CRF quality (default 21)")
    ap.add_argument("--maxrate", default="7500k", help="VBV maxrate (default 7500k)")
    args = ap.parse_args()

    out = args.output
    if not out:
        stem, ext = os.path.splitext(args.input)
        out = f"{stem}_compact{ext}"
    compress_video(args.input, out, args.crf, args.maxrate)


if __name__ == "__main__":
    main()
