import copy
import json
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import game as game_module  # noqa: E402
from game import (  # noqa: E402
    ACHIEVEMENT_KEYS, ACHIEVEMENTS, CHALLENGE_KEYS, OBJECTIVE_KEYS,
    OBJECTIVES, REAL_PLAYERS, Game
)

START = 1000.0

NEW_OBJECTIVES = (
    "motivate", "away_win", "away_clean", "narrow", "sell", "search",
    "scout", "levels"
)
NEW_CHALLENGES = ("big5", "hattrick", "narrow", "captain", "star", "down2")
NEW_ACHIEVEMENTS = (
    "estrellas", "icono", "idolos", "dt", "capitan", "quimica", "camiseta",
    "racha", "veteranos", "especial", "motivador", "busquedas", "ojeados",
    "vendedor", "triplete", "bolsa", "niveles", "cruces", "visitante"
)


def make(seed=7):
    game = Game(rng=random.Random(seed))
    game.tick(START)
    return game


def one_objective(game, key, target=1):
    game.objectives["items"] = [{
        "key": key, "level": "easy", "target": target, "progress": 0,
        "reward": 1, "claimed": False
    }]

    return game.objectives["items"][0]


def result(home, away, authors_home=(), authors_away=(), events=()):
    return {
        "home_goals": home, "away_goals": away,
        "authors": {"home": list(authors_home), "away": list(authors_away)},
        "events": list(events)
    }


def goal(side, minute):
    return {"kind": "goal", "side": side, "minute": minute}


def star_player(game, weight=None):
    star = next(
        p for p in REAL_PLAYERS
        if p["position"] == "DEL" and (weight is None or p["weight"] == weight)
    )
    player = game.players[-1]
    player["real_player_id"] = star["id"]

    return player


class DefinitionTests(unittest.TestCase):

    def test_new_keys_exist(self):
        self.assertTrue(set(NEW_OBJECTIVES) <= set(OBJECTIVE_KEYS))
        self.assertTrue(set(NEW_CHALLENGES) <= set(CHALLENGE_KEYS))
        self.assertTrue(set(NEW_ACHIEVEMENTS) <= set(ACHIEVEMENT_KEYS))
        self.assertEqual(len(set(ACHIEVEMENT_KEYS)), len(ACHIEVEMENT_KEYS))

    def test_achievement_shape(self):
        for key, name, text, source, tiers, glory in ACHIEVEMENTS:
            self.assertEqual(list(tiers), sorted(set(tiers)), key)
            self.assertIn(glory, (0, 1, 2), key)
            self.assertIn("{n}", text) if len(tiers) > 1 else None

    def test_stat_keys_default_zero(self):
        game = make()
        for key in (
            "away_wins", "hat_tricks", "captain_wins", "stars_signed",
            "special_trainings", "motivations", "searches"
        ):
            self.assertEqual(game.stats[key], 0, key)


class ObjectiveTests(unittest.TestCase):

    def test_motivate(self):
        game = make()
        item = one_objective(game, "motivate")
        player = game.players[0]
        player["form"] = "bad"
        self.assertTrue(game.motivate_player(player["id"]))
        self.assertEqual(item["progress"], 1)
        self.assertEqual(game.stats["motivations"], 1)

    def test_away_wins_and_clean_and_narrow(self):
        game = make()
        away = one_objective(game, "away_win")
        clean = {"key": "away_clean", "level": "easy", "target": 1,
                 "progress": 0, "reward": 1, "claimed": False}
        narrow = {"key": "narrow", "level": "easy", "target": 1,
                  "progress": 0, "reward": 1, "claimed": False}
        game.objectives["items"] += [clean, narrow]

        game.count_match(1, 0, "win", 10, False, "X", "Liga", False)
        self.assertEqual(
            (away["progress"], clean["progress"], narrow["progress"]),
            (1, 1, 1)
        )

        # de local no cuenta de visitante; goleada no es "por la mínima"
        game.count_match(4, 0, "win", 10, False, "X", "Liga", True)
        game.count_match(2, 1, "loss", 10, False, "X", "Liga", False)
        self.assertEqual(
            (away["progress"], clean["progress"], narrow["progress"]),
            (1, 1, 1)
        )
        self.assertEqual(game.stats["away_wins"], 1)

    def test_sell_search_scout_levels(self):
        game = make()
        game.coins = 10 ** 9

        sell = one_objective(game, "sell")
        sub = game.players[0]
        game.players.remove(sub)
        game.bench.append(sub)
        self.assertTrue(game.sell_player(sub["id"]))
        self.assertEqual(sell["progress"], 1)

        search = one_objective(game, "search")
        self.assertTrue(game.start_search())
        self.assertEqual(search["progress"], 1)
        self.assertEqual(game.stats["searches"], 1)

        scout = one_objective(game, "scout")
        self.assertTrue(game.send_scout(next(iter(game_module.REGIONS))))
        self.assertEqual(scout["progress"], 1)

        levels = one_objective(game, "levels", 3)
        player = game.players[1]
        player["level_cap"] = 100
        game.add_xp(player, 10 ** 6)
        self.assertGreaterEqual(levels["progress"], 3)
        self.assertGreater(game.stats["levels_gained"], 3)

    def test_eligibility(self):
        game = make()
        game.bench = []
        game.bids = []
        self.assertFalse(game.objective_eligible("sell"))
        game.bids.append({"id": 1})
        self.assertTrue(game.objective_eligible("sell"))
        game.coins = 0
        self.assertFalse(game.objective_eligible("search"))
        self.assertFalse(game.objective_eligible("scout"))
        for p in game.players:
            p["level"] = p["level_cap"] = 50
        self.assertFalse(game.objective_eligible("levels"))

    def test_all_templates_have_scale(self):
        for key, text, targets, counters in OBJECTIVES:
            self.assertLess(targets[0], targets[1], key)
            self.assertTrue(counters, key)

    def test_pool_draws_new_ones_deterministically(self):
        seen = set()
        for day in range(300):
            a, b = make(), make()
            for g in (a, b):
                g.coins = 10 ** 6
                g.bench.append(copy.deepcopy(g.players[0]))
            a, b = a.build_objectives(day), b.build_objectives(day)
            self.assertEqual(a, b)
            seen |= {i["key"] for i in a["items"]}
        self.assertTrue(set(NEW_OBJECTIVES) <= seen)

    def test_rng_untouched(self):
        a = make()
        b = make()
        a.build_objectives(77)
        self.assertEqual(a.rng.getstate(), b.rng.getstate())


