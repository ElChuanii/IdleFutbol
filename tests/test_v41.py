import copy
import os
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
import game as game_module  # noqa: E402
from game import (  # noqa: E402
    BENCH_SIZE, CAPTAIN_MULT, CHEMISTRY_CAP, COACH_BONUS, COACH_GLORY_COST,
    FORM_RECOVER_CHANCE, POSITIONS, SECONDARY_OPTIONS,
    SECONDARY_STAT_FACTOR, Game, chemistry, clean_legend_coach,
    player_form, private_rng, secondary_position, slot_position
)


def make(seed=7):
    game = Game(rng=random.Random(seed))
    game.coins = 10 ** 12
    return game


def neutral(game):
    """Plantel sin rasgos ni formas: la fuerza solo depende del nivel."""

    for player in game.all_players():
        player["trait"] = None
        player["age"] = 24
        player.pop("form", None)


def no_chemistry(test):
    test.addCleanup(setattr, game_module, "CHEMISTRY_CAP",
                    game_module.CHEMISTRY_CAP)
    game_module.CHEMISTRY_CAP = 0


def bench_player(game, base, player_id, name, **extra):
    sub = dict(base, id=player_id, name=name)
    sub.pop("special_training", None)
    sub.pop("played_as", None)
    sub.update(extra)
    game.bench.append(sub)
    return sub


def hall_entry(name="Don Leyenda", position="DEL"):
    return {
        "name": name, "position": position, "rarity": "legend",
        "trait": None, "from_season": 1, "to_season": 5, "age": 36,
        "matches": 200, "goals": 80, "titles": 4, "awards": 2,
        "level": 100, "overall": 70.0, "score": 500, "country": "AR"
    }


def find_with_secondary(position, want=None):
    """Un jugador (dict mínimo) con puesto secundario."""

    for number in range(1000, 3000):
        player = {"id": number, "name": "Cand%d" % number,
                  "position": position}
        second = secondary_position(player)

        if second is not None and (want is None or second == want):
            return player

    raise AssertionError("no hay candidato")


class PowerBaselineTests(unittest.TestCase):

    def test_default_power_is_bit_identical(self):
        no_chemistry(self)
        game = make()
        neutral(game)

        for index, player in enumerate(game.players):
            player["level"] = 3 + index * 4

        self.assertIsNone(game.captain_id)
        self.assertIsNone(game.legend_coach)
        self.assertEqual(game.team_power(), game.legacy_power())

    def test_other_formation_is_bit_identical(self):
        no_chemistry(self)
        game = make()
        neutral(game)

        for index, player in enumerate(game.players):
            player["level"] = 3 + index * 4

        game.formation = "4-4-2"
        game.players = game.rebuild_lineup(game.players)
        power = game.team_power()
        tilt = game_module.FORMATIONS["4-4-2"]["tilt"]
        raw = game.line_power()

        if tilt != 1.0:
            raw["offense"] *= tilt
            raw["defense"] /= tilt

        self.assertEqual(power, raw)

    def test_chemistry_scales_offense_and_defense(self):
        game = make()
        neutral(game)

        value = chemistry(game.players, game.season)
        base = dict(game.legacy_power())
        power = game.team_power()

        self.assertEqual(power["strength"], base["strength"])
        self.assertAlmostEqual(
            power["offense"], base["offense"] * (1.0 + value), places=9)
        self.assertAlmostEqual(
            power["defense"], base["defense"] * (1.0 + value), places=9)


