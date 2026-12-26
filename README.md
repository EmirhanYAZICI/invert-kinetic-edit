# invert-kinetic-edit

Multi-video **Difference-Blend Kinetic Typography** & beat-synced velocity music edit skill for Antigravity / agent workflows.

Drop one or more raw videos into a workspace folder, name a song (with optional instrumental/piano beat-cut sections), and run the end-to-end FFmpeg + `faster-whisper` + HyperFrames pipeline to produce a clean, matte, Instagram-ready Full HD (`1920x1080`, `30 fps`, `~33 MB`) edit.

## Highlights

- **Multi-clip hero scanning (`scan_clips.py`):** Builds timestamped contact sheets across all videos in a folder so the best moments can be sequenced cleanly.
- **Dip-free audio assembly (`prep_audio.py`):** Trims and crossfades vocal verses into instrumental/piano finales with zero volume dips and safe headroom.
- **PyAV-safe Whisper sync (`extract_words.py`):** Pipes 16 kHz float32 PCM directly from FFmpeg into `faster-whisper`, eliminating PyAV version errors and supporting Turkish uppercase normalization (`i -> İ`).
- **Piano/drum onset detection (`detect_beats.py`):** Detects sharp RMS energy peaks with NumPy to lock zero-text instrumental cuts straight onto every note/chord hit.
- **Matte Difference-Blend typography (`render_invert_html.py`):** Uses `mix-blend-mode: difference` with CSS-grid-stacked glitch slices, optional tactical HUD target-lock reticles, zero cluttered title banners by default, and a social-safe `bottom: 92px` signature line.
- **Social compression & QA (`compress_social.py`, `qa_audit.py`):** Shrinks renders ~70% (`CRF 21`, `preset slow`, `+faststart`) and verifies audio headroom + 20-tile visual contact sheets.

## Quick Verification

```powershell
python -m unittest discover -s tests -v
```
