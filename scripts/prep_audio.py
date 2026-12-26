"""Prepare song audio: optional YouTube download, multi-section trim, and dip-free crossfade.

Usage:
    python prep_audio.py <audio_plan.json>

Plan schema:
{
  "output": "work/song.wav",
  "duration": 45.2,
  "volume_db": -1.5,
  "fade_in": 0.08,
  "fade_out": 1.1,
  "sections": [
    {"src": "work/audio/track.mp3", "start": 34.18, "end": 67.42},
    {"src": "work/audio/track.mp3", "start": 107.74, "end": 119.95, "xfade": 0.14}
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
        raise RuntimeError(f"FFmpeg audio prep failed:\n{res.stderr[-700:]}")


def build_audio(plan: dict) -> str:
    sections = plan["sections"]
    if not sections:
        raise ValueError("audio_plan.json must contain at least one section")

    out_wav = plan["output"]
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    dur = float(plan["duration"])
    vol_db = float(plan.get("volume_db", -1.5))
    fade_in = float(plan.get("fade_in", 0.08))
    fade_out = float(plan.get("fade_out", 1.1))

    cmd = ["ffmpeg", "-y", "-v", "error"]
    for sec in sections:
        cmd += ["-i", sec["src"]]

    fc_parts = []
    for idx, sec in enumerate(sections):
        s, e = float(sec["start"]), float(sec["end"])
        gain = float(sec.get("volume", 1.0))
        chain = f"[{idx}:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS"
        if idx == 0 and fade_in > 0:
            chain += f",afade=t=in:st=0:d={fade_in:.3f}"
        if gain != 1.0:
            chain += f",volume={gain:.3f}"
        chain += f"[a{idx}]"
        fc_parts.append(chain)

    cur = "[a0]"
    for idx in range(1, len(sections)):
        xf = float(sections[idx].get("xfade", 0.14))
        nxt_label = f"[m{idx}]"
        fc_parts.append(f"{cur}[a{idx}]acrossfade=d={xf:.3f}:c1=tri:c2=tri{nxt_label}")
        cur = nxt_label

    fo_start = max(0.0, dur - fade_out)
    fc_parts.append(
        f"{cur}atrim=0:{dur:.3f},afade=t=out:st={fo_start:.3f}:d={fade_out:.3f},"
        f"volume={vol_db:.2f}dB,alimiter=limit=0.92[out]"
    )

    cmd += [
        "-filter_complex", ";".join(fc_parts),
        "-map", "[out]",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        out_wav,
    ]
    run(cmd)
    print(f"Prepared audio master -> {out_wav} ({dur:.2f}s)")
    return out_wav


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("Usage: python prep_audio.py <audio_plan.json>")
    plan = json.load(open(sys.argv[1], encoding="utf-8"))
    build_audio(plan)


if __name__ == "__main__":
    main()
