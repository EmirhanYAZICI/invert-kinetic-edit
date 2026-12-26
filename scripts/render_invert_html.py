"""Generate a HyperFrames index.html for Difference-Blend Kinetic Typography edits.

Usage:
    python render_invert_html.py <config.json>

Config schema:
{
  "project": "proje",
  "width": 1280,
  "height": 720,
  "fps": 30,
  "duration": 24.0,
  "base": "assets/base.mp4",
  "song": "assets/song.wav",
  "font": "assets/Montserrat-Black.ttf",
  "signature": "biyikliteknisyen",
  "words": [
    {"w": "EVERYTHING", "s": 0.05, "e": 0.45, "mode": "invert"},
    {"w": "GO", "s": 7.50, "e": 8.05, "mode": "glitch", "emph": true}
  ],
  "hud_windows": [
    {"s": 13.3, "e": 16.4, "start_num": 38, "end_num": 24}
  ],
  "telemetry": ["128540883", "TUS-A001"],
  "outro": {"s": 22.0, "e": 24.0, "title": "KAAN", "subtitle": "BLOCK 01"}
}
"""
import html
import json
import os
import sys


def clamp_font_size(word: str, width: int, base_size: int, max_ratio: float = 0.62) -> int:
    # Wide geometric uppercase glyphs average ~0.68em width; 62% max width keeps subject visible
    est_width_per_px = max(1, len(word)) * 0.68
    max_by_width = int((width * max_ratio) / est_width_per_px)
    return max(38, min(base_size, max_by_width))


