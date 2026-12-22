import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import Game, never_retires  # noqa: E402


def with_star(seed=3):
    game = Game(rng=random.Random(seed))
    game.division = 1
    game.coins = 10 ** 15
    for _ in range(40000):
        if game.generate_real_player("DEL", game.next_offer_id):
            offer = game.generate_offer("DEL")
            game.market.append(offer)
            before = {p["id"] for p in game.all_players()}
            game.buy_player(offer["id"])
            star = [p for p in game.all_players() if p["id"] not in before]
            return game, star[0]
        game.next_offer_id += 1
    raise AssertionError("no star")


class StarsNeverRetireTests(unittest.TestCase):

    def test_bought_star_has_no_retire_age(self):
        game, star = with_star()
        self.assertIsNone(star["retire_age"])
        self.assertTrue(never_retires(star))
        view = game.player_view(star, False)
        self.assertTrue(view["never_retires"])
        self.assertIsNone(view["retires_in"])

    def test_never_retires_and_no_decline(self):
        game, star = with_star()
        base = game.player_stats(star)["overall"]
        star["age"] = 60
        self.assertFalse(game.due_to_retire(star))
        self.assertNotIn(star["name"], game.retire_players())
        self.assertIsNotNone(game.find_player(star["id"]))
        self.assertEqual(game.player_stats(star)["overall"], base)
        self.assertNotIn(star["id"], [r["id"] for r in game.retiring_view()])

    def test_old_save_star_is_fixed_on_load(self):
        game, star = with_star()
        star["retire_age"] = 36
        star["age"] = 70
        loaded = Game.from_dict(game.to_dict())
        kept = loaded.find_player(star["id"])
        self.assertIsNone(kept["retire_age"])
        self.assertEqual(kept["age"], 70)

    def test_normal_players_unchanged(self):
        game = Game(rng=random.Random(3))
        player = game.players[0]
        self.assertFalse(never_retires(player))
        data = game.to_dict()
        data["players"][0]["age"] = 50
        with self.assertRaises(ValueError):
            Game.from_dict(data)


if __name__ == "__main__":
    unittest.main()
