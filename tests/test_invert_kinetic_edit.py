"""Unit tests for invert-kinetic-edit skill scripts."""
import os
import sys
import unittest

SCRIPTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.path.insert(0, SCRIPTS_DIR)

import extract_words  # noqa: E402
import render_invert_html  # noqa: E402


class TestInvertKineticEdit(unittest.TestCase):
    def test_turkish_uppercase(self) -> None:
        self.assertEqual(extract_words.tr_upper("tabii göremez"), "TABİİ GÖREMEZ")
        self.assertEqual(extract_words.tr_upper("yandık ışık"), "YANDIK IŞIK")

    def test_normalize_word_slots_removes_overlaps_and_micro_gaps(self) -> None:
        words = [
            {"w": "A", "s": 0.0, "e": 0.52},
            {"w": "B", "s": 0.50, "e": 0.90},
            {"w": "C", "s": 0.98, "e": 1.40},
            {"w": "D", "s": 2.00, "e": 2.50},
        ]
        norm = extract_words.normalize_word_slots(words, max_gap_bridge=0.14)
        self.assertEqual(norm[0]["e"], 0.50)   # overlap trimmed
        self.assertEqual(norm[1]["e"], 0.98)   # 0.08s gap bridged
        self.assertEqual(norm[2]["e"], 1.40)   # 0.60s real pause preserved

    def test_clamp_font_size_prevents_horizontal_overflow(self) -> None:
        short_fs = render_invert_html.clamp_font_size("GO", 1920, 162)
        long_fs = render_invert_html.clamp_font_size("OVERDRIVE", 1920, 162)
        self.assertEqual(short_fs, 162)
        self.assertLessEqual(long_fs * len("OVERDRIVE") * 0.68, 1920 * 0.62 + 5)

    def test_build_html_uses_css_grid_for_glitch_and_safe_signature(self) -> None:
        cfg = {
            "project": "tmp_proj",
            "width": 1920,
            "height": 1080,
            "fps": 30,
            "duration": 10.0,
            "base": "assets/base.mp4",
            "song": "assets/song.wav",
            "font": "assets/Montserrat-Black.ttf",
            "signature": "biyikliteknisyen | edit byemir__",
            "sig_bottom_px": 92,
            "telemetry": [],
            "hud_windows": [{"s": 4.0, "e": 6.0, "start_num": 38, "end_num": 24}],
            "words": [
                {"w": "YOKTUR", "s": 0.5, "e": 1.2, "mode": "glitch", "emph": True},
                {"w": "TABİİ", "s": 1.2, "e": 1.9, "mode": "invert"},
            ],
        }
        doc = render_invert_html.build_html(cfg)
        self.assertIn("mix-blend-mode: difference;", doc)
        self.assertIn("grid-area: 1 / 1;", doc)
        self.assertIn("bottom: 92px;", doc)
        self.assertIn("font-size:162px", doc)
        self.assertIn("font-size:127px", doc)
        self.assertIn("biyikliteknisyen | edit byemir__", doc)
        self.assertNotIn('id="hud-ambient"', doc)
        self.assertNotIn('id="outro"', doc)


if __name__ == "__main__":
    unittest.main()
