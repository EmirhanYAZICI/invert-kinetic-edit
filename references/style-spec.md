# Visual & Technical Style Spec — Difference-Blend Kinetic Edit

Derived from high-retention military aviation lyric edits (`16:9` 1280x720 / 1920x1080 or `9:16` 1080x1920, 30 fps).

## 1. Typography Contract

| Parameter | Value | Notes |
| --- | --- | --- |
| Font family | Heavy wide geometric grotesque (`Montserrat Black`, `Inter Black`, `Gotham Black`) | Loaded via `@font-face` from `assets/` |
| Casing | `UPPERCASE` | Single word per beat/syllable |
| Placement | Dead center (`50%`, `50%`) | Locked over the aircraft center mass |
| Blend mode | `mix-blend-mode: difference` | White `#FFFFFF` fill auto-inverts underlying RGB |
| Font size (16:9 1280px) | `110px – 155px` (auto-clamped to `<= 78%` frame width) | Larger punch on drop words (`145px – 175px`) |
| Font size (9:16 1080px) | `96px – 140px` (auto-clamped to `<= 82%` frame width) | Safe inside Reels/TikTok vertical margins |
| Letter spacing | `-0.02em` to `0.01em` | Tight, solid block feel |
| Entrance tween | `scale: 1.14 -> 1.0`, `opacity: 0 -> 1`, `0.07s`, `power4.out` | Crisp percussive snap; no slow fade-outs |

## 2. Word Visual Modes

1. **`invert` (Default Verse & Buildup):** Pure `#FFFFFF` text with `mix-blend-mode: difference` directly over the video track. No drop-shadow (shadows muddy the difference inversion).
2. **`glitch` (Chorus Drop Emphasis):** Duplicates the difference-blended word across 3 sliced horizontal bands with micro `x` jitter (`±8px`, `steps(4)`) and an optional mosaic displacement pass for 0.12s on beat impact.
3. **`hud_lock` (Aerial Target-Lock Segment):** Renders crisp white corner brackets (`220x160px` on 720p, scaled proportionally) centered on the aircraft with a ticking numeric range/lock readout (`38 -> 24`) above the top edge while `invert` words punch directly inside the brackets.

## 3. Tactical Color Grade & Vignette

Applied uniformly to `base.mp4` before text compositing so cuts across multiple source cameras look cohesive:
- Contrast & saturation: `eq=contrast=1.14:brightness=-0.03:saturation=0.88:gamma=0.95`
- Split-tone mood: slight cool shadows / warm mid-highlights via `colorbalance=rs=-0.03:gs=0.00:bs=0.04:rm=0.03:gm=0.01:bm=-0.02`
- Subtle crispness: `unsharp=3:3:0.45`
- Heavy tactical vignette: `vignette=PI/4.5`

## 4. Cut Cadence & Velocity Rules

- **Verse / Intro Buildup:** `0.50s – 1.05s` per shot (1–2 beats per cut). Alternate camera scale: close-up canopy -> rear twin-nozzle -> side roll -> runway line-up.
- **Drop Silence / Pre-Hit:** `0.45s – 0.70s` dark backlit or slow-motion hold right before the vocal drop.
- **Chorus Drop:** `1.50s – 4.50s` sustained heroic shots (afterburner rotation, aerial banking, HUD target-lock, chase-jet cockpit formation).
- **Outro (Final 1.2s–1.8s):** Fade video to dark (`brightness -> 0.18`), centered crisp white minimal emblem/badge fade-in, clean fade-out on audio tail.

## 5. Watermark & Clean Screen Policy

- Optional creator signature: small clean serif or wide-tracked sans at bottom center (`bottom: 4.5%`, `font-size: 18px`, `letter-spacing: 0.28em`, `rgba(255,255,255,0.72)`).
- Never render internal tool/skill names (`AI`, `SKILL`, `HYPERFRAMES`, `FFMPEG`, `REC`) anywhere on screen.
