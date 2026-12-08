import copy
import json
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
from game import (  # noqa: E402
    Game, clean_crest, CREST_PATTERNS, LOAN_MAX_ACTIVE
)


def make_game(seed=5):
    return Game(rng=random.Random(seed), now=1000.0)


# ======================================================
# PRÉSTAMOS
# ======================================================

class LoanTests(unittest.TestCase):

    def test_take_adds_coins_and_caps_at_three(self):

        game = make_game()
        before = game.coins
        offers = game.loan_offers()

        self.assertEqual(
            [o["size"] for o in offers], ["small", "medium", "large"]
        )
        self.assertTrue(game.take_loan("small"))
        self.assertEqual(game.coins, before + offers[0]["amount"])
        self.assertEqual(offers[0]["debt"], round(offers[0]["amount"] * 1.25))

        self.assertTrue(game.take_loan("medium"))
        self.assertTrue(game.take_loan("large"))
        self.assertEqual(len(game.loans), LOAN_MAX_ACTIVE)
        self.assertFalse(game.take_loan("small"))
        self.assertFalse(game.get_state(1000.0)["loans"]["can_take"])
        self.assertFalse(game.take_loan("huge"))

    def test_stadium_income_is_cut_per_loan(self):

        for loans, mult in ((0, 1.0), (1, 0.8), (2, 0.6), (3, 0.4)):

            game = make_game()
            game.facilities["stadium"] = 5

            for _ in range(loans):
                game.take_loan("large")

            totals = {"xp": 0.0, "levels": 0, "stadium": 0, "players": 0}

            game.accrue(100, totals)

            gross = 100 * game.coins_per_sec()

            self.assertAlmostEqual(totals["stadium"], gross * mult, delta=1.0)

    def test_player_income_and_match_reward_are_cut(self):

        game = make_game()
        game.facilities["stadium"] = 0

        gross = copy.deepcopy(game).collect_player_income(120)

        self.assertGreater(gross, 0)

        game.take_loan("large")
        before = game.coins
        totals = {"xp": 0.0, "levels": 0, "stadium": 0, "players": 0}

        game.accrue(120, totals)

        self.assertAlmostEqual(game.coins - before, gross * 0.8, delta=1.0)

        game.take_loan("large")
        before = game.coins

        self.assertEqual(game.earn(1000), 600)
        self.assertEqual(game.coins - before, 600)

    def test_withheld_money_pays_debt_and_excess_returns(self):

        game = make_game()
        game.take_loan("small")

        loan = game.loans[0]
        loan["paid"] = loan["debt"] - 10
        before = game.coins

        net = game.earn(1000)

        # 20% = 200, solo 10 pagan la deuda: 800 + 190 vuelven al club
        self.assertEqual(net, 990)
        self.assertEqual(game.coins - before, 990)
        self.assertEqual(game.loans, [])
        self.assertIn("Terminaste de pagar el préstamo", game.messages[-1])

    def test_sales_and_bids_are_not_cut(self):

        game = make_game()
        game.take_loan("large")
        game.bench.append(dict(game.players[0], id=999))
        before = game.coins
        value = game.sell_player(999)

        self.assertTrue(value)
        self.assertGreater(game.coins, before)
        self.assertEqual(game.loans[0]["paid"], 0.0)

    def test_payoff_and_failure_without_coins(self):

        game = make_game()
        game.take_loan("small")
        loan_id = game.loans[0]["id"]
        remaining = game.loans[0]["debt"]

        game.coins = remaining - 1

        self.assertFalse(game.payoff_loan(loan_id))
        self.assertEqual(len(game.loans), 1)

        game.coins = remaining + 5

        self.assertTrue(game.payoff_loan(loan_id))
        self.assertEqual(game.coins, 5)
        self.assertEqual(game.loans, [])
        self.assertFalse(game.payoff_loan(loan_id))

    def test_offline_tick_splits_and_reports(self):

        game = make_game()
        game.facilities["stadium"] = 5
        game.take_loan("large")
        game.take_loan("large")

        game.loans[0]["debt"] = 10 ** 9
        game.loans[1]["debt"] = 10 ** 9
        game.last_tick = 1000.0
        before = game.coins

        game.tick(1000.0 + 3600)

        report = game.offline_report

        self.assertIsNotNone(report)
        self.assertGreater(report["loan_paid"], 0)

        withheld = sum(x["paid"] for x in game.loans)

        self.assertAlmostEqual(report["loan_paid"], withheld, delta=2)

        gained = game.coins - before

        self.assertAlmostEqual(
            gained / (gained + withheld), 0.6, delta=0.01
        )

    def test_refound_clears_loans_and_old_saves_load(self):

        game = make_game()
        game.take_loan("medium")

        data = game.to_dict()

        self.assertEqual(len(data["loans"]), 1)

        loaded = Game.from_dict(copy.deepcopy(data))

        self.assertEqual(len(loaded.loans), 1)
        self.assertEqual(loaded.next_loan_id, 2)

        data.pop("loans")
        data.pop("next_loan_id")
        data.pop("loan_buffer")

        old = Game.from_dict(copy.deepcopy(data))

        self.assertEqual(old.loans, [])
        self.assertEqual(old.next_loan_id, 1)

        data["loans"] = [
            {"id": 1}, "x", {
                "id": 2, "size": "small", "amount": 100, "debt": 125,
                "paid": 5.5, "taken_season": 1
            }
        ]

        self.assertEqual(len(Game.from_dict(data).loans), 1)

    def test_take_does_not_consume_rng(self):

        game = make_game()
        state = game.rng.getstate()

        game.take_loan("large")
        game.earn(500)
        game.get_state(1000.0)

        self.assertEqual(game.rng.getstate(), state)