def build_html(cfg: dict) -> str:
    W = int(cfg.get("width", 1280))
    H = int(cfg.get("height", 720))
    FPS = int(cfg.get("fps", 30))
    DUR = float(cfg["duration"])
    # Subject-visible scale: compact enough that aircraft wings/canopy remain clearly visible
    base_size_normal = int(cfg.get("font_size", round(min(W, H) * 0.118)))
    base_size_emph = int(cfg.get("emph_size", round(min(W, H) * 0.150)))

    clips = []
    tweens = []

    # Optional subtle floating tactical telemetry overlays
    telemetry_items = cfg.get("telemetry", [])
    if telemetry_items:
        t_left = html.escape(str(telemetry_items[0]))
        t_right = html.escape(str(telemetry_items[1])) if len(telemetry_items) > 1 else ""
        clips.append(
            f'<div id="hud-ambient" class="clip ambient-hud" data-start="0" '
            f'data-duration="{round(DUR, 3)}" data-track-index="1">'
            f'<span class="tele-l">{t_left}</span>'
            f'<span class="tele-r">{t_right}</span>'
            f'<span class="chev-r">&#8250;</span>'
            f"</div>"
        )

    # Tactical HUD Target-Lock Reticle windows
    for idx, hw in enumerate(cfg.get("hud_windows", [])):
        s = float(hw["s"])
        e = float(hw["e"])
        n0 = int(hw.get("start_num", 38))
        n1 = int(hw.get("end_num", 24))
        steps = max(2, int(round((e - s) * 2)))
        step_dur = (e - s) / steps
        for k in range(steps):
            val = int(round(n0 + (n1 - n0) * (k / max(1, steps - 1))))
            ks = s + k * step_dur
            kd = step_dur + 0.02
            hid = f"hud{idx}_{k}"
            clips.append(
                f'<div id="{hid}" class="clip hud-wrap" data-start="{round(ks, 3)}" '
                f'data-duration="{round(kd, 3)}" data-track-index="4">'
                f'<div class="reticle">'
                f'<div class="ret-top"><span class="ret-num">{val}</span><div class="ret-bar"></div></div>'
                f'<span class="c tl"></span><span class="c tr"></span>'
                f'<span class="c bl"></span><span class="c br"></span>'
                f"</div></div>"
            )

    # Single-word Difference-Blend Kinetic Typography
    words = cfg.get("words", [])
    for i, item in enumerate(words):
        raw_w = str(item["w"]).strip().upper()
        if not raw_w:
            continue
        s = float(item["s"])
        e = float(item["e"])
        if e <= s:
            continue
        dur = max(0.06, e - s)
        mode = item.get("mode", "invert")
        emph = bool(item.get("emph", False))
        tr = 2 if i % 2 == 0 else 3
        wid = f"w{i:03d}"
        esc = html.escape(raw_w)
        fs = clamp_font_size(raw_w, W, base_size_emph if emph else base_size_normal)

        if mode == "glitch":
            inner = (
                f'<div class="word-stage diff-layer">'
                f'<span class="w-slice s1" style="font-size:{fs}px">{esc}</span>'
                f'<span class="w-slice s2" style="font-size:{fs}px">{esc}</span>'
                f'<span class="w-slice s3" style="font-size:{fs}px">{esc}</span>'
                f"</div>"
            )
            clips.append(
                f'<div id="{wid}" class="clip tx diff-clip" data-start="{round(s, 3)}" '
                f'data-duration="{round(dur, 3)}" data-track-index="{tr}">{inner}</div>'
            )
            tweens.append(
                f'tl.fromTo("#{wid} .word-stage", {{scale:1.10,opacity:0}}, '
                f'{{scale:1,opacity:1,duration:0.07,ease:"power4.out"}}, {round(s, 3)});'
            )
            tweens.append(
                f'tl.fromTo("#{wid} .s1", {{x:-10}}, {{x:0,duration:{round(min(0.15, dur), 3)},ease:"steps(4)"}}, {round(s, 3)});'
            )
            tweens.append(
                f'tl.fromTo("#{wid} .s3", {{x:10}}, {{x:0,duration:{round(min(0.15, dur), 3)},ease:"steps(4)"}}, {round(s, 3)});'
            )
        else:
            inner = (
                f'<div class="word-stage diff-layer">'
                f'<span class="w-main" style="font-size:{fs}px">{esc}</span>'
                f"</div>"
            )
            clips.append(
                f'<div id="{wid}" class="clip tx diff-clip" data-start="{round(s, 3)}" '
                f'data-duration="{round(dur, 3)}" data-track-index="{tr}">{inner}</div>'
            )
            s0 = 1.09 if emph else 1.06
            tweens.append(
                f'tl.fromTo("#{wid} .w-main", {{scale:{s0},opacity:0}}, '
                f'{{scale:1,opacity:1,duration:0.07,ease:"power4.out"}}, {round(s, 3)});'
            )
            if dur > 0.16:
                tweens.append(
                    f'tl.to("#{wid} .w-main", {{scale:1.03,duration:{round(dur - 0.08, 3)},ease:"none"}}, {round(s + 0.08, 3)});'
                )

    # Optional Outro Card / Emblem fade
    outro = cfg.get("outro")
    if outro:
        os_t = float(outro["s"])
        oe_t = float(outro["e"])
        od = max(0.3, oe_t - os_t)
        otitle = html.escape(str(outro.get("title", "")))
        osub = html.escape(str(outro.get("subtitle", "")))
        clips.append(
            f'<div id="outro" class="clip outro-wrap" data-start="{round(os_t, 3)}" '
            f'data-duration="{round(od, 3)}" data-track-index="8">'
            f'<div class="outro-veil"></div>'
            f'<div class="outro-box">'
            f'<div class="outro-title">{otitle}</div>'
            f'<div class="outro-sub">{osub}</div>'
            f"</div></div>"
        )
        tweens.append(
            f'tl.fromTo("#outro .outro-veil", {{opacity:0}}, {{opacity:0.78,duration:{round(min(0.8, od * 0.6), 3)},ease:"power2.out"}}, {round(os_t, 3)});'
        )
        tweens.append(
            f'tl.fromTo("#outro .outro-box", {{opacity:0,scale:0.94}}, {{opacity:1,scale:1,duration:{round(min(0.6, od * 0.5), 3)},ease:"power3.out"}}, {round(os_t + 0.1, 3)});'
        )

    # Optional subtle bottom-center signature
    sig = cfg.get("signature", "").strip()
    if sig:
        clips.append(
            f'<div id="sig" class="clip sig-wrap" data-start="0" '
            f'data-duration="{round(DUR, 3)}" data-track-index="9">'
            f'<span class="sig-text">{html.escape(sig)}</span></div>'
        )

    ret_w = int(round(min(W, H) * 0.34))
    ret_h = int(round(min(W, H) * 0.25))
    sig_fs = int(cfg.get("sig_size", max(16, int(round(min(W, H) * 0.0204)))))
    sig_bottom = int(cfg.get("sig_bottom_px", int(round(H * 0.085))))

    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>Invert Kinetic Edit</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
  @font-face {{
    font-family: "KineticSans";
    src: url("{cfg["font"]}") format("truetype");
    font-weight: 900;
    font-display: block;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: #000; }}
  #root {{
    position: relative;
    width: {W}px;
    height: {H}px;
    overflow: hidden;
    background: #000;
    font-family: "KineticSans", sans-serif;
  }}
  #base {{
    position: absolute;
    inset: 0;
    width: {W}px;
    height: {H}px;
    object-fit: cover;
  }}
  .tx {{
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    pointer-events: none;
  }}
  .diff-clip {{
    mix-blend-mode: difference;
  }}
  .word-stage {{
    position: relative;
    display: grid;
    place-items: center;
  }}
  .w-main, .w-slice {{
    grid-area: 1 / 1;
    display: block;
    color: #ffffff;
    font-weight: 900;
    letter-spacing: -0.015em;
    line-height: 0.92;
    white-space: nowrap;
    user-select: none;
  }}
  .w-slice.s1 {{ clip-path: inset(0 0 66% 0); }}
  .w-slice.s2 {{ clip-path: inset(33% 0 33% 0); }}
  .w-slice.s3 {{ clip-path: inset(66% 0 0 0); }}

  /* Tactical HUD Target-Lock Reticle */
  .hud-wrap {{
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    pointer-events: none;
  }}
  .reticle {{
    position: relative;
    width: {ret_w}px;
    height: {ret_h}px;
  }}
  .ret-top {{
    position: absolute;
    top: -36px;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
  }}
  .ret-num {{
    color: rgba(255,255,255,0.88);
    font-size: 16px;
    letter-spacing: 0.14em;
    font-weight: 700;
  }}
  .ret-bar {{
    width: {int(ret_w * 0.72)}px;
    height: 2px;
    background: rgba(255,255,255,0.65);
  }}
  .reticle .c {{
    position: absolute;
    width: 24px;
    height: 24px;
    border-color: rgba(255,255,255,0.92);
    border-style: solid;
    border-width: 0;
  }}
  .reticle .tl {{ top: 0; left: 0; border-top-width: 3px; border-left-width: 3px; }}
  .reticle .tr {{ top: 0; right: 0; border-top-width: 3px; border-right-width: 3px; }}
  .reticle .bl {{ bottom: 0; left: 0; border-bottom-width: 3px; border-left-width: 3px; }}
  .reticle .br {{ bottom: 0; right: 0; border-bottom-width: 3px; border-right-width: 3px; }}

  /* Subtle Ambient Telemetry */
  .ambient-hud {{
    position: absolute;
    inset: 0;
    pointer-events: none;
  }}
  .tele-l {{
    position: absolute;
    left: 14%;
    bottom: 22%;
    color: rgba(255,255,255,0.16);
    font-size: 16px;
    letter-spacing: 0.14em;
  }}
  .tele-r {{
    position: absolute;
    right: 14%;
    bottom: 22%;
    color: rgba(255,255,255,0.16);
    font-size: 16px;
    letter-spacing: 0.14em;
  }}
  .chev-r {{
    position: absolute;
    right: 17%;
    top: 47%;
    color: rgba(255,255,255,0.22);
    font-size: 38px;
    font-weight: 400;
  }}

  /* Outro */
  .outro-wrap {{
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    pointer-events: none;
  }}
  .outro-veil {{
    position: absolute;
    inset: 0;
    background: #000;
  }}
  .outro-box {{
    position: relative;
    z-index: 2;
    text-align: center;
    color: rgba(255,255,255,0.92);
  }}
  .outro-title {{
    font-size: {int(round(min(W, H) * 0.085))}px;
    letter-spacing: 0.28em;
    padding-left: 0.28em;
  }}
  .outro-sub {{
    margin-top: 10px;
    font-size: {int(round(min(W, H) * 0.026))}px;
    letter-spacing: 0.36em;
    padding-left: 0.36em;
    color: rgba(255,255,255,0.58);
  }}

  /* Signature */
  .sig-wrap {{
    position: absolute;
    inset: 0;
    pointer-events: none;
  }}
  .sig-text {{
    position: absolute;
    left: 50%;
    bottom: {sig_bottom}px;
    transform: translateX(-50%);
    color: rgba(255,255,255,0.82);
    font-size: {sig_fs}px;
    letter-spacing: 0.16em;
    white-space: nowrap;
    text-transform: lowercase;
    text-shadow: 0 2px 12px rgba(0,0,0,0.92);
  }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-width="{W}" data-height="{H}" data-duration="{round(DUR, 3)}" data-fps="{FPS}">
  <video id="base" src="{cfg["base"]}" data-start="0" data-duration="{round(DUR, 3)}" data-track-index="0" muted playsinline></video>
  <audio id="song" src="{cfg["song"]}" data-start="0" data-duration="{round(DUR, 3)}" data-track-index="11" data-volume="1"></audio>
{chr(10).join("  " + c for c in clips)}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join("  " + t for t in tweens)}
  window.__timelines["main"] = tl;
</script>
</body>
</html>
"""


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python render_invert_html.py <config.json>")
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        cfg = json.load(fh)
    proj = cfg["project"]
    os.makedirs(proj, exist_ok=True)
    out_path = os.path.join(proj, "index.html")
    html_text = build_html(cfg)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(html_text)
    print(f"Wrote {out_path} ({len(cfg.get('words', []))} words, {len(cfg.get('hud_windows', []))} HUD windows)")


if __name__ == "__main__":
    main()
