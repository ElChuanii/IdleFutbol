import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402


# ======================================================
# ESPACIOS DE GUARDADO
# ======================================================

class SlotTests(unittest.TestCase):

    def setUp(self):

        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.dir = self.tmp.name
        self.save_path = os.path.join(self.dir, "partida.json")

        app_module.app.config["SAVE_PATH"] = self.save_path
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)

        self.client = app_module.app.test_client()

    def post(self, url, **body):
        return self.client.post(url, json=body)

    def slot2(self):
        return os.path.join(self.dir, "partida.slot2.json")

    def test_default_slot_uses_partida_json(self):

        self.client.get("/api/state")

        self.assertTrue(os.path.exists(self.save_path))
        self.assertFalse(os.path.exists(self.slot2()))

        data = self.client.get("/api/slots").get_json()

        self.assertEqual(data["active"], 1)
        self.assertEqual(
            [s["empty"] for s in data["slots"]], [False, True, True]
        )
        self.assertFalse(os.path.exists(self.slot2()))

    def test_listing_does_not_create_files(self):

        self.client.get("/api/slots")

        self.assertEqual(
            [n for n in os.listdir(self.dir) if n.endswith(".json")], []
        )

    def test_new_in_slot_2_leaves_slot_1_alone(self):

        self.client.get("/api/state")

        with open(self.save_path, "rb") as file:
            before = file.read()

        mtime = os.path.getmtime(self.save_path)

        response = self.post("/api/slots/new", slot=2, club_name="Club Dos")

        self.assertTrue(response.get_json()["success"])
        self.assertTrue(os.path.exists(self.slot2()))

        # El espacio 1 se guarda al irse, pero sigue siendo el mismo club
        with open(self.save_path, "rb") as file:
            self.assertEqual(
                json.loads(file.read())["club_name"],
                json.loads(before)["club_name"]
            )

        self.assertGreaterEqual(os.path.getmtime(self.save_path), mtime)

        state = self.client.get("/api/state").get_json()

        self.assertEqual(state["club_name"], "Club Dos")
        self.assertEqual(state["slot"], 2)

    def test_select_empty_fails_and_select_switches(self):

        response = self.post("/api/slots/select", slot=2)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.get_json()["message"], "Ese espacio está vacío."
        )

        self.client.get("/api/state")
        self.post("/api/slots/new", slot=2, club_name="Club Dos")

        self.assertTrue(
            self.post("/api/slots/select", slot=1).get_json()["success"]
        )
        self.assertNotEqual(
            self.client.get("/api/state").get_json()["club_name"], "Club Dos"
        )

        self.post("/api/slots/select", slot=2)

        self.assertEqual(
            self.client.get("/api/state").get_json()["club_name"], "Club Dos"
        )

    def test_copy(self):

        self.client.get("/api/state")

        same = self.post("/api/slots/copy", **{"from": 1, "to": 1})
        empty = self.post("/api/slots/copy", **{"from": 2, "to": 3})

        self.assertEqual(same.status_code, 400)
        self.assertEqual(empty.status_code, 400)

        ok = self.post("/api/slots/copy", **{"from": 1, "to": 3})

        self.assertTrue(ok.get_json()["success"])
        self.assertTrue(
            os.path.exists(os.path.join(self.dir, "partida.slot3.json"))
        )
        self.assertEqual(self.client.get("/api/state").get_json()["slot"], 1)

    def test_delete(self):

        self.client.get("/api/state")
        self.post("/api/slots/new", slot=2, club_name="Club Dos")

        refused = self.post("/api/slots/delete", slot=2)

        self.assertEqual(refused.status_code, 400)
        self.assertTrue(os.path.exists(self.slot2()))

        self.post("/api/slots/select", slot=1)

        self.assertTrue(
            self.post("/api/slots/delete", slot=2).get_json()["success"]
        )
        self.assertFalse(os.path.exists(self.slot2()))

    def test_bad_bodies(self):

        self.assertEqual(
            self.post("/api/slots/select", slot=9).status_code, 400
        )
        self.assertEqual(
            self.post("/api/slots/new", slot=True).status_code, 400
        )
        self.assertEqual(
            self.post("/api/slots/new", slot=2, club_name="").status_code, 400
        )

    def test_accounts_have_their_own_slots_and_login_resets(self):

        self.client.post(
            "/api/auth/register", json={
                "username": "Ana", "password": "clave1"
            }
        )
        self.post("/api/slots/new", slot=2, club_name="Ana Dos")

        self.assertTrue(
            os.path.exists(os.path.join(self.dir, "users", "ana.slot2.json"))
        )
        self.assertFalse(os.path.exists(self.slot2()))
        self.assertEqual(self.client.get("/api/state").get_json()["slot"], 2)

        self.client.post("/api/auth/logout")

        self.assertEqual(self.client.get("/api/state").get_json()["slot"], 1)

        self.client.post(
            "/api/auth/login", json={"username": "ana", "password": "clave1"}
        )

        self.assertEqual(self.client.get("/api/state").get_json()["slot"], 1)


if __name__ == "__main__":

    unittest.main()
