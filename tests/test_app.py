import json
import os
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import app as app_module  # noqa: E402
from game import (  # noqa: E402
    Game, SAVE_VERSION, MARKET_SEARCH_MATCHES, scout_matches
)
from v5shape import as_v5  # noqa: E402

import game as game_module  # noqa: E402

REAL_ROLLS = (
    game_module.roll_trait, game_module.roll_age, game_module.roll_retire_age
)


def setUpModule():
    game_module.roll_trait = lambda name, talent, position: None
    game_module.roll_age = lambda name, talent, low, high: 24
    game_module.roll_retire_age = lambda name, talent, trait: 36


def tearDownModule():
    (
        game_module.roll_trait, game_module.roll_age,
        game_module.roll_retire_age
    ) = REAL_ROLLS


V2_KEYS = (
    "facilities", "coin_buffer", "bench", "next_player_id", "market",
    "market_refresh_at", "next_offer_id"
)

V4_KEYS = (
    "market_searches", "next_search_id", "scout_missions",
    "next_mission_id", "academy"
)


# ======================================================
# PRUEBAS DE LA API
# ======================================================

class AppTests(unittest.TestCase):

    def setUp(self):

        self.tmp = tempfile.TemporaryDirectory()

        self.save_path = os.path.join(self.tmp.name, "partida.json")

        app_module.app.config["SAVE_PATH"] = self.save_path
        app_module.app.config["TESTING"] = True

        app_module.reset_cache()

        self.clock = [1000.0]

        patcher = patch.object(
            app_module, "now", lambda: self.clock[0]
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(app_module.reset_cache)

        # Un solo juvenil por ojeador, salvo en las pruebas de varios
        scout_patch = patch("game.roll_scout_count", lambda odds, rng: 1)
        scout_patch.start()
        self.addCleanup(scout_patch.stop)

        self.client = app_module.app.test_client()

    def skip_matches(self, matches):
        """Pasan partidos de tu club sin jugarlos (cuentan para las
        esperas)."""

        current = app_module.current_game()

        for _ in range(matches):
            current.after_match()

    def test_index(self):

        self.assertEqual(self.client.get("/").status_code, 200)

    def test_state(self):

        response = self.client.get("/api/state")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()["players"]), 11)

    def test_train(self):

        coins = self.client.get("/api/state").get_json()["coins"]

        response = self.client.post("/api/train", json={"player_id": 1})
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["coins"], coins - 10)

    def test_train_invalid(self):

        self.assertEqual(
            self.client.post("/api/train", json={"player_id": 99})
            .status_code, 400
        )
        self.assertEqual(
            self.client.post("/api/train", json={}).status_code, 400
        )
        self.assertEqual(
            self.client.post("/api/train").status_code, 400
        )
        self.assertEqual(
            self.client.post(
                "/api/train", json={"player_id": 1, "times": 0}
            ).status_code, 400
        )

    def test_train_without_coins(self):

        self.client.post("/api/train", json={"player_id": 1, "times": 100})

        response = self.client.post("/api/train", json={"player_id": 1})
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertFalse(data["success"])
        self.assertTrue(data["message"])

    def test_match_and_cooldown(self):

        first = self.client.post("/api/match").get_json()

        self.assertTrue(first["success"])
        self.assertEqual(first["game"]["league"]["round"], 1)

        second = self.client.post("/api/match")

        self.assertEqual(second.status_code, 200)
        self.assertFalse(second.get_json()["success"])

        self.clock[0] += 25

        third = self.client.post("/api/match").get_json()

        self.assertTrue(third["success"])
        self.assertEqual(third["game"]["league"]["round"], 2)

    def test_save_persists(self):

        self.client.post("/api/train", json={"player_id": 1})

        self.assertTrue(os.path.exists(self.save_path))

        app_module.reset_cache()

        data = self.client.get("/api/state").get_json()

        self.assertEqual(data["coins"], 40)

    def test_offline_report(self):

        self.client.post("/api/train", json={"player_id": 1})

        before = self.client.get("/api/state").get_json()

        app_module.reset_cache()

        self.clock[0] += 3600

        after = self.client.get("/api/state").get_json()

        self.assertIsNotNone(after["offline_report"])
        self.assertGreater(
            after["players"][0]["level"], before["players"][0]["level"]
        )

        response = self.client.post("/api/offline-ok").get_json()

        self.assertIsNone(response["game"]["offline_report"])

    def test_corrupt_save(self):

        with open(self.save_path, "w", encoding="utf-8") as file:
            file.write("{esto no es json")

        response = self.client.get("/api/state")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            os.path.exists(
                os.path.join(self.tmp.name, "partida.corrupta.json")
            )
        )

    def test_restart(self):

        ok = self.client.post(
            "/api/restart", json={"club_name": " Los Pibes "}
        )

        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.get_json()["game"]["club_name"], "Los Pibes")

        bad = self.client.post("/api/restart", json={"club_name": "x" * 31})

        self.assertEqual(bad.status_code, 400)

        empty = self.client.post("/api/restart", json={"club_name": "  "})

        self.assertEqual(empty.status_code, 400)

    def test_next_season_requires_finish(self):

        response = self.client.post("/api/next-season")

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.get_json()["success"])

    # ======================================================
    # INSTALACIONES, MERCADO Y MIGRACIÓN
    # ======================================================

    def get_state(self):
        return self.client.get("/api/state").get_json()

    def give_coins(self, amount):
        self.get_state()
        app_module.game.coins = amount

    def test_facility_upgrade(self):

        self.give_coins(1000)

        response = self.client.post(
            "/api/facility/upgrade", json={"key": "stadium"}
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["facilities"][0]["level"], 1)
        self.assertEqual(data["game"]["coins"], 900)

    def test_facility_invalid(self):

        for body in ({"key": "piscina"}, {"key": 3}, {}):
            self.assertEqual(
                self.client.post(
                    "/api/facility/upgrade", json=body
                ).status_code, 400
            )

        self.assertEqual(
            self.client.post("/api/facility/upgrade").status_code, 400
        )

    def test_facility_without_coins(self):

        self.give_coins(0)

        response = self.client.post(
            "/api/facility/upgrade", json={"key": "gym"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.get_json()["success"])

    def test_buy_and_sell(self):

        self.give_coins(100000)

        state = self.get_state()
        offer = state["market"]["offers"][0]

        response = self.client.post(
            "/api/market/buy", json={"offer_id": offer["id"]}
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["success"])
        self.assertEqual(len(data["game"]["bench"]), 1)

        bench_id = data["game"]["bench"][0]["id"]

        sold = self.client.post(
            "/api/squad/sell", json={"player_id": bench_id}
        ).get_json()

        self.assertTrue(sold["success"])
        self.assertEqual(sold["game"]["bench"], [])

    def test_sell_starter_rejected(self):

        response = self.client.post("/api/squad/sell", json={"player_id": 1})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.get_json()["success"])

    def test_buy_invalid(self):

        self.get_state()

        for body in (
            {"offer_id": 9999}, {"offer_id": "1"}, {"offer_id": True}, {}
        ):
            self.assertEqual(
                self.client.post("/api/market/buy", json=body).status_code,
                400
            )

        offer_id = self.get_state()["market"]["offers"][0]["id"]

        self.assertEqual(
            self.client.post(
                "/api/market/buy",
                json={"offer_id": offer_id, "replace_id": "x"}
            ).status_code, 400
        )

    def test_market_search(self):

        self.give_coins(100000)

        data = self.client.post(
            "/api/market/search", json={"position": "DEF"}
        ).get_json()

        self.assertTrue(data["success"])
        self.assertEqual(
            data["game"]["market"]["searches"][0]["status"], "searching"
        )

        self.skip_matches(MARKET_SEARCH_MATCHES)

        searches = self.get_state()["market"]["searches"]

        self.assertEqual(searches[0]["status"], "done")
        self.assertEqual(len(searches[0]["offers"]), 2)
        self.assertTrue(
            all(o["position"] == "DEF" for o in searches[0]["offers"])
        )

        self.assertEqual(
            self.client.post("/api/market/refresh").status_code, 404
        )

    def test_swap_invalid(self):

        self.get_state()

        response = self.client.post(
            "/api/squad/swap", json={"starter_id": 1, "bench_id": 2}
        )

        self.assertEqual(response.status_code, 400)

        response = self.client.post(
            "/api/squad/swap", json={"starter_id": "a", "bench_id": 2}
        )

        self.assertEqual(response.status_code, 400)

    def test_v1_save_migrates(self):

        game = Game(rng=random.Random(5))

        data = as_v5(game.to_dict())

        for key in V2_KEYS:
            del data[key]

        for key in V4_KEYS:
            data.pop(key, None)

        data["version"] = 1
        data["coins"] = 777
        data["last_tick"] = self.clock[0]

        with open(self.save_path, "w", encoding="utf-8") as file:
            json.dump(data, file)

        state = self.get_state()

        self.assertEqual(state["coins"], 777)
        self.assertFalse(
            os.path.exists(
                os.path.join(self.tmp.name, "partida.corrupta.json")
            )
        )

        self.client.post("/api/train", json={"player_id": 1})

        with open(self.save_path, "r", encoding="utf-8") as file:
            self.assertEqual(json.load(file)["version"], SAVE_VERSION)

    def test_offline_coins_report(self):

        self.get_state()

        app_module.game.facilities["stadium"] = 10

        app_module.save_game()
        app_module.reset_cache()

        self.clock[0] += 3600

        report = self.get_state()["offline_report"]

        self.assertGreater(report["coins"], 0)

    def test_state_has_income(self):

        state = self.get_state()

        self.assertIn("income", state)
        self.assertEqual(state["market"]["size"], 4)
        self.assertIn("income_payout", state["players"][0])

    def test_v2_save_migrates(self):

        game = Game(rng=random.Random(5))

        data = as_v5(game.to_dict())

        for player in data["players"]:
            del player["income_progress"]

        del data["facilities"]["shop"]

        for team in data["league"]["teams"]:
            del team["form"]

        data["version"] = 2
        data["coins"] = 555
        data["last_tick"] = self.clock[0]

        with open(self.save_path, "w", encoding="utf-8") as file:
            json.dump(data, file)

        state = self.get_state()

        self.assertEqual(state["coins"], 555)
        self.assertEqual(len(state["facilities"]), 6)
        self.assertFalse(
            os.path.exists(
                os.path.join(self.tmp.name, "partida.corrupta.json")
            )
        )

        self.client.post("/api/train", json={"player_id": 1})

        with open(self.save_path, "r", encoding="utf-8") as file:
            self.assertEqual(json.load(file)["version"], SAVE_VERSION)

    def test_offline_report_has_player_coins(self):

        self.get_state()

        app_module.save_game()
        app_module.reset_cache()

        self.clock[0] += 3600

        report = self.get_state()["offline_report"]

        self.assertGreater(report["player_coins"], 0)

    def test_shop_upgrade(self):

        self.give_coins(1000)

        data = self.client.post(
            "/api/facility/upgrade", json={"key": "shop"}
        ).get_json()

        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["coins"], 800)

    # ======================================================
    # BÚSQUEDAS Y CANTERA
    # ======================================================

    def post(self, url, **body):
        return self.client.post(url, json=body)

    def test_search_invalid(self):

        self.give_coins(1000)

        for body in ({}, {"position": 1}, {"position": "XYZ"}):
            self.assertEqual(
                self.client.post("/api/market/search", json=body).status_code,
                400
            )

        self.assertEqual(
            self.client.post("/api/market/search", json=[1]).status_code, 400
        )

    def test_search_full(self):

        self.give_coins(1000)

        for _ in range(3):
            data = self.post("/api/market/search", position="ANY").get_json()
            self.assertTrue(data["success"])

        response = self.post("/api/market/search", position="ANY")

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.get_json()["success"])

    def test_search_clear(self):

        self.give_coins(1000)

        self.post("/api/market/search", position="ARQ")
        sid = self.get_state()["market"]["searches"][0]["id"]

        bad = ({"search_id": "a"}, {"search_id": True}, {"search_id": 99})

        for body in bad:
            self.assertEqual(
                self.client.post(
                    "/api/market/search/clear", json=body
                ).status_code,
                400
            )

        data = self.post("/api/market/search/clear", search_id=sid).get_json()

        self.assertFalse(data["success"])

        self.skip_matches(MARKET_SEARCH_MATCHES)

        data = self.post("/api/market/search/clear", search_id=sid).get_json()

        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["market"]["searches"], [])

    def test_scout_flow(self):

        self.give_coins(1000)

        data = self.post(
            "/api/academy/scout", region="asia", position="ANY"
        ).get_json()

        self.assertTrue(data["success"])
        self.assertEqual(len(data["game"]["academy"]["missions"]), 1)

        self.skip_matches(scout_matches("asia", 0))

        academy = self.get_state()["academy"]

        self.assertEqual(academy["missions"], [])
        self.assertEqual(len(academy["youths"]), 1)

    def test_scout_invalid(self):

        self.give_coins(1000)

        bodies = (
            {},
            {"region": 1, "position": "ANY"},
            {"region": "marte", "position": "ANY"},
            {"region": "asia", "position": "XYZ"},
            {"region": "asia"},
        )

        for body in bodies:
            self.assertEqual(
                self.client.post("/api/academy/scout", json=body).status_code,
                400
            )

    def test_scout_no_slot(self):

        self.give_coins(100000)

        for _ in range(3):
            self.post("/api/academy/scout", region="asia", position="ANY")

        response = self.post(
            "/api/academy/scout", region="asia", position="ANY"
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.get_json()["success"])

    def arrive_youth(self):

        self.give_coins(100000)

        self.post("/api/academy/scout", region="asia", position="DEF")

        self.skip_matches(scout_matches("asia", 0))

        return self.get_state()["academy"]["youths"][0]

    def test_promote(self):

        youth = self.arrive_youth()

        data = self.post(
            "/api/academy/promote", youth_id=youth["id"], replace_id=None
        ).get_json()

        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["academy"]["youths"], [])
        self.assertEqual(data["game"]["bench"][0]["id"], youth["id"])
        self.assertEqual(data["game"]["bench"][0]["region"], "asia")

    def test_sell(self):

        youth = self.arrive_youth()

        data = self.post("/api/academy/sell", youth_id=youth["id"]).get_json()

        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["academy"]["youths"], [])

    def test_promote_invalid(self):

        youth = self.arrive_youth()

        bodies = (
            {"youth_id": "1"},
            {"youth_id": True},
            {"youth_id": 9999},
            {"youth_id": youth["id"], "replace_id": "x"},
            {"youth_id": youth["id"], "replace_id": 9999},
        )

        for body in bodies:
            self.assertEqual(
                self.client.post(
                    "/api/academy/promote", json=body
                ).status_code,
                400
            )

        for body in ({"youth_id": 1}, {"youth_id": "x"}):
            self.assertEqual(
                self.client.post("/api/academy/sell", json=body).status_code,
                400
            )

    def test_train_rejects_youth_id(self):

        youth = self.arrive_youth()

        self.assertEqual(
            self.post("/api/train", player_id=youth["id"]).status_code, 400
        )

    def test_v3_save_migrates(self):

        game = Game(rng=random.Random(5))

        data = as_v5(game.to_dict())

        for key in V4_KEYS:
            del data[key]

        data["market_rerolls"] = 3
        data["version"] = 3
        data["coins"] = 444
        data["last_tick"] = self.clock[0]

        with open(self.save_path, "w", encoding="utf-8") as file:
            json.dump(data, file)

        state = self.get_state()

        self.assertEqual(state["coins"], 444)
        self.assertIn("academy", state)
        self.assertFalse(
            os.path.exists(
                os.path.join(self.tmp.name, "partida.corrupta.json")
            )
        )

        self.client.post("/api/train", json={"player_id": 1})

        with open(self.save_path, "r", encoding="utf-8") as file:
            saved = json.load(file)

        self.assertEqual(saved["version"], SAVE_VERSION)
        self.assertNotIn("market_rerolls", saved)

    def test_v4_save_without_cap_migrates(self):

        self.get_state()

        with open(self.save_path, "r", encoding="utf-8") as file:
            data = as_v5(json.load(file))

        for group in ("players", "bench"):
            for player in data[group]:
                del player["level_cap"]

        data["version"] = 4
        data["last_tick"] = self.clock[0]

        with open(self.save_path, "w", encoding="utf-8") as file:
            json.dump(data, file)

        app_module.reset_cache()

        state = self.get_state()

        self.assertFalse(
            os.path.exists(
                os.path.join(self.tmp.name, "partida.corrupta.json")
            )
        )

        for player in state["players"]:
            self.assertGreater(player["level_cap"], player["level"])

        self.client.post("/api/train", json={"player_id": 1})

        with open(self.save_path, "r", encoding="utf-8") as file:
            saved = json.load(file)

        self.assertEqual(saved["version"], SAVE_VERSION)

    def test_train_at_cap_fails(self):

        self.get_state()

        current = app_module.current_game()
        current.players[0]["level"] = 6
        current.players[0]["level_cap"] = 6
        current.coins = 10 ** 6

        response = self.client.post("/api/train", json={"player_id": 1})
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertFalse(data["success"])

        player = data["game"]["players"][0]

        self.assertTrue(player["capped"])
        self.assertEqual(player["level_cap"], 6)

    # ======================================================
    # V6: COPA, CONGELAR Y TÍTULOS
    # ======================================================

    def test_state_v6_keys(self):

        state = self.get_state()

        self.assertEqual(state["lowest_division"], 8)
        self.assertEqual(state["league_titles"], 0)
        self.assertEqual(state["cup_titles"], 0)
        self.assertEqual(len(state["trophies"]["shelf"]), 16)
        self.assertEqual(state["trophies"]["recent"], [])
        self.assertEqual(state["cup"]["status"], "alive")
        self.assertEqual(state["cup"]["name"], "Copa del Potrero")
        self.assertEqual(state["market"]["frozen_count"], 0)
        self.assertNotIn("refresh_in", state["market"])

    def test_cup_blocked(self):

        response = self.client.post("/api/cup")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertFalse(data["success"])
        self.assertIn("fecha 3", data["message"])
        self.assertEqual(data["game"]["cup"]["stage"], 0)

    def test_cup_playable(self):

        self.get_state()

        app_module.game.league["round"] = 3

        data = self.client.post("/api/cup").get_json()

        self.assertTrue(data["success"])

        # si quedás eliminado, el resto del cuadro se simula hasta la final
        expected = 1 if data["game"]["cup"]["status"] == "alive" else 3

        self.assertEqual(data["game"]["cup"]["stage"], expected)
        self.assertEqual(data["game"]["last_match"]["competition"], "cup")
        self.assertEqual(
            data["game"]["last_match"]["stage_name"], "Cuartos de final"
        )

        again = self.client.post("/api/cup").get_json()

        self.assertFalse(again["success"])

        with open(self.save_path, "r", encoding="utf-8") as file:
            self.assertEqual(json.load(file)["cup"]["stage"], expected)

    def test_freeze_flow(self):

        self.get_state()

        ids = [o["id"] for o in self.get_state()["market"]["offers"]]

        for offer_id in ids[:3]:

            data = self.post(
                "/api/market/freeze", offer_id=offer_id, frozen=True
            ).get_json()

            self.assertTrue(data["success"])

        self.assertEqual(data["game"]["market"]["frozen_count"], 3)

        response = self.post(
            "/api/market/freeze", offer_id=ids[3], frozen=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.get_json()["success"])

        data = self.post(
            "/api/market/freeze", offer_id=ids[0], frozen=False
        ).get_json()

        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["market"]["frozen_count"], 2)

    def test_freeze_invalid(self):

        offer_id = self.get_state()["market"]["offers"][0]["id"]

        bodies = (
            {},
            {"offer_id": offer_id},
            {"offer_id": offer_id, "frozen": 1},
            {"offer_id": offer_id, "frozen": "true"},
            {"offer_id": str(offer_id), "frozen": True},
            {"offer_id": True, "frozen": True},
            {"offer_id": 99999, "frozen": True},
        )

        for body in bodies:
            self.assertEqual(
                self.client.post("/api/market/freeze", json=body).status_code,
                400,
                body
            )

        self.assertEqual(
            self.client.post("/api/market/freeze").status_code, 400
        )

    def test_v5_save_migrates_from_file(self):

        game = Game(rng=random.Random(5))

        data = as_v5(game.to_dict())

        data["division"] = 3
        data["titles"] = 1
        data["coins"] = 999
        data["last_tick"] = self.clock[0]

        with open(self.save_path, "w", encoding="utf-8") as file:
            json.dump(data, file)

        state = self.get_state()

        self.assertEqual(state["division"], 6)
        self.assertEqual(state["division_name"], "Liga Regional")
        self.assertEqual(state["coins"], 999)
        self.assertEqual(state["titles"], 1)
        self.assertEqual(state["cup"]["name"], "Copa Regional")
        self.assertFalse(
            os.path.exists(
                os.path.join(self.tmp.name, "partida.corrupta.json")
            )
        )

        self.client.post("/api/train", json={"player_id": 1})

        with open(self.save_path, "r", encoding="utf-8") as file:
            saved = json.load(file)

        self.assertEqual(saved["version"], SAVE_VERSION)
        self.assertEqual(saved["division"], 6)
        self.assertEqual(len(saved["trophies"]), 1)

    def test_club_customize(self):

        response = self.client.post("/api/club/customize", json={
            "name": "Los Pibes", "short": "lp", "country": "CL",
            "crest": None
        })
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["club_name"], "Los Pibes")
        self.assertEqual(data["game"]["club"]["short"], "LP")

        with open(self.save_path, "r", encoding="utf-8") as file:
            saved = json.load(file)

        self.assertEqual(saved["club_name"], "Los Pibes")
        self.assertEqual(saved["club"]["country"], "CL")

    def test_club_customize_invalid(self):

        bad = self.client.post("/api/club/customize", json={"country": "XX"})

        self.assertEqual(bad.status_code, 400)
        self.assertFalse(bad.get_json()["success"])

        raw = self.client.post(
            "/api/club/customize", data="[1]", content_type="application/json"
        )

        self.assertEqual(raw.status_code, 400)

        state = self.client.get("/api/state").get_json()

        self.assertEqual(state["club"]["country"], "AR")

    def test_load_save_without_club(self):

        game = Game(rng=random.Random(1), now=1000.0)
        data = game.to_dict()
        del data["club"]

        with open(self.save_path, "w", encoding="utf-8") as file:
            json.dump(data, file)

        state = self.client.get("/api/state").get_json()

        self.assertEqual(state["club"]["country"], "AR")
        self.assertIsNone(state["club"]["crest"])

    # ======================================================
    # v7: CUERPO TÉCNICO, CLÁSICO Y GOLEADORES
    # ======================================================

    def test_state_has_v7_keys(self):

        state = self.client.get("/api/state").get_json()

        self.assertEqual(state["auto"]["available"], False)
        self.assertEqual(state["auto"]["reward_ratio"], 0.6)
        self.assertIsNone(state["auto"]["next_in"])
        self.assertTrue(state["classic"]["name"])
        self.assertEqual(state["classic"]["played"], 0)
        self.assertEqual(state["league"]["scorers"]["top"], [])
        self.assertEqual(len(state["facilities"]), 6)

    def test_auto_endpoint(self):

        self.client.get("/api/state")

        app_module.current_game().facilities["staff"] = 1

        response = self.client.post(
            "/api/auto", json={"enabled": True, "season": False}
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["success"])

        auto = data["game"]["auto"]

        self.assertTrue(auto["available"])
        self.assertTrue(auto["enabled"])
        self.assertFalse(auto["season"])
        self.assertEqual(auto["interval"], 1800)
        self.assertAlmostEqual(auto["next_in"], 1800, delta=1)

        data = self.client.post(
            "/api/auto", json={"enabled": False, "season": True}
        ).get_json()

        self.assertFalse(data["game"]["auto"]["enabled"])
        self.assertIsNone(data["game"]["auto"]["next_in"])

    def test_auto_endpoint_without_staff(self):

        response = self.client.post(
            "/api/auto", json={"enabled": True, "season": True}
        )
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertFalse(data["success"])
        self.assertEqual(
            data["message"], "Primero construí el Cuerpo técnico."
        )

    def test_auto_endpoint_invalid(self):

        for body in (
            {}, {"enabled": True}, {"enabled": "si", "season": True},
            {"enabled": 1, "season": True}, {"enabled": True, "season": None}
        ):
            self.assertEqual(
                self.client.post("/api/auto", json=body).status_code, 400
            )

        self.assertEqual(self.client.post("/api/auto").status_code, 400)

    def test_staff_can_be_built(self):

        self.client.get("/api/state")

        app_module.current_game().coins = 5000

        data = self.client.post(
            "/api/facility/upgrade", json={"key": "staff"}
        ).get_json()

        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["facilities"][-1]["key"], "staff")
        self.assertEqual(data["game"]["facilities"][-1]["level"], 1)
        self.assertEqual(
            data["game"]["facilities"][-1]["effect"], "1 partido cada 30 min"
        )

    def test_auto_matches_while_polling_are_saved_at_once(self):

        self.client.get("/api/state")

        current = app_module.current_game()

        current.facilities["staff"] = 1
        current.set_auto(True, True)

        self.client.get("/api/state")

        self.clock[0] += 1900

        with patch.object(app_module, "AUTOSAVE_SECONDS", 10 ** 9):
            state = self.client.get("/api/state").get_json()

        self.assertEqual(state["league"]["round"], 1)
        self.assertTrue(state["last_match"]["auto"])

        with open(self.save_path, "r", encoding="utf-8") as file:
            saved = json.load(file)

        self.assertEqual(saved["league"]["round"], 1)
        self.assertEqual(saved["version"], 9)

    def test_v6_save_loads_with_new_keys(self):

        from test_game import as_v6

        game = Game(rng=random.Random(1), now=1000.0)

        with open(self.save_path, "w", encoding="utf-8") as file:
            json.dump(as_v6(game.to_dict()), file)

        state = self.client.get("/api/state").get_json()

        self.assertEqual(state["classic"]["played"], 0)
        self.assertFalse(state["auto"]["available"])

    # ======================================================
    # FASE B: TÁCTICAS Y OFERTAS
    # ======================================================

    def test_state_has_v8_keys(self):

        state = self.client.get("/api/state").get_json()

        self.assertEqual(state["tactics"]["formation"], "4-3-3")
        self.assertEqual(state["tactics"]["style"], "equilibrado")
        self.assertEqual(len(state["tactics"]["formations"]), 5)
        self.assertEqual(state["bids"], [])
        self.assertEqual(state["hall_of_fame"], [])
        self.assertEqual(state["retiring"], [])
        self.assertIn("trait", state["players"][0])

    def test_tactics_style(self):

        data = self.client.post(
            "/api/tactics", json={"style": "ofensivo"}
        ).get_json()

        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["tactics"]["style"], "ofensivo")

    def test_tactics_formation_and_failure(self):

        current = app_module.current_game()

        bad = self.client.post("/api/tactics", json={"formation": "4-4-2"})

        self.assertEqual(bad.status_code, 200)
        self.assertFalse(bad.get_json()["success"])
        self.assertIn("Te falta un MED", bad.get_json()["message"])

        current.bench.append({
            **current.players[6], "id": 500, "name": "Banco Medio"
        })

        ok = self.client.post("/api/tactics", json={"formation": "4-4-2"})

        self.assertTrue(ok.get_json()["success"])
        self.assertEqual(
            ok.get_json()["game"]["tactics"]["formation"], "4-4-2"
        )

    def test_tactics_invalid(self):

        for body in (
            {}, {"formation": "1-1-8"}, {"style": "x"}, {"formation": 5},
            [], {"style": None}
        ):
            self.assertEqual(
                self.client.post("/api/tactics", json=body).status_code, 400
            )

    def add_bid(self, player):

        current = app_module.current_game()

        current.bids.append({
            "id": current.next_bid_id, "player_id": player["id"],
            "club": "Club de Prueba", "amount": 3000, "matches_left": 6
        })
        current.next_bid_id += 1

        return current.bids[-1]

    def test_bid_accept_and_reject(self):

        current = app_module.current_game()

        current.bench.append({
            **current.players[6], "id": 501, "name": "Banco Uno"
        })
        current.bench.append({
            **current.players[7], "id": 502, "name": "Banco Dos"
        })

        first = self.add_bid(current.bench[0])
        second = self.add_bid(current.bench[1])

        coins = current.coins

        data = self.client.post(
            "/api/bids/accept", json={"bid_id": first["id"]}
        ).get_json()

        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["coins"], coins + 3000)

        data = self.client.post(
            "/api/bids/reject", json={"bid_id": second["id"]}
        ).get_json()

        self.assertTrue(data["success"])
        self.assertEqual(data["game"]["bids"], [])

    def test_bid_invalid(self):

        for route in ("accept", "reject"):

            url = f"/api/bids/{route}"

            self.assertEqual(self.client.post(url, json={}).status_code, 400)
            self.assertEqual(
                self.client.post(url, json={"bid_id": "1"}).status_code, 400
            )
            self.assertEqual(
                self.client.post(url, json={"bid_id": 99}).status_code, 400
            )

    def test_bid_accept_starter_without_bench_fails(self):

        current = app_module.current_game()

        bid = self.add_bid(current.players[0])

        data = self.client.post(
            "/api/bids/accept", json={"bid_id": bid["id"]}
        ).get_json()

        self.assertFalse(data["success"])
        self.assertEqual(
            data["message"], "No tenés reemplazo en el banco para ese puesto."
        )
        self.assertEqual(len(data["game"]["bids"]), 1)

    def test_v7_save_loads_with_new_keys(self):

        from test_game import game_module_as_v7

        game = Game(rng=random.Random(1), now=1000.0)

        with open(self.save_path, "w", encoding="utf-8") as file:
            json.dump(game_module_as_v7(game.to_dict()), file)

        state = self.client.get("/api/state").get_json()

        self.assertEqual(state["tactics"]["formation"], "4-3-3")
        self.assertEqual(state["bids"], [])


if __name__ == "__main__":
    unittest.main()
