import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
from tests.test_game import play_season  # noqa: E402
from game import (  # noqa: E402
    Game, BENCH_SIZE, MAX_LEVEL, SPECIAL_TRAINING_MATCHES,
    SPECIAL_TRAINING_CAP_MIN, SPECIAL_TRAINING_CAP_MAX,
    SPECIAL_TRAINING_COST_MULT, in_special_training
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fresh():
    return Game(rng=random.Random(5))


def capped(game, index=0, age=20):
    """Deja a un titular joven en su techo y con plata de sobra."""

    player = game.players[index]
    player["age"] = age
    player["level"] = 30
    player["level_cap"] = 30
    game.coins = 10 ** 9

    return player


class EligibilityTests(unittest.TestCase):

    def test_ok_and_cost(self):
        game = fresh()
        player = capped(game)
        cost = SPECIAL_TRAINING_COST_MULT * game.player_train_cost(player)
        self.assertEqual(game.special_training_cost(player), cost)
        before = game.coins
        self.assertTrue(game.start_special_training(player["id"]))
        self.assertEqual(game.coins, before - cost)
        self.assertEqual(player["special_training"], SPECIAL_TRAINING_MATCHES)
        self.assertIn("arrancó un entrenamiento especial", game.messages[-1])

    def test_rules(self):
        game = fresh()
        player = capped(game, age=25)
        self.assertFalse(game.start_special_training(player["id"]))
        self.assertIn("hasta 24", game.messages[-1])

        player["age"] = 24
        player["level_cap"] = 40
        self.assertFalse(game.start_special_training(player["id"]))
        self.assertIn("Todavía no llegó", game.messages[-1])

        player["level_cap"] = 30
        game.coins = 0
        self.assertFalse(game.start_special_training(player["id"]))
        self.assertIn("No te alcanza la plata", game.messages[-1])

        game.coins = 10 ** 9
        player["level"] = player["level_cap"] = MAX_LEVEL
        self.assertFalse(game.start_special_training(player["id"]))

        player["level"] = player["level_cap"] = 30
        self.assertTrue(game.start_special_training(player["id"]))
        coins = game.coins
        self.assertFalse(game.start_special_training(player["id"]))
        self.assertEqual(game.coins, coins)
        self.assertFalse(game.start_special_training(99999))

    def test_view_fields(self):
        game = fresh()
        player = capped(game)
        view = game.player_view(player, True)
        self.assertTrue(view["can_special_train"])
        self.assertIsNone(view["special_train_reason"])
        self.assertEqual(view["special_training"], 0)
        self.assertFalse(view["in_special_training"])
        lo, hi = view["special_train_gain_estimate"]
        self.assertTrue(
            SPECIAL_TRAINING_CAP_MIN <= lo <= hi <= SPECIAL_TRAINING_CAP_MAX
        )
        self.assertIn(
            view["performance_label"],
            ("Excelente", "Bueno", "Regular", "Flojo")
        )
        player["age"] = 30
        view = game.player_view(player, True)
        self.assertFalse(view["can_special_train"])
        self.assertIn("24", view["special_train_reason"])


class EffectTests(unittest.TestCase):

    def test_power_lower_and_no_crash(self):
        for formation in ("4-3-3", "4-4-2"):
            game = fresh()
            if formation != "4-3-3":
                if not game.set_formation(formation):
                    continue
            base = game.team_power()["strength"]
            player = capped(game, index=len(game.players) - 1)
            game.start_special_training(player["id"])
            self.assertLess(game.team_power()["strength"], base)

    def test_whole_line_empty_does_not_crash(self):
        game = fresh()
        for p in game.players:
            p["special_training"] = 3
        power = game.team_power()
        self.assertEqual(power["strength"], 0)

    def test_not_a_scorer_and_no_stats(self):
        game = fresh()
        player = capped(game, index=len(game.players) - 1)
        game.start_special_training(player["id"])
        for _ in range(200):
            self.assertIsNot(game.pick_scorer(), player)
        game.register_stats([])
        self.assertEqual(player.get("matches", 0), 0)
        self.assertEqual(player.get("season_matches", 0), 0)
        self.assertEqual(game.players[0].get("matches", 0), 1)

    def test_blocked_actions(self):
        game = fresh()
        player = capped(game)
        game.start_special_training(player["id"])
        self.assertEqual(game.train(player["id"]), 0)
        player["form"] = "bad"
        self.assertFalse(game.motivate_player(player["id"]))

        sub = dict(
            game.players[0], id=900, position=player["position"],
            age=20, level=10, level_cap=10
        )
        sub.pop("special_training", None)
        sub.pop("special_training_gain", None)
        game.bench.append(sub)
        game.start_special_training(sub["id"])
        starter = next(
            p for p in game.players if p["position"] == sub["position"]
        )
        self.assertFalse(game.swap_players(starter["id"], sub["id"]))
        self.assertIn(starter, game.players)
        self.assertFalse(game.sell_player(sub["id"]))
        self.assertIn(sub, game.bench)

        # sacar a un titular en entrenamiento al banco sí se puede
        other = dict(sub, id=901)
        other.pop("special_training", None)
        other.pop("special_training_gain", None)
        game.bench.append(other)
        self.assertTrue(game.swap_players(player["id"], other["id"]))

    def test_countdown_and_cap_rise(self):
        game = fresh()
        player = capped(game)
        game.start_special_training(player["id"])
        gain = player["special_training_gain"]
        self.assertTrue(
            SPECIAL_TRAINING_CAP_MIN <= gain <= SPECIAL_TRAINING_CAP_MAX
        )
        player["form"] = "bad"
        for left in range(SPECIAL_TRAINING_MATCHES - 1, 0, -1):
            game.after_match()
            self.assertEqual(player["special_training"], left)
            self.assertEqual(player["form"], "bad")
        self.assertEqual(player["level_cap"], 30)
        game.after_match()
        self.assertFalse(in_special_training(player))
        self.assertNotIn("special_training", player)
        self.assertNotIn("special_training_gain", player)
        self.assertEqual(player["level_cap"], 30 + gain)
        self.assertIn("terminó el entrenamiento especial", game.messages[-1])
        self.assertTrue(game.train(player["id"]) > 0)

    def test_cap_clamped_to_max_level(self):
        game = fresh()
        player = capped(game)
        player["level"] = player["level_cap"] = MAX_LEVEL - 2
        game.start_special_training(player["id"])
        self.assertLessEqual(player["special_training_gain"], 2)
        for _ in range(SPECIAL_TRAINING_MATCHES):
            game.after_match()
        self.assertEqual(player["level_cap"], MAX_LEVEL)

    def test_deterministic_and_rng_untouched(self):
        a, b = fresh(), fresh()
        pa, pb = capped(a), capped(b)
        state = a.rng.getstate()
        a.start_special_training(pa["id"])
        b.start_special_training(pb["id"])
        self.assertEqual(a.rng.getstate(), state)
        self.assertEqual(
            pa["special_training_gain"], pb["special_training_gain"]
        )
        for _ in range(SPECIAL_TRAINING_MATCHES):
            a.after_match()
        self.assertEqual(a.rng.getstate(), a.rng.getstate())


class PerformanceTests(unittest.TestCase):

    def setup_team(self, game):
        for p in game.all_players():
            p["season_matches"] = 20
            p["season_goals"] = 0
            p["last_season_matches"] = 20
            p["last_season_goals"] = 0

    def test_higher_performance_higher_gain(self):
        game = fresh()
        self.setup_team(game)
        player = capped(game, index=len(game.players) - 1)
        self.assertEqual(player["position"], "DEL")
        player["season_matches"] = 3
        player["last_season_matches"] = 2
        low = game.special_training_base_gain(player)
        low_score = game.performance_score(player)
        player["season_matches"] = player["last_season_matches"] = 20
        player["season_goals"] = player["last_season_goals"] = 14
        high = game.special_training_base_gain(player)
        self.assertGreater(game.performance_score(player), low_score)
        self.assertGreater(high, low)
        self.assertEqual(high, SPECIAL_TRAINING_CAP_MAX)

    def test_previous_season_counts(self):
        game = fresh()
        self.setup_team(game)
        player = capped(game, index=len(game.players) - 1)
        player["season_goals"] = 0
        player["last_season_goals"] = 0
        flat = game.performance_score(player)
        player["last_season_goals"] = 12
        self.assertGreater(game.performance_score(player), flat)

    def test_neutral_without_data(self):
        game = fresh()
        player = capped(game)
        self.assertEqual(game.performance_score(player), 0.5)

    def test_form_bonus(self):
        game = fresh()
        player = capped(game)
        base = game.performance_score(player)
        player["form"] = "good"
        self.assertGreater(game.performance_score(player), base)

    def test_rollover_sets_previous_keys(self):
        game = fresh()
        play_season(game)
        before = {
            p["id"]: (p["season_matches"], p["season_goals"])
            for p in game.all_players()
        }
        self.assertGreater(max(m for m, _ in before.values()), 0)
        self.assertTrue(game.next_season())
        checked = 0
        for p in game.all_players():
            if p["id"] in before:
                checked += 1
                self.assertEqual(
                    (p["last_season_matches"], p["last_season_goals"]),
                    before[p["id"]]
                )
                self.assertEqual(p["season_matches"], 0)
        self.assertGreater(checked, 0)

    def test_old_save_without_keys(self):
        game = fresh()
        for p in game.all_players():
            self.assertNotIn("last_season_matches", p)
        data = game.to_dict()
        loaded = Game.from_dict(data, rng=random.Random(1))
        player = capped(loaded)
        self.assertTrue(loaded.start_special_training(player["id"]))
        view = loaded.player_view(player, True)
        self.assertTrue(view["in_special_training"])


class BenchAndSaveTests(unittest.TestCase):

    def test_bench_has_eleven_slots(self):
        self.assertEqual(BENCH_SIZE, 11)
        game = fresh()
        self.assertEqual(game.get_state(1000.0)["bench_size"], 11)

    def test_save_round_trip(self):
        game = fresh()
        player = capped(game)
        game.start_special_training(player["id"])
        game.after_match()
        loaded = Game.from_dict(game.to_dict(), rng=random.Random(2))
        again = loaded.find_player(player["id"])
        self.assertEqual(again["special_training"], 4)
        self.assertEqual(
            again["special_training_gain"], player["special_training_gain"]
        )
        view = loaded.get_state(1000.0)["players"][0]
        self.assertTrue(view["in_special_training"])
        self.assertEqual(loaded.get_state(1000.0)["training_starters"], 1)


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

    def test_route(self):
        current = app_module.current_game()
        player = capped(current)
        data = self.client.post(
            "/api/player/special-training", json={"player_id": player["id"]}
        ).get_json()
        self.assertTrue(data["success"])
        view = next(
            p for p in data["game"]["players"] if p["id"] == player["id"]
        )
        self.assertEqual(view["special_training"], SPECIAL_TRAINING_MATCHES)

        again = self.client.post(
            "/api/player/special-training", json={"player_id": player["id"]}
        ).get_json()
        self.assertFalse(again["success"])

        for body in ({}, {"player_id": "x"}):
            bad = self.client.post("/api/player/special-training", json=body)
            self.assertEqual(bad.status_code, 400)


class ClientTests(unittest.TestCase):

    def test_relative_urls(self):
        with open(
            os.path.join(ROOT, "static", "app.js"), encoding="utf-8"
        ) as handle:
            source = handle.read()
        self.assertNotIn('"/api/', source)
        self.assertIn("api/player/special-training", source)


if __name__ == "__main__":
    unittest.main()
