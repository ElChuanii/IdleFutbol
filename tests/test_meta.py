import copy
import json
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
    Game, migrate_save, SAVE_VERSION, MATCH_COOLDOWN, OBJ_DAY_OFFSET,
    OBJ_REWARD, OBJ_BONUS, ACH_REWARD, ACHIEVEMENTS, CONFINES_NAME,
    CONFINES_UNLOCK, CONFINES_WIN_PRIZE, CONFINES_BASE, CONFINES_STEP,
    CONFINES_LOSS_PRIZE, CONFINES_EVERY,
    EVENT_MIN_GAP, EVENT_DEADLINE, EVENT_SPONSOR_PRIZE, START_COINS,
    base_strength, division_scale, match_reward,
    OFFLINE_CAP, LOWEST_DIVISION, GLORY_XP_STEP, GLORY_PRIZE_STEP
)


# ======================================================
# JUGADORES SIN SORTEO (como las pruebas anteriores)
# ======================================================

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


DAY = 86400
# Un instante cualquiera justo al empezar un día rioplatense
START = 400 * DAY - OBJ_DAY_OFFSET


def new_game(seed=1, now=START):
    return Game(rng=random.Random(seed), now=now)


def win_result(game, mine, theirs, home=True):
    """Un resultado armado a mano para registrar un partido de liga."""

    return {
        "home_goals": mine if home else theirs,
        "away_goals": theirs if home else mine,
        "events": [],
        "authors": {"home": [], "away": []}
    }


def register_league(game, mine, theirs):
    """Registra un partido de liga de tu club contra el rival de la fecha."""

    me = game.team_by_id(0)
    rival = game.team_by_id(1)

    game.register_player_match(
        me, rival, win_result(game, mine, theirs), game.league["round"] + 1
    )
    game.after_match()


def force_title(game, kind="league"):
    game.award_trophy(kind)


# ======================================================
# CONTADORES
# ======================================================

class StatsTests(unittest.TestCase):

    def test_a_win_bumps_each_counter_once(self):

        game = new_game()

        register_league(game, 5, 0)

        stats = game.stats

        self.assertEqual(stats["matches"], 1)
        self.assertEqual(stats["wins"], 1)
        self.assertEqual(stats["goals_for"], 5)
        self.assertEqual(stats["goals_against"], 0)
        self.assertEqual(stats["clean_sheets"], 1)
        self.assertEqual(stats["big_wins"], 1)
        self.assertEqual(stats["match_coins"], game.last_match["reward"])

    def test_draw_and_loss(self):

        game = new_game()

        register_league(game, 1, 1)
        register_league(game, 0, 2)

        self.assertEqual(game.stats["draws"], 1)
        self.assertEqual(game.stats["losses"], 1)
        self.assertEqual(game.stats["goals_against"], 3)
        self.assertEqual(game.stats["clean_sheets"], 0)
        self.assertEqual(game.stats["big_wins"], 0)

    def test_other_hooks(self):

        game = new_game()
        game.coins = 10 ** 6

        game.train(1, 2)
        game.upgrade_facility("stadium")

        self.assertEqual(game.stats["trainings"], 2)
        self.assertEqual(game.stats["facility_upgrades"], 1)

        game.refresh_market()
        game.buy_player(game.market[0]["id"])

        self.assertEqual(game.stats["signings"], 1)

    def test_season_hooks(self):

        game = new_game()
        game.division = 2

        game.start_season()

        # Un torneo sin derrotas y primero: ascenso y liga invicta
        game.team_by_id(0)["p"] = 0
        game.team_by_id(0)["pts"] = 99

        game.finish_season()

        self.assertEqual(game.stats["promotions"], 1)
        self.assertEqual(game.stats["unbeaten_leagues"], 1)
        self.assertTrue(game.confines_ticket)

        game.next_season()

        self.assertEqual(game.stats["seasons"], 1)
        self.assertEqual(game.division, 1)
        self.assertEqual(game.best_division, 1)

    def test_doublete(self):

        game = new_game()

        force_title(game, "cup")
        force_title(game, "league")

        self.assertEqual(game.stats["doubles"], 1)

    def test_auto_matches_count(self):

        game = new_game()
        game.facilities["staff"] = 1
        game.set_auto(True, True)

        game.tick(START + 4 * 1800)

        self.assertGreater(game.stats["matches"], 0)
        self.assertEqual(
            game.stats["matches"],
            game.stats["wins"] + game.stats["draws"] + game.stats["losses"]
        )


# ======================================================
# OBJETIVOS DIARIOS
# ======================================================

