import os
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
from game import (  # noqa: E402
    Game, train_xp, xp_needed, rarity_of,
    YOUTH_TRAIN_COST_MULT, YOUTH_TRAIN_TALENT_STEP, YOUTH_TRAIN_TALENT_MAX,
    RIVAL_BUYS_PER_SEASON, RIVAL_BUY_DROP, BENCH_SIZE, private_rng
)

import game as game_module  # noqa: E402


# ======================================================
# ENTRENAR JUVENILES
# ======================================================

def game_with_youth(talent=1.0, level=10):

    game = Game(rng=random.Random(5), now=0.0)

    youth = game.generate_youth(
        {"region": "sudamerica", "position": "DEL", "cost": 100},
        rng=random.Random(9)
    )
    youth["talent"] = talent
    youth["level"] = level
    youth["xp"] = 0.0
    youth.pop("trained_talent", None)
    youth.pop("trait", None)

    game.academy.append(youth)
    game.coins = 10 ** 9

    return game, youth


class YouthTrainTests(unittest.TestCase):

    def test_cost_is_three_times_first_team(self):

        game, youth = game_with_youth()
        player = game.players[0]
        player["level"] = youth["level"]

        self.assertEqual(
            game.youth_train_cost(youth),
            YOUTH_TRAIN_COST_MULT * game.player_train_cost(player)
        )

        before = game.coins
        ok, _ = game.train_youth(youth["id"])

        self.assertTrue(ok)
        self.assertEqual(before - game.coins, game.youth_train_cost(
            {"level": 10}
        ))

    def test_xp_stops_at_academy_cap(self):

        game, youth = game_with_youth(level=1)
        cap = game.academy_level_cap()

        youth["level"] = cap
        youth["talent"] = 1.4
        before = game.coins

        ok, message = game.train_youth(youth["id"])

        self.assertFalse(ok)
        self.assertIn("subilo al plantel", message)
        self.assertEqual(game.coins, before)

        youth["level"] = max(1, cap - 1)
        youth["talent"] = 1.0
        game.train_youth(youth["id"], 10)

        self.assertEqual(youth["level"], cap)

    def test_xp_amount(self):

        game, youth = game_with_youth(level=3)
        game.train_youth(youth["id"])

        self.assertAlmostEqual(
            youth["xp"] + sum(
                xp_needed(lvl) for lvl in range(3, youth["level"])
            ),
            train_xp(3)
        )

    def test_talent_steps_and_lifetime_limit(self):

        game, youth = game_with_youth(talent=1.0, level=1)
        youth["level"] = game.academy_level_cap()

        game.train_youth(youth["id"])

        self.assertAlmostEqual(youth["talent"], 1.0 + YOUTH_TRAIN_TALENT_STEP)

        game.train_youth(youth["id"], 100)

        self.assertAlmostEqual(youth["trained_talent"], YOUTH_TRAIN_TALENT_MAX)
        self.assertAlmostEqual(youth["talent"], 1.0 + YOUTH_TRAIN_TALENT_MAX)

        ok, _ = game.train_youth(youth["id"])
        self.assertFalse(ok)

    def test_global_talent_max(self):

        game, youth = game_with_youth(talent=1.398)
        youth["level"] = game.academy_level_cap()

        game.train_youth(youth["id"], 5)

        self.assertLessEqual(youth["talent"], 1.4 + 1e-9)

    def test_rarity_can_change(self):

        game, youth = game_with_youth(talent=1.178)
        youth["level"] = game.academy_level_cap()

        self.assertEqual(rarity_of(youth["talent"]), "good")

        ok, message = game.train_youth(youth["id"])

        self.assertEqual(rarity_of(youth["talent"]), "crack")
        self.assertIn("Subió a Crack", message)

    def test_x10_partial_when_broke(self):

        game, youth = game_with_youth(level=1)
        game.academy_level_cap = lambda: 50
        cost = game.youth_train_cost(youth)
        game.coins = cost * 3

        ok, _ = game.train_youth(youth["id"], 10)

        self.assertTrue(ok)
        self.assertLess(game.coins, cost)
        self.assertAlmostEqual(
            youth["trained_talent"], 3 * YOUTH_TRAIN_TALENT_STEP
        )

        ok, message = game.train_youth(youth["id"], 10)

        self.assertFalse(ok)
        self.assertIn("monedas", message)

    def test_rng_not_consumed(self):

        game, youth = game_with_youth()
        state = game.rng.getstate()

        game.train_youth(youth["id"], 10)

        self.assertEqual(game.rng.getstate(), state)

    def test_view_fields(self):

        game, youth = game_with_youth()
        game.train_youth(youth["id"], 2)

        view = game.youth_view(youth)

        self.assertTrue(view["can_train"])
        self.assertEqual(view["train_cost_10"], 10 * view["train_cost"])
        self.assertAlmostEqual(view["trained_talent"], 0.008)
        self.assertAlmostEqual(view["talent_room"], 0.072)


