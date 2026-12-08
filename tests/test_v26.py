import copy
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
from game import FACILITIES, Game  # noqa: E402


def fresh(coins=10 ** 9, seed=5):
    game = Game(rng=random.Random(seed))
    game.coins = coins
    return game


class MaxUpgradeTests(unittest.TestCase):

    def test_reaches_cap_for_every_facility(self):
        for key, spec in FACILITIES.items():
            game = fresh()
            self.assertTrue(game.upgrade_facility(key, "max"))
            self.assertEqual(game.facilities[key], spec["max_level"])

    def test_partial_when_money_short(self):
        game = fresh(coins=0)
        game.facilities["stadium"] = 0
        c0 = game.facility_price("stadium", 0)
        c1 = game.facility_price("stadium", 1)
        game.coins = c0 + c1 + 1
        self.assertTrue(game.upgrade_facility("stadium", "max"))
        self.assertEqual(game.facilities["stadium"], 2)
        self.assertEqual(game.coins, 1)

    def test_nothing_affordable(self):
        game = fresh(coins=0)
        before = game.facilities["gym"]
        self.assertFalse(game.upgrade_facility("gym", "max"))
        self.assertEqual(game.facilities["gym"], before)
        self.assertIn("alcanzan", game.messages[-1])

    def test_already_max(self):
        game = fresh()
        game.upgrade_facility("staff", "max")
        coins = game.coins
        self.assertFalse(game.upgrade_facility("staff", "max"))
        self.assertEqual(game.coins, coins)
        self.assertIn("máximo", game.messages[-1])

    def test_total_cost_and_state_match_single_upgrades(self):
        for key in FACILITIES:
            a = fresh(coins=50000)
            b = fresh(coins=50000)
            steps, cost = a.facility_max_plan(key)
            n = 0
            while b.upgrade_facility(key):
                n += 1
            self.assertEqual(steps, n)
            self.assertEqual(a.coins, 50000)
            a.upgrade_facility(key, "max")
            self.assertEqual(a.coins, 50000 - cost)
            self.assertEqual(a.coins, b.coins)
            self.assertEqual(a.facilities, b.facilities)
            self.assertEqual(a.stats, b.stats)

    def test_chronicle_single_line(self):
        game = fresh()
        game.facilities["gym"] = 0
        n = len(game.messages)
        game.upgrade_facility("gym", "max")
        self.assertEqual(len(game.messages), n + 1)
        self.assertIn("al máximo (+20 niveles)", game.messages[-1])
        self.assertIn("nivel 20", game.messages[-1])

    def test_preview_does_not_mutate(self):
        game = fresh(coins=3000)
        state = copy.deepcopy(game.facilities)
        coins = game.coins
        rng = game.rng.getstate()
        for key in FACILITIES:
            view = game.facility_view(key)
            self.assertIn("max_steps", view)
            self.assertIn("max_cost", view)
        self.assertEqual(game.facilities, state)
        self.assertEqual(game.coins, coins)
        self.assertEqual(game.rng.getstate(), rng)

    def test_rng_untouched(self):
        game = fresh()
        rng = game.rng.getstate()
        game.upgrade_facility("stadium", "max")
        self.assertEqual(game.rng.getstate(), rng)

    def test_view_at_max(self):
        game = fresh()
        game.upgrade_facility("shop", "max")
        view = game.facility_view("shop")
        self.assertEqual(view["max_steps"], 0)
        self.assertEqual(view["max_cost"], 0)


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
        self.game = app_module.current_game()
        self.game.coins = 10 ** 9

    def post(self, body):
        return self.client.post("/api/facility/upgrade", json=body)

    def test_route_max(self):
        r = self.post({"key": "training", "times": "max"})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.get_json()["success"])
        self.assertEqual(self.game.facilities["training"], 10)

    def test_route_default_still_single(self):
        before = self.game.facilities["gym"]
        self.post({"key": "gym"})
        self.assertEqual(self.game.facilities["gym"], before + 1)

    def test_route_bad_input(self):
        for body in ({"key": "gym", "times": 5}, {"key": "gym", "times": "x"},
                     {"key": "gym", "times": True},
                     {"key": "nope", "times": "max"}):
            self.assertEqual(self.post(body).status_code, 400, body)

    def test_route_already_max(self):
        self.post({"key": "staff", "times": "max"})
        r = self.post({"key": "staff", "times": "max"})
        self.assertFalse(r.get_json()["success"])


if __name__ == "__main__":
    unittest.main()