class ObjectiveTests(unittest.TestCase):

    def test_three_distinct_items_and_same_day_is_stable(self):

        game = new_game()
        game.tick(START + 10)

        items = game.objectives["items"]
        keys = [i["key"] for i in items]

        self.assertEqual(len(items), 3)
        self.assertEqual(len(set(keys)), 3)

        game.tick(START + 5000)

        self.assertEqual(
            [i["key"] for i in game.objectives["items"]], keys
        )

    def test_rollover_at_the_boundary(self):

        game = new_game()

        game.tick(START + DAY - 1)
        first = game.objectives["day"]

        game.tick(START + DAY)

        self.assertEqual(game.objectives["day"], first + 1)

    def test_same_day_gives_the_same_set_in_two_games(self):

        a = new_game(1)
        b = new_game(2)

        a.tick(START + 5)
        b.tick(START + 5)

        self.assertEqual(
            [i["key"] for i in a.objectives["items"]],
            [i["key"] for i in b.objectives["items"]]
        )

    def test_eligibility(self):

        game = new_game()
        game.cup["status"] = "eliminated"

        for player in game.players:
            player["level"] = player["level_cap"]

        for key in game.facilities:
            game.facilities[key] = game_module.FACILITIES[key]["max_level"]

        seen = set()

        for day in range(60):
            for item in game.build_objectives(day)["items"]:
                seen.add(item["key"])

        self.assertFalse(seen & {"train", "cup", "build"})

    def test_progress_and_claims(self):

        game = new_game()
        game.tick(START + 5)

        game.objectives["items"][0].update(
            {"key": "win", "target": 1, "progress": 0, "reward": 100}
        )

        register_league(game, 2, 0)

        self.assertEqual(game.objectives["items"][0]["progress"], 1)

        coins = game.coins

        self.assertTrue(game.claim_objective(0))
        self.assertEqual(game.coins, coins + 100)
        self.assertFalse(game.claim_objective(0))
        self.assertEqual(game.stats["objectives_done"], 1)
        self.assertFalse(game.claim_objective(1))
        self.assertFalse(game.claim_objective(7))

    def test_bonus_needs_the_three(self):

        game = new_game()
        game.tick(START + 5)

        for item in game.objectives["items"]:
            item["progress"] = item["target"]

        self.assertFalse(game.claim_objective_bonus())

        for index in range(3):
            self.assertTrue(game.claim_objective(index))

        coins = game.coins
        bonus = game.objectives["bonus_reward"]

        self.assertTrue(game.claim_objective_bonus())
        self.assertEqual(game.coins, coins + bonus)
        self.assertFalse(game.claim_objective_bonus())

    def test_unclaimed_is_lost_at_rollover(self):

        game = new_game()
        game.tick(START + 5)

        game.objectives["items"][0]["progress"] = 10 ** 6

        game.tick(START + DAY + 5)

        self.assertTrue(
            all(i["progress"] == 0 for i in game.objectives["items"])
        )

    def test_rewards_scale_with_the_division(self):

        low = new_game()
        low.tick(START + 5)

        high = new_game()
        high.division = 4
        high.start_season()
        high.tick(START + 5)

        unit_low = match_reward("win", LOWEST_DIVISION)
        unit_high = match_reward("win", 4)

        for item in low.objectives["items"]:
            self.assertEqual(
                item["reward"], round(OBJ_REWARD[item["level"]] * unit_low)
            )

        for item in high.objectives["items"]:
            self.assertEqual(
                item["reward"], round(OBJ_REWARD[item["level"]] * unit_high)
            )

        self.assertEqual(
            high.objectives["bonus_reward"], round(OBJ_BONUS * unit_high)
        )

    def test_objectives_do_not_touch_the_game_rng(self):

        game = new_game()

        game.tick(START + 5)

        before = game.rng.getstate()

        game.tick(START + 5 + 3 * DAY)

        self.assertEqual(
            game.objectives["day"], game.objective_day(START + 3 * DAY)
        )
        self.assertEqual(game.rng.getstate(), before)


# ======================================================
# LOGROS
# ======================================================

class AchievementTests(unittest.TestCase):

    def state_of(self, game, key):
        return next(a for a in game.achievements_view() if a["key"] == key)

    def test_tiers_are_claimed_one_at_a_time(self):

        game = new_game()
        unit = match_reward("win", game.division)

        self.assertFalse(game.claim_achievement("partidos"))

        game.stats["matches"] = 300

        row = self.state_of(game, "partidos")

        self.assertTrue(row["claimable"])
        self.assertEqual(row["target"], 50)

        coins = game.coins

        self.assertTrue(game.claim_achievement("partidos"))
        self.assertEqual(game.coins, coins + ACH_REWARD[0] * unit)

        self.assertTrue(game.claim_achievement("partidos"))
        self.assertEqual(
            game.coins, coins + (ACH_REWARD[0] + ACH_REWARD[1]) * unit
        )

        self.assertFalse(game.claim_achievement("partidos"))
        self.assertEqual(game.achievements["partidos"], 2)

        game.stats["matches"] = 1000

        self.assertTrue(game.claim_achievement("partidos"))
        self.assertTrue(self.state_of(game, "partidos")["complete"])

    def test_glory_on_the_last_tier(self):

        game = new_game()
        game.best_division = 1

        self.assertEqual(self.state_of(game, "cima")["glory"], 1)

        game.claim_achievement("cima")

        self.assertEqual(game.gloria, 1)

        game.stats["wins"] = 1
        game.claim_achievement("debut")

        self.assertEqual(game.gloria, 1)

    def test_live_values(self):

        game = new_game()
        game.coins = 120000

        self.assertEqual(self.state_of(game, "ahorro")["value"], 120000)
        self.assertTrue(self.state_of(game, "ahorro")["claimable"])

        game.hall_of_fame = [{"name": "x"}] * 3

        self.assertEqual(self.state_of(game, "salon")["value"], 3)

        for key in game.facilities:
            game.facilities[key] = game_module.FACILITIES[key]["max_level"]

        self.assertTrue(self.state_of(game, "obras")["claimable"])

    def test_every_achievement_is_in_the_view(self):

        game = new_game()

        self.assertEqual(
            [a["key"] for a in game.achievements_view()],
            [a[0] for a in ACHIEVEMENTS]
        )


