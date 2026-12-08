import os
import random
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
from game import (  # noqa: E402
    Game, FORM_FACTOR, FORM_LOSE_CHANCE, FORM_RECOVER_CHANCE,
    FORM_BAD_TO_MEDIUM, MOTIVATE_PER_MATCH, player_form
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fresh():
    return Game(rng=random.Random(5))


class FormTests(unittest.TestCase):

    def test_default_is_medium(self):
        game = fresh()
        for p in game.all_players():
            self.assertEqual(player_form(p), "medium")
            self.assertNotIn("form", p)
        view = game.get_state(1000.0)["players"][0]
        self.assertEqual(view["form"], "medium")
        self.assertEqual(view["form_name"], "Normal")
        self.assertEqual(view["form_factor"], 1.0)
        self.assertFalse(view["can_motivate"])

    def test_transition_frequencies(self):
        game = fresh()
        counts = {"good": [0, 0], "medium": [0, 0], "bad": [0, 0]}
        target = {"good": "bad", "medium": "good", "bad": "medium"}

        for i in range(400):
            game.match_count = i
            for start in counts:
                for p in game.players:
                    p["form"] = start
                game.update_form()
                for p in game.players:
                    counts[start][0] += 1
                    if player_form(p) == target[start]:
                        counts[start][1] += 1

        for start, chance in (
            ("good", FORM_LOSE_CHANCE),
            ("medium", FORM_RECOVER_CHANCE),
            ("bad", FORM_BAD_TO_MEDIUM)
        ):
            total, hits = counts[start]
            self.assertAlmostEqual(hits / total, chance, delta=0.03)

    def test_form_does_not_touch_rng(self):
        game = fresh()
        state = game.rng.getstate()

        for p in game.players:
            p["form"] = "bad"

        game.update_form()
        game.players[0]["form"] = "bad"
        game.motivate_player(game.players[0]["id"])

        self.assertEqual(state, game.rng.getstate())

    def test_motivate_rules(self):
        game = fresh()
        p1, p2, p3 = game.players[:3]

        self.assertFalse(game.motivate_player(p1["id"]))
        self.assertIn("Solo podés motivar", game.messages[-1])

        for p in (p1, p2, p3):
            p["form"] = "bad"

        self.assertTrue(game.motivate_player(p1["id"]))
        self.assertTrue(game.motivate_player(p2["id"]))
        self.assertIn("va a jugar con todo", game.messages[-1])
        self.assertFalse(game.motivate_player(p3["id"]))
        self.assertIn("Ya usaste las 2", game.messages[-1])
        self.assertEqual(MOTIVATE_PER_MATCH, 2)

        state = game.get_state(1000.0)
        self.assertEqual(state["motivations_left"], 0)
        self.assertEqual(state["motivate_limit"], 2)

        game.after_match()

        self.assertEqual(game.get_state(1000.0)["motivations_left"], 2)
        self.assertNotIn("motivated", p1)

    def test_motivated_plays_as_good(self):
        game = fresh()
        player = game.players[0]
        base = game.team_power()["strength"]

        player["form"] = "bad"
        low = game.team_power()["strength"]
        game.motivate_player(player["id"])
        high = game.team_power()["strength"]

        self.assertLess(low, base)
        self.assertGreater(high, base)
        self.assertEqual(FORM_FACTOR["good"], 1.08)

    def test_round_trip(self):
        game = fresh()
        game.players[0]["form"] = "bad"
        game.motivate_player(game.players[0]["id"])
        game.players[1]["form"] = "bad"

        loaded = Game.from_dict(game.to_dict())

        self.assertEqual(loaded.motivations_used, 1)
        self.assertEqual(player_form(loaded.players[0]), "good")
        self.assertEqual(player_form(loaded.players[1]), "bad")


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
        pid = current.players[0]["id"]

        data = self.client.post(
            "/api/player/motivate", json={"player_id": pid}
        ).get_json()
        self.assertFalse(data["success"])

        current.players[0]["form"] = "bad"
        data = self.client.post(
            "/api/player/motivate", json={"player_id": pid}
        ).get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["motivations_left"], 1)
        self.assertEqual(data["game"]["players"][0]["form"], "good")

        bad = self.client.post("/api/player/motivate", json={})
        self.assertEqual(bad.status_code, 400)


class ClientTests(unittest.TestCase):

    def test_relative_urls(self):
        path = os.path.join(ROOT, "static", "app.js")
        with open(path, encoding="utf-8") as f:
            source = f.read()
        self.assertNotIn('"/api/', source)
        self.assertIn("api/player/motivate", source)
        self.assertIsNone(re.search(r"function formOf\b", source))


if __name__ == "__main__":
    unittest.main()