class ChemistryTests(unittest.TestCase):

    def test_bounds(self):
        rnd = random.Random(3)
        codes = ("AR", "UY", "CL", "BR", "ES")

        for _ in range(300):
            season = rnd.randint(1, 12)
            starters = [
                {"joined_season": rnd.randint(1, season),
                 "country": rnd.choice(codes)}
                for _ in range(11)
            ]
            value = chemistry(starters, season)
            self.assertGreaterEqual(value, 0.0)
            self.assertLessEqual(value, CHEMISTRY_CAP)

    def test_zero_and_cap(self):
        mixed = [
            {"joined_season": 5, "country": code}
            for code in ("AR", "UY", "CL", "BR", "ES", "IT", "FR", "DE",
                         "PT", "PE", "CO")
        ]
        self.assertEqual(chemistry(mixed, 5), 0.0)

        veterans = [
            {"joined_season": 1, "country": "AR"} for _ in range(11)
        ]
        self.assertEqual(chemistry(veterans, 20), CHEMISTRY_CAP)

    def test_pure_function_of_the_starters(self):
        game = make()
        before = copy.deepcopy(game.players)
        first = chemistry(game.players, game.season)

        self.assertEqual(first, chemistry(game.players, game.season))
        self.assertEqual(before, game.players)

    def test_more_seasons_more_chemistry(self):
        starters = [
            {"joined_season": 1, "country": "AR" if i < 3 else "X%d" % i}
            for i in range(11)
        ]

        self.assertLess(chemistry(starters, 1), chemistry(starters, 3))
        self.assertEqual(chemistry(starters, 5), chemistry(starters, 9))

    def test_cap_zero_disables_it(self):
        no_chemistry(self)
        veterans = [
            {"joined_season": 1, "country": "AR"} for _ in range(11)
        ]

        self.assertEqual(chemistry(veterans, 9), 0.0)

    def test_view(self):
        game = make()
        view = game.get_state(1000.0)["chemistry"]

        self.assertGreaterEqual(view["pct"], 0)
        self.assertLessEqual(view["pct"], 100)
        self.assertEqual(view["cap"], CHEMISTRY_CAP)
        self.assertIn("group_size", view)


class CaptainTests(unittest.TestCase):

    def test_bonus_only_when_starter_and_available(self):
        no_chemistry(self)
        game = make()
        neutral(game)
        base = game.team_power()
        starter = game.players[5]
        sub = bench_player(game, game.players[0], 900, "Suplente Uno")

        self.assertTrue(game.set_captain(starter["id"]))
        power = game.team_power()
        self.assertEqual(power["strength"], base["strength"])
        self.assertEqual(power["offense"], base["offense"] * CAPTAIN_MULT)
        self.assertEqual(power["defense"], base["defense"] * CAPTAIN_MULT)

        starter["special_training"] = 3
        self.assertIsNone(game.captain_player())
        del starter["special_training"]

        self.assertTrue(game.set_captain(sub["id"]))
        self.assertIsNone(game.captain_player())
        self.assertEqual(game.team_power(), base)

    def test_set_and_clear(self):
        game = make()

        self.assertFalse(game.set_captain(99999))
        self.assertTrue(game.set_captain(3))
        self.assertEqual(game.captain_id, 3)
        self.assertTrue(game.set_captain(None))
        self.assertIsNone(game.captain_id)

    def test_cleared_on_sale(self):
        game = make()
        sub = bench_player(game, game.players[1], 901, "Vendido Uno")

        game.set_captain(sub["id"])
        self.assertTrue(game.sell_player(sub["id"]))
        self.assertIsNone(game.captain_id)

    def test_cleared_on_retirement(self):
        game = make()
        starter = game.players[2]
        starter["age"] = 60
        starter["retire_age"] = 35

        game.set_captain(starter["id"])
        names = game.retire_players()

        self.assertIn(starter["name"], names)
        self.assertIsNone(game.captain_id)

    def test_cleared_on_refound(self):
        game = make()
        game.set_captain(4)
        game.refound_unlocked = lambda: True

        self.assertTrue(game.refound(game_module.REFOUND_WORD))
        self.assertIsNone(game.captain_id)

    def test_cleared_when_a_bid_sells_him(self):
        game = make()
        sub = bench_player(game, game.players[1], 902, "Oferta Uno")
        game.set_captain(sub["id"])
        game.bids.append({
            "id": 1, "player_id": sub["id"], "club": "Rival", "amount": 10,
            "matches_left": 5
        })

        self.assertTrue(game.accept_bid(1))
        self.assertIsNone(game.captain_id)

    def test_form_shift_uses_the_same_private_roll(self):
        game = make()
        game.set_captain(game.players[0]["id"])
        game.players[0]["form"] = "good"

        for player in game.all_players():
            if player is not game.players[0]:
                player.pop("form", None)

        expected = {}

        for player in game.all_players():
            roll = private_rng(
                "form", game.season, game.match_count, player["id"],
                player["name"]
            ).random()
            expected[player["id"]] = roll < (
                FORM_RECOVER_CHANCE + game_module.CAPTAIN_FORM_SHIFT
            )

        rng_state = game.rng.getstate()
        game.update_form()
        self.assertEqual(game.rng.getstate(), rng_state)

        for player in game.players[1:]:
            self.assertEqual(
                player_form(player) == "good", expected[player["id"]]
            )

    def test_no_captain_keeps_the_old_thresholds(self):
        game = make()

        for player in game.all_players():
            player.pop("form", None)

        expected = {}

        for player in game.all_players():
            roll = private_rng(
                "form", game.season, game.match_count, player["id"],
                player["name"]
            ).random()
            expected[player["id"]] = roll < FORM_RECOVER_CHANCE

        game.update_form()

        for player in game.players:
            self.assertEqual(
                player_form(player) == "good", expected[player["id"]]
            )

    def test_save_roundtrip_and_sanitising(self):
        game = make()
        game.set_captain(6)
        data = game.to_dict()
        self.assertEqual(data["captain_id"], 6)
        self.assertEqual(Game.from_dict(data).captain_id, 6)

        for bad in (9999, "x", True, 1.5, None):
            data["captain_id"] = bad
            self.assertIsNone(Game.from_dict(data).captain_id)

        del data["captain_id"]
        self.assertIsNone(Game.from_dict(data).captain_id)


