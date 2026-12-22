import copy
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402
import game as game_module  # noqa: E402
from game import (  # noqa: E402
    CUP_STAGE_NAMES, MATCH_COOLDOWN, RIVAL_BOOST_CAP, TOURNAMENTS,
    WINDOW_DISCOUNT, WINDOW_MATCHES, Game, new_auto_summary
)


def make(seed=7):
    game = Game(rng=random.Random(seed))
    game.coins = 10 ** 9
    return game


def finish_league(game, start=1000.0):
    now = start

    while not game.league["finished"]:
        now += MATCH_COOLDOWN + 1
        game.play_round(now)

    return now


def to_season(game, season):
    """Pasa de temporada (jugando la liga) hasta `season`."""

    now = 1000.0

    while game.season < season:
        now = finish_league(game, now)
        game.next_season()

    return now


def make_unbeatable(cup):
    for team in cup["teams"][1:]:
        team["strength"] = 0.01
        team["offense"] = 0.01
        team["defense"] = 0.01


def play_out(game, kind, now=5000.0):
    """Juega el torneo hasta que deja de estar vivo."""

    count = 0

    while game.tournaments[kind]["status"] == "alive":
        now += MATCH_COOLDOWN + 1
        game.league["round"] = max(game.league["round"], 0)
        assert game.play_tournament(kind, now), game.messages[-1]
        count += 1

    return count


