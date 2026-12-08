import os
import random
import sys
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import (  # noqa: E402
    TEAM_STRENGTH_GLORY, TEAM_STRENGTH_GOAL, Game)


def fresh(seed=5):
    game = Game(rng=random.Random(seed))
    game.coins = 10 ** 12
    return game


def power(strength):
    return {"offense": strength, "defense": strength, "strength": strength}


class StrengthGloryTests(unittest.TestCase):

    def test_no_award_below_goal(self):
        game = fresh()
        g0 = game.gloria
        self.assertFalse(game.check_strength_glory())
        self.assertEqual(game.gloria, g0)

    def test_award_once_per_era(self):
        game = fresh()
        g0 = game.gloria

        with mock.patch.object(
            Game, "team_power", return_value=power(TEAM_STRENGTH_GOAL)
        ):
            self.assertTrue(game.check_strength_glory())
            self.assertFalse(game.check_strength_glory())

        self.assertEqual(game.gloria, g0 + TEAM_STRENGTH_GLORY)
        self.assertEqual(game.strength_glory_era, game.era)
        self.assertTrue(
            any("Equipo de leyenda" in m for m in game.messages)
        )

        game.era += 1

        with mock.patch.object(
            Game, "team_power", return_value=power(TEAM_STRENGTH_GOAL + 3)
        ):
            self.assertTrue(game.check_strength_glory())

        self.assertEqual(game.gloria, g0 + 2 * TEAM_STRENGTH_GLORY)

    def test_rounding_counts_displayed_value(self):
        game = fresh()

        with mock.patch.object(
            Game, "team_power", return_value=power(199.96)
        ):
            self.assertTrue(game.check_strength_glory())

        game = fresh()

        with mock.patch.object(
            Game, "team_power", return_value=power(199.9)
        ):
            self.assertFalse(game.check_strength_glory())

    def test_tick_checks(self):
        game = fresh()
        g0 = game.gloria

        with mock.patch.object(
            Game, "team_power", return_value=power(TEAM_STRENGTH_GOAL)
        ):
            game.tick(time.time())

        self.assertEqual(game.gloria, g0 + TEAM_STRENGTH_GLORY)

    def test_save_round_trip(self):
        game = fresh()

        with mock.patch.object(
            Game, "team_power", return_value=power(TEAM_STRENGTH_GOAL)
        ):
            game.check_strength_glory()

        loaded = Game.from_dict(game.to_dict())
        self.assertEqual(loaded.strength_glory_era, game.era)

        data = game.to_dict()
        del data["strength_glory_era"]
        self.assertEqual(Game.from_dict(data).strength_glory_era, 0)

    def test_rng_untouched(self):
        game = fresh()
        state = game.rng.getstate()

        with mock.patch.object(
            Game, "team_power", return_value=power(TEAM_STRENGTH_GOAL)
        ):
            game.check_strength_glory()

        self.assertEqual(game.rng.getstate(), state)


if __name__ == "__main__":
    unittest.main()