class YouthTrainRouteTests(unittest.TestCase):

    def setUp(self):

        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.save_path = os.path.join(self.tmp.name, "partida.json")

        app_module.app.config["SAVE_PATH"] = self.save_path
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)

        self.client = app_module.app.test_client()

    def test_route_trains_and_persists(self):

        self.client.get("/api/state")

        game, youth = game_with_youth()
        app_module.game.academy.append(youth)
        app_module.game.coins = 10 ** 6

        bad = self.client.post("/api/academy/train", json={"youth_id": 999})
        self.assertEqual(bad.status_code, 400)

        data = self.client.post(
            "/api/academy/train", json={"youth_id": youth["id"], "times": 10}
        ).get_json()

        self.assertTrue(data["success"])

        shown = next(
            y for y in data["game"]["academy"]["youths"]
            if y["id"] == youth["id"]
        )

        self.assertGreater(shown["trained_talent"], 0)

        app_module.reset_cache()
        state = self.client.get("/api/state").get_json()
        again = next(
            y for y in state["academy"]["youths"] if y["id"] == youth["id"]
        )

        self.assertAlmostEqual(
            again["trained_talent"], shown["trained_talent"]
        )


# ======================================================
# DETALLE DE EQUIPOS Y FICHAJES A RIVALES
# ======================================================

def fixed_bid_roll(value):
    """private_rng con la tirada de las ofertas fija."""

    original = private_rng

    class Fixed:
        def random(self):
            return value

    def fake(*parts):
        return Fixed() if parts and parts[0] == "bid" else original(*parts)

    return patch.object(game_module, "private_rng", fake)


def rival_game():

    game = Game(rng=random.Random(5), now=0.0)
    game.coins = 10 ** 9

    # Un rival que no es el clásico
    team = next(
        t for t in game.league["teams"]
        if not t["is_player"] and not t.get("classic")
    )

    return game, team


