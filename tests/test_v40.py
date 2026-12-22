import copy
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import game as game_module  # noqa: E402
from game import (  # noqa: E402
    CHALLENGE_KEYS, HISTORY_CAP, KIT_PATTERNS, Game, clean_history,
    clean_kit, clean_records
)

START = 1000.0

KIT = {
    "home": {"pattern": "rayas", "c1": 0, "c2": 21},
    "away": {"pattern": "banda", "c1": 5, "c2": 10}
}


def make(seed=7):
    game = Game(rng=random.Random(seed))
    game.tick(START)
    return game


def play_season(game, start=START):
    now = start

    while not game.league["finished"]:
        now += game_module.MATCH_COOLDOWN + 1
        game.play_round(now)

    return now


class CountingRandom(random.Random):
    """Cuenta las llamadas al generador del juego."""

    calls = 0

    def random(self):
        type(self).calls += 1
        return super().random()

    def randint(self, a, b):
        type(self).calls += 1
        return super().randint(a, b)


class KitTests(unittest.TestCase):

    def test_clean_kit_accepts_valid(self):
        self.assertEqual(clean_kit(KIT), KIT)

        for pattern in KIT_PATTERNS:
            kit = copy.deepcopy(KIT)
            kit["home"]["pattern"] = pattern
            self.assertEqual(clean_kit(kit), kit)

    def test_clean_kit_rejects_invalid(self):
        bad = []

        for change in (
            ("home", "pattern", "lunares"), ("home", "c1", 99),
            ("home", "c1", -1), ("home", "c1", True),
            ("away", "c2", "5"), ("away", "c2", 5)
        ):
            kit = copy.deepcopy(KIT)
            kit[change[0]][change[1]] = change[2]
            bad.append(kit)

        bad += [None, [], "x", {}, {"home": KIT["home"]},
                {"away": KIT["away"]}, {"home": 1, "away": 2}]

        for kit in bad:
            self.assertIsNone(clean_kit(kit), kit)

    def test_clean_kit_drops_extra_keys(self):
        kit = copy.deepcopy(KIT)
        kit["home"]["evil"] = "<script>"
        kit["extra"] = 1

        self.assertEqual(clean_kit(kit), KIT)

    def test_customize_saves_and_clears_kit(self):
        game = make()

        ok, _ = game.customize_club({"kit": KIT})
        self.assertTrue(ok)
        self.assertEqual(game.club["kit"], KIT)
        self.assertEqual(game.club_view()["kit"], KIT)

        ok, message = game.customize_club({"kit": {"home": 1}})
        self.assertFalse(ok)
        self.assertEqual(game.club["kit"], KIT)
        self.assertIn("camisetas", message)

        ok, _ = game.customize_club({"short": "ABC"})
        self.assertTrue(ok)
        self.assertEqual(game.club["kit"], KIT)

        ok, _ = game.customize_club({"kit": None})
        self.assertTrue(ok)
        self.assertNotIn("kit", game.club)
        self.assertIsNone(game.club_view()["kit"])

    def test_kit_survives_save_and_rename(self):
        game = make()
        game.customize_club({"kit": KIT})

        loaded = Game.from_dict(copy.deepcopy(game.to_dict()))
        self.assertEqual(loaded.club["kit"], KIT)

        game.customize_club({"name": "Los Nuevos de Siempre"})
        self.assertEqual(game.club["kit"], KIT)

    def test_broken_saved_kit_is_dropped(self):
        data = make().to_dict()
        data["club"]["kit"] = {"home": {"pattern": "x"}, "away": 3}

        loaded = Game.from_dict(data)
        self.assertNotIn("kit", loaded.club)

    def test_old_save_without_kit(self):
        data = make().to_dict()
        data["club"].pop("kit", None)

        loaded = Game.from_dict(data)
        self.assertIsNone(loaded.club_view()["kit"])


