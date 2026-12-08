import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402


# ======================================================
# MODO WEB, INVITADO POR VISITANTE Y PARTIDAS COMPARTIDAS
# ======================================================

class WebBase(unittest.TestCase):

    web = True

    def setUp(self):

        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.dir = self.tmp.name
        self.save_path = os.path.join(self.dir, "partida.json")

        cfg = app_module.app.config
        self.old_web = cfg["WEB_MODE"]
        self.old_max = app_module.GAME_CACHE_MAX
        cfg["SAVE_PATH"] = self.save_path
        cfg["TESTING"] = True
        cfg["WEB_MODE"] = self.web
        self.addCleanup(self.restore)

        # La sesión ya existe antes del primer before_request: clave previa
        app_module.app.secret_key = app_module.load_secret_key()
        cfg["_secret_dir"] = app_module.saves_dir()

        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)

    def restore(self):

        app_module.app.config["WEB_MODE"] = self.old_web
        app_module.GAME_CACHE_MAX = self.old_max

    def client(self):
        return app_module.app.test_client()

    def post(self, client, url, **body):
        return client.post(url, json=body)

    def coins(self, client):
        return client.get("/api/state").get_json()["coins"]

    def guest_files(self):
        return os.listdir(os.path.join(self.dir, "guests"))


class LocalModeTests(WebBase):

    web = False

    def test_guest_uses_partida_json(self):

        client = self.client()
        client.get("/api/state")

        self.assertTrue(os.path.exists(self.save_path))
        self.assertFalse(os.path.exists(os.path.join(self.dir, "guests")))

        with client.session_transaction() as sess:
            self.assertNotIn("guest", sess)


class GuestTests(WebBase):

    def test_two_clients_get_different_files(self):

        a, b = self.client(), self.client()
        a.get("/api/state")
        b.get("/api/state")

        files = self.guest_files()

        self.assertEqual(len(files), 2)
        self.assertFalse(os.path.exists(self.save_path))

        with a.session_transaction() as sess:
            token = sess["guest"]
            self.assertTrue(sess.permanent)

        self.assertIn(token + ".json", files)

    def test_same_client_keeps_its_guest(self):

        a = self.client()
        a.get("/api/state")
        a.get("/api/state")

        self.assertEqual(len(self.guest_files()), 1)

    def test_token_validation(self):

        for bad in ["", "short", "../../etc/passwd" + "x" * 20,
                    "a" * 33, "a" * 15, "abc def ghi jkl mno", None, 5]:

            with self.assertRaises(ValueError):
                app_module.guest_save_path(bad)

        self.assertTrue(
            app_module.guest_save_path("abcdefghijklmnop").endswith(
                os.path.join("guests", "abcdefghijklmnop.json")))

    def test_tampered_session_token_gets_replaced(self):

        a = self.client()
        a.get("/api/state")

        with a.session_transaction() as sess:
            sess["guest"] = "../../evil"

        a.get("/api/state")

        with a.session_transaction() as sess:
            self.assertRegex(sess["guest"], r"^[A-Za-z0-9_-]{16,32}$")
            token = sess["guest"]

        self.assertIn(token + ".json", self.guest_files())
        self.assertFalse(os.path.exists(os.path.join(self.dir, "evil.json")))

    def test_slot_new_goes_to_visitor_files(self):

        a = self.client()
        a.get("/api/state")
        self.post(a, "/api/slots/new", slot=2, club_name="Mi Club")

        with a.session_transaction() as sess:
            token = sess["guest"]

        self.assertTrue(os.path.exists(
            os.path.join(self.dir, "guests", token + ".slot2.json")))

    def test_register_keep_guest_copies_own_game(self):

        a, b = self.client(), self.client()
        self.post(a, "/api/restart", club_name="Club de A")
        b.get("/api/state")

        self.post(a, "/api/auth/register", username="jugadora",
                  password="clave1", keep_guest=True)

        self.assertEqual(
            a.get("/api/state").get_json()["club_name"], "Club de A")


