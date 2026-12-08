import os
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
from game import (  # noqa: E402
    Game, ACADEMY_SIZE, EXTRA_YOUTH_PENALTY, scout_count_odds,
    roll_scout_count, private_rng
)


# ======================================================
# CUENTAS
# ======================================================

class AuthTests(unittest.TestCase):

    def setUp(self):

        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.save_path = os.path.join(self.tmp.name, "partida.json")

        app_module.app.config["SAVE_PATH"] = self.save_path
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)

        self.client = app_module.app.test_client()

    def auth(self, action, **body):
        return self.client.post("/api/auth/" + action, json=body).get_json()

    def club(self):
        return self.client.get("/api/state").get_json()["club_name"]

    def test_register_login_logout_me(self):

        self.assertIsNone(self.client.get("/api/auth/me").get_json()["user"])

        data = self.auth("register", username="Pepe_1", password="1234")
        self.assertTrue(data["success"])
        self.assertEqual(
            self.client.get("/api/auth/me").get_json()["user"], "Pepe_1"
        )
        self.assertEqual(
            self.client.get("/api/state").get_json()["user"], "Pepe_1"
        )

        self.auth("logout")
        self.assertIsNone(self.client.get("/api/auth/me").get_json()["user"])

        data = self.auth("login", username="pepe_1", password="1234")
        self.assertTrue(data["success"])
        self.assertEqual(
            self.client.get("/api/auth/me").get_json()["user"], "Pepe_1"
        )

    def test_wrong_password_and_validation(self):

        self.auth("register", username="pepe", password="1234")
        self.auth("logout")

        data = self.auth("login", username="pepe", password="nope")
        self.assertFalse(data["success"])
        self.assertEqual(data["message"], "Usuario o contraseña incorrectos.")

        self.assertFalse(
            self.auth("login", username="nadie", password="1234")["success"]
        )
        self.assertFalse(
            self.auth("register", username="ab", password="1234")["success"]
        )
        self.assertFalse(
            self.auth("register", username="pepe!", password="1234")["success"]
        )
        self.assertFalse(
            self.auth("register", username="otro", password="123")["success"]
        )
        self.assertFalse(
            self.auth("register", username="PEPE", password="1234")["success"]
        )

    def test_guest_uses_partida_json(self):

        self.client.post("/api/train", json={"player_id": 1})

        self.assertTrue(os.path.exists(self.save_path))
        self.assertFalse(os.path.exists(
            os.path.join(self.tmp.name, "users", "pepe.json")
        ))

    def test_keep_guest_copies_save(self):

        self.client.post("/api/restart", json={"club_name": "Mi Club"})

        self.auth(
            "register", username="pepe", password="1234", keep_guest=True
        )

        self.assertEqual(self.club(), "Mi Club")
        self.assertTrue(os.path.exists(self.save_path))
        self.assertTrue(os.path.exists(
            os.path.join(self.tmp.name, "users", "pepe.json")
        ))

    def test_register_without_keep_guest_is_fresh(self):

        self.client.post("/api/restart", json={"club_name": "Mi Club"})

        self.auth(
            "register", username="pepe", password="1234", keep_guest=False
        )

        self.assertNotEqual(self.club(), "Mi Club")

    def test_users_have_separate_saves(self):

        self.auth("register", username="ana", password="1234")
        self.client.post("/api/restart", json={"club_name": "Club Ana"})
        self.auth("logout")

        self.auth("register", username="beto", password="1234")
        self.client.post("/api/restart", json={"club_name": "Club Beto"})
        self.auth("logout")

        self.auth("login", username="ana", password="1234")
        self.assertEqual(self.club(), "Club Ana")
        self.auth("logout")

        self.auth("login", username="beto", password="1234")
        self.assertEqual(self.club(), "Club Beto")
        self.auth("logout")

        self.assertIsNone(self.client.get("/api/state").get_json()["user"])

    def test_secret_key_persisted(self):

        self.client.get("/api/auth/me")

        path = os.path.join(self.tmp.name, "secret.key")
        self.assertTrue(os.path.exists(path))

        with open(path, encoding="utf-8") as file:
            first = file.read()

        self.assertEqual(len(first), 64)
        self.assertEqual(app_module.load_secret_key(), first)


