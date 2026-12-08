import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import game as game_module  # noqa: E402
from game import ACHIEVEMENTS, ERA_INCOME_MULT, Game  # noqa: E402

START = 1000.0


def make(era=1, seed=7):
    game = Game(rng=random.Random(seed))
    game.era = era
    game.facilities["stadium"] = 4
    return game


def totals():
    return {"xp": 0.0, "levels": 0, "stadium": 0, "players": 0}


def accrue(game, seconds):
    out = totals()
    game.accrue(seconds, out)
    return out


class IncomeMultTests(unittest.TestCase):

    def test_mult_values(self):
        self.assertEqual(ERA_INCOME_MULT, 3)
        self.assertEqual(make(1).income_mult(), 1)
        self.assertEqual(make(2).income_mult(), 3)
        self.assertEqual(make(3).income_mult(), 3)
        self.assertEqual(make(9).income_mult(), 3)

    def test_accrue_era1_unchanged_and_era2_era3_triple(self):
        base = accrue(make(1), 3600)
        self.assertGreater(base["stadium"], 0)
        self.assertGreater(base["players"], 0)

        for era in (2, 3, 4):
            out = accrue(make(era), 3600)
            self.assertEqual(out["stadium"], base["stadium"] * 3)
            self.assertEqual(out["players"], base["players"] * 3)

    def test_view_rate_matches_earnings(self):
        for era in (1, 2, 3):
            game = make(era)
            income = game.income_summary()
            rate = income["stadium"] + income["players"] + income["bench"]
            self.assertAlmostEqual(income["total"], rate)
            out = accrue(game, 7200)
            earned = out["stadium"] + out["players"]
            total = rate * 7200
            self.assertAlmostEqual(earned, total, delta=total * 0.01 + 40)

    def test_player_view_payout_and_rate(self):
        g1, g2 = make(1), make(2)
        v1 = g1.player_view(g1.players[0], True)
        v2 = g2.player_view(g2.players[0], True)
        self.assertAlmostEqual(
            v2["income_payout"], v1["income_payout"] * 3, places=2)
        self.assertAlmostEqual(
            v2["income_rate"], v1["income_rate"] * 3, places=3)

    def test_state_and_facility_previews(self):
        g1, g2 = make(1), make(2)
        self.assertAlmostEqual(
            g2.get_state(START)["coins_per_sec"],
            g1.get_state(START)["coins_per_sec"] * 3, places=6)
        self.assertEqual(g2.get_state(START)["prestige"]["income_mult"], 3)
        self.assertEqual(g1.get_state(START)["prestige"]["income_mult"], 1)
        f1 = g1.facility_effect("stadium", 4)
        f2 = g2.facility_effect("stadium", 4)
        self.assertEqual(
            float(f2.split()[0].lstrip("+")),
            round(float(f1.split()[0].lstrip("+")) * 3, 2))

    def test_match_prize(self):
        deltas = []
        for era in (1, 2, 3):
            game = make(era)
            before = game.coins
            self.assertTrue(game.play_round(100.0))
            deltas.append(game.coins - before)
        self.assertGreater(deltas[0], 0)
        self.assertEqual(deltas[1], deltas[0] * 3)
        self.assertEqual(deltas[2], deltas[0] * 3)

    def test_season_prize_and_awards(self):
        prizes = []
        for era in (1, 2, 3):
            game = make(era)
            game.finish_season()
            prizes.append(game.season_result["prize"])
        self.assertGreater(prizes[0], 0)
        self.assertEqual(prizes[1], prizes[0] * 3)
        self.assertEqual(prizes[2], prizes[0] * 3)

    def test_objectives_and_bonus(self):
        # las metas dependen de la era (su semilla), asi que se compara
        # cada partida contra su propio valor crudo guardado
        for era, mult in ((1, 1), (2, 3), (3, 3)):
            game = make(era)
            game.objectives = game.build_objectives(game.objective_day(START))
            raw_items = sum(i["reward"] for i in game.objectives["items"])
            raw_bonus = game.objectives["bonus_reward"]
            view = game.objectives_view(START)
            self.assertEqual(view["bonus"]["reward"], raw_bonus * mult)
            self.assertEqual(
                sum(i["reward"] for i in view["items"]), raw_items * mult)
            before = game.coins
            for item in game.objectives["items"]:
                item["progress"] = item["target"]
            for i in range(len(game.objectives["items"])):
                self.assertTrue(game.claim_objective(i))
            mid = game.coins
            self.assertTrue(game.claim_objective_bonus())
            self.assertEqual(mid - before, raw_items * mult)
            self.assertEqual(game.coins - mid, raw_bonus * mult)

    def test_achievement(self):
        key = ACHIEVEMENTS[0][0]
        gains = []
        for era in (1, 2, 3):
            game = make(era)
            game.achievement_value = lambda source: 10 ** 9
            before = game.coins
            self.assertTrue(game.claim_achievement(key))
            gains.append(game.coins - before)
        self.assertGreater(gains[0], 0)
        self.assertEqual(gains[1], gains[0] * 3)
        self.assertEqual(gains[2], gains[0] * 3)

    def test_sponsor_and_events(self):
        prizes = []
        for era in (1, 2, 3):
            game = make(era)
            game.add_effect("sponsor", 3, 0)
            before = game.coins
            for _ in range(game_module.EVENT_SPONSOR_WINS):
                game.track_sponsor(True)
            prizes.append(game.coins - before)
        self.assertGreater(prizes[0], 0)
        self.assertEqual(prizes[1], prizes[0] * 3)
        self.assertEqual(prizes[2], prizes[0] * 3)

    def test_donation_and_tip(self):
        for choice, key in (("plata", "donation"), ("plata", "tip")):
            gains = []
            for era in (1, 2):
                game = make(era)
                game.event = {
                    "key": key, "data": {"w": 10},
                    "choices": [{"key": choice, "cost": 0}],
                }
                game.event_choice_problem = lambda c: None
                before = game.coins
                self.assertTrue(game.apply_event(choice, False))
                gains.append(game.coins - before)
            self.assertGreater(gains[0], 0)
            self.assertEqual(gains[1], gains[0] * 3)

    def test_not_income_not_multiplied(self):
        g1, g2 = make(1), make(2)
        for game in (g1, g2):
            offers = game.loan_offers()
            before = game.coins
            self.assertTrue(game.take_loan(offers[0]["size"]))
            game.last_loan = game.coins - before
        # el monto del préstamo escala con el ingreso por hora, pero lo
        # que entra es exactamente la oferta (nunca se multiplica aparte)
        self.assertEqual(g1.last_loan, g1.loans[0]["amount"])
        self.assertEqual(g2.last_loan, g2.loans[0]["amount"])

    def test_sales_not_multiplied(self):
        gains = []
        for era in (1, 2):
            game = make(era, seed=11)
            game.bench = game.bench or []
            if not game.bench:
                game.bench.append(game.players.pop())
            pid = game.bench[0]["id"]
            before = game.coins
            self.assertTrue(game.sell_player(pid))
            gains.append(game.coins - before)
        self.assertGreater(gains[0], 0)
        self.assertEqual(gains[0], gains[1])

    def test_loan_cut_on_multiplied_gross(self):
        g1, g2 = make(1), make(2)
        for game in (g1, g2):
            game.loans = [{"id": 1, "size": 0, "amount": 100, "debt": 10 ** 9,
                           "paid": 0.0, "taken_season": 1}]
            game.loan_buffer = 0.0
        self.assertEqual(g1.earn(1000), 800)
        self.assertEqual(g2.earn(1000), 2400)
        self.assertAlmostEqual(g2.loans[0]["paid"], 600.0)

    def test_refound_sets_era2_and_triples(self):
        game = make(1)
        game.division = 1
        game.start_season()
        game.era_top_seasons = 1
        self.assertEqual(game.era, 1)
        self.assertTrue(game.refound("REFUNDAR"))
        self.assertEqual(game.era, 2)
        self.assertEqual(game.income_mult(), 3)
        self.assertEqual(game.get_state(START)["prestige"]["income_mult"], 3)
        self.assertEqual(game.earn(100), 300)