class SecondaryPositionTests(unittest.TestCase):

    def test_deterministic_and_adjacent(self):
        found = 0

        for number in range(600):
            for position in POSITIONS:
                player = {"id": number, "name": "Nom%d" % number,
                          "position": position}
                second = secondary_position(player)
                self.assertEqual(second, secondary_position(player))

                if position == "ARQ":
                    self.assertIsNone(second)
                    continue

                if second is not None:
                    found += 1
                    self.assertIn(second, SECONDARY_OPTIONS[position])
                    self.assertNotEqual(second, "ARQ")

        share = found / (600 * 3)
        self.assertGreater(share, 0.15)
        self.assertLess(share, 0.35)

    def test_slot_position(self):
        self.assertEqual(slot_position({"position": "DEF"}), "DEF")
        self.assertEqual(
            slot_position({"position": "DEF", "played_as": "MED"}), "MED")
        self.assertEqual(
            slot_position({"position": "DEF", "played_as": "ARQ"}), "DEF")
        self.assertEqual(
            slot_position({"position": "DEF", "played_as": "XX"}), "DEF")

    def test_swap_with_secondary_position(self):
        no_chemistry(self)
        game = make()
        neutral(game)
        starter = next(p for p in game.players if p["position"] == "DEF")
        candidate = find_with_secondary("MED", "DEF")
        sub = bench_player(
            game, next(p for p in game.players if p["position"] == "MED"),
            candidate["id"], candidate["name"], level=40
        )

        self.assertEqual(secondary_position(sub), "DEF")
        natural = game.player_stats(sub)
        self.assertTrue(game.swap_players(starter["id"], sub["id"]))
        self.assertEqual(sub["played_as"], "DEF")
        self.assertNotIn("played_as", starter)
        self.assertIn(sub, game.players)
        self.assertEqual(slot_position(sub), "DEF")

        played = game.player_stats(sub)
        reference = game.player_stats(sub, "DEF")
        self.assertEqual(played, reference)
        self.assertLessEqual(played["overall"], natural["overall"] * 1.5)

        view = game.player_view(sub, True)
        self.assertEqual(view["position"], "DEF")
        self.assertEqual(view["natural_position"], "MED")
        self.assertTrue(view["out_of_position"])

        # Vuelve a su puesto: se limpia
        self.assertTrue(game.swap_players(sub["id"], starter["id"]))
        self.assertNotIn("played_as", sub)

    def test_stat_factor(self):
        game = make()
        neutral(game)
        player = dict(game.players[5], level=30)

        player["position"] = "MED"
        natural = game.player_stats(player, "MED")
        alt = game.player_stats(player, "DEF")
        scaled = dict(player, talent=player["talent"]
                      * SECONDARY_STAT_FACTOR, position="DEF")

        self.assertEqual(alt, game.player_stats(scaled, "DEF"))
        self.assertNotEqual(natural, alt)

    def test_swap_rejects_unrelated_positions(self):
        game = make()
        starter = next(p for p in game.players if p["position"] == "DEL")
        sub = bench_player(
            game, next(p for p in game.players if p["position"] == "ARQ"),
            903, "Arquero Banco"
        )

        self.assertFalse(game.swap_players(starter["id"], sub["id"]))
        self.assertEqual(
            game.messages[-1], "Tiene que ser de la misma posición.")

    def test_best_xi_never_lowers_strength_and_roles_are_clean(self):
        for seed in range(25):
            game = make(seed)
            rnd = private_rng("v41best", seed)

            for number in range(BENCH_SIZE):
                base = game.players[(number * 3 + 1) % len(game.players)]
                bench_player(game, base, 700 + number, "Sup%d" % number,
                             level=rnd.randint(1, 70))

            for player in game.all_players():
                player["level"] = rnd.randint(1, 70)

            before = game.lineup_score(game.players)
            state = [
                (p["id"], p.get("played_as")) for p in game.all_players()
            ]
            game.best_xi_plan()
            self.assertEqual(state, [
                (p["id"], p.get("played_as")) for p in game.all_players()
            ])

            game.pick_best_xi()
            self.assertGreaterEqual(game.lineup_score(game.players), before)

            for player in game.bench:
                self.assertNotIn("played_as", player)

            for player in game.players:
                played = player.get("played_as")
                self.assertIn(played, (None, secondary_position(player)))

            counts = [
                sum(1 for p in game.players if slot_position(p) == pos)
                for pos in POSITIONS
            ]
            self.assertEqual(counts, [1, 4, 3, 3])

    def test_best_xi_can_use_a_secondary_position(self):
        game = make()
        neutral(game)

        # Un delantero flojo y un suplente de mediocampo que también
        # juega de delantero y es muchísimo mejor
        weak = next(p for p in game.players if p["position"] == "DEL")
        weak["level"] = 1

        for player in game.players:
            if player["position"] != "DEL":
                player["level"] = 200
        candidate = find_with_secondary("MED", "DEL")
        sub = bench_player(
            game, next(p for p in game.players if p["position"] == "MED"),
            candidate["id"], candidate["name"], level=150
        )
        sub["talent"] = 1.4

        self.assertTrue(game.pick_best_xi())
        self.assertIn(sub, game.players)
        self.assertEqual(sub["played_as"], "DEL")
        self.assertEqual(game.formation, "4-3-3")

    def test_formation_change_clears_roles_of_benched(self):
        game = make()
        neutral(game)

        for player in game.players:
            player["level"] = 50

        starter = next(p for p in game.players if p["position"] == "DEF")
        candidate = find_with_secondary("MED", "DEF")
        sub = bench_player(
            game, next(p for p in game.players if p["position"] == "MED"),
            candidate["id"], candidate["name"], level=1
        )
        self.assertTrue(game.swap_players(starter["id"], sub["id"]))
        self.assertEqual(sub["played_as"], "DEF")

        # 3-4-3 pide un DEF menos: sale el peor (el que juega de DEF) y
        # entra un mediocampista del banco
        bench_player(
            game, next(p for p in game.players if p["position"] == "MED"),
            951, "Extra Medio"
        )
        self.assertTrue(game.set_formation("3-4-3"))
        self.assertIn(sub, game.bench)
        self.assertNotIn("played_as", sub)

        for player in game.bench:
            self.assertNotIn("played_as", player)

    def test_old_save_loads_and_bad_roles_are_dropped(self):
        game = make()
        data = game.to_dict()
        data["players"][0]["played_as"] = "DEL"
        data["bench"] = []
        loaded = Game.from_dict(data)

        for player in loaded.players:
            self.assertIn(
                player.get("played_as"), (None, secondary_position(player)))


