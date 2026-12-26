# Visual & Technical Style Spec — Difference-Blend Kinetic Edit

Derived from high-retention military aviation lyric edits (`16:9` 1920x1080 / 1280x720 or `9:16` 1080x1920, 30 fps).

## 1. Typography Contract

| Parameter | Value | Notes |
| --- | --- | --- |
| Font family | Heavy wide geometric grotesque (`Montserrat Black`, `Inter Black`) | Loaded via `@font-face` from `assets/` |
| Casing | `UPPERCASE` (Turkish-aware `i -> İ`, `ı -> I`) | Single word per Whisper timestamp slot |
| Placement | Dead center (`50%`, `50%`) | Locked over subject center mass |
| Blend mode | `mix-blend-mode: difference` | White `#FFFFFF` fill auto-inverts underlying RGB |
| Font size (1080p) | `124px – 132px` normal (`~11.8% H`), `155px – 165px` emphasis (`~15.0% H`), clamped `<= 62%` width | Compact subject-visible scale so aircraft silhouette/wings stay clearly readable behind/around text; zero neon/gold glow |
| Entrance tween | `scale: 1.06–1.10 -> 1.0`, `opacity: 0 -> 1`, `0.07s`, `power4.out` | Crisp percussive snap without swallowing the subject on beat 1 |

## 2. Word Visual Modes & Zero-Text Instrumental Sections

1. **`invert` (Default Verse):** Pure `#FFFFFF` text with `mix-blend-mode: difference` directly over the video track.
2. **`glitch` (Drop / Keyword Hit):** Stacks 3 horizontal slices (`clip-path: inset(...)`) inside a CSS Grid (`grid-area: 1 / 1`) so GSAP horizontal jitter (`±14px -> 0`, `steps(4)`) never fights centering.
3. **`hud_lock` (Aerial Target-Lock Segment):** Crisp white corner brackets (`[  ]`) centered on the aircraft with a ticking numeric range/lock readout (`38 -> 24`) above the top bar.
4. **Pure Instrumental / Piano Staccato Sections:** Render **ZERO text** on screen; lock rapid velocity cuts directly to NumPy-detected RMS onset peaks (`0.4s – 1.7s` cadence) so the footage breathes and slams on every musical chord.

## 3. Tactical Color Grade & Vignette

Applied uniformly to `base.mp4` before text compositing so cuts across multiple source cameras feel cohesive:
- Contrast & saturation: `eq=contrast=1.14:brightness=-0.03:saturation=0.88:gamma=0.95`
- Split-tone mood: `colorbalance=rs=-0.03:gs=0.00:bs=0.04:rm=0.03:gm=0.01:bm=-0.02`
- Subtle crispness: `unsharp=3:3:0.45`
- Heavy tactical vignette: `vignette=PI/4.5`

## 4. Clean Screen & Signature Safe Zone

- **Zero Clutter Default:** Do **not** add title banners (`KAAN-1`, `TEST 02`, `MİLLİ MUHARİP UÇAK`), shiny/gold text, cinema bars, or closing title screens unless explicitly asked.
- **Signature Safe Zone:** Single-line lowercase signature (`biyikliteknisyen | edit byemir__`) at **`bottom: 92px` (`8.5%` on 1080p)**, `22px`, `letter-spacing: 0.16em`, `white-space: nowrap`, `rgba(255,255,255,0.82)` — clears Instagram/Reels bottom UI without touching the subject.
- Never render internal tool/skill names (`AI`, `SKILL`, `HYPERFRAMES`, `FFMPEG`, `REC`) anywhere on screen.

## 5. Social Delivery & Compression Targets

- Master render: `1920x1080`, `30 fps`, HyperFrames `--quality high` (`~110-125 MB` for 45–53s).
- Social compact master (`compress_social.py`): `H.264 High`, `level 4.1`, `preset slow`, `CRF 21`, `maxrate 7500k`, `bufsize 15000k`, `yuv420p`, `+faststart`, `AAC 192k 48 kHz` -> **`~30–40 MB`** (visually indistinguishable, optimal for Instagram/Reels upload).
- Audio headroom: `max_volume <= -1.0 dB` (zero clipping), `mean_volume` `-13` to `-17 dB`.
