import copy
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
from game import (  # noqa: E402
    Game, MAX_LEVEL, NATURAL_MAX_LEVEL, OVR_MAX, SPECIAL_TRAINING_MATCHES,
    level_cap_for, xp_needed, train_cost, train_xp, player_value,
    sell_value, income_payout, income_interval, train_total
)


def fresh():
    return Game(rng=random.Random(5))


class LevelTests(unittest.TestCase):

    def test_constants(self):
        self.assertEqual(MAX_LEVEL, 200)
        self.assertEqual(NATURAL_MAX_LEVEL, 100)
        self.assertEqual(OVR_MAX, 200)

    def test_natural_caps_never_above_100(self):
        for talent in (0.5, 0.85, 1.0, 1.2, 1.4, 1.6, 2.0):
            for level in range(1, 101):
                self.assertLessEqual(level_cap_for(talent, level), 100)

    def test_generated_players_capped_at_100(self):
        for seed in range(30):
            game = Game(rng=random.Random(seed))
            for player in game.all_players():
                self.assertLessEqual(player["level_cap"], 100)
            for offer in game.market:
                self.assertLessEqual(offer["level_cap"], 100)

    def test_stats_clamped(self):
        game = fresh()
        player = game.players[0]
        player["talent"] = 1.4
        player["level"] = player["level_cap"] = MAX_LEVEL
        for position in ("ARQ", "DEF", "MED", "DEL"):
            player["position"] = position
            stats = game.player_stats(player)
            for key in ("ataque", "defensa", "fisico", "overall"):
                self.assertLessEqual(stats[key], OVR_MAX)
        self.assertEqual(
            max(stats["ataque"], stats["defensa"], stats["fisico"]), OVR_MAX
        )

    def test_low_values_unchanged(self):
        game = fresh()
        player = game.players[0]
        player["level"] = 30
        stats = game.player_stats(player)
        self.assertLess(stats["ataque"], OVR_MAX)

    def test_economy_finite_and_monotonic(self):
        prev = None
        for level in range(1, MAX_LEVEL + 1):
            row = (
                xp_needed(level), train_cost(level), train_xp(level),
                player_value(1.0, level), sell_value(1.0, level),
                income_payout(level, 1.0), train_total(level)
            )
            for value in row:
                self.assertTrue(value == value and value < 10 ** 12)
            if prev:
                for a, b in zip(prev, row):
                    self.assertGreaterEqual(b, a)
            prev = row
            self.assertGreater(income_interval(level), 0)
        self.assertLess(train_cost(200), 10 * train_cost(100))


class SpecialTrainingTests(unittest.TestCase):

    def setUp(self):
        self.game = fresh()
        self.player = self.game.players[0]
        self.player.update(age=22, level=100, level_cap=100)
        self.game.coins = 10 ** 9

    def test_special_from_100(self):
        view = self.game.player_view(self.player, True)
        self.assertTrue(view["can_special_train"])
        self.assertFalse(view["max_level"])
        self.assertTrue(self.game.start_special_training(self.player["id"]))
        for _ in range(SPECIAL_TRAINING_MATCHES):
            self.game.after_match()
        self.assertGreater(self.player["level_cap"], 100)
        self.assertLessEqual(self.player["level_cap"], MAX_LEVEL)

    def test_no_special_at_200(self):
        self.player.update(level=200, level_cap=200)
        view = self.game.player_view(self.player, True)
        self.assertTrue(view["max_level"])
        self.assertFalse(view["can_special_train"])

    def test_cap_never_above_200(self):
        self.player.update(level=195, level_cap=195)
        self.game.start_special_training(self.player["id"])
        for _ in range(SPECIAL_TRAINING_MATCHES):
            self.game.after_match()
        self.assertEqual(self.player["level_cap"], 200)

    def test_train_above_100(self):
        self.player["level_cap"] = 110
        self.game.train(self.player["id"], "max")
        self.assertEqual(self.player["level"], 110)


class TrainMaxTests(unittest.TestCase):

    def make(self, coins=10 ** 9):
        game = fresh()
        player = game.players[0]
        player["level"] = 5
        player["xp"] = 0.0
        player["level_cap"] = 40
        game.coins = coins
        return game, player

    def test_max_trains_to_cap_and_matches_singles(self):
        game, player = self.make()
        single, sp = self.make()
        rng_state = game.rng.getstate()
        view = game.player_view(player, True)
        game.train(player["id"], "max")
        self.assertEqual(player["level"], 40)
        self.assertEqual(game.rng.getstate(), rng_state)
        spent = 10 ** 9 - game.coins
        self.assertEqual(view["train_max_cost"], spent)
        steps = 0
        while sp["level"] < sp["level_cap"]:
            single.train(sp["id"], 1)
            steps += 1
        self.assertEqual(steps, view["train_max_steps"])
        self.assertEqual(10 ** 9 - single.coins, spent)
        self.assertEqual(sp["xp"], player["xp"])
        self.assertIn("al máximo", game.messages[-1])
        self.assertIn(f"({steps} entrenamientos)", game.messages[-1])

    def test_partial_when_short(self):
        game, player = self.make(coins=300)
        view = game.player_view(player, True)
        self.assertGreater(view["train_max_steps"], 0)
        game.train(player["id"], "max")
        self.assertLess(player["level"], 40)
        self.assertEqual(300 - game.coins, view["train_max_cost"])
        self.assertLess(game.coins, game.player_train_cost(player))

    def test_no_money(self):
        game, player = self.make(coins=0)
        self.assertEqual(game.train(player["id"], "max"), 0)
        self.assertIn("No te alcanzan", game.messages[-1])

    def test_x1_x10_unchanged(self):
        game, player = self.make()
        self.assertEqual(game.train(player["id"], 10), 10)
        self.assertIn("(10x)", game.messages[-1])
        self.assertEqual(game.train(player["id"], 1), 1)
        self.assertIn("(1x)", game.messages[-1])

    def test_preview_does_not_mutate(self):
        game, player = self.make()
        snapshot = copy.deepcopy(game.players)
        coins = game.coins
        game.player_view(player, True)
        self.assertEqual(snapshot, game.players)
        self.assertEqual(coins, game.coins)

    def test_youth_max(self):
        game = fresh()
        game.coins = 10 ** 9
        if not game.academy:
            self.skipTest("sin juveniles")
        youth = game.academy[0]
        view = game.youth_view(youth)
        before = game.coins
        ok, _ = game.train_youth(youth["id"], "max")
        self.assertTrue(ok)
        self.assertEqual(before - game.coins, view["train_max_cost"])


class RouteTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        app_module.app.config["SAVE_PATH"] = os.path.join(
            self.tmp.name, "partida.json"
        )
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(app_module.reset_cache)
        self.client = app_module.app.test_client()

    def test_max_and_validation(self):
        current = app_module.current_game()
        player = current.players[0]
        player["level_cap"] = 30
        current.coins = 10 ** 9
        pid = player["id"]
        data = self.client.post(
            "/api/train", json={"player_id": pid, "times": "max"}
        ).get_json()
        self.assertTrue(data["success"])
        self.assertEqual(player["level"], 30)
        for bad in (0, "x", 101, True):
            data = self.client.post(
                "/api/train", json={"player_id": pid, "times": bad}
            ).get_json()
            self.assertFalse(data["success"])


if __name__ == "__main__":
    unittest.main()
