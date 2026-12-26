"""Build a beat-synced, tactically graded multi-source velocity montage via FFmpeg.

Usage:
    python build_velocity_montage.py <montage_plan.json>

Plan schema:
{
  "width": 1280,
  "height": 720,
  "fps": 30,
  "output": "work/base.mp4",
  "tmp_dir": "work/segs",
  "segments": [
    {
      "src": "vid1.mp4",
      "in_s": 14.2,
      "out_t0": 0.0,
      "out_t1": 1.033,
      "speed": 0.9,
      "zoom": "in",
      "flash": false,
      "rgb": false
    }
  ]
}
"""
import json
import os
import subprocess
import sys


def run(cmd: list[str]) -> None:
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg failed:\n{' '.join(cmd)}\n{res.stderr[-800:]}")


def build_montage(plan: dict) -> None:
    W = int(plan.get("width", 1280))
    H = int(plan.get("height", 720))
    FPS = int(plan.get("fps", 30))
    tmp_dir = plan.get("tmp_dir", "work/segs")
    output = plan["output"]
    os.makedirs(tmp_dir, exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(output)), exist_ok=True)

    seg_files = []
    for idx, seg in enumerate(plan["segments"]):
        t0 = float(seg["out_t0"])
        t1 = float(seg["out_t1"])
        n_frames = max(1, round(t1 * FPS) - round(t0 * FPS))
        dur = n_frames / FPS
        speed = float(seg.get("speed", 1.0))
        src_read = max(0.25, dur * speed + 0.35)
        in_s = float(seg["in_s"])
        zoom = seg.get("zoom", "in")
        flash = bool(seg.get("flash", False))
        rgb = bool(seg.get("rgb", False))

        # Scale & center-crop to exact target aspect ratio, then apply subtle zoom punch
        z_amp = float(seg.get("zoom_amp", 0.07))
        if zoom == "in":
            z_expr = f"1+{z_amp}*(on/{max(1, n_frames - 1)})"
        elif zoom == "out":
            z_expr = f"{1 + z_amp}-{z_amp}*(on/{max(1, n_frames - 1)})"
        else:
            z_expr = "1.0"

        vf_parts = [
            f"setpts=PTS/{speed}",
            f"fps={FPS}",
            f"scale={W}:{H}:force_original_aspect_ratio=increase",
            f"crop={W}:{H}",
        ]
        if zoom in ("in", "out"):
            vf_parts.append(
                f"zoompan=z='{z_expr}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}"
            )
        # Tactical gritty film grade + vignette
        vf_parts.append("eq=contrast=1.14:brightness=-0.03:saturation=0.88:gamma=0.95")
        vf_parts.append("colorbalance=rs=-0.03:gs=0.00:bs=0.04:rm=0.03:gm=0.01:bm=-0.02")
        vf_parts.append("unsharp=3:3:0.45")
        vf_parts.append("vignette=PI/4.5")

        if rgb:
            vf_parts.append("rgbashift=rh=-4:bh=4:rv=1:bv=-1")
        if flash:
            vf_parts.append("eq=brightness='if(lt(t,0.06),0.45,0)':eval=frame")

        vf_parts.append("format=yuv420p")
        seg_out = os.path.join(tmp_dir, f"seg_{idx:03d}.mp4")

        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{in_s:.3f}",
            "-t", f"{src_read:.3f}",
            "-i", seg["src"],
            "-vf", ",".join(vf_parts),
            "-frames:v", str(n_frames),
            "-an",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
            "-r", str(FPS),
            seg_out,
        ]
        run(cmd)
        seg_files.append(seg_out)

    concat_txt = os.path.join(tmp_dir, "concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as fh:
        for sf in seg_files:
            escaped = os.path.abspath(sf).replace("\\", "/").replace("'", "'\\''")
            fh.write(f"file '{escaped}'\n")

    run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0",
        "-i", concat_txt,
        "-c", "copy",
        output,
    ])
    print(f"Built velocity montage -> {output} ({len(seg_files)} segments)")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python build_velocity_montage.py <montage_plan.json>")
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        plan = json.load(fh)
    build_montage(plan)


if __name__ == "__main__":
    main()
