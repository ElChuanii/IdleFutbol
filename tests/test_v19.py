import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubs import (  # noqa: E402
    CLUB_COUNTRY, CONTINENTAL_CLUBS, WORLD_CLUBS, team_country
)
from game import Game, COUNTRY_CODES  # noqa: E402


def make_game(seed=5, country="UY", division=None):
    game = Game(rng=random.Random(seed), now=1000.0)

    if country != game.club["country"]:
        game.club["country"] = country

    if division is not None:
        game.division = division

    game.start_season()

    return game


class ClubCountryTests(unittest.TestCase):

    def test_every_real_club_has_a_valid_country(self):

        names = set()

        for tiers in CONTINENTAL_CLUBS.values():
            for clubs in tiers.values():
                names.update(clubs)

        for clubs in WORLD_CLUBS.values():
            names.update(clubs)

        for name in names:
            self.assertIn(CLUB_COUNTRY.get(name), COUNTRY_CODES, name)

    def test_national_division_uses_league_country(self):

        game = make_game(country="UY", division=5)

        for team in game.league["teams"]:
            self.assertEqual(team["country"], "UY", team["name"])

    def test_fallback_is_deterministic_and_in_continent(self):

        first = team_country("Zzz Inventado", "UY", 4)

        self.assertEqual(first, team_country("Zzz Inventado", "UY", 4))
        self.assertIn(
            first, ("AR", "UY", "CL", "PY", "BO", "PE", "CO", "VE", "EC", "BR")
        )
        self.assertIn(team_country("Zzz Inventado", "UY", 1), COUNTRY_CODES)

    def test_state_has_countries_for_all_teams(self):

        game = make_game(country="UY", division=2)
        countries = game.get_state(1000.0)["club_countries"]

        for team in game.league["teams"]:
            self.assertIn(
                countries.get(team["name"]), COUNTRY_CODES
            )

        for team in game.league["teams"]:
            self.assertEqual(
                team["country"], countries[team["name"]]
            )

        detail = game.team_detail(3)

        self.assertEqual(
            detail["country"], countries[detail["name"]]
        )
        self.assertTrue(detail["country_name"])

    def test_old_saves_without_country(self):

        game = make_game(country="UY", division=3)

        for team in game.league["teams"]:
            team.pop("country", None)

        countries = game.get_state(1000.0)["club_countries"]

        for team in game.league["teams"]:
            self.assertIn(
                countries.get(team["name"]), COUNTRY_CODES
            )

        self.assertNotIn("country", game.league["teams"][3])

    def test_does_not_consume_rng(self):

        game = make_game(country="UY", division=2)
        before = game.rng.getstate()

        game.get_state(1000.0)
        game.team_detail(2)

        self.assertEqual(game.rng.getstate(), before)


class PayoutTests(unittest.TestCase):

    def test_scaled_payout_accumulates_fraction(self):

        game = make_game()
        player = game.players[0]
        player["income_progress"] = 0.0
        player["income_frac"] = 0.0

        game.players[1:] = []
        game.bench[:] = []
        player["level"] = 1
        player["talent"] = 1.0
        player["trait"] = None

        self.assertEqual(game.player_income_payout(player), 0.5)

        # medio ciclo de moneda: no se acredita nada, queda en el buffer
        self.assertEqual(game.collect_player_income(30.0), 0)
        self.assertAlmostEqual(player["income_frac"], 0.5)

        # el segundo ciclo completa la moneda
        self.assertEqual(game.collect_player_income(30.0), 1)
        self.assertAlmostEqual(player["income_frac"], 0.0)


if __name__ == "__main__":
    unittest.main()