class LoanRouteTests(unittest.TestCase):

    def setUp(self):

        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        cfg = app_module.app.config
        self.old = (cfg.get("SAVE_PATH"), cfg.get("TESTING"))
        cfg["SAVE_PATH"] = os.path.join(self.tmp.name, "partida.json")
        cfg["TESTING"] = True
        self.addCleanup(self.restore)

        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)

    def restore(self):

        cfg = app_module.app.config
        cfg["SAVE_PATH"], cfg["TESTING"] = self.old

    def test_routes(self):

        client = app_module.app.test_client()

        bad = client.post("/api/loan/take", json={"size": 3})

        self.assertFalse(bad.get_json()["success"])

        ok = client.post("/api/loan/take", json={"size": "small"}).get_json()

        self.assertTrue(ok["success"])
        self.assertEqual(len(ok["game"]["loans"]["active"]), 1)
        self.assertEqual(ok["game"]["loans"]["cut"], 20)

        loan_id = ok["game"]["loans"]["active"][0]["id"]
        poor = client.post("/api/loan/payoff", json={"loan_id": loan_id})

        self.assertFalse(poor.get_json()["success"])

        app_module.game.coins = 10 ** 6

        poor = client.post("/api/loan/payoff", json={"loan_id": loan_id})

        self.assertTrue(poor.get_json()["success"])

        with open(app_module.app.config["SAVE_PATH"], encoding="utf-8") as f:
            self.assertEqual(json.load(f)["loans"], [])

        none = client.post("/api/loan/payoff", json={"loan_id": "x"})

        self.assertFalse(none.get_json()["success"])


# ======================================================
# ESCUDO: ESTRELLAS
# ======================================================

class StarfieldCrestTests(unittest.TestCase):

    def test_new_pattern_is_valid(self):

        self.assertEqual(len(CREST_PATTERNS), 35)

        spec = {
            "shape": "round", "pattern": 20, "primary": 1,
            "secondary": 4, "emblem": "none"
        }

        self.assertEqual(clean_crest(spec)["pattern"], 20)
        self.assertEqual(clean_crest(dict(spec, pattern=21))["pattern"], 21)
        self.assertIsNone(clean_crest(dict(spec, pattern=35)))

    def test_auto_spec_never_uses_tiny_stars(self):

        with open(
            os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "static", "app.js"
            ), encoding="utf-8"
        ) as handle:
            source = handle.read()

        # El modulo del automático sigue en 21 (índices 0 a 20)
        self.assertIn("pattern: (h >>> 16) % 21,", source)


if __name__ == "__main__":
    unittest.main()