# ======================================================
# EVENTOS
# ======================================================

def pending(game, key, rng=None):
    """Fuerza un evento de esa clase."""

    with patch.object(game, "event_candidates", lambda: [key]):
        game.create_event(rng or random.Random(5))


class EventTests(unittest.TestCase):

    def test_gap_and_chance(self):

        game = new_game()

        with patch.object(game_module, "EVENT_CHANCE", 1.0):

            for _ in range(EVENT_MIN_GAP - 1):
                game.after_match()

            self.assertIsNone(game.event)

            game.after_match()

            self.assertIsNotNone(game.event)

        with patch.object(game_module, "EVENT_CHANCE", 0.0):

            other = new_game()

            for _ in range(40):
                other.after_match()

            self.assertIsNone(other.event)

    def test_never_two_at_once_and_no_game_rng(self):

        game = new_game()
        before = game.rng.getstate()

        with patch.object(game_module, "EVENT_CHANCE", 1.0), patch.object(
            game, "resolve_waits", lambda: None
        ):

            for _ in range(EVENT_MIN_GAP):
                game.after_match()

            first = game.event["id"]

            game.after_match()

            self.assertEqual(game.event["id"], first)

        self.assertEqual(game.rng.getstate(), before)

    def test_deadline_resolves_with_the_default(self):

        game = new_game()
        pending(game, "donation")

        coins = game.coins

        for _ in range(EVENT_DEADLINE):
            game.after_match()

        self.assertIsNone(game.event)
        self.assertEqual(
            game.coins, coins + 3 * match_reward("win", game.division)
        )
        self.assertEqual(game.stats["events_done"], 1)

    def test_donation_for_the_kids(self):

        game = new_game()
        pending(game, "donation")

        game.resolve_event("pibes")

        self.assertTrue(all(p["xp"] > 0 for p in game.players))

    def test_tv_doubles_one_match(self):

        game = new_game()
        base = game.match_rewards(100, 20, False)

        pending(game, "tv")
        game.resolve_event("dale")

        self.assertEqual(game.match_rewards(100, 20, False), (200, 40))

        register_league(game, 1, 0)

        self.assertEqual(game.effect_mult("tv"), 1.0)
        self.assertEqual(game.match_rewards(100, 20, False), base)

    def test_costs(self):

        game = new_game()
        game.coins = 0
        pending(game, "fair")

        self.assertFalse(game.resolve_event("organizar"))
        self.assertIsNotNone(game.event)

        unit = match_reward("win", game.division)

        game.coins = 2 * unit
        self.assertTrue(game.resolve_event("organizar"))
        self.assertEqual(game.coins, 0)
        self.assertEqual(game.effect_mult("fair"), 2.0)

    def test_knock_lowers_the_player_and_expires(self):

        game = new_game()
        pending(game, "knock")

        pid = game.event["data"]["player_id"]
        player = game.find_player(pid)
        before = game.player_stats(player)["overall"]

        game.resolve_event("juega")

        self.assertLess(game.player_stats(player)["overall"], before)

        for _ in range(3):
            game.after_match()

        self.assertEqual(game.effects, [])
        self.assertEqual(game.player_stats(player)["overall"], before)

    def test_raise_angry_and_motivated(self):

        game = new_game()
        pending(game, "raise")

        pid = game.event["data"]["player_id"]
        player = game.find_player(pid)

        game.resolve_event("nohay")

        self.assertEqual(game.effect_mult("angry", pid), 0.0)
        self.assertEqual(game.effect_mult("angry", pid + 100), 1.0)

        income = game.collect_player_income(10 ** 5)
        other = new_game()
        expected = other.collect_player_income(10 ** 5)

        self.assertLess(income, expected)

        game.effects = []
        game.add_effect("motivated", 10, 1.5, pid)

        a = copy.deepcopy(player)
        b = copy.deepcopy(player)
        game.add_xp(a, 100)
        game.effects = []
        game.add_xp(b, 100)

        self.assertGreater(a["xp"], b["xp"])

    def test_effects_of_a_player_who_left_are_dropped(self):

        game = new_game()
        game.add_effect("knock", 3, 0.9, 999)

        game.after_match()

        self.assertEqual(game.effects, [])

    def test_sponsor_pays_on_the_third_win(self):

        game = new_game()
        pending(game, "sponsor")
        game.resolve_event("acepto")

        coins = game.coins
        prize = EVENT_SPONSOR_PRIZE * match_reward("win", game.division)

        register_league(game, 1, 0)
        register_league(game, 0, 1)
        register_league(game, 1, 0)

        paid = game.coins - coins

        self.assertLess(paid, prize)

        register_league(game, 1, 0)

        self.assertGreaterEqual(game.coins - coins, prize)
        self.assertFalse(any(e["key"] == "sponsor" for e in game.effects))

    def test_tip_needs_a_free_slot(self):

        game = new_game()
        pending(game, "tip")

        game.searches = [
            {"id": i, "position": None, "matches_left": 3, "matches_total": 6,
             "done": False, "offers": []}
            for i in range(3)
        ]

        view = game.event_view()

        self.assertFalse(
            next(c for c in view["choices"] if c["key"] == "dato")["enabled"]
        )
        self.assertFalse(game.resolve_event("dato"))

        game.searches = []

        self.assertTrue(game.resolve_event("dato"))
        self.assertEqual(len(game.searches), 1)

    def test_bad_choice(self):

        game = new_game()

        self.assertFalse(game.resolve_event("dale"))

        pending(game, "tv")

        self.assertFalse(game.resolve_event("nada"))