class LegendCoachTests(unittest.TestCase):

    def test_hire_costs_gloria_and_boosts_the_line(self):
        no_chemistry(self)
        game = make()
        neutral(game)
        game.hall_of_fame.append(hall_entry("Don Leyenda", "DEL"))
        game.gloria = COACH_GLORY_COST + 2
        base = dict(game.team_power())

        self.assertTrue(game.hire_legend(0))
        self.assertEqual(game.gloria, 2)
        self.assertEqual(game.legend_coach["position"], "DEL")
        self.assertEqual(game.legend_coach["season"], game.season)

        power = game.team_power()
        gain = 1.0 + COACH_BONUS * game_module.COACH_OFFENSE_SHARE
        self.assertEqual(power["strength"], base["strength"])
        self.assertAlmostEqual(power["offense"], base["offense"] * gain)
        self.assertEqual(power["defense"], base["defense"])

    def test_defensive_line_boosts_defense(self):
        no_chemistry(self)
        game = make()
        neutral(game)
        game.hall_of_fame.append(hall_entry("Muro Viejo", "DEF"))
        game.gloria = 10
        base = dict(game.team_power())

        self.assertTrue(game.hire_legend(0))
        power = game.team_power()

        self.assertEqual(power["offense"], base["offense"])
        self.assertGreater(power["defense"], base["defense"])
        self.assertLess(power["defense"], base["defense"] * 1.02)

    def test_once_per_season(self):
        game = make()
        game.hall_of_fame.append(hall_entry("Uno Leyenda", "DEL"))
        game.hall_of_fame.append(hall_entry("Dos Leyenda", "MED"))
        game.gloria = 30

        self.assertTrue(game.hire_legend(0))
        self.assertFalse(game.hire_legend(1))
        self.assertEqual(game.messages[-1],
                         "Ya cambiaste de DT esta temporada.")
        self.assertEqual(game.gloria, 30 - COACH_GLORY_COST)
        self.assertFalse(game.coach_view()["can_change"])

        game.season += 1
        self.assertTrue(game.coach_view()["can_change"])
        self.assertFalse(game.hire_legend(0))
        self.assertTrue(game.hire_legend(1))
        self.assertEqual(game.legend_coach["name"], "Dos Leyenda")
        self.assertEqual(game.gloria, 30 - 2 * COACH_GLORY_COST)

    def test_needs_gloria_and_a_valid_entry(self):
        game = make()
        game.hall_of_fame.append(hall_entry())
        game.gloria = COACH_GLORY_COST - 1

        self.assertFalse(game.hire_legend(0))
        self.assertFalse(game.hire_legend(5))
        self.assertFalse(game.hire_legend(-1))
        self.assertFalse(game.hire_legend(True))
        self.assertFalse(game.hire_legend("0"))
        self.assertIsNone(game.legend_coach)
        self.assertEqual(game.gloria, COACH_GLORY_COST - 1)

    def test_persists_and_is_sanitised(self):
        game = make()
        game.hall_of_fame.append(hall_entry())
        game.gloria = 9
        game.hire_legend(0)
        data = game.to_dict()

        self.assertEqual(
            Game.from_dict(data).legend_coach, game.legend_coach)

        for bad in ({"name": "", "position": "DEL", "season": 1},
                    {"name": "X", "position": "ARQX", "season": 1},
                    {"name": "X", "position": "DEL", "season": -3},
                    {"name": "X", "position": "DEL", "season": True},
                    "texto", 7, []):
            self.assertIsNone(clean_legend_coach(bad))
            data["legend_coach"] = bad
            self.assertIsNone(Game.from_dict(data).legend_coach)

        del data["legend_coach"]
        self.assertIsNone(Game.from_dict(data).legend_coach)

    def test_survives_refound(self):
        game = make()
        game.hall_of_fame.append(hall_entry())
        game.gloria = 9
        game.hire_legend(0)
        game.refound_unlocked = lambda: True

        self.assertTrue(game.refound(game_module.REFOUND_WORD))
        self.assertIsNotNone(game.legend_coach)
        self.assertTrue(game.coach_view()["can_change"])