# ======================================================
# OJEADORES CON VARIOS JUVENILES
# ======================================================

class MultiYouthTests(unittest.TestCase):

    def arrive(self, game, count):

        game.coins = 10 ** 9
        game.send_scout("europa", None)

        mission = game.missions[0]
        mission["matches_left"] = 0

        with patch("game.roll_scout_count", lambda odds, rng: count):
            game.resolve_waits()

        return mission

    def test_odds_formula(self):

        self.assertEqual(scout_count_odds(0), [40, 30, 20, 10])
        self.assertEqual(sum(scout_count_odds(5)), 100)
        self.assertEqual(scout_count_odds(5), [30, 30, 25, 15])
        self.assertGreaterEqual(scout_count_odds(10)[0], 5)

    def test_count_bounds_and_distribution(self):

        odds = scout_count_odds(0)
        counts = [
            roll_scout_count(odds, private_rng("t", i)) for i in range(2000)
        ]

        self.assertEqual(set(counts), {1, 2, 3, 4})
        self.assertTrue(0.34 < counts.count(1) / 2000 < 0.46)

    def test_extra_youths_wait_and_are_delivered(self):

        game = Game(rng=random.Random(3))
        game.academy = []

        # Una primera tanda para tener juveniles de relleno
        game.coins = 10 ** 9
        game.send_scout("asia", None)
        game.missions[0]["matches_left"] = 0

        with patch("game.roll_scout_count", lambda odds, rng: 1):
            game.resolve_waits()

        base = game.academy[0]

        game.academy = [
            dict(base, id=900 + i) for i in range(ACADEMY_SIZE - 1)
        ]

        mission = self.arrive(game, 3)

        self.assertEqual(len(game.academy), ACADEMY_SIZE)
        self.assertEqual(len(game.missions), 1)
        self.assertEqual(game.mission_view(mission)["waiting_count"], 2)
        self.assertIn("3 juveniles", " ".join(game.messages))

        # Si se libera lugar entra el siguiente
        game.sell_youth(900)
        self.assertEqual(
            game.mission_view(game.missions[0])["waiting_count"], 1
        )

        game.sell_youth(901)
        self.assertEqual(game.missions, [])
        self.assertEqual(len(game.academy), ACADEMY_SIZE)

    def test_waiting_survives_save(self):

        game = Game(rng=random.Random(5))
        game.academy = []

        self.arrive(game, 4)
        self.assertEqual(len(game.academy), 4)

        full = Game(rng=random.Random(5))
        full.academy = [
            dict(game.academy[0], id=800 + i) for i in range(ACADEMY_SIZE)
        ]
        self.arrive(full, 4)

        again = Game.from_dict(full.to_dict())

        self.assertEqual(len(again.missions[0]["waiting"]), 3)

    def test_extra_penalty_constant(self):

        self.assertGreater(EXTRA_YOUTH_PENALTY, 0)


# ======================================================
# PREMIOS INDIVIDUALES
# ======================================================

class IndividualAwardsTests(unittest.TestCase):

    def test_view_counts_only_my_awards(self):

        game = Game(rng=random.Random(2))

        awards = [
            {
                "key": "boot", "title": "Botín de oro", "player": "Juan",
                "player_id": None, "club": "Mi club", "mine": True,
                "reward": 10, "detail": "12 goles"
            },
            {
                "key": "glove", "title": "Guante de oro", "player": None,
                "player_id": None, "club": "Otro", "mine": False,
                "reward": 0, "detail": "5 goles en contra"
            },
            {
                "key": "boot", "title": "Botín de oro", "player": "Pedro",
                "player_id": None, "club": "Otro", "mine": False,
                "reward": 0, "detail": "20 goles"
            }
        ]

        game.pay_awards(awards)
        game.pay_awards(awards[:1])

        view = game.get_state(game.last_tick)["individual_awards"]

        self.assertEqual(view["items"]["boot"]["count"], 2)
        self.assertEqual(view["items"]["glove"]["count"], 0)
        self.assertEqual(len(view["entries"]), 2)
        self.assertEqual(view["entries"][0]["player"], "Juan")

        again = Game.from_dict(game.to_dict())

        self.assertEqual(
            again.get_state(again.last_tick)["individual_awards"], view
        )


if __name__ == "__main__":
    unittest.main()
