"""PyAV-safe local faster-whisper word-level timestamp extractor.

Decodes audio through FFmpeg straight into a 16kHz float32 NumPy array so it never
breaks on PyAV version mismatches (e.g. av.open metadata_errors TypeError).

Usage:
    python extract_words.py <audio_file> <out_json> [--lang tr] [--model small] [--max-sec 120]
"""
import argparse
import json
import os
import subprocess
import numpy as np


def load_pcm_16k(audio_path: str, max_sec: float | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", audio_path]
    if max_sec is not None:
        cmd += ["-t", f"{max_sec:.3f}"]
    cmd += ["-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32)


def normalize_word_slots(words: list[dict], max_gap_bridge: float = 0.14) -> list[dict]:
    """Eliminate overlaps and micro-gaps between consecutive word slots."""
    out = [dict(w) for w in words]
    for i in range(len(out) - 1):
        nxt_s = out[i + 1]["s"]
        if out[i]["e"] > nxt_s:
            out[i]["e"] = round(nxt_s, 3)
        elif nxt_s - out[i]["e"] < max_gap_bridge:
            out[i]["e"] = round(nxt_s, 3)
    return out


def tr_upper(text: str) -> str:
    """Turkish-aware uppercase (i -> I with dot, dotless i -> I)."""
    return text.replace("i", "İ").replace("ı", "I").upper()


def transcribe(audio_path: str, out_json: str, lang: str = "tr", model_size: str = "small",
               max_sec: float | None = None) -> list[dict]:
    from faster_whisper import WhisperModel

    arr = load_pcm_16k(audio_path, max_sec)
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(arr, language=lang, word_timestamps=True, vad_filter=False)
    lines = []
    for seg in segs:
        words = [
            {"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)}
            for w in (seg.words or []) if w.word.strip()
        ]
        lines.append({
            "s": round(seg.start, 3),
            "e": round(seg.end, 3),
            "text": seg.text.strip(),
            "words": words,
        })
    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(lines, fh, ensure_ascii=False, indent=2)
    print(f"Transcribed {len(lines)} lines -> {out_json}")
    return lines


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract word timestamps via local faster-whisper.")
    ap.add_argument("audio", help="Input MP3/WAV file")
    ap.add_argument("out_json", help="Output JSON path")
    ap.add_argument("--lang", default="tr", help="ISO language code (tr, en, etc.)")
    ap.add_argument("--model", default="small", help="Whisper model size")
    ap.add_argument("--max-sec", type=float, default=None, help="Optional max seconds to transcribe")
    args = ap.parse_args()
    transcribe(args.audio, args.out_json, args.lang, args.model, args.max_sec)


if __name__ == "__main__":
    main()
