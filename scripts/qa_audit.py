"""Automated QA auditor: ffprobe stream check, volumedetect headroom check, and 20-tile sheet.

Usage:
    python qa_audit.py <video.mp4> <out_dir>
"""
import argparse
import json
import os
import re
import subprocess


def audit_video(video_path: str, out_dir: str) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(video_path))[0]

    probe_raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", video_path,
    ], text=True)
    probe = json.loads(probe_raw)
    v_stream = next((s for s in probe["streams"] if s["codec_type"] == "video"), {})
    a_stream = next((s for s in probe["streams"] if s["codec_type"] == "audio"), {})
    dur = float(probe["format"]["duration"])
    size_mb = round(os.path.getsize(video_path) / (1024 * 1024), 2)

    vol_proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", video_path, "-af", "volumedetect", "-f", "null", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    mean_m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", vol_proc.stderr)
    max_m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", vol_proc.stderr)
    mean_db = float(mean_m.group(1)) if mean_m else None
    max_db = float(max_m.group(1)) if max_m else None

    sheet_jpg = os.path.join(out_dir, f"{stem}_qa20.jpg")
    fps = round(20.0 / max(1.0, dur), 4)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", video_path,
        "-vf", f"fps={fps},scale=320:180,tile=5x4",
        "-frames:v", "1", sheet_jpg,
    ], check=True)

    report = {
        "video": os.path.abspath(video_path),
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "fps": v_stream.get("r_frame_rate"),
        "duration_s": round(dur, 3),
        "size_mb": size_mb,
        "audio_sample_rate": int(a_stream.get("sample_rate", 0)),
        "mean_volume_db": mean_db,
        "max_volume_db": max_db,
        "clipping_safe": (max_db is not None and max_db <= -0.5),
        "contact_sheet": os.path.abspath(sheet_jpg),
    }
    json_out = os.path.join(out_dir, f"{stem}_qa.json")
    with open(json_out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(json.dumps(report, indent=2))
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Run audio/video QA and generate 20-tile contact sheet.")
    ap.add_argument("video", help="Rendered MP4 path")
    ap.add_argument("out_dir", help="Directory for QA JSON and contact sheet")
    args = ap.parse_args()
    audit_video(args.video, args.out_dir)


if __name__ == "__main__":
    main()