class RecordsTests(unittest.TestCase):

    def record(self, game, mine, theirs, outcome=None, rival="X"):
        if outcome is None:
            outcome = (
                "win" if mine > theirs else "draw" if mine == theirs
                else "loss"
            )

        game.update_records(mine, theirs, outcome, rival, "Liga", True)

    def test_scripted_results(self):
        game = make()
        records = game.records

        self.assertIsNone(records["biggest_win"])

        self.record(game, 2, 0)
        self.record(game, 3, 1)
        self.record(game, 4, 2)
        self.assertEqual(records["streak"], 3)
        self.assertEqual(records["best_streak"], 3)
        self.assertEqual(
            (records["biggest_win"]["mine"], records["biggest_win"]["theirs"]),
            (4, 2)
        )

        self.record(game, 0, 0)
        self.assertEqual(records["streak"], 0)
        self.assertEqual(records["best_streak"], 3)

        self.record(game, 5, 0, rival="Goleado")
        self.assertEqual(records["biggest_win"]["rival"], "Goleado")
        self.assertEqual(records["top_score_match"]["mine"], 5)

        # Mismo margen y más goles: reemplaza; menos goles, no
        self.record(game, 6, 1, rival="Mas goles")
        self.assertEqual(records["biggest_win"]["rival"], "Mas goles")
        self.assertEqual(records["top_score_match"]["mine"], 6)
        self.record(game, 4, 0, rival="Menos")
        self.assertEqual(records["biggest_win"]["rival"], "Mas goles")

        self.record(game, 0, 1)
        self.record(game, 1, 4)
        self.assertEqual(
            (records["worst_loss"]["mine"], records["worst_loss"]["theirs"]),
            (1, 4)
        )
        self.record(game, 0, 3)
        self.assertEqual(records["worst_loss"]["theirs"], 4)

    def test_penalty_win_extends_streak_without_margin(self):
        game = make()

        self.record(game, 1, 1, outcome="win")
        self.assertEqual(game.records["streak"], 1)
        self.assertIsNone(game.records["biggest_win"])

        self.record(game, 0, 0, outcome="loss")
        self.assertEqual(game.records["streak"], 0)
        self.assertIsNone(game.records["worst_loss"])

    def test_season_updates_records_and_history(self):
        game = make()
        play_season(game)

        self.assertGreater(game.stats["matches"], 0)
        self.assertEqual(len(game.history), 1)

        row = game.history[0]
        team = game.team_by_id(0)

        self.assertEqual(row["season"], 1)
        self.assertEqual(row["points"], team["pts"])
        self.assertEqual(row["gf"], team["gf"])
        self.assertEqual(row["ga"], team["gc"])
        self.assertEqual(row["position"], game.player_position())
        self.assertEqual(row["league"], row["position"] == 1)

        view = game.records_view()
        self.assertEqual(view["totals"]["matches"], game.stats["matches"])
        self.assertEqual(len(view["seasons"]), 1)
        self.assertIn("division_name", view["seasons"][0])
        self.assertGreaterEqual(
            view["best_streak"], view["streak"]
        )

        goals = [s["goals"] for s in view["scorers"]]
        self.assertEqual(goals, sorted(goals, reverse=True))
        self.assertLessEqual(len(view["scorers"]), 10)

    def test_history_is_written_once_per_season(self):
        game = make()
        play_season(game)
        game.push_history(1)

        self.assertEqual(len(game.history), 1)

    def test_cup_trophy_after_season_marks_the_row(self):
        game = make()
        play_season(game)
        self.assertFalse(game.history[0]["cup"])

        game.award_trophy("cup")
        self.assertTrue(game.history[0]["cup"])

    def test_history_cap(self):
        game = make()
        play_season(game)

        for _ in range(HISTORY_CAP + 5):
            game.season += 1
            game.push_history(2)

        self.assertEqual(len(game.history), HISTORY_CAP)
        self.assertEqual(game.history[-1]["season"], game.season)
        self.assertGreater(game.history[0]["season"], 1)

    def test_save_roundtrip_and_refound_keep(self):
        game = make()
        play_season(game)
        before = (copy.deepcopy(game.records), copy.deepcopy(game.history))

        loaded = Game.from_dict(copy.deepcopy(game.to_dict()))
        self.assertEqual(loaded.records, before[0])
        self.assertEqual(loaded.history, before[1])

    def test_old_save_and_garbage(self):
        data = make().to_dict()
        data.pop("records")
        data.pop("history")

        loaded = Game.from_dict(data)
        self.assertEqual(loaded.history, [])
        self.assertEqual(loaded.records["best_streak"], 0)
        self.assertEqual(loaded.records_view()["seasons"], [])

        data = make().to_dict()
        data["records"] = {"biggest_win": {"mine": "x"}, "streak": -4,
                           "best_streak": True}
        data["history"] = [1, {"season": 1}, "x"]
        loaded = Game.from_dict(data)
        self.assertIsNone(loaded.records["biggest_win"])
        self.assertEqual(loaded.records["streak"], 0)
        self.assertEqual(loaded.history, [])

        self.assertEqual(clean_records(None)["best_streak"], 0)
        self.assertEqual(clean_history(None), [])


