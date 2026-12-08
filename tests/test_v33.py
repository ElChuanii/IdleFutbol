import json
import os
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
from game import TIMELINE_PHASES, Game  # noqa: E402


# ======================================================
# V33: PARTIDO EN VIVO (LÍNEA DE TIEMPO DEL VISOR)
# ======================================================

NOW = 10 ** 9


def played(seed, rounds=1):
    """Juego con `rounds` fechas jugadas; devuelve (juego, alineación del
    último partido)."""

    game = Game(rng=random.Random(seed))
    lineup = None

    for index in range(rounds):
        lineup = game.watch_lineup()
        game.play_round(NOW + index * 10 ** 6)

    return game, lineup


def shootout_game():
    """Un partido de copa que se definió por penales."""

    for seed in range(1, 400):

        game = Game(rng=random.Random(seed))
        moment = NOW

        while not game.league["finished"] and not game.cup_open(game.cup):
            game.play_round(moment)
            moment += 10 ** 6

        if not game.cup_open(game.cup):
            continue

        lineup = game.watch_lineup()
        game.play_cup(moment)

        if game.last_match and game.last_match.get("penalty_events"):
            return game, lineup

    raise AssertionError("no apareció una tanda de penales")


class TimelineTests(unittest.TestCase):

    def test_goal_events_match_score(self):
        for seed in range(1, 25):
            game, lineup = played(seed)
            tl = game.match_timeline(lineup)
            match = game.last_match

            for side in ("home", "away"):
                goals = [
                    e for e in tl["events"]
                    if e["kind"] == "goal" and e["side"] == side
                ]
                self.assertEqual(len(goals), match[side + "_goals"])

    def test_my_scorers_in_lineup(self):
        ids_seen = 0

        for seed in range(1, 40):
            game, lineup = played(seed)
            tl = game.match_timeline(lineup)
            ids = {p["id"] for p in tl["lineup"]}
            mine = "home" if tl["home"]["mine"] else "away"

            for event in tl["events"]:
                if event["kind"] == "goal" and event["side"] == mine:
                    self.assertIn(event["scorer_id"], ids)
                    ids_seen += 1

        self.assertGreater(ids_seen, 0)

    def test_deterministic_and_idempotent(self):
        game, lineup = played(3)

        first = game.match_timeline(lineup)
        second = game.match_timeline(lineup)

        self.assertEqual(first, second)
        self.assertEqual(
            json.dumps(first, sort_keys=True),
            json.dumps(second, sort_keys=True)
        )

    def test_does_not_touch_state(self):
        game, lineup = played(4)

        rng_before = game.rng.getstate()
        data_before = json.dumps(game.to_dict(), sort_keys=True)
        match_before = json.dumps(game.last_match, sort_keys=True)

        game.watch_lineup()
        game.match_timeline(lineup)

        self.assertEqual(game.rng.getstate(), rng_before)
        self.assertEqual(
            json.dumps(game.to_dict(), sort_keys=True), data_before
        )
        self.assertEqual(
            json.dumps(game.last_match, sort_keys=True), match_before
        )

    def test_stats_are_coherent(self):
        for seed in range(1, 30):
            game, lineup = played(seed)
            tl = game.match_timeline(lineup)
            home, away = tl["stats"]

            self.assertEqual(home["possession"] + away["possession"], 100)
            self.assertTrue(32 <= home["possession"] <= 68)

            for side, stat in zip(("home", "away"), tl["stats"]):
                goals = game.last_match[side + "_goals"]
                self.assertLessEqual(stat["on_target"], stat["shots"])
                self.assertGreaterEqual(stat["on_target"], goals)

    def test_phases_sorted_and_bounded(self):
        for seed in range(1, 30):
            game, lineup = played(seed)
            phases = game.match_timeline(lineup)["phases"]
            minutes = [p["m"] for p in phases]

            self.assertLessEqual(len(phases), TIMELINE_PHASES)
            self.assertEqual(minutes, sorted(minutes))
            self.assertTrue(all(0 <= m <= 90 for m in minutes))
            self.assertTrue(all(0 <= p["zone"] <= 2 for p in phases))

    def test_none_for_auto_match(self):
        game, lineup = played(5)
        game.last_match["auto"] = True

        self.assertIsNone(game.match_timeline(lineup))

        game.last_match = None

        self.assertIsNone(game.match_timeline(lineup))

    def test_shootout_exposes_penalties(self):
        game, lineup = shootout_game()
        tl = game.match_timeline(lineup)

        self.assertTrue(tl["penalties"])
        self.assertEqual(tl["penalties"], game.last_match["penalty_events"])

    def test_watching_does_not_change_the_game(self):
        plain = Game(rng=random.Random(9))
        watched = Game(rng=random.Random(9))

        for index in range(4):
            moment = NOW + index * 10 ** 6
            plain.play_round(moment)
            lineup = watched.watch_lineup()
            watched.play_round(moment)
            watched.match_timeline(lineup)

        self.assertEqual(plain.rng.getstate(), watched.rng.getstate())
        self.assertEqual(
            json.dumps(plain.to_dict(), sort_keys=True),
            json.dumps(watched.to_dict(), sort_keys=True)
        )


class WatchEndpointTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        app_module.app.config["SAVE_PATH"] = os.path.join(
            self.tmp.name, "partida.json"
        )
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)

        self.clock = [1000.0]
        patcher = patch.object(app_module, "now", lambda: self.clock[0])
        patcher.start()
        self.addCleanup(patcher.stop)

        self.client = app_module.app.test_client()

    def test_without_body_has_no_timeline(self):
        data = self.client.post("/api/match").get_json()

        self.assertTrue(data["success"])
        self.assertNotIn("timeline", data)

    def test_watch_true_returns_timeline(self):
        data = self.client.post("/api/match", json={"watch": True}).get_json()

        self.assertTrue(data["success"])
        self.assertIn("timeline", data)
        self.assertEqual(len(data["timeline"]["lineup"]), 11)
        self.assertEqual(data["game"]["league"]["round"], 1)

    def test_watch_must_be_exactly_true(self):
        data = self.client.post("/api/match", json={"watch": 1}).get_json()

        self.assertTrue(data["success"])
        self.assertNotIn("timeline", data)

    def test_rest_gives_no_timeline(self):
        self.client.post("/api/match", json={"watch": True})

        data = self.client.post("/api/match", json={"watch": True}).get_json()

        self.assertFalse(data["success"])
        self.assertNotIn("timeline", data)


if __name__ == "__main__":
    unittest.main()
