import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import (  # noqa: E402
    COUNTRY_CODES, COUNTRY_CONTINENT, Game, guess_country
)
from names import REGION_NAMES, SURNAME_COUNTRIES  # noqa: E402


def fresh(seed=5):
    game = Game(rng=random.Random(seed))
    game.coins = 10 ** 12
    return game


class GuessCountryTests(unittest.TestCase):

    def test_pure_and_valid(self):
        for name in ("Juan Perez", "Piotr Kowalczyk", "Kenta Watanabe"):
            code = guess_country(name, None, "UY")
            self.assertIn(code, COUNTRY_CODES)
            self.assertEqual(code, guess_country(name, None, "UY"))

    def test_regional_surnames_are_coherent(self):
        self.assertEqual(guess_country("Piotr Kowalczyk"), "PL")
        self.assertEqual(guess_country("Kenta Watanabe"), "JP")
        self.assertIn(guess_country("Matteo Dubois"), ("FR", "BE"))

        for region, pool in REGION_NAMES.items():
            for last in pool["last"]:
                self.assertIn(last, SURNAME_COUNTRIES)
                code = guess_country("X " + last)
                self.assertIn(code, SURNAME_COUNTRIES[last])

    def test_home_share_and_same_continent(self):
        home = 0
        total = 600

        for i in range(total):
            code = guess_country("Nombre%d Apellido%d" % (i, i), None, "UY")
            self.assertEqual(COUNTRY_CONTINENT[code], "sudamerica")
            home += code == "UY"

        self.assertTrue(0.5 < home / total < 0.7, home / total)


class GamePlayersTests(unittest.TestCase):

    def test_new_players_have_country(self):
        game = fresh()

        for player in game.players:
            self.assertIn(player["country"], COUNTRY_CODES)

        for _ in range(10):
            offer = game.generate_offer()
            self.assertIn(offer["country"], COUNTRY_CODES)

        mission = {"region": "europa", "position": None, "cost": 1}
        youth = game.generate_youth(mission)
        self.assertIn(youth["country"], COUNTRY_CODES)
        self.assertEqual(
            youth["country"], guess_country(youth["name"], "europa")
        )

    def test_same_seed_same_country(self):
        a = [p["country"] for p in fresh(7).players]
        b = [p["country"] for p in fresh(7).players]
        self.assertEqual(a, b)

    def test_rng_sequence_untouched(self):
        a = fresh(11)
        b = fresh(11)

        for game in (a, b):
            for _ in range(5):
                game.generate_offer()

        for player in b.players:  # las vistas deducen nacionalidades
            b.player_view(player, True)

        self.assertEqual(a.rng.getstate(), b.rng.getstate())

    def test_old_save_gets_stable_country(self):
        game = fresh(3)
        data = game.to_dict()

        for key in ("players", "bench", "market"):
            for person in data[key]:
                person.pop("country", None)

        loaded = Game.from_dict(data, rng=random.Random(1))
        first = [p["country"] for p in loaded.players]

        for code in first:
            self.assertIn(code, COUNTRY_CODES)

        again = Game.from_dict(loaded.to_dict(), rng=random.Random(2))
        self.assertEqual(first, [p["country"] for p in again.players])

        # Sin club guardado el default es el mismo para ambos
        self.assertEqual(
            [p["country"] for p in Game.from_dict(
                data, rng=random.Random(9)).players],
            first
        )

    def test_views_expose_country(self):
        game = fresh(4)
        view = game.player_view(game.players[0], True)

        self.assertIn(view["country"], COUNTRY_CODES)
        self.assertTrue(view["country_name"])

        offer = game.offer_view(game.generate_offer())
        self.assertIn(offer["country"], COUNTRY_CODES)
        self.assertTrue(offer["country_name"])

    def test_rival_squad_countries(self):
        game = fresh(6)
        team = game.league["teams"][1]
        squad = game.rival_squad(team)
        home = game.country_of(
            team, game.league.get("country") or game.club["country"],
            game.division
        )
        mine = 0

        for player in squad:
            self.assertIn(player["country"], COUNTRY_CODES)
            self.assertTrue(player["country_name"])
            mine += player["country"] == home

        self.assertGreater(mine, 0)
        self.assertEqual(
            [p["country"] for p in squad],
            [p["country"] for p in game.rival_squad(team)]
        )

    def test_hall_entry_country(self):
        game = fresh(8)
        player = game.players[0]
        player["matches"] = 10 ** 6
        self.assertTrue(game.induct(player, 1))
        entry = game.hall_view()[0]
        self.assertEqual(entry["country"], player["country"])

    def test_scorers_have_country(self):
        game = fresh(9)
        rows = game.scorers_view()["top"]

        for row in rows:
            self.assertIn(row["country"], COUNTRY_CODES)


if __name__ == "__main__":
    unittest.main()
