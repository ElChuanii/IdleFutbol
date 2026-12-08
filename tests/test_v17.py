import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubs import NATIONAL_LEAGUES  # noqa: E402
from crests import CLUB_CRESTS, club_crest  # noqa: E402
from game import (  # noqa: E402
    Game, clean_crest, CREST_SHAPES, CREST_PATTERNS, CREST_EMBLEMS,
    CREST_COLOR_COUNT
)


class ClubCrestsTest(unittest.TestCase):

    def test_every_first_and_second_division_club_has_a_crest(self):

        for country, tiers in NATIONAL_LEAGUES.items():
            for division in (5, 6):
                for name in tiers[division]["clubs"]:
                    self.assertIn((country, name), CLUB_CRESTS)

    def test_all_specs_are_valid(self):

        for key, spec in CLUB_CRESTS.items():
            self.assertEqual(clean_crest(spec), spec, key)
            self.assertIn(spec["shape"], CREST_SHAPES)
            self.assertIn(spec["pattern"], CREST_PATTERNS)
            self.assertIn(spec["emblem"], CREST_EMBLEMS)
            self.assertLess(spec["primary"], CREST_COLOR_COUNT)
            self.assertNotEqual(spec["primary"], spec["secondary"])

    def test_spot_checks(self):

        penarol = CLUB_CRESTS[("UY", "Peñarol")]
        self.assertEqual({penarol["primary"], penarol["secondary"]}, {2, 11})
        self.assertEqual(penarol["pattern"], 1)

        boca = CLUB_CRESTS[("AR", "Boca Juniors")]
        self.assertEqual((boca["primary"], boca["secondary"]), (6, 2))
        self.assertEqual(boca["pattern"], 2)

        river = CLUB_CRESTS[("AR", "River Plate")]
        self.assertEqual((river["primary"], river["secondary"]), (21, 0))
        self.assertIn(river["pattern"], (3, 10))

        nacional = CLUB_CRESTS[("UY", "Nacional")]
        self.assertEqual(nacional["primary"], 21)
        self.assertEqual({nacional["secondary"], nacional["tertiary"]}, {6, 0})

    def test_name_fallback_and_ambiguity(self):

        self.assertEqual(
            club_crest("UY", "Liverpool"), CLUB_CRESTS[("UY", "Liverpool")]
        )
        self.assertEqual(
            club_crest("AR", "Liverpool"), CLUB_CRESTS[("ENG", "Liverpool")]
        )
        self.assertIsNone(club_crest("UY", "Club Inventado"))

    def test_state_includes_league_crests(self):

        game = Game(rng=random.Random(3), now=0.0)
        game.club["country"] = "UY"
        game.division = 5
        game.start_season()
        state = game.get_state(0.0)

        names = {t["name"] for t in game.league["teams"] if not t["is_player"]}
        self.assertTrue(names)
        self.assertTrue(names <= set(state["club_crests"]))
        self.assertNotIn(game.club_name, state["club_crests"])

    def test_clean_crest_new_keys(self):

        base = {
            "shape": "diamond", "pattern": 19, "primary": 3, "secondary": 4,
            "emblem": "wave"
        }
        ok = dict(base, tertiary=23, stars=5, ribbon=True)
        self.assertEqual(clean_crest(ok), ok)
        self.assertEqual(clean_crest(dict(base, tertiary=None)), base)

        for bad in (
            {"tertiary": 24}, {"tertiary": 3}, {"tertiary": "a"},
            {"stars": 6}, {"stars": -1}, {"stars": True},
            {"ribbon": 1}, {"shape": "cube"}, {"emblem": "skull"}
        ):
            self.assertIsNone(clean_crest(dict(base, **bad)), bad)

    def test_old_four_key_crest_still_valid(self):

        old = {
            "shape": "classic", "pattern": 3, "primary": 0, "secondary": 10,
            "emblem": "initials"
        }
        self.assertEqual(clean_crest(old), old)


if __name__ == "__main__":
    unittest.main()
