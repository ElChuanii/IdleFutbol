import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.test_game import play_season  # noqa: E402
from game import Game, in_special_training  # noqa: E402


def pending_game(training=True, scouts=2, searches=1):
    game = Game(rng=random.Random(5))
    game.coins = 10 ** 9
    player = game.players[0]
    player["age"] = 20
    player["level"] = 30
    player["level_cap"] = 30
    if training:
        assert game.start_special_training(player["id"])
        player["special_training"] = 99
        player["special_training_gain"] = 7
    for region in range(scouts):
        assert game.send_scout(list(_regions())[region])
    for _ in range(searches):
        assert game.start_search()
    for item in game.missions + game.searches:
        item["matches_left"] = 99
    return game, player


def _regions():
    from game import REGIONS
    return REGIONS


class RolloverTests(unittest.TestCase):

    def test_all_three_complete_via_real_rollover(self):
        game, player = pending_game()
        season = game.season
        play_season(game)
        self.assertTrue(in_special_training(player))
        self.assertTrue(all(m["youth"] is None for m in game.missions))
        self.assertTrue(all(not s["done"] for s in game.searches))
        self.assertTrue(game.next_season())
        self.assertEqual(game.season, season + 1)
        self.assertFalse(in_special_training(player))
        self.assertEqual(player["level_cap"], 37)
        self.assertNotIn("special_training_gain", player)
        # cada ojeador trae de 1 a 4 juveniles; la cantera tiene 6 lugares
        self.assertGreaterEqual(len(game.academy), 2)
        self.assertLessEqual(len(game.academy), 6)
        self.assertTrue(all(s["done"] and s["offers"] for s in game.searches))
        text = [m for m in game.messages if "Fin de temporada" in m]
        self.assertEqual(len(text), 1)
        self.assertIn(
            "1 entrenamiento especial, 2 búsquedas de canteranos y "
            "1 búsqueda en el mercado.", text[0])
        self.assertIn("se completaron", text[0])

    def test_matches_normal_completion(self):
        a, pa = pending_game()
        b, pb = pending_game()
        for item in b.missions + b.searches:
            item["matches_left"] = 0
        pb["special_training"] = 1
        b.update_special_training()
        b.resolve_searches()
        b.resolve_missions()
        b.settle_academy()
        a.complete_season_processes()
        self.assertEqual(pa["level_cap"], pb["level_cap"])
        self.assertGreaterEqual(len(a.academy), 2)
        self.assertEqual(a.academy, b.academy)
        self.assertEqual(
            [s["offers"] for s in a.searches],
            [s["offers"] for s in b.searches])

    def test_untouched_things(self):
        game, player = pending_game(training=False, scouts=0, searches=0)
        game.take_loan(game.loan_offers()[0]["size"])
        game.effects.append({
            "id": "x", "label": "x", "matches_left": 5, "kind": "x"})
        loans = [dict(loan) for loan in game.loans]
        effects = [dict(e) for e in game.effects]
        coins = game.coins
        self.assertEqual(game.complete_season_processes(), (0, 0, 0))
        self.assertEqual(game.loans, loans)
        self.assertEqual(game.effects, effects)
        self.assertEqual(game.coins, coins)
        self.assertFalse(any("Fin de temporada" in m for m in game.messages))

    def test_nothing_pending_no_message_and_singular(self):
        game, _ = pending_game(training=False, scouts=0, searches=0)
        game.complete_season_processes()
        self.assertFalse(any("Fin de temporada" in m for m in game.messages))
        game, _ = pending_game(training=True, scouts=0, searches=0)
        game.complete_season_processes()
        self.assertIn(
            "Fin de temporada: se completó 1 entrenamiento especial.",
            game.messages[-1])

    def test_done_search_not_redone(self):
        game, _ = pending_game(training=False, scouts=0, searches=1)
        game.complete_season_processes()
        offers = list(game.searches[0]["offers"])
        n = len(game.messages)
        game.complete_season_processes()
        self.assertEqual(game.searches[0]["offers"], offers)
        self.assertEqual(len(game.messages), n)


if __name__ == "__main__":
    unittest.main()
