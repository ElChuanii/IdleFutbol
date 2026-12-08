import json
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import TIMELINE_VERSION, Game  # noqa: E402

NOW = 10 ** 9
BOOKENDS = ("kickoff", "halftime", "fulltime")
TYPES = {
    "tiki", "banda", "corner", "falta", "contra", "filtrado", "distancia",
    "gambeta", "saque_arco", "saque_lateral", "despeje", "atajada"
}


def played(seed):
    game = Game(rng=random.Random(seed))
    lineup = game.watch_lineup()
    game.play_round(NOW)

    return game, lineup


# ======================================================
# V34: JUGADAS DEL VISOR
# ======================================================

class PlaysTests(unittest.TestCase):

    def timelines(self, count=60):
        for seed in range(1, count):
            game, lineup = played(seed)
            yield game, lineup, game.match_timeline(lineup)

    def test_version_two(self):
        self.assertEqual(TIMELINE_VERSION, 2)

        for _, _, tl in self.timelines(5):
            self.assertEqual(tl["v"], 2)
            self.assertIn("plays", tl)
            self.assertIn("phases", tl)

    def test_sorted_and_not_overlapping(self):
        for _, _, tl in self.timelines():
            previous = 0

            for play in tl["plays"]:
                self.assertIn(play["type"], TYPES)
                self.assertIn(play["side"], ("home", "away"))
                self.assertGreaterEqual(play["m"], previous)
                self.assertGreaterEqual(play["end"], play["m"])
                self.assertLessEqual(play["end"], 90)
                self.assertTrue(
                    play["end"] <= 45 or play["m"] >= 45, play
                )
                previous = play["end"]

    def test_every_event_has_one_play(self):
        for _, _, tl in self.timelines():
            wanted = [
                i for i, e in enumerate(tl["events"])
                if e["kind"] not in BOOKENDS
            ]
            seen = [
                p["event"] for p in tl["plays"] if p["event"] is not None
            ]

            self.assertEqual(sorted(seen), wanted)

    def test_play_matches_event(self):
        for _, _, tl in self.timelines():
            for play in tl["plays"]:

                if play["event"] is None:
                    self.assertNotIn(play["outcome"], ("goal", "save", "post",
                                                       "card"))
                    continue

                event = tl["events"][play["event"]]
                kind = event["kind"]

                self.assertEqual(play["end"], event["minute"])

                if kind == "goal":
                    self.assertEqual(play["outcome"], "goal")
                    self.assertEqual(play["side"], event["side"])
                elif kind == "corner":
                    self.assertEqual(play["type"], "corner")
                    self.assertEqual(play["side"], event["side"])
                elif kind == "yellow":
                    self.assertEqual(play["type"], "falta")
                    self.assertEqual(play["outcome"], "card")
                    self.assertNotEqual(play["side"], event["side"])
                elif kind == "save":
                    self.assertEqual(play["outcome"], "save")
                    self.assertNotEqual(play["side"], event["side"])
                elif kind == "post":
                    self.assertEqual(play["outcome"], "post")
                    self.assertEqual(play["side"], event["side"])
                elif kind == "chance":
                    self.assertEqual(play["outcome"], "wide")
                    self.assertEqual(play["side"], event["side"])

    def test_my_scorer_is_the_protagonist(self):
        checked = 0

        for _, _, tl in self.timelines():
            for play in tl["plays"]:

                if play["event"] is None:
                    continue

                event = tl["events"][play["event"]]

                if event["kind"] == "goal" and event["is_player"]:
                    if event["scorer_id"] is not None:
                        self.assertEqual(play["actors"][0], event["scorer_id"])
                        checked += 1

        self.assertGreater(checked, 0)

    def test_actors_belong_to_the_right_side(self):
        for _, lineup, tl in self.timelines():
            ids = {p["id"] for p in lineup}
            mine = "home" if tl["home"]["mine"] else "away"

            for play in tl["plays"]:
                self.assertTrue(play["actors"])
                self.assertEqual(
                    len(play["actors"]), len(set(play["actors"]))
                )

                for actor in play["actors"]:
                    if play["side"] == mine:
                        self.assertIn(actor, ids)
                    else:
                        self.assertTrue(2 <= actor <= 11)

    def test_deterministic_and_pure(self):
        game, lineup = played(7)

        rng_before = game.rng.getstate()
        data_before = json.dumps(game.to_dict(), sort_keys=True)
        match_before = json.dumps(game.last_match, sort_keys=True)

        first = game.match_timeline(lineup)
        second = game.match_timeline(lineup)

        self.assertEqual(first["plays"], second["plays"])
        self.assertEqual(game.rng.getstate(), rng_before)
        self.assertEqual(
            json.dumps(game.to_dict(), sort_keys=True), data_before
        )
        self.assertEqual(
            json.dumps(game.last_match, sort_keys=True), match_before
        )

    def test_payload_is_small(self):
        for _, _, tl in self.timelines(80):
            self.assertLess(len(json.dumps(tl)), 15000)

    def test_variety_and_text(self):
        kinds = set()
        texts = 0

        for _, _, tl in self.timelines(80):
            for play in tl["plays"]:
                kinds.add(play["type"])
                texts += 1 if play.get("text") else 0

        self.assertEqual(kinds, TYPES)
        self.assertGreater(texts, 0)


if __name__ == "__main__":
    unittest.main()