# ======================================================
# COPA DE LOS CONFINES
# ======================================================

def confines_game(season=CONFINES_EVERY):

    game = new_game()
    game.season = season
    game.confines_ticket = True
    game.start_season()

    return game


def win_every_match(game):
    """Que tu club le gane 3-0 a quien sea (sin tocar la lógica de copa)."""

    original = game.simulate_match

    def simulate(
        home, away, with_events, competition="league", round_number=0
    ):

        result = original(home, away, with_events, competition, round_number)

        if home["is_player"] or away["is_player"]:

            mine = "home_goals" if home["is_player"] else "away_goals"
            theirs = "away_goals" if home["is_player"] else "home_goals"

            result[mine], result[theirs] = 3, 0

        return result

    game.simulate_match = simulate


class ConfinesTests(unittest.TestCase):

    def test_only_edition_seasons(self):

        for season in (1, 2, 3, 5):
            game = confines_game(season)
            self.assertIsNone(game.confines)

        self.assertIsNotNone(confines_game(4).confines)
        self.assertIsNotNone(confines_game(8).confines)

    def test_no_ticket_no_cup(self):

        game = new_game()
        game.season = 4
        game.confines_ticket = False
        game.start_season()

        self.assertIsNone(game.confines)
        self.assertIn("solo entran campeones", game.messages[-1])

    def test_ticket_is_consumed_and_earned(self):

        game = confines_game()

        self.assertFalse(game.confines_ticket)

        game.award_trophy("league")

        self.assertTrue(game.confines_ticket)

    def test_rivals(self):

        game = confines_game()
        cup = game.confines
        base = base_strength(game.division, game.top_seasons)

        self.assertEqual(len(cup["teams"]), 8)
        self.assertTrue(cup["teams"][0]["is_player"])

        names = [t["name"] for t in cup["teams"][1:]]

        self.assertEqual(len(set(names)), 7)

        for i, team in enumerate(cup["teams"][1:]):

            ratio = team["strength"] / base

            self.assertGreaterEqual(
                ratio, (CONFINES_BASE + CONFINES_STEP * i) * 0.97 - 1e-9
            )
            self.assertLessEqual(
                ratio, (CONFINES_BASE + CONFINES_STEP * i) * 1.03 + 1e-9
            )
            self.assertEqual(len(team["scorers"]), 3)

        # Mismo sorteo cada vez, sin tocar el rng del juego
        again = confines_game()

        self.assertEqual(
            [t["name"] for t in again.confines["teams"]],
            [t["name"] for t in cup["teams"]]
        )

    def test_unlock_rounds(self):

        game = confines_game()

        for stage, rounds in enumerate(CONFINES_UNLOCK):

            game.confines["stage"] = stage

            game.league["round"] = rounds - 1
            self.assertFalse(game.confines_unlocked())

            game.league["round"] = rounds
            self.assertTrue(game.confines_unlocked())

    def test_not_playable_early(self):

        game = confines_game()

        self.assertFalse(game.play_confines(START + 100))
        self.assertFalse(new_game().play_confines(START + 100))

    def test_champion_prize_trophy_and_glory(self):

        game = confines_game()
        win_every_match(game)

        game.league["round"] = 13
        coins = game.coins
        scale = division_scale(game.division)

        now = START + 100

        for _ in range(3):
            now += MATCH_COOLDOWN + 1
            self.assertTrue(game.play_confines(now))

        self.assertEqual(game.confines["status"], "champion")
        self.assertEqual(game.gloria, 1)
        self.assertEqual(game.trophies[-1]["kind"], "confines")
        self.assertEqual(game.trophies[-1]["name"], CONFINES_NAME)

        prizes = sum(round(p * scale) for p in CONFINES_WIN_PRIZE)

        self.assertGreaterEqual(game.coins - coins, prizes)
        self.assertEqual(game.last_match["competition"], "confines")
        self.assertEqual(
            game.get_state(now)["trophies"]["confines"]["count"], 1
        )

        # No usa la liga ni la copa de la temporada
        self.assertEqual(game.cup["status"], "alive")
        self.assertEqual(game.stats["cup_ties_won"], 3)

    def test_loss_pays_the_small_prize(self):

        game = confines_game()
        game.league["round"] = 13

        def lose(
            home, away, with_events, competition="league", round_number=0
        ):

            mine = "home_goals" if home["is_player"] else "away_goals"
            theirs = "away_goals" if home["is_player"] else "home_goals"

            return {
                mine: 0,
                theirs: 4,
                "events": [],
                "authors": {"home": [], "away": []}
            }

        original = game.simulate_match

        def simulate(
            home, away, with_events, competition="league", round_number=0
        ):

            if home["is_player"] or away["is_player"]:
                return lose(home, away, with_events, competition, round_number)

            return original(home, away, with_events, competition, round_number)

        game.simulate_match = simulate

        coins = game.coins

        self.assertTrue(game.play_confines(START + 100))
        self.assertEqual(game.confines["status"], "eliminated")

        loss = round(CONFINES_LOSS_PRIZE * division_scale(game.division))

        self.assertGreaterEqual(game.coins - coins, loss)
        self.assertEqual(game.gloria, 0)

    def test_abandoned_when_the_season_passes(self):

        game = confines_game()

        game.league["finished"] = True
        game.season_result = {
            "position": 4, "outcome": "permanece", "prize": 0,
            "new_division": game.division, "champion": False, "awards": []
        }

        game.next_season()

        self.assertIsNone(game.confines)

    def test_auto_play_goes_to_the_confines_first(self):

        game = confines_game()
        game.league["round"] = 13
        game.cup["stage"] = 0

        self.assertTrue(game.cup_unlocked())
        self.assertTrue(game.confines_unlocked())

        summary = game_module.new_auto_summary()

        self.assertTrue(game.auto_step(START + 100, summary))
        self.assertEqual(game.last_match["competition"], "confines")
        self.assertEqual(summary["cup_played"], 1)

    def test_save_round_trip_and_validation(self):

        game = confines_game()

        copy_ = Game.from_dict(json.loads(json.dumps(game.to_dict())))

        self.assertEqual(copy_.confines, game.confines)
        self.assertEqual(copy_.to_dict(), game.to_dict())

        data = game.to_dict()
        data["confines"]["teams"] = data["confines"]["teams"][:5]

        with self.assertRaises(ValueError):
            Game.from_dict(data)

    def test_view(self):

        view = confines_game().get_state(START)["confines"]

        self.assertTrue(view["edition"])
        self.assertTrue(view["qualified"])
        self.assertEqual(view["seasons_to_next"], 0)
        self.assertEqual(view["cup"]["name"], CONFINES_NAME)

        other = new_game().get_state(START)["confines"]

        self.assertFalse(other["qualified"])
        self.assertEqual(other["seasons_to_next"], 3)
        self.assertIsNone(other["cup"])