class RivalTests(unittest.TestCase):

    def test_detail_keys_and_squad(self):

        game, team = rival_game()
        detail = game.team_detail(team["id"])

        for key in ("name", "pos", "pts", "form", "strength", "offense",
                    "defense", "league", "is_player", "is_classic", "h2h",
                    "scorers", "squad", "buys_left"):
            self.assertIn(key, detail)

        self.assertEqual(len(detail["squad"]), 16)
        self.assertEqual(sum(p["starter"] for p in detail["squad"]), 11)

        names = [p["name"] for p in detail["squad"]]

        for figure in game.figure_names(team):
            self.assertIn(figure, names)

        self.assertIsNone(game.team_detail(999))

    def test_deterministic_and_rng_untouched(self):

        game, team = rival_game()
        state = game.rng.getstate()

        first = game.team_detail(team["id"])["squad"]
        second = game.team_detail(team["id"])["squad"]

        self.assertEqual(first, second)

        game.bid_rival_player(team["id"], first[0]["id"], "low")

        self.assertEqual(game.rng.getstate(), state)

    def test_own_club_shows_real_squad(self):

        game, _ = rival_game()
        detail = game.team_detail(0)

        self.assertTrue(detail["is_player"])
        self.assertEqual(
            [p["name"] for p in detail["squad"]],
            [p["name"] for p in game.players + game.bench]
        )

    def test_price_tiers_and_chances(self):

        game, team = rival_game()
        player = game.team_detail(team["id"])["squad"][1]
        offers = {o["tier"]: o for o in player["offers"]}

        self.assertEqual(
            [offers[k]["chance"] for k in ("low", "fair", "high")],
            [25, 60, 95]
        )
        self.assertEqual(offers["fair"]["price"], round(player["price"] * 1.4))
        self.assertEqual(offers["high"]["price"], round(player["price"] * 2.0))

    def test_buy_flow_limits_and_drop(self):

        game, team = rival_game()
        squad = game.team_detail(team["id"])["squad"]
        before = (team["strength"], team["offense"], team["defense"])
        coins = game.coins

        with fixed_bid_roll(0.99):
            self.assertFalse(
                game.bid_rival_player(team["id"], squad[1]["id"], "fair")
            )

        self.assertEqual(game.coins, coins)
        self.assertEqual(len(game.bench), 0)

        # Un solo intento por jugador
        with fixed_bid_roll(0.0):
            self.assertFalse(
                game.bid_rival_player(team["id"], squad[1]["id"], "high")
            )

        self.assertEqual(game.messages[-1], "Rechazó tu oferta.")

        with fixed_bid_roll(0.0):
            self.assertTrue(
                game.bid_rival_player(team["id"], squad[2]["id"], "fair")
            )
            self.assertTrue(
                game.bid_rival_player(team["id"], squad[3]["id"], "fair")
            )

            # Tope de la temporada
            self.assertFalse(
                game.bid_rival_player(team["id"], squad[4]["id"], "fair")
            )

        self.assertEqual(len(game.bench), RIVAL_BUYS_PER_SEASON)
        self.assertAlmostEqual(
            team["strength"], before[0] * (1 - RIVAL_BUY_DROP) ** 2
        )

        shown = [p["id"] for p in game.team_detail(team["id"])["squad"]]

        self.assertNotIn(squad[2]["id"], shown)
        self.assertEqual(len(shown), 14)

        bought = game.bench[0]

        self.assertEqual(bought["name"], squad[2]["name"])
        self.assertIn("level_cap", bought)

        # Nueva temporada: se reinicia
        game.season += 1
        self.assertEqual(game.rival_state()["bought"], [])

    def test_bench_full_and_classic(self):

        game, team = rival_game()
        squad = game.team_detail(team["id"])["squad"]

        game.bench = [dict(game.players[0]) for _ in range(BENCH_SIZE)]

        with fixed_bid_roll(0.0):
            self.assertFalse(
                game.bid_rival_player(team["id"], squad[0]["id"], "high")
            )

        self.assertEqual(game.messages[-1], "Liberá un lugar en el banco.")

        classic = next(t for t in game.league["teams"] if t.get("classic"))
        detail = game.team_detail(classic["id"])

        self.assertTrue(detail["is_classic"])
        self.assertTrue(
            all(p["status"] == "locked_classic" for p in detail["squad"])
        )

        game.bench = []

        with fixed_bid_roll(0.0):
            self.assertFalse(game.bid_rival_player(
                classic["id"], detail["squad"][0]["id"], "high"
            ))

        self.assertEqual(game.messages[-1], "El clásico no le vende a vos.")

    def test_routes(self):

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app_module.app.config["SAVE_PATH"] = os.path.join(
            tmp.name, "partida.json"
        )
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)

        client = app_module.app.test_client()
        client.get("/api/state")

        missing = client.get("/api/team/999")

        self.assertEqual(missing.status_code, 404)
        self.assertFalse(missing.get_json()["success"])

        ok = client.get("/api/team/1").get_json()

        self.assertEqual(len(ok["team"]["squad"]), 16)

        bad = client.post(
            "/api/team/bid", json={"team_id": 1, "player_id": 3, "tier": "x"}
        )

        self.assertEqual(bad.status_code, 400)


if __name__ == "__main__":
    unittest.main()