class StateAndRouteTests(unittest.TestCase):

    def test_state_fields(self):
        game = make()
        state = game.get_state(1000.0)

        self.assertIn("captain_id", state)
        self.assertIn("chemistry", state)
        self.assertIn("legend_coach", state)
        self.assertIsNone(state["legend_coach"]["coach"])

        for player in state["players"]:
            self.assertIn("position2", player)
            self.assertIn("is_captain", player)
            self.assertIn("out_of_position", player)

    def test_routes(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app_module.app.config["SAVE_PATH"] = os.path.join(
            tmp.name, "partida.json")
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)

        with patch.object(app_module, "now", lambda: 1000.0):
            client = app_module.app.test_client()
            state = client.get("/api/state").get_json()
            first = state["players"][3]["id"]

            reply = client.post(
                "/api/squad/captain", json={"player_id": first}).get_json()
            self.assertTrue(reply["success"])
            self.assertEqual(reply["game"]["captain_id"], first)

            reply = client.post(
                "/api/squad/captain", json={"player_id": 99999}).get_json()
            self.assertFalse(reply["success"])

            reply = client.post(
                "/api/squad/captain", json={"player_id": "x"}).get_json()
            self.assertFalse(reply["success"])

            reply = client.post(
                "/api/squad/captain", json={"player_id": None}).get_json()
            self.assertTrue(reply["success"])
            self.assertIsNone(reply["game"]["captain_id"])

            current = app_module.current_game()
            current.hall_of_fame.append(hall_entry())
            current.gloria = 8

            reply = client.post("/api/hall/coach", json={"index": 0})
            reply = reply.get_json()
            self.assertTrue(reply["success"])
            self.assertEqual(
                reply["game"]["legend_coach"]["coach"]["name"],
                "Don Leyenda")

            reply = client.post(
                "/api/hall/coach", json={"index": "x"}).get_json()
            self.assertFalse(reply["success"])


if __name__ == "__main__":
    unittest.main()
