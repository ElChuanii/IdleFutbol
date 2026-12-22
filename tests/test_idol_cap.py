import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import MAX_LEVEL, Game  # noqa: E402


def with_idol(division):
    game = Game(rng=random.Random(4))
    idol = dict(game.players[5])
    game.keep_idol(idol)
    game.division = division
    return game, game.find_player(idol["id"])


class IdolCapTests(unittest.TestCase):

    def test_no_unlock_below_top(self):
        game, idol = with_idol(2)
        cap = idol["level_cap"]
        self.assertEqual(game.unlock_idol_caps(), [])
        self.assertEqual(idol["level_cap"], cap)
        self.assertLess(cap, MAX_LEVEL)

    def test_unlock_in_liga_eterna_once(self):
        game, idol = with_idol(1)
        self.assertEqual(game.unlock_idol_caps(), [idol["name"]])
        self.assertEqual(idol["level_cap"], MAX_LEVEL)
        self.assertEqual(game.unlock_idol_caps(), [])
        self.assertTrue(any("ídolo eterno" in m for m in game.messages))

    def test_keeps_cap_after_relegation(self):
        game, idol = with_idol(1)
        game.unlock_idol_caps()
        game.division = 3
        loaded = Game.from_dict(game.to_dict())
        self.assertEqual(loaded.find_player(idol["id"])["level_cap"],
                         MAX_LEVEL)

    def test_normal_players_untouched(self):
        game, idol = with_idol(1)
        caps = {p["id"]: p["level_cap"] for p in game.all_players()
                if not p.get("eternal")}
        game.unlock_idol_caps()
        for p in game.all_players():
            if not p.get("eternal"):
                self.assertEqual(p["level_cap"], caps[p["id"]])

    def test_tick_unlocks(self):
        game, idol = with_idol(1)
        game.tick(game.last_tick + 1)
        self.assertEqual(idol["level_cap"], MAX_LEVEL)


if __name__ == "__main__":
    unittest.main()