class ChallengeTests(unittest.TestCase):

    def facts(self, **change):
        base = {
            "win": True, "away": False, "mine": 1, "clean": False,
            "comeback": False, "brace": False, "classic": False,
            "won": True, "cup_tie": False, "diff": 1, "hattricks": 0,
            "captain_in": False, "captain_scored": False,
            "star_scored": False, "down2": False
        }
        base.update(change)
        return base

    def test_feed_each_new_kind(self):
        cases = {
            "big5": (self.facts(diff=5, mine=5), self.facts(diff=4)),
            "hattrick": (self.facts(hattricks=1), self.facts()),
            "narrow": (
                self.facts(mine=1, clean=True),
                self.facts(mine=2, clean=True),
                self.facts(mine=1, clean=False)
            ),
            "captain": (self.facts(captain_scored=True), self.facts()),
            "star": (self.facts(star_scored=True), self.facts()),
            "down2": (self.facts(down2=True), self.facts())
        }
        self.assertEqual(set(cases), set(NEW_CHALLENGES))

        for key, (good, *bad) in cases.items():
            game = make()
            game.objectives["challenge"]["key"] = key
            for facts in bad:
                game.feed_challenge(facts)
                self.assertEqual(
                    game.objectives["challenge"]["progress"], 0, key
                )
            game.feed_challenge(good)
            self.assertEqual(game.objectives["challenge"]["progress"], 1, key)

    def test_match_facts_real(self):
        game = make()
        captain = game.players[3]
        star = star_player(game)
        game.set_captain(captain["id"])
        game.captain_id = captain["id"]

        res = result(
            4, 2, [captain["id"], star["id"], star["id"], star["id"]],
            events=[goal("away", 5), goal("away", 9), goal("home", 20),
                    goal("home", 30), goal("home", 40), goal("home", 50),
                    goal("away", 60)]
        )
        facts = game.match_facts(res, True, 4, 2, False)
        self.assertEqual(facts["hattricks"], 1)
        self.assertTrue(facts["captain_scored"])
        self.assertTrue(facts["star_scored"])
        self.assertTrue(facts["down2"])
        self.assertEqual(facts["diff"], 2)

        res = result(1, 0, [], events=[goal("home", 3)])
        facts = game.match_facts(res, True, 1, 0, False)
        self.assertFalse(facts["down2"])
        self.assertFalse(facts["captain_scored"])

    def test_eligibility(self):
        game = make()
        game.captain_id = None
        self.assertFalse(game.challenge_eligible("captain"))
        game.captain_id = game.players[0]["id"]
        self.assertTrue(game.challenge_eligible("captain"))
        self.assertFalse(game.challenge_eligible("star"))
        star_player(game)
        self.assertTrue(game.challenge_eligible("star"))
        for day in range(200):
            key = game.build_challenge(day)["key"]
            self.assertIn(key, CHALLENGE_KEYS)

        game.captain_id = None
        for p in game.players:
            p.pop("real_player_id", None)
        for day in range(300):
            self.assertNotIn(
                game.build_challenge(day)["key"], ("captain", "star")
            )

    def test_register_feeds_counters_and_challenge(self):
        game = make()
        captain = game.players[3]
        game.captain_id = captain["id"]
        game.objectives["challenge"]["key"] = "captain"
        home = {"is_player": True, "name": "A"}
        away = {"is_player": False, "name": "B"}
        res = result(
            3, 0, [captain["id"]] * 3, events=[goal("home", 1)] * 3
        )
        game.register_player_match(home, away, res, 1)
        self.assertEqual(game.stats["hat_tricks"], 1)
        self.assertEqual(game.stats["captain_wins"], 1)
        self.assertEqual(game.objectives["challenge"]["progress"], 1)


