import os
import random
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import Game  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_static(name):

    with open(os.path.join(ROOT, "static", name), encoding="utf-8") as handle:
        return handle.read()


class FaceFrontendTests(unittest.TestCase):

    def setUp(self):
        self.js = read_static("app.js")

    def test_face_functions_defined(self):

        names = (
            "faceSvg", "faceSpec", "faceHtml", "clubColors", "dorsalOf",
            "radarSvg"
        )

        for name in names:
            self.assertIn("function " + name + "(", self.js)

    def test_face_variety_tables(self):

        skins = re.search(
            r"const FACE_SKINS = \[(.*?)\];", self.js, re.S
        ).group(1)
        self.assertGreaterEqual(len(re.findall(r"#[0-9a-f]{6}", skins)), 6)

        styles = re.search(
            r"const FACE_STYLES = \[(.*?)\];", self.js, re.S
        ).group(1)
        self.assertGreaterEqual(len(re.findall(r'"\w+"', styles)), 8)

        for style in ("bald", "buzz", "curly", "long", "mohawk", "pony"):
            self.assertIn('"' + style + '"', styles)

    def test_face_is_not_random(self):

        start = self.js.index("function faceSpec(")
        end = self.js.index("function faceBackHair(")

        self.assertNotIn("Math.random", self.js[start:end])
        section = self.js[self.js.index("// V22: CARAS"):]

        self.assertNotIn("Math.random", section)

    def test_no_absolute_api_urls(self):

        self.assertNotIn('"/api/', self.js)
        self.assertNotIn("'/api/", self.js)

    def test_style_has_v22_section(self):

        css = read_static("style.css")

        self.assertIn("V22: CARAS", css)
        self.assertIn(".dt-hero", css)


class DeterminismTests(unittest.TestCase):

    def test_player_view_is_stable_and_rng_untouched(self):

        game = Game(random.Random(22))
        player = game.players[0]

        state = game.rng.getstate()
        first = game.player_view(player, True)
        second = game.player_view(player, True)

        self.assertEqual(first, second)
        self.assertEqual(state, game.rng.getstate())

    def test_save_version_unchanged(self):

        import game as game_module

        self.assertEqual(game_module.SAVE_VERSION, 9)


if __name__ == "__main__":
    unittest.main()