class BracketTests(unittest.TestCase):

    def test_sizes_and_stages(self):

        expected = {"supercup": (2, 1), "summer": (4, 2), "worlds": (8, 3)}

        for kind, (size, stages) in expected.items():

            game = make()
            game.season = 2
            cup = game.build_tournament(kind)

            self.assertEqual(len(cup["teams"]), size)
            self.assertEqual(len(cup["stage_names"]), stages)
            self.assertEqual(len(cup["rounds"]), 1)
            self.assertEqual(len(cup["rounds"][0]), size // 2)
            self.assertTrue(game.cup_shape_ok(cup))

            ids = sorted(
                t for tie in cup["rounds"][0]
                for t in (tie["home"], tie["away"])
            )
            self.assertEqual(ids, list(range(size)))

    def test_stage_names(self):
        self.assertEqual(TOURNAMENTS["supercup"]["stage_names"], ("Final",))
        self.assertEqual(
            TOURNAMENTS["summer"]["stage_names"], ("Semifinal", "Final")
        )
        self.assertEqual(TOURNAMENTS["worlds"]["stage_names"], CUP_STAGE_NAMES)

    def test_full_run_has_one_match_per_stage(self):

        for kind, stages in (("supercup", 1), ("summer", 2), ("worlds", 3)):

            game = make()
            to_season(game, 2)
            game.division = 1
            cup = game.build_tournament(kind)
            make_unbeatable(cup)
            game.tournaments = {kind: cup}
            game.league["round"] = 14 if kind == "worlds" else 0

            self.assertEqual(play_out(game, kind), stages)
            self.assertEqual(cup["status"], "champion")
            self.assertEqual(len(cup["rounds"]), stages)
            self.assertEqual(
                [len(r) for r in cup["rounds"]],
                [2 ** (stages - 1 - i) for i in range(stages)]
            )
            self.assertEqual(game.tournament_titles[-1]["kind"], kind)
            self.assertEqual(game.last_match["stages"], stages)

    def test_eliminated_plays_out_the_bracket(self):

        game = make()
        to_season(game, 2)
        cup = game.build_tournament("worlds")

        for team in cup["teams"][1:]:
            team["strength"] = team["offense"] = team["defense"] = 10 ** 6

        game.tournaments = {"worlds": cup}
        game.league["round"] = 13
        play_out(game, "worlds")

        self.assertEqual(cup["status"], "eliminated")
        self.assertEqual(cup["stage"], 3)
        self.assertIsNotNone(cup["champion"])
        self.assertEqual(game.tournament_titles, [])

    def test_prize_scales_with_win_units(self):

        game = make()
        to_season(game, 2)
        unit = game_module.match_reward("win", game.division)
        cup = game.build_tournament("worlds")

        self.assertEqual(
            game_module.cup_stage_prize(cup, 2, True, game.division),
            round(15 * unit)
        )
        self.assertEqual(
            game_module.cup_stage_prize(cup, 0, False, game.division),
            round(1 * unit)
        )

    def test_champion_feeds_fans_and_history(self):

        game = make()
        to_season(game, 2)
        finish_league(game, 20000.0)
        cup = game.build_tournament("summer")
        make_unbeatable(cup)
        game.tournaments = {"summer": cup}
        game.fans = 50
        game.league["round"] = 1
        before = game.titles
        trophies = len(game.trophies)

        play_out(game, "summer", 30000.0)

        self.assertGreater(game.fans, 50)
        self.assertEqual(game.history[-1]["tournaments"], ["summer"])
        # No cuenta como título de liga, copa o Confines
        self.assertEqual(game.titles, before)
        self.assertEqual(len(game.trophies), trophies)
        self.assertIn(
            "tournaments", game.records_view()["seasons"][0]
        )


class CupUnchangedTests(unittest.TestCase):

    def run_cup(self, enabled):

        game_module.TOURNAMENTS_ENABLED = 1 if enabled else 0

        try:
            game = make(11)
            now = to_season(game, 3)
            game.league["round"] = 11

            while game.cup["status"] == "alive":
                now += MATCH_COOLDOWN + 1
                self.assertTrue(game.play_cup(now))
        finally:
            game_module.TOURNAMENTS_ENABLED = 1

        return game

    def test_league_cup_identical_with_and_without_tournaments(self):

        a = self.run_cup(True)
        b = self.run_cup(False)

        self.assertEqual(a.cup, b.cup)
        self.assertEqual(a.last_match, b.last_match)
        self.assertEqual(a.rng.getstate(), b.rng.getstate())
        self.assertNotIn("stages", a.last_match)
        self.assertNotIn("stage_names", a.cup)
        self.assertEqual(
            [len(r) for r in a.cup["rounds"]], [4, 2, 1]
        )
        self.assertEqual(a.cup_view(0.0)["stage_names"], list(CUP_STAGE_NAMES))

    def test_cup_messages_keep_their_text(self):

        game = make()
        game.league["round"] = 0
        self.assertFalse(game.play_cup(5000.0))
        self.assertIn("se habilita tras la fecha 3", game.messages[-1])


class EligibilityTests(unittest.TestCase):

    def test_first_season_has_no_tournaments(self):
        game = make()
        self.assertEqual(game.tournaments, {})

    def test_summer_every_season_from_the_second(self):
        game = make()
        to_season(game, 3)
        self.assertIn("summer", game.tournaments)
        self.assertEqual(game.tournaments["summer"]["season"], 3)

    def test_supercup_needs_a_title_last_season(self):

        game = make()
        game.season = 5
        self.assertFalse(game.tournament_eligible("supercup"))

        game.trophies.append({
            "kind": "league", "division": 8, "name": "x", "season": 4
        })
        self.assertTrue(game.tournament_eligible("supercup"))

        game.trophies[-1]["kind"] = "cup"
        self.assertTrue(game.tournament_eligible("supercup"))

        game.trophies[-1]["kind"] = "confines"
        self.assertFalse(game.tournament_eligible("supercup"))

        game.trophies[-1].update(kind="cup", season=3)
        self.assertFalse(game.tournament_eligible("supercup"))

    def test_supercup_is_built_at_season_start(self):

        game = make()
        finish_league(game)
        game.award_trophy("league")
        game.next_season()

        self.assertEqual(game.season, 2)
        self.assertIn("supercup", game.tournaments)
        self.assertEqual(len(game.tournaments["supercup"]["teams"]), 2)

    def test_supercup_and_summer_deadlines(self):

        game = make()
        game.season = 2
        game.tournaments = {
            "supercup": game.build_tournament("supercup"),
            "summer": game.build_tournament("summer")
        }

        game.league["round"] = 0
        self.assertTrue(game.tournament_open("supercup"))
        self.assertTrue(game.tournament_open("summer"))

        game.league["round"] = 1
        self.assertFalse(game.tournament_open("supercup"))
        self.assertTrue(game.tournament_open("summer"))

        game.league["round"] = 2
        self.assertFalse(game.tournament_open("summer"))
        self.assertFalse(game.play_tournament("summer", 9000.0))

    def test_deadline_passed_abandons_the_tournament(self):

        game = make()
        game.season = 2
        game.tournaments = {"supercup": game.build_tournament("supercup")}

        game.play_round(1000.0)

        self.assertEqual(game.tournaments["supercup"]["status"], "abandoned")

    def test_worlds_every_fourth_season_and_conditions(self):

        game = make()
        game.division = 1

        eligible = []

        for season in range(1, 15):
            game.season = season
            if game.tournament_eligible("worlds"):
                eligible.append(season)

        self.assertEqual(eligible, [2, 6, 10, 14])

        game.division = 5
        game.season = 6
        self.assertFalse(game.tournament_eligible("worlds"))

        game.division = 2
        self.assertTrue(game.tournament_eligible("worlds"))

        game.division = 5
        game.trophies.append({
            "kind": "confines", "division": 5, "name": "x", "season": 4
        })
        self.assertTrue(game.tournament_eligible("worlds"))

        game.season = 7
        self.assertFalse(game.tournament_eligible("worlds"))
        self.assertEqual(game.next_tournament_season("worlds"), 10)

    def test_worlds_follow_the_confines_schedule(self):

        game = make()
        game.season = 2
        game.division = 1
        cup = game.build_tournament("worlds")
        game.tournaments = {"worlds": cup}

        for round_number, open_ in ((4, False), (5, True)):
            game.league["round"] = round_number
            self.assertEqual(game.tournament_open("worlds"), open_)

    def test_disabled_flag(self):

        game = make()
        game.season = 2

        game_module.TOURNAMENTS_ENABLED = 0

        try:
            self.assertFalse(game.tournament_eligible("summer"))
        finally:
            game_module.TOURNAMENTS_ENABLED = 1


class RivalTests(unittest.TestCase):

    def start_top(self, boosts):

        game = make()
        game.division = 1
        game.top_seasons = 2
        game.rival_clubs = copy.deepcopy(boosts)
        state = game.rng.getstate()
        game.start_season()

        return game, state

    def names_for(self):
        game = make()
        game.division = 1
        game.top_seasons = 2
        game.start_season()

        return [t["name"] for t in game.league["teams"][1:]]

    def test_boost_only_in_first_division_with_top_seasons(self):

        names = self.names_for()
        boosts = {names[0]: {"boost": 0.1, "streak": 3}}

        plain = make()
        plain.division = 1
        plain.top_seasons = 2
        plain.start_season()
        strengths = {t["name"]: t["strength"] for t in plain.league["teams"]}

        boosted, _ = self.start_top(boosts)
        by_name = {t["name"]: t["strength"] for t in boosted.league["teams"]}

        self.assertAlmostEqual(
            by_name[names[0]], strengths[names[0]] * 1.1
        )

        for name in names[1:]:
            self.assertEqual(by_name[name], strengths[name])

        # Segunda división o primera temporada arriba: nada
        for division, top in ((2, 2), (1, 0)):
            game = make()
            game.division = division
            game.top_seasons = top
            game.rival_clubs = copy.deepcopy(boosts)
            game.start_season()
            again = {t["name"]: t["strength"] for t in game.league["teams"]}
            other = make()
            other.division = division
            other.top_seasons = top
            other.start_season()
            base = {t["name"]: t["strength"] for t in other.league["teams"]}
            self.assertEqual(again, base)

    def test_boost_does_not_consume_rng(self):

        names = self.names_for()
        boosts = {names[0]: {"boost": 0.1, "streak": 3}}

        with_boost, _ = self.start_top(boosts)
        without, _ = self.start_top({})

        self.assertEqual(with_boost.rng.getstate(), without.rng.getstate())

    def test_update_top_three_up_bottom_two_down_and_capped(self):

        game = make()
        game.division = 1
        finish_league(game)
        table = [r["name"] for r in game.standings() if not r["is_player"]]

        game.rival_clubs = {table[-1]: {"boost": 0.05, "streak": 2}}

        for _ in range(30):
            game.update_rivals()

        for name in table[:3]:
            self.assertLessEqual(
                game.rival_clubs[name]["boost"], RIVAL_BOOST_CAP
            )

        self.assertAlmostEqual(
            game.rival_clubs[table[0]]["boost"], RIVAL_BOOST_CAP
        )
        self.assertNotIn(table[-1], game.rival_clubs)
        self.assertNotIn(table[-2], game.rival_clubs)
        self.assertTrue(
            any("fichó a" in m for m in game.messages)
        )

    def test_no_update_outside_first_division(self):

        game = make()
        finish_league(game)
        game.division = 3
        game.update_rivals()

        self.assertEqual(game.rival_clubs, {})

    def test_finish_season_in_first_updates_rivals(self):

        game = make()
        game.division = 1
        game.start_season()
        finish_league(game)

        self.assertEqual(len(game.rival_clubs), 3)

    def test_flag_off(self):

        game_module.RIVALS_ENABLED = 0

        try:
            game = make()
            game.division = 1
            game.start_season()
            finish_league(game)
            self.assertEqual(game.rival_clubs, {})
        finally:
            game_module.RIVALS_ENABLED = 1


class WindowTests(unittest.TestCase):

    def test_opens_after_round_one_and_eight_once(self):

        game = make()
        now = 1000.0
        seen = []

        while not game.league["finished"]:
            now += MATCH_COOLDOWN + 1
            game.play_round(now)
            specials = [o for o in game.market if o.get("special")]
            seen.append((game.league["round"], len(specials)))

        self.assertEqual(seen[0], (1, 2))
        self.assertIn((2, 2), seen)
        self.assertIn((3, 2), seen)
        self.assertEqual(dict(seen)[4], 0)

        opens = [r for (r, n), (_, p) in zip(seen[1:], seen) if n > p]
        self.assertEqual(opens, [8])

    def test_special_offers_do_not_shift_self_rng(self):

        game = make()
        game.league["round"] = 1
        state = game.rng.getstate()
        ids = game.next_offer_id

        game.open_window("summer", "de verano")

        self.assertEqual(game.rng.getstate(), state)
        self.assertEqual(game.next_offer_id, ids + 2)

    def test_discount_expiry_and_no_stars(self):

        game = make()
        game.division = 1
        game.start_season()
        game.open_window("summer", "de verano")
        specials = [o for o in game.market if o.get("special")]

        self.assertEqual(len(specials), 2)

        for offer in specials:
            self.assertFalse(offer.get("real_player_id"))
            self.assertEqual(
                offer["price"],
                max(1, round(offer["list_price"] * (1 - WINDOW_DISCOUNT)))
            )
            self.assertEqual(offer["special_left"], WINDOW_MATCHES)

        ids = [o["id"] for o in game.market]
        self.assertEqual(len(ids), len(set(ids)))

        for left in range(WINDOW_MATCHES - 1, 0, -1):
            game.update_specials()
            self.assertEqual(
                len([o for o in game.market if o.get("special")]), 2
            )
            self.assertEqual(specials[0]["special_left"], left)

        game.update_specials()
        self.assertEqual(
            [o for o in game.market if o.get("special")], []
        )

    def test_specials_survive_refresh_but_not_the_season(self):

        game = make()
        game.open_window("summer", "de verano")
        game.refresh_market()

        specials = [o for o in game.market if o.get("special")]
        regular = [o for o in game.market if not o.get("special")]

        self.assertEqual(len(specials), 2)
        self.assertEqual(len(regular), game_module.MARKET_SIZE)

        finish_league(game)
        game.next_season()

        self.assertEqual(
            [o for o in game.market if o.get("special")], []
        )

    def test_can_buy_a_special_at_the_discount(self):

        game = make()
        game.open_window("summer", "de verano")
        offer = next(o for o in game.market if o.get("special"))
        coins = game.coins
        price = offer["price"]

        self.assertTrue(game.buy_player(offer["id"]))
        self.assertEqual(game.coins, coins - price)

    def test_view_flags_specials(self):

        game = make()
        game.open_window("winter", "de invierno")
        view = game.get_state(0.0)["market"]

        self.assertTrue(view["window"]["open"])
        self.assertEqual(view["window"]["matches_left"], WINDOW_MATCHES)
        self.assertEqual(
            sum(1 for o in view["offers"] if o["special"]), 2
        )

    def test_flag_off(self):

        game_module.WINDOWS_ENABLED = 0

        try:
            game = make()
            game.play_round(1000.0)
            self.assertEqual(
                [o for o in game.market if o.get("special")], []
            )
        finally:
            game_module.WINDOWS_ENABLED = 1

    def test_market_price_matches_normal_generation(self):
        """generate_offer con el rng del juego sigue igual que antes."""

        a = make(3)
        b = make(3)

        self.assertEqual(
            a.generate_offer(), b.generate_offer(rng=b.rng)
        )


class LifecycleTests(unittest.TestCase):

    def test_unplayed_tournaments_are_lost_at_season_change(self):

        game = make()
        to_season(game, 2)
        game.division = 1
        game.tournaments["worlds"] = game.build_tournament("worlds")
        finish_league(game, 50000.0)

        self.assertEqual(game.tournaments["worlds"]["status"], "alive")

        game.next_season()

        # Los de la temporada que terminó ya no están: son los nuevos
        self.assertEqual(game.season, 3)
        self.assertNotIn("worlds", game.tournaments)

    def test_season_change_marks_alive_ones_abandoned(self):

        game = make()
        to_season(game, 2)
        cup = game.build_tournament("worlds")
        game.tournaments = {"worlds": cup}
        finish_league(game, 50000.0)
        game.next_season()

        self.assertEqual(cup["status"], "abandoned")
        self.assertTrue(any("sin jugar" in m for m in game.messages))

    def test_auto_play_plays_tournaments_first(self):

        game = make()
        to_season(game, 2)
        self.assertIn("summer", game.tournaments)

        summary = new_auto_summary()
        now = 90000.0

        self.assertTrue(game.auto_step(now, summary))
        self.assertEqual(game.last_match["competition"], "summer")
        self.assertEqual(game.league["round"], 0)

        game.auto_step(now + 10, summary)

        self.assertNotEqual(game.tournaments["summer"]["status"], "alive")

        game.auto_step(now + 20, summary)

        if game.tournaments["summer"]["status"] != "alive":
            self.assertEqual(game.last_match["competition"], "league")

    def test_auto_play_waits_when_nothing_left(self):

        game = make()
        to_season(game, 2)
        finish_league(game, 60000.0)
        game.facilities["staff"] = 1
        game.auto["season"] = False
        game.cup["status"] = "abandoned"

        summary = new_auto_summary()

        self.assertFalse(game.auto_step(90000.0, summary))
        self.assertTrue(summary["waiting"])

    def test_old_save_loads(self):

        game = make()
        to_season(game, 2)
        data = game.to_dict()

        for key in ("tournaments", "tournament_titles", "rival_clubs",
                    "window"):
            data.pop(key)

        loaded = Game.from_dict(data)

        self.assertEqual(loaded.tournaments, {})
        self.assertEqual(loaded.tournament_titles, [])
        self.assertEqual(loaded.rival_clubs, {})
        self.assertIsNone(loaded.window)

        loaded.play_round(1000.0)
        self.assertEqual(loaded.league["round"], 1)

    def test_roundtrip_keeps_tournaments_and_specials(self):

        game = make()
        to_season(game, 2)
        game.open_window("summer", "de verano")
        game.rival_clubs = {"X": {"boost": 0.03, "streak": 1}}
        game.play_tournament("summer", 80000.0)

        loaded = Game.from_dict(copy.deepcopy(game.to_dict()))

        self.assertEqual(loaded.tournaments, game.tournaments)
        self.assertEqual(loaded.rival_clubs, game.rival_clubs)
        self.assertEqual(
            [o["id"] for o in loaded.market if o.get("special")],
            [o["id"] for o in game.market if o.get("special")]
        )
        self.assertEqual(loaded.to_dict()["tournaments"],
                         game.to_dict()["tournaments"])

    def test_broken_saved_data_is_dropped(self):

        game = make()
        to_season(game, 2)
        game.open_window("summer", "de verano")
        data = game.to_dict()

        data["tournaments"]["summer"]["rounds"] = "roto"
        data["tournaments"]["worlds"] = {"kind": "worlds"}
        data["tournaments"]["otro"] = 3
        data["rival_clubs"] = {"A": {"boost": 99, "streak": -2}, 4: 5}
        data["tournament_titles"] = [{"kind": "x"}, 3]
        data["window"] = "nada"

        for offer in data["market"]:
            if offer.get("special"):
                offer["special_left"] = "mucho"

        loaded = Game.from_dict(data)

        self.assertEqual(loaded.tournaments, {})
        self.assertEqual(loaded.tournament_titles, [])
        self.assertEqual(loaded.rival_clubs["A"]["boost"], RIVAL_BOOST_CAP)
        self.assertEqual(loaded.rival_clubs["A"]["streak"], 0)
        self.assertEqual(len(loaded.rival_clubs), 1)
        self.assertEqual(
            [o for o in loaded.market if o.get("special")], []
        )

    def test_stale_tournament_from_other_season_is_dropped(self):

        game = make()
        to_season(game, 2)
        data = game.to_dict()
        data["season"] += 1

        loaded = Game.from_dict(data)

        self.assertEqual(loaded.tournaments, {})

    def test_refound_clears_them(self):

        game = make()
        to_season(game, 2)
        game.division = 1
        game.start_season()
        game.era_top_seasons = 1
        game.tournaments["worlds"] = game.build_tournament("worlds")
        game.rival_clubs = {"X": {"boost": 0.05, "streak": 1}}
        game.open_window("summer", "de verano")
        game.window = {"season": game.season, "summer": True, "winter": False}
        old = game.tournaments["worlds"]

        self.assertTrue(game.refound("REFUNDAR"))

        self.assertEqual(game.rival_clubs, {})
        self.assertIsNone(game.window)
        self.assertNotIn("worlds", game.tournaments)
        self.assertIsNot(game.tournaments.get("summer"), old)
        self.assertEqual(
            [o for o in game.market if o.get("special")], []
        )

    def test_state_exposes_tournaments_and_rivals(self):

        game = make()
        to_season(game, 2)
        state = game.get_state(0.0)

        listing = {t["kind"]: t for t in state["tournaments"]["list"]}

        self.assertEqual(
            sorted(listing), ["summer", "supercup", "worlds"]
        )
        self.assertIsNotNone(listing["summer"]["cup"])
        self.assertEqual(
            listing["summer"]["cup"]["stage_names"], ["Semifinal", "Final"]
        )
        self.assertEqual(len(listing["summer"]["cup"]["rounds"]), 2)
        self.assertEqual(listing["worlds"]["next_season"], 6)
        self.assertIn("boosted", state["rivals"])


class RouteTests(unittest.TestCase):

    def setUp(self):
        self.client = app_module.app.test_client()

    def test_invalid_kind(self):

        for body in ({}, {"kind": "otro"}, {"kind": 3}):
            response = self.client.post("/api/tournament", json=body)
            self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
