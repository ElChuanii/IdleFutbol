import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import MARKET_REFRESH_MATCHES, MARKET_SIZE, Game  # noqa: E402


def game_with_market():
    game = Game(rng=random.Random(9))
    game.refresh_market()
    game.market_matches_left = 3
    return game


class MarketRerollTests(unittest.TestCase):

    def test_reroll_pays_and_renews(self):
        game = game_with_market()
        cost = game.market_reroll_cost()
        game.coins = cost + 5
        old = [o["id"] for o in game.market]
        self.assertTrue(game.reroll_market())
        self.assertEqual(game.coins, 5)
        self.assertEqual(len(game.market), MARKET_SIZE)
        self.assertFalse(set(old) & {o["id"] for o in game.market})
        self.assertEqual(game.market_matches_left, MARKET_REFRESH_MATCHES)

    def test_frozen_stay(self):
        game = game_with_market()
        game.coins = 10 ** 9
        keep = game.market[0]
        keep["frozen"] = True
        self.assertTrue(game.reroll_market())
        self.assertIn(keep, game.market)

    def test_not_enough_coins(self):
        game = game_with_market()
        game.coins = game.market_reroll_cost() - 1
        old = list(game.market)
        self.assertFalse(game.reroll_market())
        self.assertEqual(game.market, old)

    def test_all_frozen_refused(self):
        game = game_with_market()
        game.coins = 10 ** 9
        for offer in game.market:
            offer["frozen"] = True
        coins = game.coins
        self.assertFalse(game.reroll_market())
        self.assertEqual(game.coins, coins)

    def test_cost_in_state(self):
        game = game_with_market()
        state = game.get_state(game.last_tick)
        self.assertEqual(state["market"]["reroll_cost"],
                         game.market_reroll_cost())

    def test_route(self):
        import app
        app.app.config["TESTING"] = True
        self.assertIn("market_reroll", app.app.view_functions)


if __name__ == "__main__":
    unittest.main()
