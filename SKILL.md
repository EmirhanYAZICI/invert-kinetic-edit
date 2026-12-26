---
name: invert-kinetic-edit
description: Difference-Blend Kinetic Typography (Invert-Text Velocity & HUD Lock) music edit skill. Turns raw aviation, defense, or action footage + a song into a beat-synced lyric edit where centered bold single-word lyrics sit directly over the subject using CSS mix-blend-mode:difference (auto-inverting against bright sky and dark fuselage), paired with pixel-glitch drop hits, tactical HUD target-lock reticles, dark vignette grading, and HyperFrames + FFmpeg rendering. Use when the user asks for an "invert text edit", "difference blend lyric edit", "uçağın önünde ters renkli şarkılı edit", "ilteris tarzı edit", or military velocity lyric edits.
---

# invert-kinetic-edit — Difference-Blend Kinetic Typography & Velocity Edit

Produces viral military/aviation music edits (**Difference-Blend Kinetic Typography** / **Invert-Text Velocity Edit**) without 3D/Blender renders — pure real footage, FFmpeg velocity montage, HyperFrames (`mix-blend-mode: difference` + GSAP), and beat-locked lyric sync.

## What Makes This Style Distinct

Unlike *Text Behind Subject* (rotoscope/luma masking where the aircraft hides the text), this style places **centered, single-word, wide geometric uppercase typography directly over the aircraft** using **`mix-blend-mode: difference`**:
- Over bright white/beige fuselage or bright sky -> letters automatically invert to **deep black / royal blue**.
- Over dark shadows, nose cone, or asphalt -> letters automatically invert to **crisp white / warm cream**.
- On heavy chorus drops -> letters fracture with **mosaic/slice glitch hits** while a **tactical HUD target-lock reticle** (`[  ]` + range counter) locks onto aerial shots.

## 5-Stage Pipeline

### Stage 1 — Scan Source Footage & Map Hero Moments
Generate timestamped contact sheets for every raw video in the folder to catalog hero shots (hangar/tail emblem, taxi, afterburner takeoff, aerial climb, formation flight alongside chase jet, HUD top-down shots, touchdown):
```powershell
ffmpeg -y -v error -i "<source.mp4>" -vf "fps=0.35,scale=320:180,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='%{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.7,tile=7x7" -frames:v 1 sheet.jpg
```
Always visually inspect `sheet.jpg` before writing the cut list. Prioritize:
- **Verse / Buildup (0.5s–1.3s rapid cuts):** Tight close-ups, nose/canopy pans, runway spool-up, ground rolling angles.
- **Pre-Drop Pause (0.4s–0.8s):** Menacing head-on backlit silhouette or runway brake-release right before the beat drops.
- **Chorus / Drop (1.5s–4.5s heroic holds):** Afterburner liftoff, top-down tactical HUD lock, high-altitude banking, and **chase-jet cockpit formation** shots.

### Stage 2 — Map Song Beats & Word Timestamps
1. Trim the song's strongest 20–45s section (verse buildup -> explosive chorus drop) to `song.wav` (`48 kHz` stereo PCM).
2. Extract word-level timestamps using `whisper-tr` (or `faster-whisper`) and verify/correct every lyric word manually so spelling matches the actual song 100%.
3. Eliminate gaps and overlaps between consecutive words: `word[i].e = word[i+1].s` (never leave blank frames during fast lyric flows).

### Stage 3 — Build Velocity & Gritty Tactical Base Montage (`scripts/build_velocity_montage.py`)
Write `montage_plan.json` mapping each beat cut to `(source_file, start_s, speed, zoom_mode, flash)` and render `base.mp4`:
```powershell
python scripts/build_velocity_montage.py montage_plan.json
```
Key visual grade applied automatically:
- Desaturated teal-shadow / warm-highlight tactical film look (`eq` + `colorbalance`).
- Heavy radial cinema vignette (`vignette=PI/4.5`).
- Subtle alternating push-in / pull-out zoom (`1.00 -> 1.07`) and 1-frame white impact flash on drop downbeats.

### Stage 4 — Generate Difference-Blend Typography + HUD Layer (`scripts/render_invert_html.py`)
Initialize a HyperFrames project, place `base.mp4`, `song.wav`, and a heavy wide geometric font (`Montserrat-Black.ttf` or `Inter-Black.ttf` — loaded via `@font-face`, never system font names) inside `assets/`, then generate `index.html`:
```powershell
npx hyperframes init proje --example blank --non-interactive
python scripts/render_invert_html.py invert_config.json
cd proje
npx hyperframes lint
npx hyperframes snapshot --at 1,4,8,12,15,20
```
Visually verify the snapshot contact sheet before final render:
- Confirm `mix-blend-mode: difference` is visibly inverting over the fuselage (dark letters on bright fuselage, bright letters on dark nose/background).
- Confirm no word overflows horizontally or collides with the signature watermark.
- Confirm HUD target-lock windows align cleanly with aerial shots.

Then render high quality:
```powershell
npx hyperframes render --quality high --output ..\out\final_edit.mp4
```

### Stage 5 — Audio Master & Frame-by-Frame QA
Verify loudness and clipping (`ffmpeg -i out/final_edit.mp4 -af volumedetect -f null -`).
- Target integrated music loudness: `-11` to `-14 LUFS`, peak `<= -0.5 dBTP` (apply `volume=-1.5dB` or `alimiter` if peak hits `0.0 dB`).
- Generate a 20-tile contact sheet from `out/final_edit.mp4` and inspect every tile for double-words, clipped margins, or stale cuts.

## References & Scripts
- [references/style-spec.md](references/style-spec.md) — Exact typography, `difference` blend mode, glitch shatter, HUD reticle, and tactical color-grade specs.
- `scripts/build_velocity_montage.py` — Multi-source beat-synced FFmpeg montage builder with velocity slow-mo and tactical grade.
- `scripts/render_invert_html.py` — HyperFrames HTML/GSAP generator with `mix-blend-mode: difference`, glitch shatter drops, HUD reticle, and outro emblem.