class ChallengeTests(unittest.TestCase):

    def test_exists_and_valid(self):
        game = make()
        challenge = game.objectives["challenge"]

        self.assertIn(challenge["key"], CHALLENGE_KEYS)
        self.assertEqual(challenge["progress"], 0)
        self.assertFalse(challenge["claimed"])
        self.assertEqual(
            challenge["reward"],
            round(game_module.OBJ_CHALLENGE_REWARD * game.win_unit())
        )

        view = game.get_state(START)["objectives"]["challenge"]
        self.assertEqual(view["key"], challenge["key"])
        self.assertTrue(view["text"])
        self.assertFalse(view["done"])

    def test_deterministic_and_not_touching_game_rng(self):
        CountingRandom.calls = 0
        game = Game(rng=CountingRandom(3))
        game.tick(START)
        calls = CountingRandom.calls

        first = game.build_challenge(20000)
        again = game.build_challenge(20000)

        self.assertEqual(first, again)
        self.assertEqual(CountingRandom.calls, calls)

        keys = {game.build_challenge(day)["key"] for day in range(300)}
        self.assertGreater(len(keys), 2)
        self.assertTrue(keys <= set(CHALLENGE_KEYS))

    def test_eligibility(self):
        game = make()

        game.cup = None
        self.assertFalse(game.challenge_eligible("cup"))
        self.assertTrue(game.challenge_eligible("classic"))

        for day in range(200):
            self.assertNotEqual(
                game.build_challenge(day)["key"], "cup"
            )

        game.league["finished"] = True
        self.assertFalse(game.challenge_eligible("classic"))

    def facts(self, **change):
        base = {
            "win": True, "away": False, "mine": 1, "clean": False,
            "comeback": False, "brace": False, "classic": False,
            "won": True, "cup_tie": False
        }
        base.update(change)
        return base

    def test_feed_each_kind(self):
        cases = {
            "away_clean": (
                self.facts(away=True, clean=True),
                self.facts(away=False, clean=True),
                self.facts(away=True, clean=False)
            ),
            "comeback": (
                self.facts(comeback=True), self.facts()
            ),
            "brace": (self.facts(brace=True), self.facts()),
            "four": (self.facts(mine=4), self.facts(mine=3)),
            "classic": (
                self.facts(classic=True),
                self.facts(classic=True, won=False, win=False)
            ),
            "cup": (self.facts(cup_tie=True), self.facts())
        }

        # Los desafíos de V42 se prueban en test_metas_v2
        self.assertTrue(set(cases) <= set(CHALLENGE_KEYS))

        for key, (good, bad) in (
            (k, (v[0], v[1:])) for k, v in cases.items()
        ):
            game = make()
            game.objectives["challenge"]["key"] = key

            for facts in bad:
                game.feed_challenge(facts)
                self.assertEqual(
                    game.objectives["challenge"]["progress"], 0, key
                )

            game.feed_challenge(good)
            self.assertEqual(game.objectives["challenge"]["progress"], 1, key)

    def test_match_facts(self):
        game = make()

        def goal(side, minute):
            return {"kind": "goal", "side": side, "minute": minute}

        result = {
            "events": [
                goal("away", 10), goal("home", 30), goal("home", 60),
                {"kind": "chance", "side": "away", "minute": 70}
            ],
            "authors": {"home": [4, 4], "away": []}
        }

        facts = game.match_facts(result, True, 2, 1, False)
        self.assertTrue(facts["comeback"])
        self.assertTrue(facts["brace"])
        self.assertTrue(facts["win"])
        self.assertFalse(facts["away"])

        facts = game.match_facts(result, False, 1, 2, False)
        self.assertFalse(facts["comeback"])
        self.assertTrue(facts["away"])
        self.assertFalse(facts["win"])

        result["authors"]["home"] = [4, 5]
        self.assertFalse(
            game.match_facts(result, True, 2, 1, False)["brace"]
        )

    def test_claim_flow(self):
        game = make()
        coins = game.coins

        self.assertFalse(game.claim_challenge())
        self.assertEqual(game.coins, coins)
        self.assertEqual(game.claimable_goals(), 0)

        game.objectives["challenge"]["progress"] = 1
        self.assertEqual(game.claimable_goals(), 1)
        self.assertTrue(game.claim_challenge())
        self.assertEqual(game.coins, coins + game.inc(
            game.objectives["challenge"]["reward"]))
        self.assertEqual(game.stats["objectives_done"], 1)
        self.assertFalse(game.claim_challenge())
        self.assertEqual(game.claimable_goals(), 0)

        # No cuenta para el cofre de los tres
        self.assertFalse(game.objective_bonus_ready())

    def test_season_plays_feed_challenge(self):
        game = make()
        game.objectives["challenge"]["key"] = "four"
        game.objectives["challenge"]["progress"] = 0
        game.objectives["day"] = game.objective_day(START)

        play_season(game)

        # Si en alguna fecha metió 4 o más, quedó cumplido
        scored_four = (
            game.records["top_score_match"] is not None
            and game.records["top_score_match"]["mine"] >= 4
        )
        challenge = (game.objectives or {}).get("challenge")

        if challenge is not None and scored_four:
            self.assertEqual(challenge["progress"], 1)

    def test_old_objectives_get_a_challenge(self):
        game = make()
        data = copy.deepcopy(game.to_dict())
        data["objectives"].pop("challenge")

        loaded = Game.from_dict(data)
        self.assertNotIn("challenge", loaded.objectives)

        loaded.tick(START + 5)
        self.assertIn("challenge", loaded.objectives)
        self.assertEqual(
            loaded.objectives["challenge"]["key"],
            game.objectives["challenge"]["key"]
        )

    def test_broken_challenge_is_dropped(self):
        game = make()
        data = copy.deepcopy(game.to_dict())
        data["objectives"]["challenge"] = {"key": "x", "target": 1}

        loaded = Game.from_dict(data)
        self.assertNotIn("challenge", loaded.objectives)
        self.assertEqual(len(loaded.objectives["items"]), 3)

    def test_state_without_objectives(self):
        game = make()
        game.objectives = None
        self.assertEqual(game.claimable_goals(), 0)
        self.assertIsNone(game.objectives_view(START)["challenge"])
        self.assertFalse(game.claim_challenge())


if __name__ == "__main__":
    unittest.main()
