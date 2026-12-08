import os
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
from game import (  # noqa: E402
    BENCH_SIZE, FORMATIONS, POSITIONS, Game, in_special_training,
    private_rng, slot_position)


def fresh(seed=5):
    game = Game(rng=random.Random(seed))
    game.coins = 10 ** 12
    return game


def power(game):
    return game.lineup_score(game.players)[0]


def counts(game):
    return [
        sum(1 for p in game.players if slot_position(p) == pos)
        for pos in POSITIONS
    ]


def fill_bench(game, level=None, seed=0):
    """Banco de 8: copias de titulares de distintas posiciones."""

    rnd = private_rng("v29bench", seed)
    next_id = max(p["id"] for p in game.players) + 100

    for i in range(BENCH_SIZE):
        base = game.players[(i * 3 + 1) % len(game.players)]
        sub = dict(base, id=next_id + i)
        sub["name"] = "Sup%d" % i
        sub["level"] = level or rnd.randint(1, 60)
        sub.pop("special_training", None)
        game.bench.append(sub)


def scramble(game, seed):
    """Plantel al azar: niveles, formas y entrenamientos distintos y
    algunos titulares malos."""

    rnd = private_rng("v29", seed)

    for p in game.all_players():
        p["level"] = rnd.randint(1, 60)
        p["form"] = rnd.choice(("good", "medium", "bad"))
        if rnd.random() < 0.15:
            p["special_training"] = 3


class BestXiTests(unittest.TestCase):

    def test_improves_bad_lineup(self):
        game = fresh()
        fill_bench(game, 80)
        before = power(game)
        self.assertGreater(game.best_xi_gain(), 0)
        self.assertTrue(game.pick_best_xi())
        self.assertGreater(power(game), before)
        self.assertEqual(game.best_xi_gain(), 0)
        self.assertTrue(game.messages[-1].startswith("Armaste el mejor"))

    def test_no_trainee_when_available(self):
        game = fresh()
        fill_bench(game, 1)
        game.bench[1]["position"] = game.players[3]["position"]
        trainee = game.players[3]
        trainee["special_training"] = 4
        pos = trainee["position"]
        self.assertTrue(
            any(p["position"] == pos for p in game.bench))
        game.pick_best_xi()
        self.assertFalse(any(in_special_training(p) for p in game.players
                             if p["position"] == pos))
        self.assertIn(trainee, game.bench)

    def test_idempotent_and_invariants(self):
        game = fresh()
        fill_bench(game, 70)
        ids = sorted(p["id"] for p in game.all_players())
        rng_state = game.rng.getstate()
        formation = game.formation
        slots = counts(game)
        game.pick_best_xi()
        self.assertEqual(game.rng.getstate(), rng_state)
        self.assertEqual(game.formation, formation)
        self.assertEqual(counts(game), slots)
        self.assertEqual(len(game.players), 11)
        self.assertLessEqual(len(game.bench), BENCH_SIZE)
        self.assertEqual(
            sorted(p["id"] for p in game.all_players()), ids)
        snap = ([p["id"] for p in game.players],
                [p["id"] for p in game.bench])
        self.assertFalse(game.pick_best_xi())
        self.assertEqual(game.messages[-1],
                         "Ya tenés el mejor equipo disponible.")
        self.assertEqual(snap, ([p["id"] for p in game.players],
                                [p["id"] for p in game.bench]))

    def test_every_formation(self):
        for key in FORMATIONS:
            game = fresh()
            fill_bench(game, 50)
            if game.formation_plan(key)[0] is None:
                game.set_formation(key)
            slots = counts(game)
            game.pick_best_xi()
            self.assertEqual(counts(game), slots)

    def test_property_never_worse(self):
        for seed in range(40):
            game = fresh(seed)
            fill_bench(game, None, seed)
            scramble(game, seed)
            before = power(game)
            ids = sorted(p["id"] for p in game.all_players())
            blen = len(game.bench)
            game.pick_best_xi()
            self.assertGreaterEqual(power(game), before)
            self.assertEqual(len(game.bench), blen)
            self.assertEqual(
                sorted(p["id"] for p in game.all_players()), ids)
            for pos in POSITIONS:
                avail = [p for p in game.bench if p["position"] == pos
                         and not in_special_training(p)]
                trainees = [p for p in game.players
                            if slot_position(p) == pos
                            and in_special_training(p)]
                self.assertFalse(avail and trainees)

    def test_state_field(self):
        game = fresh()
        self.assertIn("best_xi_gain", game.get_state(1000.0))


class RouteTests(unittest.TestCase):

    def test_route(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app_module.app.config["SAVE_PATH"] = os.path.join(
            tmp.name, "partida.json")
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)
        with patch.object(app_module, "now", lambda: 1000.0):
            client = app_module.app.test_client()
            client.get("/api/state")
            current = app_module.current_game()
            fill_bench(current, 90)
            reply = client.post("/api/lineup/best").get_json()
            self.assertTrue(reply["success"])
            self.assertIn("best_xi_gain", reply["game"])
            reply = client.post("/api/lineup/best").get_json()
            self.assertFalse(reply["success"])
            self.assertEqual(reply["message"],
                             "Ya tenés el mejor equipo disponible.")


if __name__ == "__main__":
    unittest.main()