# ======================================================
# REFUNDACIÓN
# ======================================================

def ready_to_refound(game):
    """Una temporada completa en la Liga Eterna, con algunos títulos."""

    game.division = 1
    game.start_season()
    game.era_top_seasons = 1

    return game


class PrestigeTests(unittest.TestCase):

    def test_locked_until_a_top_season(self):

        game = new_game()

        self.assertFalse(game.get_state(START)["prestige"]["unlocked"])
        self.assertFalse(game.refound("REFUNDAR"))

        ready_to_refound(game)

        self.assertTrue(game.get_state(START)["prestige"]["unlocked"])

    def test_bad_confirmation(self):

        game = ready_to_refound(new_game())

        self.assertFalse(game.refound("refundar"))
        self.assertFalse(game.refound(""))
        self.assertEqual(game.era, 1)

    def test_gain_formula(self):

        game = ready_to_refound(new_game())

        self.assertEqual(game.refound_gain()["total"], 10)

        for kind, division in (
            ("league", 1), ("league", 1), ("league", 3), ("cup", 2),
            ("confines", 1)
        ):
            game.trophies.append({
                "kind": kind, "division": division, "name": "x", "season": 1
            })

        # 10 + 5 x 2 + 3 x 1 + min(10, 2)
        self.assertEqual(game.refound_gain()["total"], 10 + 10 + 3 + 2)

        game.hall_of_fame = [{"name": "x"}] * 9

        self.assertEqual(game.refound_gain()["total"], 10 + 10 + 3 + 2 + 5)

        # Lo ganado antes de la era no cuenta
        game.era_start["trophies"] = len(game.trophies)
        game.era_start["hall"] = 9

        self.assertEqual(game.refound_gain()["total"], 10)

    def test_resets_and_persists(self):

        game = ready_to_refound(new_game(3))
        game.coins = 123456
        game.facilities["stadium"] = 5
        game.facilities["staff"] = 2
        game.bench = [dict(game.players[0], id=99)]
        game.titles = 4
        game.trophies.append(
            {"kind": "league", "division": 1, "name": "x", "season": 2}
        )
        game.hall_of_fame = [{
            "name": "Viejo", "position": "DEL", "rarity": "common", "score": 5
        }]
        game.achievements = {"debut": 1}
        game.stats["matches"] = 77
        game.top_seasons = 3
        game.auto["enabled"] = True
        game.add_effect("tv", 1, 2.0)
        pending(game, "tv")
        classic = copy.deepcopy(game.classic)
        season = game.season
        names = [p["name"] for p in game.players]

        self.assertTrue(game.refound("REFUNDAR"))

        # Se pierde
        self.assertEqual(game.coins, START_COINS)
        self.assertEqual(len(game.players), 11)
        self.assertNotEqual([p["name"] for p in game.players], names)
        self.assertEqual(game.bench, [])
        self.assertEqual(game.academy, [])
        self.assertEqual(game.missions, [])
        self.assertEqual(game.searches, [])
        self.assertEqual(game.bids, [])
        self.assertTrue(all(v == 0 for v in game.facilities.values()))
        self.assertEqual(game.division, LOWEST_DIVISION)
        self.assertEqual(game.top_seasons, 0)
        self.assertEqual(game.era_top_seasons, 0)
        self.assertEqual(game.effects, [])
        self.assertIsNone(game.event)
        self.assertIsNone(game.last_match)
        self.assertIsNone(game.season_result)
        self.assertFalse(game.confines_ticket)
        self.assertEqual(game.league["round"], 0)
        self.assertEqual(len(game.market), 4)

        # Se conserva
        self.assertEqual(game.titles, 4)
        self.assertEqual(game.trophies[-1]["season"], 2)
        self.assertEqual(game.hall_of_fame[0]["name"], "Viejo")
        self.assertEqual(game.achievements, {"debut": 1})
        self.assertEqual(game.stats["matches"], 77)
        self.assertEqual(game.stats["refounds"], 1)
        self.assertEqual(game.classic["name"], classic["name"])
        self.assertEqual(game.classic["played"], classic["played"])
        self.assertTrue(game.auto["enabled"])
        self.assertEqual(game.season, season + 1)
        self.assertEqual(game.era, 2)
        # 10 de base + 5 por el título de la Liga Eterna + 1 por el Salón
        self.assertEqual(game.gloria, 16)
        self.assertEqual(game.era_start["season"], season + 1)
        self.assertIn("Era 2", game.messages[-1])

        # Y se puede jugar
        state = game.get_state(START)

        self.assertEqual(state["prestige"]["era"], 2)
        self.assertTrue(state["prestige"]["visible"])
        self.assertFalse(state["prestige"]["unlocked"])

    def test_upgrades(self):

        game = new_game()
        game.gloria = 1000

        self.assertFalse(game.buy_glory_upgrade("nada"))

        rate = game.xp_rate()

        game.buy_glory_upgrade("mistica")
        game.buy_glory_upgrade("mistica")

        self.assertAlmostEqual(game.xp_rate(), rate * (1 + 2 * GLORY_XP_STEP))
        # Costo: base x (nivel + 1)
        self.assertEqual(
            game.get_state(START)["prestige"]["upgrades"][0]["cost"], 6
        )

        base = game.match_rewards(100, 50, False)

        game.buy_glory_upgrade("socios")

        mult = 1 + GLORY_PRIZE_STEP

        self.assertEqual(
            game.match_rewards(100, 50, False),
            (round(100 * mult), round(50 * mult))
        )
        self.assertEqual(base, (100, 50))
        self.assertEqual(game.scaled_prize(200), round(200 * mult))

        price = game.facility_price("stadium", 0)

        game.buy_glory_upgrade("obra")

        self.assertLess(game.facility_price("stadium", 0), price)

        game.buy_glory_upgrade("aguante")

        self.assertEqual(game.offline_cap(), OFFLINE_CAP + 3600)

        bonus = game.scout_bonus()

        game.buy_glory_upgrade("semillero")

        self.assertAlmostEqual(game.scout_bonus(), bonus + 0.01)

    def test_upgrade_limits(self):

        game = new_game()
        game.gloria = 10 ** 6

        results = [game.buy_glory_upgrade("atajo") for _ in range(4)]

        self.assertEqual(results, [True, True, False, False])
        self.assertEqual(game.glory_level("atajo"), 2)

        self.assertTrue(game.buy_glory_upgrade("cuerpo"))
        self.assertFalse(game.buy_glory_upgrade("cuerpo"))

        poor = new_game()

        self.assertFalse(poor.buy_glory_upgrade("mistica"))

    def test_offline_cap_is_used_by_tick(self):

        game = new_game()
        game.glory_upgrades["aguante"] = 2

        counted = game.tick(START + 20 * 3600)

        self.assertEqual(counted, OFFLINE_CAP + 2 * 3600)

    def test_herencia_atajo_cuerpo(self):

        game = ready_to_refound(new_game())
        game.glory_upgrades = {"herencia": 2, "atajo": 2, "cuerpo": 1}
        game.facilities["staff"] = 3
        game.facilities["gym"] = 4

        game.refound("REFUNDAR")

        self.assertEqual(game.coins, START_COINS + 800)
        self.assertEqual(game.division, LOWEST_DIVISION - 2)
        self.assertEqual(game.facilities["staff"], 3)
        self.assertEqual(game.facilities["gym"], 0)

    def test_idol_survives(self):

        game = ready_to_refound(new_game())
        idol = game.players[9]
        idol["level"] = 40
        idol["goals"] = 33
        idol["trait"] = "goleador"
        talent = idol["talent"]
        age = idol["age"]

        # Sin la mejora no se puede
        self.assertFalse(game.refound("REFUNDAR", idol["id"]))

        game.glory_upgrades["idolo"] = 1

        self.assertFalse(game.refound("REFUNDAR", 12345))
        self.assertTrue(game.refound("REFUNDAR", idol["id"]))

        kept = [p for p in game.players if p["talent"] == talent]

        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0]["level"], 1)
        self.assertEqual(kept[0]["xp"], 0.0)
        self.assertEqual(kept[0]["goals"], 33)
        self.assertEqual(kept[0]["trait"], "goleador")
        self.assertNotEqual(kept[0]["age"], age)
        self.assertEqual(kept[0]["age"], 14)
        self.assertTrue(kept[0]["eternal"])
        self.assertEqual(kept[0]["position"], idol["position"])
        self.assertEqual(
            [p["position"] for p in game.players],
            [p["position"] for p in new_game().players]
        )
        self.assertEqual(len({p["id"] for p in game.players}), 11)

    def test_refound_is_not_reachable_by_auto_play(self):

        game = ready_to_refound(new_game())
        game.facilities["staff"] = 3
        game.set_auto(True, True)

        game.tick(START + 8 * 3600)

        self.assertEqual(game.era, 1)