class BenchOrderTests(unittest.TestCase):
    """El banquillo se ordena en el cliente (benchSorted en app.js): el
    servidor conserva su orden porque el simulador y los desempates
    dependen de el. Todas las acciones usan ids, no indices."""

    JS = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "static", "app.js")

    def source(self):
        with open(self.JS, encoding="utf-8") as handle:
            return handle.read()

    def test_client_sorts_every_bench_listing(self):
        src = self.source()
        self.assertIn("function benchSorted(", src)
        self.assertIn(
            'BENCH_POSITION_ORDER = ["ARQ", "DEF", "MED", "DEL"]', src)
        self.assertIn("benchSorted(G.bench)", src)
        self.assertNotIn("G.bench[i]", src)
        self.assertNotIn("G.bench.filter", src)

    def test_actions_use_ids(self):
        self.assertIn(
            "bench_id: parseInt(button.dataset.bench", self.source())

    def test_reference_order(self):
        order = ["ARQ", "DEF", "MED", "DEL"]
        bench = make(1).get_state(START)["bench"]
        ranked = sorted(bench, key=lambda p: (
            order.index(p["position"]), -p["overall"], p["name"], p["id"]))
        keys = [(order.index(p["position"]), -p["overall"]) for p in ranked]
        self.assertEqual(keys, sorted(keys))


if __name__ == "__main__":
    unittest.main()
