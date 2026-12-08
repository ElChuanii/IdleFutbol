import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import (  # noqa: E402
    ACHIEVEMENTS, LEGEND_LEVEL_GLORY, MAX_LEVEL, Game, xp_needed)


def fresh(seed=5):
    game = Game(rng=random.Random(seed))
    game.coins = 10 ** 12
    return game


def near_max(game, player):
    player["level_cap"] = MAX_LEVEL
    player["level"] = MAX_LEVEL - 1
    player["xp"] = xp_needed(MAX_LEVEL - 1) - 0.01
    player["trait"] = None


class LegendGloryTests(unittest.TestCase):

    def test_idle_xp_awards_once(self):
        game = fresh()
        p = game.players[0]
        near_max(game, p)
        g0 = game.gloria
        game.add_xp(p, xp_needed(MAX_LEVEL - 1) * 2)
        self.assertEqual(p["level"], MAX_LEVEL)
        self.assertEqual(game.gloria, g0 + LEGEND_LEVEL_GLORY)
        self.assertTrue(p["glory_200"])
        self.assertEqual(game.stats["legends_200"], 1)
        self.assertTrue(any("nivel 200" in m for m in game.messages))
        game.add_xp(p, 1000)
        self.assertEqual(game.gloria, g0 + LEGEND_LEVEL_GLORY)

    def test_train_once_and_max(self):
        for times in (1, "max"):
            game = fresh()
            p = game.players[0]
            near_max(game, p)
            g0 = game.gloria
            game.train(p["id"], times)
            self.assertEqual(p["level"], MAX_LEVEL)
            self.assertEqual(game.gloria, g0 + LEGEND_LEVEL_GLORY)
            game.train(p["id"], times)
            self.assertEqual(game.gloria, g0 + LEGEND_LEVEL_GLORY)

    def test_rng_untouched(self):
        game = fresh()
        p = game.players[0]
        near_max(game, p)
        state = game.rng.getstate()
        game.add_xp(p, xp_needed(MAX_LEVEL - 1) * 2)
        self.assertEqual(game.rng.getstate(), state)

    def test_flag_survives_save_and_idol(self):
        game = fresh()
        p = game.players[0]
        near_max(game, p)
        game.add_xp(p, xp_needed(MAX_LEVEL - 1) * 2)
        g1 = game.gloria
        loaded = Game.from_dict(game.to_dict(), rng=random.Random(1))
        lp = loaded.find_player(p["id"])
        self.assertTrue(lp.get("glory_200"))
        self.assertEqual(loaded.gloria, g1)
        loaded.add_xp(lp, 10)
        self.assertEqual(loaded.gloria, g1)
        # ídolo: vuelve a nivel 1, sube de nuevo a 200 y no cobra otra vez
        idol = dict(lp)
        loaded.keep_idol(idol)
        kept = loaded.find_player(idol["id"])
        self.assertTrue(kept.get("glory_200"))
        near_max(loaded, kept)
        loaded.add_xp(kept, xp_needed(MAX_LEVEL - 1) * 2)
        self.assertEqual(loaded.gloria, g1)

    def test_old_save_at_200_pays_on_next_xp(self):
        game = fresh()
        p = game.players[0]
        p["level_cap"] = MAX_LEVEL
        p["level"] = MAX_LEVEL
        g0 = game.gloria
        game.add_xp(p, 5)
        self.assertEqual(game.gloria, g0 + LEGEND_LEVEL_GLORY)

    def test_achievement(self):
        spec = next(a for a in ACHIEVEMENTS if a[0] == "leyendas")
        self.assertEqual(spec[4], (1, 3, 5))
        game = fresh()
        game.stats["legends_200"] = 5
        for _ in range(3):
            self.assertTrue(game.claim_achievement("leyendas"))
        self.assertGreater(game.gloria, 0)


if __name__ == "__main__":
    unittest.main()
