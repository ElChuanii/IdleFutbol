import os
import random
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crests import CLUB_CRESTS  # noqa: E402
from game import (  # noqa: E402
    Game, clean_crest, CREST_PATTERNS, CREST_EMBLEMS, CREST_RIBBONS,
    CREST_WREATHS, CREST_NAME_TEXTS, CREST_TOPPERS, CREST_BORDERS
)

BASE = {
    "shape": "classic", "pattern": 3, "primary": 0, "secondary": 10,
    "emblem": "initials"
}


def read_app():
    path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "static", "app.js"
    )

    with open(path, encoding="utf-8") as handle:
        return handle.read()


class CrestExtrasTests(unittest.TestCase):

    def test_option_counts(self):

        self.assertEqual(len(CREST_PATTERNS), 35)
        self.assertEqual(len(CREST_EMBLEMS), 28)
        self.assertEqual(len(CREST_RIBBONS), 5)
        self.assertEqual(len(CREST_WREATHS), 6)
        self.assertEqual(len(CREST_NAME_TEXTS), 6)
        self.assertEqual(len(CREST_TOPPERS), 6)
        self.assertEqual(len(CREST_BORDERS), 6)

    def test_every_non_default_value_is_accepted(self):

        for key, values, default in (
            ("ribbon_style", CREST_RIBBONS, "none"),
            ("wreath", CREST_WREATHS, "none"),
            ("name_text", CREST_NAME_TEXTS, "none"),
            ("topper", CREST_TOPPERS, "none"),
            ("border", CREST_BORDERS, "single")
        ):
            for value in values:
                clean = clean_crest(dict(BASE, **{key: value}))
                self.assertIsNotNone(clean, (key, value))

                if value == default or (
                    key == "ribbon_style" and value == "straight"
                ):
                    self.assertNotIn(key, clean)
                else:
                    self.assertEqual(clean[key], value)

    def test_straight_ribbon_is_the_old_boolean(self):

        self.assertEqual(
            clean_crest(dict(BASE, ribbon_style="straight")),
            dict(BASE, ribbon=True)
        )
        self.assertEqual(
            clean_crest(dict(BASE, ribbon=True)), dict(BASE, ribbon=True)
        )
        self.assertEqual(
            clean_crest(dict(BASE, ribbon=True, ribbon_style="curved")),
            dict(BASE, ribbon_style="curved")
        )
        self.assertEqual(
            clean_crest(dict(BASE, ribbon=True, ribbon_style="none")), BASE
        )

    def test_bad_values_are_rejected(self):

        for bad in (
            {"ribbon_style": "zigzag"}, {"ribbon_style": 1},
            {"wreath": "cactus"}, {"name_text": "spiral"},
            {"topper": "hat"}, {"border": "wavy"}, {"border": None},
            {"wreath_color": 24}, {"wreath_color": -1},
            {"wreath_color": True}, {"wreath_color": "3"},
            {"text": 5}, {"text": ["A"]},
            {"year": 1849}, {"year": 2027}, {"year": "1905"},
            {"year": True}, {"year": 1905.5}
        ):
            self.assertIsNone(clean_crest(dict(BASE, **bad)), bad)

    def test_wreath_color(self):

        self.assertEqual(
            clean_crest(dict(BASE, wreath="fern", wreath_color=3)),
            dict(BASE, wreath="fern", wreath_color=3)
        )
        # El dorado es el color por omisión y no se guarda
        self.assertEqual(
            clean_crest(dict(BASE, wreath="fern", wreath_color=15)),
            dict(BASE, wreath="fern")
        )

    def test_text_is_sanitized(self):

        def text(value):
            return clean_crest(dict(BASE, text=value)).get("text")

        self.assertEqual(text("  Los Pibes  "), "Los Pibes")
        self.assertEqual(text("A<b>&\"C"), "AbC")
        self.assertEqual(text("Ñandú 10"), "Ñandú 10")
        self.assertEqual(text("ABCDEFGHIJKLMNOP"), "ABCDEFGHIJKL")
        self.assertEqual(text("a    b"), "a b")
        self.assertIsNone(text(""))
        self.assertIsNone(text("<>!!"))
        self.assertIsNone(clean_crest(dict(BASE, text=None)).get("text"))

    def test_year_range(self):

        for year in (1850, 1905, 2026):
            self.assertEqual(
                clean_crest(dict(BASE, year=year))["year"], year
            )

        self.assertNotIn("year", clean_crest(dict(BASE, year=None)))

    def test_old_specs_still_valid_and_unchanged(self):

        old = dict(BASE, tertiary=5, stars=2, ribbon=True)
        self.assertEqual(clean_crest(old), old)

        for key, spec in CLUB_CRESTS.items():
            self.assertEqual(clean_crest(spec), spec, key)

    def test_real_clubs_with_a_year(self):

        self.assertEqual(CLUB_CRESTS[("UY", "Peñarol")]["year"], 1891)
        self.assertEqual(CLUB_CRESTS[("AR", "Boca Juniors")]["year"], 1905)

    def test_state_exposes_options(self):

        game = Game(rng=random.Random(5), now=1000.0)
        game.start_season()
        options = game.get_state(1000.0)["crest_options"]

        self.assertEqual(options["patterns"], 35)
        self.assertEqual(len(options["emblems"]), 28)
        self.assertEqual(options["ribbons"], list(CREST_RIBBONS))
        self.assertEqual(options["wreaths"], list(CREST_WREATHS))
        self.assertEqual(options["name_texts"], list(CREST_NAME_TEXTS))
        self.assertEqual(options["toppers"], list(CREST_TOPPERS))
        self.assertEqual(options["borders"], list(CREST_BORDERS))
        self.assertEqual(options["text_max"], 12)
        self.assertEqual(options["year_min"], 1850)
        self.assertEqual(options["year_max"], 2026)

    def test_customize_saves_new_keys(self):

        game = Game(rng=random.Random(5), now=1000.0)
        game.start_season()
        spec = dict(
            BASE, wreath="fern", name_text="diag_up", text="Potrero",
            year=1950, topper="crown", border="gold", ribbon_style="scroll"
        )
        ok, message = game.customize_club({"crest": spec})

        self.assertTrue(ok, message)
        self.assertEqual(game.club["crest"], spec)

    def test_auto_spec_stays_in_the_old_pool(self):

        source = read_app()

        self.assertIn("pattern: (h >>> 16) % 21,", source)
        self.assertIn("(h >>> 4) % CREST_AUTO_SHAPES.length", source)
        self.assertIn("(h >>> 20) % CREST_AUTO_EMBLEMS.length", source)

        match = re.search(
            r"const CREST_AUTO_EMBLEMS = \[(.*?)\];", source, re.S
        )
        names = re.findall(r'"(\w+)"', match.group(1))

        self.assertEqual(len(names), 19)

        for name in names:
            self.assertIn(name, CREST_EMBLEMS[:18])

    def test_every_pattern_and_emblem_is_drawn_and_labelled(self):

        source = read_app()
        labels = re.search(
            r"const CREST_PATTERN_LABELS = \[(.*?)\];", source, re.S
        )

        self.assertEqual(len(re.findall(r'"[^"]+"', labels.group(1))), 35)

        for kind in range(23, 35):
            self.assertIn("kind === %d" % kind, source)

        for emblem in CREST_EMBLEMS:
            self.assertRegex(source, r'\b%s: "' % emblem)

            if emblem not in ("initials", "none"):
                self.assertIn('kind === "%s"' % emblem, source)


if __name__ == "__main__":
    unittest.main()
