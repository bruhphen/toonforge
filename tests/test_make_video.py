"""Run with:  python -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from make_video import draw_caption, gradient, hex_to_rgb, scene_base


class TestHelpers(unittest.TestCase):
    def test_hex_to_rgb(self):
        self.assertEqual(hex_to_rgb("#ff8000"), (255, 128, 0))
        self.assertEqual(hex_to_rgb("000000"), (0, 0, 0))

    def test_gradient_size_and_endpoints(self):
        img = gradient(100, 200, "#000000", "#ffffff")
        self.assertEqual(img.size, (100, 200))
        self.assertEqual(img.getpixel((50, 0)), (0, 0, 0))
        self.assertEqual(img.getpixel((50, 199)), (255, 255, 255))

    def test_scene_base_oversized_for_zoom(self):
        base = scene_base({"colors": ["#111111", "#222222"]}, 1080, 1920)
        self.assertGreater(base.width, 1080)
        self.assertGreater(base.height, 1920)

    def test_caption_draws_without_error(self):
        img = gradient(540, 960, "#141e30", "#35577d")
        out = draw_caption(img, "Hello world, this is a test caption")
        self.assertEqual(out.size, (540, 960))


if __name__ == "__main__":
    unittest.main()