# ======================================================
# MIGRACIÓN A LA V9
# ======================================================

class MigrateV9Tests(unittest.TestCase):

    NEW_KEYS = (
        "stats", "effects", "objectives", "achievements", "best_division",
        "event", "event_gap", "next_event_id", "confines", "confines_ticket",
        "gloria", "glory_upgrades", "era", "era_start", "era_top_seasons"
    )

    def as_v8(self, game):

        data = game.to_dict()

        for key in self.NEW_KEYS:
            data.pop(key)

        data["version"] = 8

        return data

    def test_version(self):
        self.assertEqual(SAVE_VERSION, 9)

    def test_v8_gets_the_new_keys(self):

        game = new_game(2)
        game.players[0]["goals"] = 12
        game.match_count = 40
        game.season = 6
        game.division = 5
        game.trophies.append(
            {"kind": "league", "division": 6, "name": "x", "season": 5}
        )

        data = migrate_save(self.as_v8(game))

        self.assertEqual(data["version"], 9)

        for key in self.NEW_KEYS:
            self.assertIn(key, data)

        self.assertEqual(data["stats"]["goals_for"], 12)
        self.assertEqual(data["stats"]["matches"], 40)
        self.assertEqual(data["stats"]["seasons"], 5)
        self.assertEqual(data["stats"]["promotions"], 3)
        self.assertEqual(data["best_division"], 5)
        self.assertTrue(data["confines_ticket"])
        self.assertIsNone(data["objectives"])
        self.assertEqual(data["era"], 1)
        self.assertEqual(data["gloria"], 0)

    def test_old_titles_give_no_ticket(self):

        data = self.as_v8(new_game())
        data["season"] = 20
        data["trophies"] = [
            {"kind": "league", "division": 8, "name": "x", "season": 3}
        ]

        self.assertFalse(migrate_save(data)["confines_ticket"])

    def test_loads_and_is_stable(self):

        data = self.as_v8(new_game(4))

        game = Game.from_dict(data)
        once = game.to_dict()

        self.assertEqual(Game.from_dict(once).to_dict(), once)
        self.assertEqual(game.get_state(START)["prestige"]["era"], 1)

    def test_unknown_things_are_dropped(self):

        data = new_game().to_dict()
        data["glory_upgrades"] = {"mistica": 99, "inventada": 3}
        data["achievements"] = {"debut": 5, "inventado": 1}
        data["stats"] = {"matches": -3, "wins": "x"}
        data["event"] = {"key": "inventado"}
        data["effects"] = [
            {
                "key": "tv", "player_id": None, "value": 2.0,
                "matches_left": 1
            },
            {"key": "x"}
        ]

        game = Game.from_dict(data)

        self.assertEqual(game.glory_upgrades, {"mistica": 10})
        self.assertEqual(game.achievements, {"debut": 1})
        self.assertEqual(game.stats["matches"], 0)
        self.assertIsNone(game.event)
        self.assertEqual(len(game.effects), 1)

    def test_pending_event_round_trip(self):

        game = new_game()
        pending(game, "knock")

        again = Game.from_dict(json.loads(json.dumps(game.to_dict())))

        self.assertEqual(again.event, game.event)

    def test_real_save(self):

        path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "saves", "real.json"
        )

        if not os.path.exists(path):
            self.skipTest("No hay saves/real.json")

        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        game = Game.from_dict(data)

        self.assertEqual(game.to_dict()["version"], 9)

        state = game.get_state(game.last_tick)

        for key in (
            "objectives", "achievements", "confines", "prestige", "event",
            "effects"
        ):
            self.assertIn(key, state)