class ShareTests(WebBase):

    def setUp(self):

        super().setUp()

        self.owner = self.client()
        self.guest = self.client()
        self.owner.get("/api/state")
        self.guest.get("/api/state")

    def create(self):
        return self.post(self.owner, "/api/share/create").get_json()["code"]

    def test_code_format_and_idempotent(self):

        code = self.create()

        self.assertRegex(code, r"^[ABCDEFGHJKLMNPQRSTUVWXYZ23456789]{6}$")
        self.assertEqual(code, self.create())

        state = self.owner.get("/api/state").get_json()

        self.assertEqual(state["share"]["code"], code)
        self.assertIsNone(state["share"]["joined"])

    def test_join_shares_the_same_game(self):

        code = self.create()
        rv = self.post(
            self.guest, "/api/share/join", code=" " + code.lower() + " "
        )

        self.assertTrue(rv.get_json()["success"])

        state = self.guest.get("/api/state").get_json()

        self.assertEqual(state["share"]["joined"], code)
        self.assertEqual(state["share"]["owner_label"], "Invitado")

        # Mismo objeto de partida: lo que hace uno lo ve el otro
        shared = app_module.share_abs(app_module.load_shares()[code]["path"])
        app_module.games[shared].coins = 777777

        self.assertGreaterEqual(self.coins(self.guest), 777777)
        self.assertGreaterEqual(self.coins(self.owner), 777777)

        self.assertEqual(len(self.guest_files()), 2)

    def test_joined_cannot_restart_or_change_slots(self):

        code = self.create()
        self.post(self.guest, "/api/share/join", code=code)

        for url, body in [
            ("/api/restart", {"club_name": "X"}),
            ("/api/refound", {"confirm": "x"}),
            ("/api/slots/new", {"slot": 2, "club_name": "X"}),
            ("/api/slots/select", {"slot": 2}),
            ("/api/slots/copy", {"from": 1, "to": 2}),
            ("/api/slots/delete", {"slot": 2}),
            ("/api/share/create", {}),
            ("/api/share/revoke", {}),
        ]:

            rv = self.guest.post(url, json=body)

            self.assertEqual(rv.status_code, 400, url)
            self.assertIn("compartida", rv.get_json()["message"], url)

    def test_leave_returns_to_own_game(self):

        self.post(self.guest, "/api/restart", club_name="Propio")
        code = self.create()
        self.post(self.guest, "/api/share/join", code=code)

        self.assertNotEqual(
            self.guest.get("/api/state").get_json()["club_name"], "Propio")

        self.post(self.guest, "/api/share/leave")

        state = self.guest.get("/api/state").get_json()

        self.assertEqual(state["club_name"], "Propio")
        self.assertIsNone(state["share"]["joined"])

    def test_revoke_falls_back_with_one_time_notice(self):

        self.post(self.guest, "/api/restart", club_name="Propio")
        code = self.create()
        self.post(self.guest, "/api/share/join", code=code)

        self.assertTrue(
            self.post(self.owner, "/api/share/revoke").get_json()["success"])

        state = self.guest.get("/api/state").get_json()

        self.assertEqual(state["club_name"], "Propio")
        self.assertEqual(
            state["notice"], "La partida compartida ya no está disponible.")
        self.assertNotIn("notice", self.guest.get("/api/state").get_json())

    def test_missing_file_falls_back(self):

        code = self.create()
        self.post(self.guest, "/api/share/join", code=code)

        os.remove(app_module.share_abs(app_module.load_shares()[code]["path"]))

        state = self.guest.get("/api/state").get_json()

        self.assertIsNone(state["share"]["joined"])
        self.assertIn("notice", state)

    def test_bad_code_and_own_code(self):

        rv = self.post(self.guest, "/api/share/join", code="ZZZZZZ")

        self.assertEqual(rv.status_code, 400)

        code = self.create()

        self.assertEqual(
            self.post(
                self.owner, "/api/share/join", code=code
            ).status_code, 400
            )

    def test_failed_join_rate_limit(self):

        code = self.create()

        for _ in range(10):
            self.post(self.guest, "/api/share/join", code="AAAAAA")

        rv = self.post(self.guest, "/api/share/join", code=code)

        self.assertEqual(rv.status_code, 400)
        self.assertEqual(
            rv.get_json()["message"],
            "Demasiados intentos, esperá unos minutos."
            )

    def test_shares_file_uses_relative_path(self):

        code = self.create()
        entry = app_module.load_shares()[code]

        self.assertFalse(os.path.isabs(entry["path"]))
        self.assertTrue(entry["path"].startswith("guests/"))

    def test_path_traversal_rejected(self):

        self.assertIsNone(app_module.share_abs("../x.json"))
        self.assertIsNone(app_module.share_abs("guests/../../x.json"))
        self.assertIsNone(app_module.share_abs("/etc/passwd"))
        self.assertIsNone(app_module.share_abs(""))


class CacheTests(WebBase):

    def test_lru_eviction_saves_and_reload_keeps_coins(self):

        app_module.GAME_CACHE_MAX = 2

        a = self.client()
        a.get("/api/state")

        with a.session_transaction() as sess:
            token = sess["guest"]

        path = app_module.guest_save_path(token)
        app_module.games[path].coins = 654321

        for _ in range(3):
            self.client().get("/api/state")

        self.assertLessEqual(len(app_module.games), 2)
        self.assertNotIn(path, app_module.games)
        self.assertTrue(os.path.exists(path))

        self.assertGreaterEqual(self.coins(a), 654321)


if __name__ == "__main__":
    unittest.main()


class RelativeUrlTests(unittest.TestCase):

    def test_client_uses_relative_api_urls(self):
        """En la web el juego vive en /potrero/: nada de "/api/..." fijo."""

        path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "static", "app.js"
        )

        with open(path, "r", encoding="utf-8") as file:
            source = file.read()

        for quote in ('"', "'", "`"):
            self.assertNotIn(quote + "/api/", source)