class AchievementTests(unittest.TestCase):

    def value(self, game, key):
        source = next(a[3] for a in ACHIEVEMENTS if a[0] == key)
        return game.achievement_value(source)

    def test_derived_values(self):
        game = make()
        self.assertEqual(self.value(game, "estrellas"), 0)
        self.assertEqual(self.value(game, "icono"), 0)
        star_player(game, 1)
        self.assertEqual(self.value(game, "estrellas"), 1)
        self.assertEqual(self.value(game, "icono"), 1)

        game.players[0]["eternal"] = True
        self.assertEqual(self.value(game, "idolos"), 1)

        self.assertEqual(self.value(game, "camiseta"), 0)
        game.club["kit"] = {"home": {}, "away": {}}
        self.assertEqual(self.value(game, "camiseta"), 1)

        game.records["best_streak"] = 12
        self.assertEqual(self.value(game, "racha"), 12)

        game.coins = 5 * 10 ** 9
        self.assertEqual(self.value(game, "bolsa"), 5 * 10 ** 9)

        self.assertEqual(self.value(game, "dt"), 0)
        game.legend_coach = {"name": "X", "position": "DEL", "season": 1}
        self.assertEqual(self.value(game, "dt"), 1)

    def test_chemistry_best_sticks(self):
        game = make()
        for p in game.players:
            p["joined_season"] = game.season - 4
            p["country"] = "AR"
        game.note_chemistry()
        self.assertEqual(game.stats["chem_best"], 100)
        for p in game.players:
            p["joined_season"] = game.season
        self.assertEqual(self.value(game, "quimica"), 100)

    def test_counters(self):
        game = make()
        game.coins = 10 ** 9
        game.bench.append(copy.deepcopy(game.players[0]))
        game.bench[-1]["id"] = 9001
        bid = {"id": 1, "player_id": 9001, "club": "Z", "amount": 10,
               "matches_left": 5}
        game.bids.append(bid)
        self.assertTrue(game.accept_bid(1))
        self.assertEqual(self.value(game, "vendedor"), 1)

        game.finish_special_training(game.players[0])
        self.assertEqual(self.value(game, "especial"), 1)

        game.bump("seasons")
        self.assertEqual(self.value(game, "veteranos"), 1)
        game.bump("cup_ties_won", 3)
        self.assertEqual(self.value(game, "cruces"), 3)

        game.gloria = 10
        game.hall_of_fame.append({
            "name": "Viejo Crack", "position": "DEL", "country": "AR"
        })
        self.assertTrue(game.hire_legend(0))
        self.assertEqual(game.stats["coaches_hired"], 1)

    def test_buy_star(self):
        game = make()
        game.division = 1
        game.coins = 10 ** 15
        star = next(p for p in REAL_PLAYERS if p["weight"] == 1)
        offer = game.generate_offer(star["position"])
        offer.update({
            "real_player_id": star["id"], "country": star["country"],
            "talent": star["talent"], "position": star["position"]
        })
        game.market.append(offer)
        self.assertTrue(game.buy_player(offer["id"]))
        self.assertEqual(game.stats["stars_signed"], 1)
        self.assertEqual(game.stats["icons_signed"], 1)

    def test_scouted_counter(self):
        game = make()
        game.coins = 10 ** 9
        self.assertTrue(game.send_scout(next(iter(game_module.REGIONS))))
        for mission in game.missions:
            mission["matches_left"] = 0
        game.resolve_missions()
        self.assertGreaterEqual(game.stats["youths_scouted"], 1)

    def test_claim_new_achievements(self):
        game = make()
        game.coins = 10 ** 9
        before = game.achievements_view()
        row = next(a for a in before if a["key"] == "bolsa")
        self.assertTrue(row["claimable"])
        self.assertTrue(game.claim_achievement("bolsa"))
        self.assertEqual(game.achievements["bolsa"], 1)

        game.stats["motivations"] = 10
        self.assertTrue(game.claim_achievement("motivador"))

    def test_round_trip_and_old_save(self):
        game = make()
        game.bump("hat_tricks", 2)
        loaded = Game.from_dict(json.loads(json.dumps(game.to_dict())))
        self.assertEqual(loaded.stats["hat_tricks"], 2)

        data = game.to_dict()
        for key in list(data["stats"]):
            if key in game_module.STAT_KEYS[-13:]:
                del data["stats"][key]
        old = Game.from_dict(data)
        self.assertEqual(old.stats["hat_tricks"], 0)
        self.assertEqual(old.stats["chem_best"], 0)
        old.tick(START + 5)
        self.assertEqual(len(old.achievements_view()), len(ACHIEVEMENTS))

    def test_shipped_saves_load(self):
        base = os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "saves")
        for name in ("partida.json", "nacional.json"):
            path = os.path.join(base, name)
            if not os.path.exists(path):
                continue
            with open(path, encoding="utf-8") as handle:
                game = Game.from_dict(json.load(handle))
            self.assertEqual(
                len(game.achievements_view()), len(ACHIEVEMENTS)
            )


if __name__ == "__main__":
    unittest.main()
