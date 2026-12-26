---
name: invert-kinetic-edit
description: End-to-end multi-video Difference-Blend Kinetic Typography (Invert-Text Velocity & HUD Lock) music edit system. Drop 1 or more raw videos into a folder, pick any song (or vocal + instrumental/piano finale), and automatically scan hero clips, extract PyAV-safe faster-whisper word timestamps, detect piano/drum onset beats, build a tactically graded FFmpeg velocity montage, render clean matte Montserrat Black mix-blend-mode:difference lyrics + HUD reticles in HyperFrames, compress to Instagram-ready compact H.264 (~33 MB), and verify via 20-tile visual + audio QA. Use whenever the user drops videos for a song edit ("şarkılı edit", "invert text edit", "uçağın önünde ters renkli edit", "ilteris tarzı edit", "müzikli klip kesimi").
---

# invert-kinetic-edit — Multi-Video Song & Difference-Blend Kinetic Edit System

Complete, zero-Blender, real-footage music edit pipeline. Drop 1–5 raw videos into a workspace folder and specify a song: the pipeline scans every clip, aligns lyrics word-for-word via local `faster-whisper`, locks instrumental/piano sections to exact NumPy onset peaks with zero text, renders clean matte `mix-blend-mode: difference` typography in HyperFrames, and delivers an Instagram-ready compact MP4 (`~30–40 MB`, `1920x1080`, `30 fps`).

## Core Aesthetic Rules (Battle-Tested)

- **Clean Matte Difference-Blend Typography (Subject-Visible Scale):** Wide geometric uppercase sans (`Montserrat Black`) centered at `50% x 50%` with `mix-blend-mode: difference` — white text auto-inverts to black/navy over bright fuselage and crisp white/cyan over dark shadows or helmets. Keep sizing compact (`~11.8%` height normal / `~15.0%` emphasis, clamped to `<= 62%` frame width, `128px / 162px` on 1080p) so the aircraft and flying moments remain clearly visible rather than swallowed by oversized words.
- **Zero Clutter by Default:** No shiny gold/neon fonts, no unrequested title banners or outro text screens (`KAAN-1`, `TEST 02`, etc.), no cinema letterbox bars unless explicitly requested.
- **Exact Whisper Sync + Zero-Text Instrumental Sections:** Every vocal word comes from `faster-whisper` word timestamps (with manual spelling polish and zero gaps/overlaps). Pure piano/guitar/instrumental sections keep **zero text** and cut strictly on detected beat/chord peaks.
- **Signature Safe Zone:** Optional single-line lowercase signature (`biyikliteknisyen | edit byemir__`) at `bottom: 92px` (`8.5%` on 1080p), `22px`, `white-space: nowrap` — never covers the subject or gets clipped by social UI bars.

## 7-Stage Automated Pipeline

### Stage 1 — Scan All Raw Videos into Timestamped Sheets (`scripts/scan_clips.py`)
```powershell
python scripts/scan_clips.py "<workspace_dir>" work/sheets --fps 0.35 --grid 7x7
```
Inspect the sheets visually to pick hero shots (close-ups, lineup, afterburner takeoff, HUD locks, formation cockpit, crowd/engineers celebration, finale). Use `--ss` and `--dur` at `fps=1.5` for fine-grained sub-second trimming of climax moments.

### Stage 2 — Prepare Song Master (`scripts/prep_audio.py`)
Download via `yt-dlp -x --audio-format mp3` if needed, then stitch chosen vocal verse(s) + instrumental/piano finale with dip-free `acrossfade` (`0.14s`) and safe headroom (`-1.5 dB`, `alimiter`):
```powershell
python scripts/prep_audio.py work/audio_plan.json
```

### Stage 3 — Extract Exact Whisper Words & Instrumental Beat Peaks
```powershell
# PyAV-safe faster-whisper (pipes 16kHz float32 PCM from FFmpeg)
python scripts/extract_words.py work/audio/song.mp3 work/audio/words.json --lang tr

# NumPy RMS onset detector for piano/guitar/drum beat cuts
python scripts/detect_beats.py work/audio/song.mp3 --ss 107.0 --dur 14.0 --out work/audio/piano_beats.json
```
Always correct Whisper lyric spelling while preserving Whisper's exact timestamps, and call `normalize_word_slots()` + `tr_upper()` for Turkish text.

### Stage 4 — Build Multi-Source Velocity Montage (`scripts/build_velocity_montage.py`)
Map every beat cut across all source videos in `montage_plan.json` (alternating `zoom: in/out`, `flash: true` on drops, `rgb: true` on climax hits, tactical grade + vignette):
```powershell
python scripts/build_velocity_montage.py work/montage_plan.json
```

### Stage 5 — Render Difference-Blend Typography + HUD Layer (`scripts/render_invert_html.py`)
```powershell
npx hyperframes init work/proj --example blank --non-interactive
# Copy base.mp4, song.wav, Montserrat-Black.ttf into work/proj/assets/
python scripts/render_invert_html.py work/invert_config.json
cd work/proj
npx hyperframes lint
npx hyperframes snapshot --at 2,14,25,41 --output ../snap
# Visually inspect ../snap/contact-sheet.jpg BEFORE rendering!
npx hyperframes render --quality high --output ../../final_edit.mp4
```

### Stage 6 — Visually Lossless Social Compression (`scripts/compress_social.py`)
Shrink high-bitrate HyperFrames master (`~110-125 MB`) by ~70% to Instagram-optimal `~33 MB` (`H.264 High`, `CRF 21`, `preset slow`, `maxrate 7500k`, `+faststart`, `AAC 192k`):
```powershell
python scripts/compress_social.py final_edit.mp4
```

### Stage 7 — Mandatory Audio & 20-Tile Visual QA (`scripts/qa_audit.py`)
```powershell
python scripts/qa_audit.py final_edit_compact.mp4 work/qa
```
Confirm `clipping_safe: true` (`max_volume <= -0.5 dB`) and inspect the 20-tile contact sheet for zero text overflow, zero double-words, and clean framing.

## Scripts & References

| File | Purpose |
| --- | --- |
| `scripts/scan_clips.py` | Multi-video timestamped contact-sheet generator |
| `scripts/prep_audio.py` | Multi-section song trimmer and dip-free crossfade builder |
| `scripts/detect_beats.py` | NumPy RMS onset peak detector for piano/drum cuts |
| `scripts/extract_words.py` | PyAV-safe `faster-whisper` word timestamp extractor + Turkish normalizer |
| `scripts/build_velocity_montage.py` | Multi-source FFmpeg velocity montage with tactical grade & vignette |
| `scripts/render_invert_html.py` | HyperFrames `mix-blend-mode: difference` + CSS-grid glitch + HUD + safe-zone signature |
| `scripts/compress_social.py` | Instagram-optimal compact H.264 High re-encoder (~70% smaller) |
| `scripts/qa_audit.py` | Automated `ffprobe`, `volumedetect`, and 20-tile contact-sheet auditor |
| `references/style-spec.md` | Typography, blend mode, safe zone, color grade, and compression specs |
| `tests/test_invert_kinetic_edit.py` | Unit tests verifying HTML generation, CSS-grid glitch stack, and word normalization |
