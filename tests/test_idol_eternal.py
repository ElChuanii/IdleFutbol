import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import IDOL_AGE, Game  # noqa: E402


def with_idol(age=33):
    game = Game(rng=random.Random(4))
    idol = dict(game.players[5])
    idol["age"] = age
    idol["level"] = 80
    game.keep_idol(idol)
    return game, game.find_player(idol["id"])


class EternalIdolTests(unittest.TestCase):

    def test_reborn_at_14(self):
        game, idol = with_idol()
        self.assertEqual(idol["age"], IDOL_AGE)
        self.assertTrue(idol["eternal"])
        self.assertIsNone(idol["retire_age"])
        self.assertEqual(idol["level"], 1)

    def test_never_retires(self):
        game, idol = with_idol()
        idol["age"] = 70
        self.assertFalse(game.due_to_retire(idol))
        self.assertNotIn(idol["name"], game.retire_players())
        self.assertIs(game.find_player(idol["id"]), idol)
        self.assertEqual(game.retiring_view(), [
            r for r in game.retiring_view() if r["id"] != idol["id"]
        ])

    def test_no_age_decline(self):
        game, idol = with_idol()
        base = game.player_stats(idol)["overall"]
        idol["age"] = 60
        self.assertEqual(game.player_stats(idol)["overall"], base)
        view = game.player_view(idol, True)
        self.assertTrue(view["eternal"])
        self.assertFalse(view["declining"])

    def test_save_round_trip_old_ages(self):
        game, idol = with_idol()
        for age in (IDOL_AGE, 15, 50, 120):
            idol["age"] = age
            loaded = Game.from_dict(game.to_dict())
            kept = loaded.find_player(idol["id"])
            self.assertEqual(kept["age"], age)
            self.assertTrue(kept["eternal"])
            self.assertIsNone(kept["retire_age"])

    def test_normal_player_still_validated(self):
        game, idol = with_idol()
        data = game.to_dict()
        data["players"][0]["age"] = 14
        with self.assertRaises(ValueError):
            Game.from_dict(data)


if __name__ == "__main__":
    unittest.main()