# ======================================================
# API
# ======================================================

class MetaAppTests(unittest.TestCase):

    def setUp(self):

        self.tmp = tempfile.TemporaryDirectory()

        self.save_path = os.path.join(self.tmp.name, "partida.json")

        app_module.app.config["SAVE_PATH"] = self.save_path
        app_module.app.config["TESTING"] = True

        app_module.reset_cache()

        self.clock = [START]

        patcher = patch.object(app_module, "now", lambda: self.clock[0])
        patcher.start()

        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(app_module.reset_cache)

        self.client = app_module.app.test_client()

    def post(self, url, body=None):
        return self.client.post(url, json=body)

    def test_state_keys(self):

        state = self.client.get("/api/state").get_json()

        self.assertEqual(len(state["objectives"]["items"]), 3)
        self.assertEqual(len(state["achievements"]), len(ACHIEVEMENTS))

        for key in (
            "event", "effects", "confines", "prestige", "stats",
            "claimable_goals"
        ):
            self.assertIn(key, state)

    def test_objectives_claim(self):

        self.client.get("/api/state")

        current = app_module.current_game()
        current.objectives["items"][0]["progress"] = 10 ** 6

        self.assertEqual(
            self.post("/api/objectives/claim", {}).status_code, 400
        )
        self.assertEqual(
            self.post("/api/objectives/claim", {"index": 9}).status_code, 400
        )
        self.assertEqual(
            self.post("/api/objectives/claim", {"index": "0"}).status_code, 400
        )
        self.assertEqual(self.post("/api/objectives/claim").status_code, 400)

        response = self.post("/api/objectives/claim", {"index": 0})

        self.assertTrue(response.get_json()["success"])
        self.assertTrue(
            response.get_json()["game"]["objectives"]["items"][0]["claimed"]
        )

        again = self.post("/api/objectives/claim", {"index": 0})

        self.assertEqual(again.status_code, 200)
        self.assertFalse(again.get_json()["success"])

        bonus = self.post("/api/objectives/claim", {"bonus": True})

        self.assertFalse(bonus.get_json()["success"])

    def test_achievements_claim(self):

        self.client.get("/api/state")

        self.assertEqual(
            self.post("/api/achievements/claim", {"key": "x"}).status_code, 400
        )
        self.assertEqual(
            self.post("/api/achievements/claim", {}).status_code, 400
        )
        self.assertFalse(
            self.post(
                "/api/achievements/claim", {"key": "debut"}
            ).get_json()["success"]
        )

        app_module.current_game().stats["wins"] = 1

        response = self.post("/api/achievements/claim", {"key": "debut"})

        self.assertTrue(response.get_json()["success"])

    def test_event(self):

        self.client.get("/api/state")

        self.assertEqual(self.post("/api/event", {}).status_code, 400)
        self.assertFalse(
            self.post("/api/event", {"choice": "dale"}).get_json()["success"]
        )

        pending(app_module.current_game(), "tv")

        state = self.client.get("/api/state").get_json()

        self.assertEqual(state["event"]["key"], "tv")

        response = self.post("/api/event", {"choice": "dale"})

        self.assertTrue(response.get_json()["success"])
        self.assertIsNone(response.get_json()["game"]["event"])
        self.assertEqual(
            response.get_json()["game"]["effects"][0]["key"], "tv"
        )

    def test_confines(self):

        self.client.get("/api/state")

        response = self.post("/api/confines", {})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.get_json()["success"])

        current = app_module.current_game()
        current.season = 4
        current.confines_ticket = True
        current.start_season()
        current.league["round"] = 5

        self.clock[0] += 100

        response = self.post("/api/confines", {})

        self.assertTrue(response.get_json()["success"])
        self.assertEqual(
            response.get_json()["game"]["last_match"]["competition"],
            "confines"
        )

    def test_refound_and_upgrade(self):

        self.client.get("/api/state")

        self.assertEqual(self.post("/api/refound", {}).status_code, 400)
        self.assertEqual(
            self.post("/api/refound", {"confirm": 3}).status_code, 400
        )
        self.assertEqual(
            self.post(
                "/api/refound", {"confirm": "REFUNDAR", "keep_id": "x"}
            ).status_code, 400
        )

        locked = self.post("/api/refound", {"confirm": "REFUNDAR"})

        self.assertFalse(locked.get_json()["success"])
        self.assertFalse(os.path.exists(
            os.path.join(self.tmp.name, "partida.pre-refundacion.json")
        ))

        app_module.current_game().era_top_seasons = 1

        wrong = self.post("/api/refound", {"confirm": "si"})

        self.assertFalse(wrong.get_json()["success"])

        done = self.post("/api/refound", {"confirm": "REFUNDAR"})

        self.assertTrue(done.get_json()["success"])
        self.assertEqual(done.get_json()["game"]["prestige"]["era"], 2)
        self.assertTrue(os.path.exists(
            os.path.join(self.tmp.name, "partida.pre-refundacion.json")
        ))

        self.assertEqual(
            self.post("/api/glory/upgrade", {"key": "x"}).status_code, 400
        )
        self.assertEqual(self.post("/api/glory/upgrade", {}).status_code, 400)

        bought = self.post("/api/glory/upgrade", {"key": "herencia"})

        self.assertTrue(bought.get_json()["success"])
        self.assertEqual(bought.get_json()["game"]["prestige"]["gloria"], 9)

        self.assertTrue(
            self.post(
                "/api/glory/upgrade", {"key": "cuerpo"}
            ).get_json()["success"]
        )

        poor = self.post("/api/glory/upgrade", {"key": "idolo"})

        self.assertFalse(poor.get_json()["success"])


if __name__ == "__main__":
    unittest.main()
