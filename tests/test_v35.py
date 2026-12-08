import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import MAX_LEVEL, OVR_MAX, Game  # noqa: E402


def legend(game, position, age=22):
    player = game.players[0]
    player["position"] = position
    player["talent"] = 1.3
    player["level"] = player["level_cap"] = MAX_LEVEL
    player["age"] = age
    player["trait"] = None
    return player


class LegendStatsTests(unittest.TestCase):

    def test_every_position_reaches_200(self):
        game = Game(rng=random.Random(3))

        for position in ("ARQ", "DEF", "MED", "DEL"):
            stats = game.player_stats(legend(game, position))
            self.assertEqual(stats["ataque"], OVR_MAX)
            self.assertEqual(stats["defensa"], OVR_MAX)
            self.assertEqual(stats["fisico"], OVR_MAX)
            self.assertEqual(stats["overall"], float(OVR_MAX))

    def test_below_max_level_unchanged(self):
        game = Game(rng=random.Random(3))
        player = legend(game, "DEF")
        player["level"] = MAX_LEVEL - 1
        self.assertLess(game.player_stats(player)["ataque"], OVR_MAX)

    def test_age_still_declines(self):
        game = Game(rng=random.Random(3))
        player = legend(game, "DEF", age=36)
        stats = game.player_stats(player)
        self.assertLess(stats["overall"], OVR_MAX)
        self.assertEqual(stats["ataque"], stats["defensa"])


if __name__ == "__main__":
    unittest.main()
