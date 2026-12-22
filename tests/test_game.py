import copy
import json
import os
import random
import sys
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from v5shape import as_v5  # noqa: E402

from game import (  # noqa: E402
    EMERGENCY_TALENT, EMERGENCY_LEVEL_RATIO,
    Game, generate_fixture, xp_needed, train_cost, train_xp,
    OFFLINE_CAP, OFFLINE_THRESHOLD, START_COINS, MATCH_COOLDOWN,
    NATURAL_MAX_LEVEL,
    BENCH_SIZE, MARKET_SIZE, MARKET_REFRESH_MATCHES, FACILITIES,
    facility_cost, stadium_income, rarity_of, player_value, sell_value,
    market_search_cost, migrate_save, training_discount, SAVE_VERSION,
    income_interval, income_payout, initial_income_progress,
    FORM_SIZE, FACILITY_ORDER, REGION_ORDER, scout_cost, scout_matches,
    promote_cost, youth_sell_value, level_cap_for, RARITIES,
    LOWEST_DIVISION, MARKET_SEARCH_MATCHES, MARKET_FREEZE_SLOTS,
    SCOUT_BASE_MATCHES, base_strength, division_scale, MARKET_ODDS,
    YOUTH_ODDS, TOP_SEASON_CAP,
    CUP_WIN_PRIZE, CUP_LOSS_PRIZE, cup_draw, cup_prize, goal_bonus,
    match_reward, season_prize, idle_xp_per_sec, PENALTY_SUDDEN_MAX,
    new_cup_tie, default_club_identity, COUNTRIES, COUNTRY_CODES,
    AUTO_INTERVALS, rival_figures, private_rng, new_player_stats,
    CLASSIC_SLOT, CLASSIC_REWARD_MULT, AWARD_BOOT, AWARD_GLOVE,
    AWARD_BREAKTHROUGH
)
from names import DIVISION_NAMES, CUP_NAMES, DIVISION_CLUBS  # noqa: E402

import game as game_module  # noqa: E402

REAL_ROLL_TRAIT = game_module.roll_trait
REAL_ROLL_AGE = game_module.roll_age
REAL_ROLL_RETIRE_AGE = game_module.roll_retire_age


# ======================================================
# RASGOS Y EDADES FIJOS PARA LAS PRUEBAS VIEJAS
# ======================================================

def use_plain_players():
    """Sin rasgos y todos de 24 años: las pruebas anteriores a la v8 no
    ven jugadores sorteados."""

    game_module.roll_trait = lambda name, talent, position: None
    game_module.roll_age = lambda name, talent, low, high: 24
    game_module.roll_retire_age = lambda name, talent, trait: 36


def use_real_rolls():
    game_module.roll_trait = REAL_ROLL_TRAIT
    game_module.roll_age = REAL_ROLL_AGE
    game_module.roll_retire_age = REAL_ROLL_RETIRE_AGE


def setUpModule():
    use_plain_players()


def tearDownModule():
    use_real_rolls()


# ======================================================
# ALEATORIEDAD FIJA
# ======================================================

class FixedRandom:

    def __init__(self, roll, high=False):
        self.roll = roll
        self.high = high

    def random(self):
        return self.roll

    def randint(self, a, b):
        return b if self.high else a


def play_season(game, start=1000.0):

    now = start

    while not game.league["finished"]:
        now += MATCH_COOLDOWN + 1
        game.play_round(now)

    return now


def advance(game, matches):
    """Pasan `matches` partidos de tu club (sin jugarlos de verdad)."""

    for _ in range(matches):
        game.after_match()


def income_game():
    """Todos los ciclos de cobro en cero; talento 1.0 (común)."""

    game = Game(rng=FixedRandom(0.5))

    for player in game.all_players():
        player["income_progress"] = 0.0
        player["talent"] = 1.0

    return game


def boost_rivals(game, factor):

    for team in game.league["teams"]:
        if not team["is_player"]:
            team["offense"] *= factor
            team["defense"] *= factor
            team["strength"] *= factor


# ======================================================
# FÓRMULAS Y FIXTURE
# ======================================================

class FormulaTests(unittest.TestCase):

    def test_basic_formulas(self):

        self.assertEqual(xp_needed(1), 40)
        self.assertEqual(train_cost(1), 10)
        self.assertEqual(train_xp(1), 10)

        for level in range(1, 50):
            self.assertLess(xp_needed(level), xp_needed(level + 1))
            self.assertLessEqual(train_cost(level), train_cost(level + 1))

    def test_fixture_double_round_robin(self):

        fixture = generate_fixture(range(8))

        self.assertEqual(len(fixture), 14)

        pairs = {}

        for round_pairs in fixture:

            self.assertEqual(len(round_pairs), 4)

            seen = []

            for home, away in round_pairs:
                seen.extend([home, away])
                pairs[(home, away)] = pairs.get((home, away), 0) + 1

            self.assertEqual(sorted(seen), list(range(8)))

        self.assertEqual(len(pairs), 56)

        for (home, away), count in pairs.items():
            self.assertEqual(count, 1)
            self.assertIn((away, home), pairs)


# ======================================================
# PLANTEL, IDLE Y ENTRENAMIENTO
# ======================================================

class SquadTests(unittest.TestCase):

    def test_new_game(self):

        game = Game(rng=random.Random(1))

        self.assertEqual(len(game.players), 11)
        self.assertEqual(game.coins, START_COINS)

        for player in game.players:
            self.assertEqual(player["level"], 1)

    def test_tick_adds_xp(self):

        game = Game(rng=FixedRandom(0.5))

        game.tick(10)

        self.assertEqual(game.players[0]["xp"], 10.0)

    def test_tick_level_up(self):

        game = Game(rng=FixedRandom(0.5))

        game.tick(40)

        self.assertEqual(game.players[0]["level"], 2)
        self.assertEqual(game.players[0]["xp"], 0)

    def test_tick_big_jump(self):

        game = Game(rng=FixedRandom(0.5))

        game.tick(10000)

        player = game.players[0]

        spent = sum(xp_needed(lvl) for lvl in range(1, player["level"]))

        self.assertGreater(player["level"], 3)
        self.assertAlmostEqual(player["xp"] + spent, 10000.0)

    def test_offline_cap(self):

        game = Game(rng=FixedRandom(0.5))

        game.tick(OFFLINE_CAP * 3)

        report = game.offline_report

        self.assertTrue(report["capped"])
        self.assertEqual(report["counted"], OFFLINE_CAP)

    def test_offline_report_threshold_and_dismiss(self):

        game = Game(rng=FixedRandom(0.5))

        game.tick(OFFLINE_THRESHOLD - 1)
        self.assertIsNone(game.offline_report)

        game.tick(OFFLINE_THRESHOLD - 1 + OFFLINE_THRESHOLD)
        self.assertIsNotNone(game.offline_report)

        game.dismiss_offline_report()
        self.assertIsNone(game.offline_report)

    def test_clock_backwards(self):

        game = Game(rng=FixedRandom(0.5), now=100.0)

        game.tick(50.0)

        self.assertEqual(game.players[0]["xp"], 0.0)
        self.assertEqual(game.players[0]["level"], 1)

    def test_train(self):

        game = Game(rng=FixedRandom(0.5))

        done = game.train(1)

        self.assertEqual(done, 1)
        self.assertEqual(game.coins, START_COINS - 10)
        self.assertEqual(game.players[0]["xp"], train_xp(1))

    def test_train_without_coins(self):

        game = Game(rng=FixedRandom(0.5))
        game.coins = 5

        done = game.train(1)

        self.assertEqual(done, 0)
        self.assertEqual(game.coins, 5)
        self.assertEqual(game.players[0]["xp"], 0.0)

    def test_train_many_stops(self):

        game = Game(rng=FixedRandom(0.5))

        done = game.train(1, 100)

        self.assertGreater(done, 0)
        self.assertLess(done, 100)
        self.assertLess(game.coins, train_cost(game.players[0]["level"]))

    def test_train_unknown_player(self):

        game = Game(rng=FixedRandom(0.5))

        self.assertEqual(game.train(99), 0)
        self.assertEqual(game.coins, START_COINS)

    def test_stats_grow_with_level(self):

        game = Game(rng=FixedRandom(0.5))

        before_stats = game.player_stats(game.players[10])
        before_power = game.team_power()

        for player in game.players:
            player["level"] = 20

        after_stats = game.player_stats(game.players[10])
        after_power = game.team_power()

        self.assertGreater(after_stats["ataque"], before_stats["ataque"])
        self.assertGreater(after_stats["overall"], before_stats["overall"])
        self.assertGreater(after_power["strength"], before_power["strength"])


# ======================================================
# LIGA
# ======================================================

class LeagueTests(unittest.TestCase):

    def test_draw_with_low_rolls(self):

        game = Game(rng=FixedRandom(0.99))

        result = game.simulate_match(
            game.league["teams"][0], game.league["teams"][1], True
        )

        self.assertEqual(result["home_goals"], 0)
        self.assertEqual(result["away_goals"], 0)

        game.play_round(100.0)

        self.assertEqual(game.last_match["result"], "draw")
        self.assertEqual(game.team_by_id(0)["pts"], 1)

    def test_max_goals(self):

        game = Game(rng=FixedRandom(0.0))

        result = game.simulate_match(
            game.league["teams"][0], game.league["teams"][1], True
        )

        self.assertEqual(result["home_goals"], 90)
        self.assertEqual(result["away_goals"], 90)

        scorers = [e["scorer_id"] for e in result["events"] if e["is_player"]]

        self.assertEqual(len(scorers), 90)

        # El arquero no hace goles: con la tirada más baja es el primer DEF
        for scorer in scorers:
            self.assertEqual(scorer, game.players[1]["id"])

    def test_play_round_updates_table(self):

        game = Game(rng=random.Random(3))

        coins = game.coins

        self.assertTrue(game.play_round(100.0))

        for team in game.league["teams"]:
            self.assertEqual(team["pj"], 1)
            self.assertEqual(team["pts"], team["g"] * 3 + team["e"])

        self.assertEqual(game.coins, coins + game.last_match["reward"])
        self.assertEqual(len(game.last_round), 4)
        self.assertEqual(game.league["round"], 1)

    def test_cooldown(self):

        game = Game(rng=random.Random(3))

        self.assertTrue(game.play_round(100.0))
        self.assertFalse(game.play_round(100.0 + MATCH_COOLDOWN / 2))
        self.assertEqual(game.league["round"], 1)
        self.assertTrue(game.play_round(100.0 + MATCH_COOLDOWN))
        self.assertEqual(game.league["round"], 2)

    def test_strong_team_finishes_top_two(self):

        game = Game(rng=random.Random(1))

        for player in game.players:
            player["level"] = 40

        play_season(game)

        self.assertLessEqual(game.season_result["position"], 2)
        self.assertEqual(game.league["round"], 14)

    def test_promotion(self):

        game = Game(rng=random.Random(1))

        for player in game.players:
            player["level"] = 40

        old_strength = game.league["teams"][7]["strength"]

        play_season(game)

        self.assertEqual(game.season_result["outcome"], "ascenso")
        self.assertEqual(
            game.season_result["new_division"], LOWEST_DIVISION - 1
        )

        self.assertTrue(game.next_season())

        self.assertEqual(game.division, LOWEST_DIVISION - 1)
        self.assertEqual(game.season, 2)
        self.assertEqual(game.league["round"], 0)
        self.assertFalse(game.league["finished"])

        for team in game.league["teams"]:
            self.assertEqual(team["pj"], 0)
            self.assertEqual(team["pts"], 0)

        self.assertGreater(game.league["teams"][7]["strength"], old_strength)

    def test_relegation(self):

        game = Game(rng=random.Random(2))
        game.division = LOWEST_DIVISION - 1
        game.start_season()

        boost_rivals(game, 10)

        play_season(game)

        self.assertEqual(game.season_result["outcome"], "descenso")

        game.next_season()

        self.assertEqual(game.division, LOWEST_DIVISION)

    def test_no_relegation_from_lowest(self):

        game = Game(rng=random.Random(2))

        boost_rivals(game, 10)

        play_season(game)

        self.assertEqual(game.season_result["outcome"], "permanece")

        game.next_season()

        self.assertEqual(game.division, LOWEST_DIVISION)

    def test_champion_in_top_division(self):

        game = Game(rng=random.Random(5))
        game.division = 1
        game.start_season()

        for player in game.players:
            player["level"] = NATURAL_MAX_LEVEL

        boost_rivals(game, 0.1)

        play_season(game)

        self.assertEqual(game.season_result["outcome"], "campeon")
        self.assertEqual(game.titles, 1)

        game.next_season()

        self.assertEqual(game.division, 1)
        self.assertEqual(game.top_seasons, 1)

    def test_play_round_after_end_fails(self):

        game = Game(rng=random.Random(1))

        now = play_season(game)

        self.assertFalse(game.play_round(now + 1000))
        self.assertFalse(Game(rng=random.Random(1)).next_season())


# ======================================================
# GUARDADO Y ESTADO
# ======================================================

class StateTests(unittest.TestCase):

    def test_roundtrip(self):

        game = Game(rng=random.Random(4))

        game.tick(500)
        game.train(3, 2)
        game.play_round(600.0)

        data = json.loads(json.dumps(game.to_dict()))

        loaded = Game.from_dict(data)

        self.assertEqual(
            json.dumps(game.get_state(610.0), sort_keys=True),
            json.dumps(loaded.get_state(610.0), sort_keys=True)
        )

    def test_get_state_shape(self):

        game = Game(rng=random.Random(4))

        state = game.get_state(0.0)

        self.assertEqual(len(state["players"]), 11)
        self.assertEqual(len(state["league"]["standings"]), 8)
        self.assertEqual(state["division_name"], "Primera C · Argentina")
        self.assertEqual(state["division_tier"], "Liga del Baldío")
        self.assertIsNotNone(state["league"]["next_match"])

        self.assertEqual(state["bench"], [])
        self.assertEqual(state["bench_size"], BENCH_SIZE)
        self.assertEqual(len(state["facilities"]), 6)
        self.assertEqual(state["market"]["offers"], [])
        self.assertEqual(state["market"]["searches"], [])
        self.assertEqual(state["market"]["search_cost"], 40)
        self.assertEqual(state["academy"]["size"], 6)
        self.assertEqual(state["academy"]["scout_slots"], 3)
        self.assertEqual(state["academy"]["youths"], [])
        self.assertEqual(state["academy"]["missions"], [])
        self.assertEqual(len(state["academy"]["regions"]), 5)
        self.assertEqual(state["positions"], ["ARQ", "DEF", "MED", "DEL"])
        self.assertEqual(state["coins_per_sec"], 0)

    def test_bad_version(self):

        data = Game(rng=random.Random(4)).to_dict()
        data["version"] = 99

        with self.assertRaises(ValueError):
            Game.from_dict(data)

    def test_missing_key(self):

        data = Game(rng=random.Random(4)).to_dict()
        del data["coins"]

        with self.assertRaises(ValueError):
            Game.from_dict(data)


# ======================================================
# INSTALACIONES
# ======================================================

class FacilityTests(unittest.TestCase):

    def test_cost_grows(self):

        self.assertEqual(facility_cost("stadium", 0), 100)

        for key in FACILITIES:
            for level in range(0, 9):
                self.assertLess(
                    facility_cost(key, level), facility_cost(key, level + 1)
                )

    def test_upgrade_spends_and_levels(self):

        game = Game(rng=FixedRandom(0.5))
        game.coins = 500

        self.assertTrue(game.upgrade_facility("stadium"))
        self.assertEqual(game.facilities["stadium"], 1)
        self.assertEqual(game.coins, 400)

    def test_upgrade_without_coins(self):

        game = Game(rng=FixedRandom(0.5))

        self.assertFalse(game.upgrade_facility("stadium"))
        self.assertEqual(game.facilities["stadium"], 0)
        self.assertEqual(game.coins, START_COINS)

    def test_upgrade_max_and_unknown(self):

        game = Game(rng=FixedRandom(0.5))
        game.coins = 10 ** 9
        game.facilities["training"] = FACILITIES["training"]["max_level"]

        self.assertFalse(game.upgrade_facility("training"))
        self.assertEqual(game.coins, 10 ** 9)
        self.assertFalse(game.upgrade_facility("piscina"))

    def test_stadium_income(self):

        game = Game(rng=FixedRandom(0.5))
        game.facilities["stadium"] = 2

        coins = game.coins
        game.tick(100)

        stadium = int(100 * stadium_income(2, game.division))

        self.assertEqual(game.tick_income["stadium"], stadium)
        self.assertEqual(
            game.coins, coins + stadium + game.tick_income["players"]
        )
        self.assertGreater(game.tick_income["stadium"], 0)

    def test_stadium_fractions_accumulate(self):

        game = Game(rng=FixedRandom(0.5))
        game.facilities["stadium"] = 1

        earned = 0

        for second in range(1, 101):
            game.tick(float(second))
            earned += game.tick_income["stadium"]

        # 100 s a 0.02 monedas/s: nada se pierde entre ticks
        total = earned + game.coin_buffer

        self.assertGreaterEqual(earned, 1)
        self.assertAlmostEqual(total, 100 * stadium_income(1, game.division))

    def test_stadium_offline_report(self):

        game = Game(rng=FixedRandom(0.5))
        game.facilities["stadium"] = 3

        rate = stadium_income(3, game.division)
        coins = game.coins

        game.tick(OFFLINE_CAP * 3)

        expected = int(OFFLINE_CAP * rate)

        self.assertEqual(game.offline_report["coins"], expected)
        self.assertEqual(
            game.coins,
            coins + expected + game.offline_report["player_coins"]
        )

    def test_report_accumulates_coins(self):

        game = Game(rng=FixedRandom(0.5))
        game.facilities["stadium"] = 2

        game.tick(1000.0)
        first = game.offline_report["coins"]
        game.tick(3000.0)

        rate = stadium_income(2, game.division)

        self.assertEqual(first, int(1000 * rate))
        self.assertEqual(
            game.offline_report["coins"], int(1000 * rate) + int(2000 * rate)
        )

    def test_stadium_scales_with_division(self):

        self.assertGreater(stadium_income(3, 1), stadium_income(3, 5))
        self.assertAlmostEqual(stadium_income(0, 1), 0.0)

    def test_gym_multiplies_xp(self):

        game = Game(rng=FixedRandom(0.5))
        game.facilities["gym"] = 4

        game.tick(10)

        self.assertAlmostEqual(game.players[0]["xp"], 12.0)

    def test_training_discount(self):

        game = Game(rng=FixedRandom(0.5))
        game.facilities["training"] = 10

        game.train(1)

        self.assertEqual(game.coins, START_COINS - 7)


# ======================================================
# MERCADO Y BANCO
# ======================================================

def market_game(coins=100000, rng=None):

    game = Game(rng=rng or FixedRandom(0.5))
    game.tick(0)
    game.coins = coins

    return game


def game_rarity(offer):
    return rarity_of(offer["talent"])


class MarketTests(unittest.TestCase):

    def test_empty_until_tick(self):

        game = Game(rng=FixedRandom(0.5))

        self.assertEqual(game.market, [])

        game.tick(0)

        self.assertEqual(len(game.market), MARKET_SIZE)

    def test_refresh_timer(self):

        game = market_game()

        ids = [o["id"] for o in game.market]

        self.assertEqual(game.market_matches_left, MARKET_REFRESH_MATCHES)

        game.tick(100000.0)
        advance(game, MARKET_REFRESH_MATCHES - 1)

        self.assertEqual([o["id"] for o in game.market], ids)
        self.assertEqual(game.market_matches_left, 1)

        advance(game, 1)

        new_ids = [o["id"] for o in game.market]

        self.assertEqual(len(new_ids), MARKET_SIZE)
        self.assertFalse(set(ids) & set(new_ids))

    def test_exact_offer_values(self):

        game = market_game()

        offer = game.market[0]

        self.assertEqual(offer["position"], "ARQ")
        self.assertEqual(rarity_of(offer["talent"]), "common")
        self.assertAlmostEqual(offer["talent"], 0.95)
        self.assertEqual(offer["level"], 1)
        self.assertEqual(offer["price"], 66)

        good = market_game(rng=FixedRandom(0.9)).market[0]

        self.assertEqual(rarity_of(good["talent"]), "good")
        self.assertAlmostEqual(good["talent"], 1.167)

    def test_rarity_edges(self):

        self.assertEqual(rarity_of(0.85), "common")
        self.assertEqual(rarity_of(1.0499), "common")
        self.assertEqual(rarity_of(1.05), "good")
        self.assertEqual(rarity_of(1.18), "crack")
        self.assertEqual(rarity_of(1.30), "legend")
        self.assertEqual(rarity_of(1.40), "legend")

    def test_rarity_by_division(self):

        game = Game(rng=random.Random(7))

        low = {game_rarity(game.generate_offer()) for _ in range(500)}

        self.assertEqual(low, {"common", "good"})

        game.division = 1

        top = {game_rarity(game.generate_offer()) for _ in range(500)}

        self.assertEqual(top, {"common", "good", "crack", "legend"})

    def test_scouting_improves_rarity(self):

        game = market_game(rng=FixedRandom(0.7))

        self.assertEqual(game_rarity(game.generate_offer()), "common")

        game.facilities["scouting"] = 10

        self.assertEqual(game_rarity(game.generate_offer()), "good")

    def test_offer_levels_follow_squad(self):

        game = Game(rng=random.Random(3))

        for player in game.players:
            player["level"] = 40

        for _ in range(50):
            offer = game.generate_offer()
            self.assertGreaterEqual(offer["level"], 34)
            self.assertLessEqual(offer["level"], 40)

    def test_value_monotonic(self):

        for level in (1, 10, 50):
            self.assertLess(player_value(0.9, level), player_value(1.1, level))

        for talent in (0.9, 1.1, 1.4):
            for level in range(1, 100):
                self.assertLess(
                    player_value(talent, level),
                    player_value(talent, level + 1)
                )

    def test_search_cost_is_fixed(self):

        game = market_game(coins=1000)

        first = game.search_cost()
        left = game.market_matches_left

        for _ in range(3):
            self.assertTrue(game.start_search("DEF"))

        self.assertEqual(game.search_cost(), first)
        self.assertEqual(game.market_matches_left, left)
        self.assertEqual(first, market_search_cost(LOWEST_DIVISION))
        self.assertEqual(first, 40)

        advance(game, MARKET_REFRESH_MATCHES)

        self.assertEqual(game.search_cost(), first)

    def test_search_without_coins(self):

        game = market_game(coins=0)

        ids = [o["id"] for o in game.market]

        self.assertFalse(game.start_search("DEF"))
        self.assertEqual([o["id"] for o in game.market], ids)
        self.assertEqual(game.searches, [])

    def test_buy_to_bench(self):

        game = market_game(coins=200)

        offer = game.market[0]

        self.assertTrue(game.buy_player(offer["id"]))
        self.assertEqual(game.coins, 200 - offer["price"])
        self.assertEqual(len(game.bench), 1)
        self.assertEqual(len(game.players), 11)
        self.assertIsNone(game.find_offer(offer["id"]))

        ids = [p["id"] for p in game.all_players()]

        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(game.bench[0]["id"], 12)

    def test_buy_replacing_starter(self):

        game = market_game(coins=200)

        offer = game.market[0]
        old = game.players[0]

        self.assertTrue(game.buy_player(offer["id"], old["id"]))
        self.assertEqual(game.players[0]["name"], offer["name"])
        self.assertEqual(game.bench, [old])
        self.assertEqual(len(game.players), 11)

    def test_buy_replace_wrong_position(self):

        game = market_game(coins=200)

        offer = game.market[0]

        self.assertFalse(game.buy_player(offer["id"], game.players[10]["id"]))
        self.assertEqual(game.coins, 200)
        self.assertEqual(game.bench, [])

    def test_buy_without_coins(self):

        game = market_game(coins=10)

        self.assertFalse(game.buy_player(game.market[0]["id"]))
        self.assertEqual(game.coins, 10)

    def test_buy_full_bench_and_unknown(self):

        game = market_game()

        for _ in range(BENCH_SIZE):
            game.market.append(game.generate_offer())
            self.assertTrue(game.buy_player(game.market[-1]["id"]))

        self.assertEqual(len(game.bench), BENCH_SIZE)

        coins = game.coins

        self.assertFalse(game.buy_player(game.market[0]["id"]))
        self.assertEqual(game.coins, coins)
        self.assertFalse(game.buy_player(9999))

    def test_swap(self):

        game = market_game()

        game.buy_player(game.market[0]["id"])

        bench_player = game.bench[0]
        starter = game.players[0]

        self.assertTrue(game.swap_players(starter["id"], bench_player["id"]))
        self.assertEqual(game.players[0], bench_player)
        self.assertEqual(game.bench[0], starter)

    def test_swap_wrong_position(self):

        game = market_game()

        game.buy_player(game.market[0]["id"])

        self.assertFalse(
            game.swap_players(game.players[10]["id"], game.bench[0]["id"])
        )
        self.assertEqual(game.players[10]["position"], "DEL")

    def test_sell_bench_only(self):

        game = market_game(coins=200)

        game.buy_player(game.market[0]["id"])

        player = game.bench[0]
        coins = game.coins

        self.assertFalse(game.sell_player(game.players[0]["id"]))
        self.assertTrue(game.sell_player(player["id"]))
        self.assertEqual(
            game.coins, coins + sell_value(player["talent"], player["level"])
        )
        self.assertEqual(game.bench, [])

    def test_no_profit_training_and_selling(self):

        talent = 1.40

        for level in range(1, 100):

            discounted = max(
                1, round(train_cost(level) * (1 - training_discount(10)))
            )

            gain = sell_value(talent, level + 1) - sell_value(talent, level)

            self.assertLessEqual(gain, 4 * discounted + 1)

    def test_bench_gets_xp_and_trains(self):

        game = market_game(coins=500)

        game.buy_player(game.market[0]["id"])

        player = game.bench[0]

        game.tick(10.0)

        self.assertGreater(player["xp"], 0)

        before = game.coins

        self.assertEqual(game.train(player["id"]), 1)
        self.assertLess(game.coins, before)

    def test_league_sequence_unchanged(self):

        a = Game(rng=random.Random(9))
        b = Game(rng=random.Random(9))

        self.assertEqual(b.market, [])
        self.assertEqual(
            a.league["teams"][3]["name"], b.league["teams"][3]["name"]
        )

    def test_new_division_forces_refresh(self):

        game = market_game(rng=random.Random(1))

        for player in game.players:
            player["level"] = 40

        play_season(game)

        game.next_season()

        self.assertEqual(game.market_matches_left, 0)

        game.tick(5000.0)

        self.assertEqual(len(game.market), MARKET_SIZE)
        self.assertEqual(game.market_matches_left, MARKET_REFRESH_MATCHES)


# ======================================================
# GUARDADO V2
# ======================================================

V2_KEYS = (
    "facilities", "coin_buffer", "bench", "next_player_id", "market",
    "market_refresh_at", "next_offer_id"
)


V4_KEYS = (
    "market_searches", "next_search_id", "scout_missions",
    "next_mission_id", "academy"
)


class SaveV2Tests(unittest.TestCase):

    def v1_data(self):

        data = as_v5(Game(rng=random.Random(4)).to_dict())

        for key in V2_KEYS:
            del data[key]

        for key in V4_KEYS:
            data.pop(key, None)

        data["version"] = 1
        data["coins"] = 321
        data["offline_report"] = {
            "seconds": 100, "counted": 100, "capped": False,
            "xp_each": 100, "levels_gained": 3
        }
        data["players"][2]["level"] = 7

        return data

    def test_roundtrip_v2(self):

        game = market_game(coins=500, rng=random.Random(8))

        game.facilities["gym"] = 3
        game.facilities["stadium"] = 2
        game.buy_player(game.market[0]["id"])
        game.tick(700.0)

        data = json.loads(json.dumps(game.to_dict()))

        loaded = Game.from_dict(data)

        self.assertEqual(data["version"], SAVE_VERSION)
        self.assertEqual(len(loaded.bench), 1)
        self.assertEqual(
            json.dumps(game.get_state(710.0), sort_keys=True),
            json.dumps(loaded.get_state(710.0), sort_keys=True)
        )

    def test_migrate_v1(self):

        game = Game.from_dict(self.v1_data())

        self.assertEqual(game.coins, 321)
        self.assertEqual(game.players[2]["level"], 7)
        self.assertEqual(game.facilities["stadium"], 0)
        self.assertEqual(game.bench, [])
        self.assertEqual(game.next_player_id, 12)
        self.assertEqual(game.to_dict()["version"], SAVE_VERSION)
        self.assertEqual(game.offline_report["coins"], 0)
        self.assertEqual(len(game.league["teams"]), 8)

    def test_migrate_does_not_mutate(self):

        data = self.v1_data()
        before = json.dumps(data, sort_keys=True)

        migrated = migrate_save(data)

        self.assertEqual(json.dumps(data, sort_keys=True), before)
        self.assertEqual(migrated["version"], SAVE_VERSION)

    def test_migrated_game_fills_market(self):

        game = Game.from_dict(self.v1_data(), rng=random.Random(2))

        self.assertEqual(game.market, [])

        game.tick(game.last_tick + 5)

        self.assertEqual(len(game.market), MARKET_SIZE)

    def test_invalid_formation(self):

        data = Game(rng=random.Random(4)).to_dict()
        data["players"][0]["position"] = "DEL"

        with self.assertRaises(ValueError):
            Game.from_dict(data)

    def test_bench_too_big(self):

        game = market_game()

        data = game.to_dict()
        data["bench"] = [dict(game.players[0]) for _ in range(BENCH_SIZE + 1)]

        with self.assertRaises(ValueError):
            Game.from_dict(data)


# ======================================================
# COBRO DE JUGADORES
# ======================================================

class IncomeFormulaTests(unittest.TestCase):

    def test_interval_by_level(self):

        levels = (1, 10, 30, 60, 81, 100)
        expected = (30.0, 27.75, 22.75, 15.25, 10.0, 10.0)

        for level, seconds in zip(levels, expected):
            self.assertAlmostEqual(income_interval(level), seconds)

        values = [income_interval(level) for level in range(1, 101)]

        self.assertEqual(values, sorted(values, reverse=True))

    def test_payout_by_level(self):

        levels = (1, 10, 14, 30, 60, 100)
        expected = (1, 1, 2, 2, 3, 5)

        for level, coins in zip(levels, expected):
            self.assertEqual(income_payout(level, 1.0), coins)

        self.assertEqual(income_payout(1, 1.35), 2)
        self.assertEqual(income_payout(100, 1.35), 10)

        for talent in (0.9, 1.1, 1.2, 1.35):
            values = [income_payout(lvl, talent) for lvl in range(1, 101)]
            self.assertEqual(values, sorted(values))

    def test_bench_and_shop_intervals(self):

        # el suplente tarda el doble, pero nadie espera más de 30 s
        self.assertEqual(income_interval(1, 0, False), 30.0)
        self.assertEqual(income_interval(61, 0, False), 30.0)
        self.assertAlmostEqual(income_interval(81, 0, False), 20.0)
        self.assertAlmostEqual(income_interval(100, 0, False), 20.0)
        self.assertAlmostEqual(income_interval(1, 10), 21.0)
        self.assertAlmostEqual(income_interval(100, 10), 7.0)
        self.assertAlmostEqual(income_interval(1, 10, False), 21.0)

    def test_interval_cap_and_floor(self):

        for level in range(1, 101):
            self.assertLessEqual(income_interval(level), 30.0)
            self.assertLessEqual(income_interval(level, 0, False), 30.0)
            self.assertGreaterEqual(income_interval(level), 10.0)

        self.assertEqual(income_interval(1), 30.0)
        self.assertEqual(income_interval(81), 10.0)
        self.assertEqual(income_interval(100), 10.0)

    def test_rate_grows_with_level(self):

        low = income_payout(1, 1.0) / income_interval(1)
        high = income_payout(100, 1.0) / income_interval(100)

        self.assertGreater(high, 10 * low)

    def test_initial_progress_is_staggered(self):

        game = Game(rng=FixedRandom(0.5))

        values = [p["income_progress"] for p in game.players]

        self.assertEqual(
            values, [(i * 4 % 11) / 11 for i in range(11)]
        )
        self.assertEqual(len(set(values)), 11)
        self.assertEqual(initial_income_progress(0), 0.0)


class IncomeTests(unittest.TestCase):

    def test_tick_before_first_cycle(self):

        game = income_game()
        game.tick(29.0)

        self.assertEqual(game.coins, START_COINS)
        self.assertAlmostEqual(game.players[0]["income_progress"], 29 / 30)

    def test_first_cycle_pays_everyone(self):

        game = income_game()
        game.tick(60.0)

        self.assertEqual(game.coins, START_COINS + 11)
        self.assertEqual(game.tick_income, {
            "stadium": 0, "players": 11, "auto": 0, "auto_matches": 0
        })

    def test_long_tick_uses_level_before(self):

        game = income_game()
        game.tick(600.0)

        self.assertEqual(game.coins, START_COINS + 110)
        self.assertGreater(game.players[0]["level"], 1)

    def test_progress_carries_between_ticks(self):

        game = income_game()

        game.tick(30.0)
        self.assertEqual(game.coins, START_COINS)

        game.tick(60.0)
        self.assertEqual(game.coins, START_COINS + 11)

    def test_higher_level_pays_more(self):

        game = income_game()
        game.players[0]["level"] = 60

        game.tick(61.0)

        self.assertEqual(game.coins, START_COINS + 16)

    def test_bench_pays_half_as_often(self):

        game = income_game()

        for player in game.players:
            player["income_progress"] = 0.0

        game.bench.append({
            "id": 50, "name": "Suplente", "position": "DEL", "talent": 1.0,
            "level": 1, "xp": 0.0, "income_progress": 0.0
        })

        # en nivel 1 el tope de 30 s iguala al suplente con el titular
        game.tick(60.0)
        self.assertEqual(game.coins, START_COINS + 12)

        # con más nivel el suplente sí tarda el doble
        game.bench[0]["level"] = 90
        game.players[0]["level"] = 90
        self.assertEqual(
            game.player_income_interval(game.bench[0], False),
            2 * game.player_income_interval(game.players[0], True)
        )

    def test_shop_shortens_interval(self):

        plain = income_game()
        plain.tick(43.0)

        self.assertEqual(plain.coins, START_COINS)

        shop = income_game()
        shop.facilities["shop"] = 10
        shop.tick(43.0)

        self.assertEqual(shop.coins, START_COINS + 11)

    def test_offline_report_counts_player_coins(self):

        game = income_game()
        game.tick(OFFLINE_CAP * 3)

        self.assertEqual(game.offline_report["player_coins"], 5280)
        self.assertEqual(game.offline_report["coins"], 0)

    def test_offline_report_separates_stadium(self):

        game = income_game()
        game.facilities["stadium"] = 3

        rate = stadium_income(3, game.division)

        game.tick(OFFLINE_CAP * 3)

        report = game.offline_report

        self.assertEqual(report["coins"], int(OFFLINE_CAP * rate))
        self.assertEqual(report["player_coins"], 5280)
        self.assertEqual(
            game.coins, START_COINS + report["coins"] + 5280
        )

    def test_max_level_players(self):

        game = income_game()

        for player in game.players:
            player["level"] = NATURAL_MAX_LEVEL

        game.tick(1000.0)

        self.assertEqual(game.coins, START_COINS + 2750)

        game.tick(4000.0)

        self.assertEqual(game.offline_report["player_coins"], 2750 + 8250)

    def test_clock_going_back_pays_nothing(self):

        game = income_game()
        game.tick(100.0)

        coins = game.coins
        progress = game.players[0]["income_progress"]

        game.tick(50.0)

        self.assertEqual(game.coins, coins)
        self.assertEqual(game.players[0]["income_progress"], progress)

    def test_buy_starts_at_zero_and_swap_keeps_progress(self):

        game = market_game()
        game.players[0]["income_progress"] = 0.5

        offer = game.market[0]
        game.buy_player(offer["id"])

        self.assertEqual(game.bench[0]["income_progress"], 0.0)

        starter = next(
            p for p in game.players if p["position"] == offer["position"]
        )
        starter["income_progress"] = 0.7
        game.bench[0]["income_progress"] = 0.2

        game.swap_players(starter["id"], game.bench[0]["id"])

        self.assertEqual(game.bench[0]["income_progress"], 0.7)
        self.assertEqual(
            game.players[
                [p["position"] for p in game.players].index(
                    offer["position"]
                )
            ]["income_progress"],
            0.2
        )

    def test_state_income(self):

        game = income_game()
        state = game.get_state(0.0)

        income = state["income"]

        self.assertEqual(
            set(income),
            {"stadium", "players", "bench", "total", "match_win",
             "offline_cap"}
        )
        self.assertAlmostEqual(income["players"], 11 * 0.5 / 30)
        self.assertEqual(income["offline_cap"], OFFLINE_CAP)
        self.assertEqual(state["coins_per_sec"], 0)
        self.assertEqual(state["market"]["size"], MARKET_SIZE)

        for player in state["players"]:
            self.assertEqual(player["income_interval"], 30.0)
            self.assertEqual(player["income_payout"], 0.5)
            self.assertEqual(player["income_progress"], 0.0)

    def test_facility_effects_unbuilt(self):

        state = Game(rng=FixedRandom(0.5)).get_state(0.0)

        self.assertEqual(len(state["facilities"]), len(FACILITY_ORDER))

        for facility in state["facilities"]:
            self.assertEqual(facility["level"], 0)
            self.assertEqual(facility["effect"], "Sin construir")

        training = next(
            f for f in state["facilities"] if f["key"] == "training"
        )

        self.assertEqual(training["next_effect"], "-3% costo de entrenar")

    def test_shop_facility(self):

        game = Game(rng=FixedRandom(0.5))
        shop = next(
            f for f in game.get_state(0.0)["facilities"]
            if f["key"] == "shop"
        )

        self.assertEqual(shop["cost"], 200)
        self.assertEqual(shop["next_effect"], "-3% tiempo de cobro")
        self.assertEqual(FACILITY_ORDER[0], "stadium")

    def test_form_streak(self):

        game = Game(rng=random.Random(3))

        game.play_round(1000.0)

        for team in game.league["teams"]:
            self.assertEqual(len(team["form"]), 1)
            self.assertIn(team["form"][0], "GEP")

        play_season(game, start=2000.0)

        for row in game.standings():
            self.assertEqual(len(row["form"]), FORM_SIZE)

    def test_roundtrip_midway_cycles(self):

        game = Game(rng=random.Random(6))
        game.tick(37.0)
        game.play_round(50.0)

        data = json.loads(json.dumps(game.to_dict()))
        loaded = Game.from_dict(data)

        self.assertEqual(
            json.dumps(game.get_state(60.0), sort_keys=True),
            json.dumps(loaded.get_state(60.0), sort_keys=True)
        )
        self.assertTrue(
            any(0 < p["income_progress"] < 1 for p in loaded.players)
        )


class MigrateV3Tests(unittest.TestCase):

    def v2_data(self):

        game = Game(rng=random.Random(4))
        game.tick(10.0)
        game.play_round(50.0)

        data = json.loads(json.dumps(as_v5(game.to_dict())))

        for player in data["players"]:
            del player["income_progress"]

        del data["facilities"]["shop"]
        data["offline_report"] = {
            "seconds": 100, "counted": 100, "capped": False,
            "xp_each": 100, "levels_gained": 3, "coins": 5
        }

        for team in data["league"]["teams"]:
            del team["form"]

        data["version"] = 2

        return data

    def test_migrate_v2(self):

        data = self.v2_data()
        before = json.dumps(data, sort_keys=True)

        migrated = migrate_save(data)

        self.assertEqual(json.dumps(data, sort_keys=True), before)
        self.assertEqual(migrated["version"], SAVE_VERSION)
        self.assertEqual(migrated["facilities"]["shop"], 0)
        self.assertEqual(migrated["offline_report"]["player_coins"], 0)

        for index, player in enumerate(migrated["players"]):
            self.assertEqual(
                player["income_progress"], (index * 4 % 11) / 11
            )

        for team in migrated["league"]["teams"]:
            self.assertEqual(team["form"], [])

    def test_migrate_v2_bench(self):

        data = self.v2_data()

        bench = dict(data["players"][0])
        bench["id"] = 40
        data["bench"] = [bench]

        migrated = migrate_save(data)

        self.assertEqual(migrated["bench"][0]["income_progress"], 0.0)

        game = Game.from_dict(data)

        self.assertEqual(game.bench[0]["income_progress"], 0.0)
        self.assertEqual(game.facilities["shop"], 0)

    def test_migrate_v1_chains_to_v3(self):

        data = SaveV2Tests().v1_data()

        for player in data["players"]:
            player.pop("income_progress", None)

        game = Game.from_dict(data)

        self.assertEqual(game.to_dict()["version"], SAVE_VERSION)
        self.assertEqual(game.facilities["shop"], 0)
        self.assertEqual(game.offline_report["player_coins"], 0)
        self.assertEqual(
            [p["income_progress"] for p in game.players],
            [(i * 4 % 11) / 11 for i in range(11)]
        )

    def test_progress_is_clamped(self):

        data = Game(rng=random.Random(4)).to_dict()
        data["players"][0]["income_progress"] = 7.5
        data["players"][1]["income_progress"] = -2

        game = Game.from_dict(data)

        self.assertEqual(game.players[0]["income_progress"], 1.0)
        self.assertEqual(game.players[1]["income_progress"], 0.0)


# ======================================================
# MERCADO: BÚSQUEDAS
# ======================================================

def make_youth(game, **changes):

    youth = {
        "id": game.next_player_id,
        "name": "Juvenil Prueba",
        "position": "DEF",
        "talent": 1.0,
        "level": 1,
        "xp": 0.0,
        "age": 17,
        "region": "sudamerica",
        "cost": 60
    }

    youth.update(changes)

    game.next_player_id += 1
    game.academy.append(youth)

    return youth


class SearchTests(unittest.TestCase):

    def test_costs_by_division(self):

        self.assertEqual(
            [market_search_cost(d) for d in (8, 7, 6, 5, 4)],
            [40, 64, 102, 164, 262]
        )
        self.assertEqual(
            [market_search_cost(d) for d in (3, 2, 1)],
            [419, 671, 1074]
        )

    def test_start_does_not_consume_rng(self):

        first = Game(rng=random.Random(9))
        second = Game(rng=random.Random(9))

        first.coins = 1000

        for position in ("DEF", None, "ARQ"):
            self.assertTrue(first.start_search(position))

        self.assertEqual(first.rng.random(), second.rng.random())

    def test_resolves_in_tick(self):

        game = market_game()

        game.start_search("DEL")

        advance(game, MARKET_SEARCH_MATCHES - 1)
        self.assertFalse(game.searches[0]["done"])
        self.assertEqual(game.searches[0]["matches_left"], 1)

        advance(game, 1)

        search = game.searches[0]

        self.assertTrue(search["done"])
        self.assertEqual(len(search["offers"]), 2)
        self.assertTrue(all(o["position"] == "DEL" for o in search["offers"]))

    def test_any_brings_three(self):

        game = market_game()

        game.start_search(None)
        advance(game, MARKET_SEARCH_MATCHES)

        self.assertEqual(len(game.searches[0]["offers"]), 3)

    def test_fourth_fails_without_charging(self):

        game = market_game()

        for _ in range(3):
            self.assertTrue(game.start_search("DEF"))

        coins = game.coins

        self.assertFalse(game.start_search("DEF"))
        self.assertEqual(game.coins, coins)
        self.assertEqual(game.messages[-1], "Ya tenés 3 búsquedas en marcha.")

    def test_offers_survive_free_refresh(self):

        game = market_game()

        game.start_search("MED")
        advance(game, MARKET_SEARCH_MATCHES)

        ids = [o["id"] for o in game.searches[0]["offers"]]

        advance(game, MARKET_REFRESH_MATCHES - MARKET_SEARCH_MATCHES)

        self.assertEqual([o["id"] for o in game.searches[0]["offers"]], ids)
        self.assertEqual(len(game.market), MARKET_SIZE)

    def test_buying_frees_slot(self):

        game = market_game()

        game.start_search("MED")
        advance(game, MARKET_SEARCH_MATCHES)

        first, second = [o["id"] for o in game.searches[0]["offers"]]

        self.assertTrue(game.buy_player(first))
        self.assertEqual(len(game.searches), 1)
        self.assertEqual(len(game.searches[0]["offers"]), 1)

        self.assertTrue(game.buy_player(second))
        self.assertEqual(game.searches, [])

    def test_clear(self):

        game = market_game()

        game.start_search("MED")
        sid = game.searches[0]["id"]

        self.assertFalse(game.clear_search(sid))
        self.assertEqual(
            game.messages[-1], "Esa búsqueda todavía no terminó."
        )

        advance(game, MARKET_SEARCH_MATCHES)

        self.assertTrue(game.clear_search(sid))
        self.assertEqual(game.searches, [])

    def test_offline_does_not_advance(self):

        game = market_game()

        game.start_search("ARQ")
        game.tick(10 * 3600.0)

        self.assertFalse(game.searches[0]["done"])
        self.assertEqual(
            game.searches[0]["matches_left"], MARKET_SEARCH_MATCHES
        )
        self.assertNotIn("searches", game.offline_report)

    def test_exact_offer(self):

        game = market_game()

        game.xp_rate = lambda: 0.0

        game.start_search("DEL")
        advance(game, MARKET_SEARCH_MATCHES)

        offer = game.searches[0]["offers"][0]

        self.assertEqual(offer["position"], "DEL")
        self.assertAlmostEqual(offer["talent"], 0.95)
        self.assertEqual(offer["level"], 1)
        self.assertEqual(offer["price"], 66)


# ======================================================
# CANTERA: FÓRMULAS
# ======================================================

class ScoutFormulaTests(unittest.TestCase):

    def test_costs(self):

        self.assertEqual(
            [scout_cost(8, r) for r in REGION_ORDER],
            [60, 96, 42, 54, 72]
        )
        self.assertEqual(
            [scout_cost(4, r) for r in REGION_ORDER],
            [393, 629, 275, 354, 472]
        )
        self.assertEqual(
            [scout_cost(1, r) for r in REGION_ORDER],
            [1611, 2577, 1127, 1450, 1933]
        )

    def test_matches(self):

        self.assertEqual(
            [scout_matches(r, 0) for r in REGION_ORDER],
            [24, 18, 36, 14, 29]
        )
        self.assertEqual(
            [scout_matches(r, 5) for r in REGION_ORDER],
            [20, 15, 31, 12, 24]
        )
        self.assertEqual(
            [scout_matches(r, 10) for r in REGION_ORDER],
            [17, 13, 25, 10, 20]
        )

    def test_promote_and_sell(self):

        self.assertEqual(promote_cost(0.95, 1), 33)
        self.assertEqual(youth_sell_value(60, 0.95), 15)

        for talent in (0.9, 1.1, 1.25, 1.35):
            for level in (1, 10, 50):
                self.assertLessEqual(
                    sell_value(talent, level), promote_cost(talent, level)
                )


# ======================================================
# CANTERA: OJEADORES
# ======================================================

class ScoutTests(unittest.TestCase):

    def setUp(self):

        # Estas pruebas miden un solo juvenil por ojeador
        patcher = patch("game.roll_scout_count", lambda odds, rng: 1)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_send_does_not_consume_rng(self):

        first = Game(rng=random.Random(9))
        second = Game(rng=random.Random(9))

        first.coins = 5000

        for region in ("europa", "asia", "africa"):
            self.assertTrue(first.send_scout(region, None))

        self.assertEqual(first.rng.random(), second.rng.random())

    def test_slots_and_coins(self):

        game = market_game()

        for _ in range(3):
            self.assertTrue(game.send_scout("sudamerica", None))

        coins = game.coins

        self.assertFalse(game.send_scout("sudamerica", None))
        self.assertEqual(game.coins, coins)
        self.assertEqual(game.messages[-1], "No tenés ojeadores libres.")

        poor = market_game(coins=10)

        self.assertFalse(poor.send_scout("sudamerica", None))
        self.assertEqual(poor.coins, 10)
        self.assertEqual(poor.missions, [])

    def test_exact_mission(self):

        game = market_game()

        game.xp_rate = lambda: 0.0

        game.send_scout("sudamerica", None)

        advance(game, SCOUT_BASE_MATCHES - 1)
        self.assertEqual(game.academy, [])

        advance(game, 1)

        youth = game.academy[0]
        view = game.youth_view(youth)

        self.assertEqual(game.missions, [])
        self.assertEqual(youth["position"], "MED")
        self.assertEqual(youth["age"], 16)
        self.assertEqual(view["rarity"], "common")
        self.assertAlmostEqual(youth["talent"], 0.95)
        self.assertEqual(youth["level"], 1)
        self.assertEqual(view["promote_cost"], 33)
        self.assertEqual(view["sell_value"], 15)

    def test_regional_bias(self):

        game = market_game(rng=FixedRandom(0.7))

        game.xp_rate = lambda: 0.0

        game.send_scout("sudamerica", None)
        game.send_scout("asia", "DEF")
        advance(game, 30)

        by_region = {y["region"]: y for y in game.academy}

        self.assertEqual(rarity_of(by_region["sudamerica"]["talent"]), "good")
        self.assertAlmostEqual(by_region["sudamerica"]["talent"], 1.141)
        self.assertEqual(rarity_of(by_region["asia"]["talent"]), "common")
        self.assertEqual(by_region["asia"]["position"], "DEF")

    def test_position_talent(self):

        results = {}

        for position in ("DEL", "DEF"):

            game = market_game(rng=FixedRandom(0.62))

            game.xp_rate = lambda: 0.0

            game.send_scout("sudamerica", position)
            advance(game, 30)

            results[position] = game.academy[0]["talent"]

        self.assertGreater(results["DEL"], results["DEF"])

    def test_position_talent_any_uses_final_position(self):

        game = market_game(rng=FixedRandom(0.62, high=True))

        game.xp_rate = lambda: 0.0

        game.send_scout("sudamerica", None)
        advance(game, 30)

        # con randint al máximo y el peso al máximo sale una delantera
        self.assertEqual(game.academy[0]["position"], "DEL")

    def test_region_view_specialties(self):

        game = market_game(rng=FixedRandom(0.5))

        views = {
            r["key"]: r for r in game.get_state(0.0)["academy"]["regions"]
        }

        south = views["sudamerica"]

        self.assertEqual(south["position_talent"]["DEL"], 0.08)
        self.assertEqual(south["specialties"], ["ARQ", "DEL"])
        self.assertEqual(south["weak"], ["DEF"])
        self.assertEqual(south["weights"], [4, 1, 2, 5])
        self.assertEqual(views["europa"]["specialties"], ["DEF", "MED"])
        self.assertEqual(views["asia"]["weak"], ["ARQ"])

    def test_age_and_level(self):

        game = market_game(rng=FixedRandom(0.5, high=True))

        for player in game.players:
            player["level"] = 40

        game.send_scout("europa", "DEF")
        advance(game, scout_matches("europa", 0))

        youth = game.academy[0]

        self.assertEqual(youth["age"], 18)
        self.assertEqual(game.academy_level_cap(), 32)
        self.assertEqual(youth["level"], 28)

    def test_office_bonus_and_time(self):

        plain = market_game(rng=FixedRandom(0.8))
        office = market_game(rng=FixedRandom(0.8))

        office.facilities["scouting"] = 10

        plain.send_scout("sudamerica", None)
        office.send_scout("sudamerica", None)

        self.assertEqual(office.missions[0]["matches_left"], 17)
        self.assertEqual(plain.missions[0]["matches_left"], 24)

        advance(plain, 24)
        advance(office, 17)

        self.assertEqual(rarity_of(plain.academy[0]["talent"]), "good")
        self.assertEqual(rarity_of(office.academy[0]["talent"]), "crack")

    def test_offline_does_not_advance(self):

        game = market_game()

        game.send_scout("africa", None)
        game.tick(20 * 3600.0)

        self.assertEqual(game.academy, [])
        self.assertEqual(game.missions[0]["matches_left"], 36)
        self.assertNotIn("youths", game.offline_report)

    def test_waiting_youth_does_not_count_matches(self):

        game = market_game()

        game.send_scout("asia", None)
        advance(game, scout_matches("asia", 0))

        self.assertEqual(len(game.academy), 1)

        for _ in range(7):
            make_youth(game)

        game.academy = game.academy[:6]
        game.send_scout("asia", None)
        advance(game, 14)

        mission = game.missions[0]

        self.assertIsNotNone(mission["youth"])
        self.assertEqual(mission["matches_left"], 0)

        advance(game, 5)

        self.assertEqual(mission["matches_left"], 0)

    def test_matches_count_down_in_order(self):

        game = market_game()

        game.send_scout("asia", None)
        game.start_search("DEF")

        advance(game, 2)

        self.assertEqual(game.missions[0]["matches_left"], 12)
        self.assertEqual(game.searches[0]["matches_left"], 4)
        self.assertEqual(game.market_matches_left, 10)

    def test_full_academy_keeps_slot(self):

        game = market_game()

        for _ in range(6):
            make_youth(game)

        game.send_scout("asia", None)
        advance(game, scout_matches("asia", 0))

        self.assertEqual(len(game.academy), 6)
        self.assertEqual(len(game.missions), 1)
        self.assertIsNotNone(game.missions[0]["youth"])
        self.assertTrue(any("llena" in m for m in game.messages))

        game.send_scout("asia", None)
        game.send_scout("asia", None)

        self.assertFalse(game.send_scout("asia", None))

        waiting = game.missions[0]["youth"]

        self.assertTrue(game.sell_youth(game.academy[0]["id"]))
        self.assertEqual(len(game.academy), 6)
        self.assertIn(waiting, game.academy)
        self.assertEqual(len(game.missions), 2)

    def test_league_unchanged_by_idle_academy(self):

        plain = Game(rng=random.Random(9))
        idle = Game(rng=random.Random(9))

        make_youth(idle)

        for game in (plain, idle):
            game.tick(100.0)
            game.play_round(200.0)
            game.tick(300.0)
            game.play_round(400.0)

        self.assertEqual(
            json.dumps(plain.standings(), sort_keys=True),
            json.dumps(idle.standings(), sort_keys=True)
        )


# ======================================================
# CANTERA: JUVENILES
# ======================================================

class AcademyTests(unittest.TestCase):

    def test_youth_levels_up(self):

        game = Game(rng=FixedRandom(0.5))

        youth = make_youth(game, region="sudamerica")

        game.tick(30.0)

        self.assertEqual(youth["level"], 2)
        self.assertAlmostEqual(youth["xp"], 5.0)

    def test_asia_grows_faster(self):

        game = Game(rng=FixedRandom(0.5))

        youth = make_youth(game, region="asia")

        game.tick(30.0)

        self.assertEqual(youth["level"], 2)
        self.assertAlmostEqual(youth["xp"], 16.25)

    def test_cap(self):

        game = Game(rng=FixedRandom(0.5))

        capped = make_youth(game, level=5, xp=3.0)
        close = make_youth(game, level=4)

        game.tick(1.0)

        self.assertEqual(capped["level"], 5)
        self.assertEqual(capped["xp"], 0.0)

        game.tick(100000.0)

        self.assertEqual(close["level"], game.academy_level_cap())
        self.assertEqual(close["xp"], 0.0)

    def test_cap_follows_roster(self):

        game = Game(rng=FixedRandom(0.5))

        for player in game.players:
            player["level"] = 50

        youth = make_youth(game, level=5)

        self.assertEqual(game.academy_level_cap(), 40)

        game.tick(1.0)

        self.assertGreater(youth["xp"], 0)

    def test_waiting_youth_does_not_grow(self):

        game = Game(rng=FixedRandom(0.5))

        for _ in range(6):
            make_youth(game)

        game.coins = 1000
        game.send_scout("asia", None)
        advance(game, scout_matches("asia", 0))

        waiting = game.missions[0]["youth"]
        level = waiting["level"]

        game.tick(1540.0)

        self.assertEqual(waiting["xp"], 0.0)
        self.assertEqual(waiting["level"], level)

    def test_youths_do_not_pay(self):

        plain = Game(rng=FixedRandom(0.5))
        with_youth = Game(rng=FixedRandom(0.5))

        make_youth(with_youth)

        plain.tick(1000.0)
        with_youth.tick(1000.0)

        self.assertEqual(plain.coins, with_youth.coins)

    def test_promote_to_bench(self):

        game = market_game()

        youth = make_youth(game, level=11, age=16, region="africa")
        fee = promote_cost(1.0, 11)
        coins = game.coins

        self.assertTrue(game.promote_youth(youth["id"]))

        player = game.bench[-1]

        self.assertEqual(game.coins, coins - fee)
        self.assertEqual(player["id"], youth["id"])
        self.assertEqual(player["age"], 16)
        self.assertEqual(player["region"], "africa")
        self.assertEqual(player["income_progress"], 0.0)
        self.assertEqual(game.academy, [])

    def test_promote_replacing(self):

        game = market_game()

        youth = make_youth(game, position="DEF")

        self.assertTrue(game.promote_youth(youth["id"], 2))
        self.assertEqual(game.players[1]["id"], youth["id"])
        self.assertEqual(game.bench[-1]["id"], 2)

    def test_promote_failures(self):

        game = market_game()

        youth = make_youth(game, position="DEF")

        self.assertFalse(game.promote_youth(youth["id"], 1))
        self.assertEqual(
            game.messages[-1], "Tiene que ser de la misma posición."
        )

        game.coins = 0

        self.assertFalse(game.promote_youth(youth["id"]))
        self.assertEqual(game.messages[-1], "No te alcanzan las monedas.")

        game.coins = 1000
        game.bench = [
            dict(game.players[0], id=100 + i) for i in range(BENCH_SIZE)
        ]

        self.assertFalse(game.promote_youth(youth["id"]))
        self.assertEqual(len(game.academy), 1)

    def test_sell_values(self):

        values = [
            youth_sell_value(60, t) for t in (0.9, 1.1, 1.25, 1.35)
        ]

        self.assertEqual(values, [15, 30, 60, 90])

    def test_sell_youth(self):

        game = market_game()

        youth = make_youth(game, cost=60, talent=1.1)
        coins = game.coins

        self.assertTrue(game.sell_youth(youth["id"]))
        self.assertEqual(game.coins, coins + 30)
        self.assertEqual(game.academy, [])

    def test_regional_stats(self):

        plain = {"position": "DEL", "talent": 1.0, "level": 11}
        regional = dict(plain, region="sudamerica")

        game = Game(rng=FixedRandom(0.5))

        a = game.player_stats(plain)
        b = game.player_stats(regional)

        self.assertEqual((a["ataque"], a["defensa"], a["fisico"]), (26, 6, 16))
        self.assertEqual((b["ataque"], b["defensa"], b["fisico"]), (28, 5, 16))

    def test_train_rejects_youth(self):

        game = market_game()

        youth = make_youth(game)

        self.assertEqual(game.train(youth["id"]), 0)
        self.assertEqual(youth["level"], 1)


# ======================================================
# MIGRACIÓN V4
# ======================================================

class MigrateV4Tests(unittest.TestCase):

    def v3_data(self):

        data = json.loads(json.dumps(
            as_v5(Game(rng=random.Random(4)).to_dict())
        ))

        for key in V4_KEYS:
            del data[key]

        data["market_rerolls"] = 2
        data["offline_report"] = {
            "seconds": 100, "counted": 100, "capped": False,
            "xp_each": 100, "levels_gained": 3, "coins": 5,
            "player_coins": 1
        }
        data["version"] = 3

        return data

    def test_migrate_v3(self):

        data = self.v3_data()
        before = json.dumps(data, sort_keys=True)

        migrated = migrate_save(data)

        self.assertEqual(json.dumps(data, sort_keys=True), before)
        self.assertEqual(migrated["version"], SAVE_VERSION)
        self.assertNotIn("market_rerolls", migrated)
        self.assertEqual(migrated["market_searches"], [])
        self.assertEqual(migrated["next_search_id"], 1)
        self.assertEqual(migrated["scout_missions"], [])
        self.assertEqual(migrated["next_mission_id"], 1)
        self.assertEqual(migrated["academy"], [])
        self.assertEqual(migrated["offline_report"]["youths"], 0)
        self.assertEqual(migrated["offline_report"]["searches"], 0)

    def test_v1_chains_to_v4(self):

        game = Game.from_dict(SaveV2Tests().v1_data())

        data = game.to_dict()

        self.assertEqual(data["version"], SAVE_VERSION)
        self.assertEqual(data["academy"], [])
        self.assertNotIn("market_rerolls", data)

    def test_roundtrip_v4(self):

        game = market_game(coins=5000, rng=random.Random(8))

        for _ in range(6):
            make_youth(game, xp=1.23456789)

        game.start_search("DEF")
        game.send_scout("asia", None)
        game.send_scout("europa", "DEF")
        advance(game, scout_matches("asia", 0))
        game.start_search(None)
        advance(game, 2)

        self.assertEqual(len(game.searches), 2)
        self.assertEqual(len(game.missions), 2)

        waiting = [m for m in game.missions if m["youth"] is not None]
        traveling = [m for m in game.missions if m["youth"] is None]

        self.assertEqual(len(waiting), 1)
        self.assertEqual(len(traveling), 1)

        data = json.loads(json.dumps(game.to_dict()))

        loaded = Game.from_dict(data)

        self.assertEqual(
            json.dumps(game.get_state(1610.0), sort_keys=True),
            json.dumps(loaded.get_state(1610.0), sort_keys=True)
        )

    def test_invalid_academy(self):

        game = Game(rng=random.Random(4))

        for _ in range(7):
            make_youth(game)

        with self.assertRaises(ValueError):
            Game.from_dict(game.to_dict())

    def test_invalid_region(self):

        game = Game(rng=random.Random(4))

        make_youth(game, region="marte")

        with self.assertRaises(ValueError):
            Game.from_dict(game.to_dict())


# ======================================================
# TECHO DE NIVEL: FÓRMULA
# ======================================================

class LevelCapFormulaTests(unittest.TestCase):

    def test_user_examples(self):

        self.assertEqual(level_cap_for(0.85, 22), 30)
        self.assertEqual(level_cap_for(1.049, 22), 33)
        self.assertEqual(level_cap_for(1.30, 22), 51)
        self.assertEqual(level_cap_for(1.40, 22), 54)

    def test_table(self):

        # (talento mínimo, talento máximo) de cada rareza
        ranges = (
            (0.85, 1.049), (1.05, 1.179), (1.18, 1.299), (1.30, 1.40)
        )

        expected = {
            1: ((12, 15), (16, 19), (20, 23), (25, 28)),
            10: ((14, 17), (17, 20), (20, 23), (25, 28)),
            22: ((30, 33), (36, 39), (43, 46), (51, 54)),
            40: ((54, 57), (66, 69), (78, 81), (92, 95))
        }

        for level, rows in expected.items():
            for index, (low, high) in enumerate(ranges):
                self.assertEqual(
                    (level_cap_for(low, level), level_cap_for(high, level)),
                    rows[index],
                    (level, index)
                )

    def test_monotonic(self):

        talents = [0.85 + i * 0.005 for i in range(111)]

        for level in (1, 10, 22, 40, 70):

            caps = [level_cap_for(t, level) for t in talents]

            self.assertEqual(caps, sorted(caps))

        for talent in (0.85, 1.0, 1.1, 1.25, 1.4):

            caps = [level_cap_for(talent, lv) for lv in range(1, 101)]

            self.assertEqual(caps, sorted(caps))

    def test_bounds(self):

        for talent in (0.85, 1.0, 1.1, 1.25, 1.4):
            for level in range(1, 101):

                cap = level_cap_for(talent, level)

                self.assertGreaterEqual(cap, level)
                self.assertLessEqual(cap, NATURAL_MAX_LEVEL)

        self.assertEqual(level_cap_for(1.35, 60), 100)

    def test_no_spiral(self):

        for reference in range(1, 101):
            for key, name, low, high in RARITIES:

                level = round(0.85 * reference)
                cap = level_cap_for(low, level)

                self.assertTrue(
                    cap > reference or cap == NATURAL_MAX_LEVEL,
                    (reference, key, cap)
                )


# ======================================================
# TECHO DE NIVEL: JUEGO
# ======================================================

class LevelCapTests(unittest.TestCase):

    def test_initial_squad(self):

        game = Game(rng=FixedRandom(0.5))

        for player in game.players:
            self.assertEqual(player["talent"], 1.0)
            self.assertEqual(player["level_cap"], level_cap_for(1.0, 1))

        game = Game(rng=random.Random(1))

        for player in game.players:
            self.assertTrue(12 <= player["level_cap"] <= 19)

    def test_idle_stops_at_cap(self):

        game = Game(rng=FixedRandom(0.5))

        player = game.players[0]
        player["level_cap"] = 5

        game.tick(OFFLINE_CAP)
        game.tick(OFFLINE_CAP * 2)

        self.assertEqual(player["level"], 5)
        self.assertEqual(player["xp"], 0.0)

    def test_train_reaches_cap_then_stops(self):

        game = Game(rng=FixedRandom(0.5))
        game.coins = 10 ** 9

        player = game.players[0]
        player["level_cap"] = 4

        done = game.train(player["id"], 50)

        self.assertEqual(player["level"], 4)
        self.assertLess(done, 50)

        coins = game.coins

        self.assertEqual(game.train(player["id"], 5), 0)
        self.assertEqual(game.coins, coins)
        self.assertEqual(game.messages[-1], "Llegó a su techo.")

    def test_capped_still_pays(self):

        game = income_game()

        player = game.players[0]
        player["level"] = 10
        player["level_cap"] = 10

        coins = game.coins

        game.tick(3600.0)

        self.assertGreater(game.coins, coins)
        self.assertEqual(player["level"], 10)

    def test_buy_sets_cap(self):

        game = market_game()

        offer = game.market[0]
        expected = level_cap_for(offer["talent"], offer["level"])

        game.buy_player(offer["id"])

        self.assertEqual(game.bench[-1]["level_cap"], expected)

        offer = game.market[0]
        expected = level_cap_for(offer["talent"], offer["level"])
        starter = next(
            p for p in game.players if p["position"] == offer["position"]
        )

        game.buy_player(offer["id"], starter["id"])

        bought = next(p for p in game.players if p["name"] == offer["name"])

        self.assertEqual(bought["level_cap"], expected)

    def test_buy_does_not_use_rng(self):

        game = market_game(rng=random.Random(5))

        offer = game.market[0]
        state = game.rng.getstate()

        game.buy_player(offer["id"])

        self.assertEqual(game.rng.getstate(), state)

    def test_league_sequence_unchanged(self):

        a = Game(rng=random.Random(9))
        b = Game(rng=random.Random(9))

        for player in b.players:
            player["level_cap"] = 1

        a.play_round(100.0)
        b.play_round(100.0)

        self.assertEqual(a.rng.getstate(), b.rng.getstate())
        self.assertEqual(a.league["round"], b.league["round"])

    def test_promote_sets_cap(self):

        game = market_game()

        youth = make_youth(game, talent=1.3, level=10)

        self.assertNotIn("level_cap", youth)

        game.promote_youth(youth["id"])

        self.assertEqual(
            game.bench[-1]["level_cap"], level_cap_for(1.3, 10)
        )

    def test_academy_cap_independent(self):

        game = market_game()

        youth = make_youth(game, talent=1.3, level=1)

        view = game.youth_view(youth)

        self.assertNotIn("level_cap", view)
        self.assertEqual(view["promote_level_cap"], level_cap_for(1.3, 1))
        self.assertEqual(
            view["promote_level_cap_full"],
            level_cap_for(1.3, max(1, game.academy_level_cap()))
        )
        self.assertEqual(
            game.get_state(0)["academy"]["level_cap"],
            game.academy_level_cap()
        )

    def test_state_keys(self):

        game = market_game()

        state = game.get_state(0)

        self.assertEqual(state["capped_starters"], 0)

        for player in state["players"] + state["bench"]:
            self.assertIn("level_cap", player)
            self.assertIn("capped", player)

        for offer in state["market"]["offers"]:
            self.assertEqual(
                offer["level_cap"],
                level_cap_for(offer["talent"], offer["level"])
            )

    def test_level_above_cap(self):

        game = Game(rng=FixedRandom(0.5))

        player = game.players[0]
        player["level"] = 40
        player["level_cap"] = 15

        state = game.get_state(0)

        self.assertTrue(state["players"][0]["capped"])
        self.assertEqual(state["players"][0]["level_cap"], 40)
        self.assertEqual(state["capped_starters"], 1)

        game.tick(OFFLINE_CAP)

        self.assertEqual(player["level"], 40)
        self.assertEqual(player["xp"], 0.0)

        loaded = Game.from_dict(json.loads(json.dumps(game.to_dict())))

        self.assertEqual(loaded.players[0]["level_cap"], 15)


# ======================================================
# MIGRACIÓN V5
# ======================================================

class MigrateV5Tests(unittest.TestCase):

    def v4_data(self):

        game = market_game(rng=random.Random(4))

        game.buy_player(game.market[0]["id"])

        data = json.loads(json.dumps(as_v5(game.to_dict())))

        for group in ("players", "bench"):
            for player in data[group]:
                del player["level_cap"]

        data["version"] = 4

        return data

    def test_migrate_v4(self):

        data = self.v4_data()
        before = json.dumps(data, sort_keys=True)

        migrated = migrate_save(data)

        self.assertEqual(json.dumps(data, sort_keys=True), before)
        self.assertEqual(migrated["version"], SAVE_VERSION)
        self.assertEqual(len(migrated["bench"]), 1)

        for player in migrated["players"] + migrated["bench"]:
            self.assertEqual(
                player["level_cap"],
                level_cap_for(player["talent"], player["level"])
            )
            self.assertGreater(player["level_cap"], player["level"])

    def test_v1_chains_to_v5(self):

        game = Game.from_dict(SaveV2Tests().v1_data())

        for player in game.all_players():
            self.assertIn("level_cap", player)

        self.assertEqual(game.to_dict()["version"], SAVE_VERSION)

    def test_roundtrip_v5(self):

        game = market_game(coins=5000, rng=random.Random(8))

        game.buy_player(game.market[0]["id"])

        youth = make_youth(game, talent=1.2, level=7)

        game.promote_youth(youth["id"])

        data = json.loads(json.dumps(game.to_dict()))
        loaded = Game.from_dict(data)

        self.assertEqual(
            json.dumps(game.get_state(10.0), sort_keys=True),
            json.dumps(loaded.get_state(10.0), sort_keys=True)
        )

    def test_real_shapes(self):

        self.assertEqual(level_cap_for(1.378, 18), 44)
        self.assertEqual(level_cap_for(1.086, 16), 27)


# ==========================================================
# FUERZA DEL EQUIPO Y BALANCE DE LIGA
# ==========================================================

class TeamPowerTests(unittest.TestCase):

    def test_strength_is_average_overall(self):
        import game as game_module
        # La química (v41) suma ataque y defensa: acá se mide sin ella
        self.addCleanup(setattr, game_module, "CHEMISTRY_CAP",
                        game_module.CHEMISTRY_CAP)
        game_module.CHEMISTRY_CAP = 0
        game = game_module.Game(rng=random.Random(3))
        for index, player in enumerate(game.players):
            player["level"] = 5 + index * 3
        overalls = [game.player_stats(p)["overall"] for p in game.players]
        power = game.team_power()
        self.assertAlmostEqual(power["strength"], sum(overalls) / 11, places=6)
        self.assertAlmostEqual(
            (power["offense"] + power["defense"]) / 2,
            power["strength"],
            places=6
        )

    def test_strength_not_below_every_player(self):
        import game as game_module
        game = game_module.Game(rng=random.Random(4))
        overalls = [game.player_stats(p)["overall"] for p in game.players]
        self.assertGreaterEqual(game.team_power()["strength"], min(overalls))

    def test_rival_spread_caps_top_rival(self):
        import game as game_module
        game = game_module.Game(rng=random.Random(5))
        base = game_module.base_strength(game.division, game.top_seasons)
        top = max(
            t["strength"] for t in game.league["teams"] if not t["is_player"]
        )
        self.assertLessEqual(
            top, base * game_module.RIVAL_SPREAD_MAX * 1.05 + 1e-9
        )


# ==========================================================
# PREMIO SEGUN GOLES
# ==========================================================

class GoalBonusTests(unittest.TestCase):

    def test_bigger_win_pays_more(self):
        import game as gm
        big = gm.match_reward("win", 8) + gm.goal_bonus(6, 2, 8)
        small = gm.match_reward("win", 8) + gm.goal_bonus(1, 0, 8)
        self.assertEqual(small, 75)
        self.assertEqual(big, 140)
        self.assertGreater(big, small)

    def test_goal_bonus_values(self):
        import game as gm
        self.assertEqual(gm.goal_bonus(0, 0, 8), 0)
        self.assertEqual(gm.goal_bonus(2, 2, 8), 20)
        self.assertEqual(gm.goal_bonus(1, 3, 8), 10)
        self.assertEqual(gm.goal_bonus(90, 0, 8), gm.goal_bonus(8, 0, 8))
        self.assertEqual(gm.goal_bonus(1, 0, 6), round(15 * 1.6 ** 2))

    def test_round_reward_includes_goal_bonus(self):
        import game as gm
        game = gm.Game(rng=random.Random(7))
        coins = game.coins
        game.play_round(0.0)
        match = game.last_match
        self.assertEqual(
            match["reward"], match["base_reward"] + match["goal_bonus"]
        )
        self.assertEqual(game.coins, coins + match["reward"])
        mine = (
            match["home_goals"] if match["player_is_home"]
            else match["away_goals"]
        )
        theirs = (
            match["away_goals"] if match["player_is_home"]
            else match["home_goals"]
        )
        self.assertEqual(
            match["goal_bonus"], gm.goal_bonus(mine, theirs, game.division)
        )


# ==========================================================
# CLUBES POR DIVISIÓN
# ==========================================================

class DivisionClubsTests(unittest.TestCase):

    def test_pools_have_same_shape(self):
        from names import DIVISION_CLUBS
        for division in range(1, LOWEST_DIVISION + 1):
            self.assertEqual(len(DIVISION_CLUBS[division]["prefixes"]), 8)
            self.assertEqual(len(DIVISION_CLUBS[division]["places"]), 16)
            self.assertEqual(len(set(DIVISION_CLUBS[division]["places"])), 16)

    def test_rivals_use_division_pool(self):
        import game as gm
        from names import DIVISION_CLUBS
        for division in range(1, LOWEST_DIVISION + 1):
            game = gm.Game(rng=random.Random(division))
            game.club["country"] = "BO"
            game.division = division
            game.start_season()
            places = DIVISION_CLUBS[division]["places"]
            if division < 5:
                continue
            for team in game.league["teams"]:
                # El clásico te sigue de categoría con su nombre de siempre
                if team["is_player"] or team.get("classic"):
                    continue
                self.assertTrue(
                    any(team["name"].endswith(place) for place in places),
                    team["name"]
                )


# ==========================================================
# DIVISIONES Y ESCALADO (v6)
# ==========================================================

class RealClubsTests(unittest.TestCase):

    def test_new_countries_and_flags(self):
        import game as gm
        for code in (
            "ENG", "SCO", "WAL", "CN", "RU", "US", "CA", "AU", "KR", "SA",
            "QA", "IR", "IN", "TR", "GR", "HR", "RS", "PL", "UA", "CH", "AT",
            "CZ", "DK", "SE", "NO", "FI", "MA", "EG", "DZ", "TN", "SN", "GH",
            "CM", "CI", "ZA", "AR", "UY", "JP"
        ):
            self.assertIn(code, gm.COUNTRY_CODES)
        self.assertGreaterEqual(len(gm.COUNTRIES), 50)
        kinds = {"cross", "saltire", "canton", "star", "crescent", "disc",
                 "rect", "poly", "jack"}
        for code, name, flag in gm.COUNTRIES:
            self.assertIn(flag["dir"], ("h", "v"))
            self.assertTrue(flag["stripes"])
            for shape in flag.get("shapes", []):
                self.assertIn(shape["t"], kinds)
                self.assertTrue(shape.get("color") or shape["t"] == "jack")

    def test_club_data_shape(self):
        import clubs
        for country, tiers in clubs.NATIONAL_LEAGUES.items():
            for division, tier in tiers.items():
                names = [c.lower() for c in tier["clubs"]]
                self.assertGreaterEqual(len(names), 10, (country, division))
                self.assertEqual(len(names), len(set(names)))
        for continent in clubs.CONTINENT_NAMES:
            for division in (3, 4):
                names = clubs.CONTINENTAL_CLUBS[continent][division]
                self.assertGreaterEqual(len(names), 10)
                self.assertEqual(len(names), len(set(names)))
        for code in __import__("game").COUNTRY_CODES:
            self.assertIn(code, clubs.COUNTRY_CONTINENT)

    def test_uruguay_primera_uses_real_clubs(self):
        import clubs
        game = Game(rng=random.Random(5), club_name="Mi Club")
        game.club["country"] = "UY"
        game.division = 5
        game.start_season()
        # El clásico todavía sin jugar se vuelve a elegir con el país nuevo
        self.assertIn(
            game.classic["name"],
            __import__("clubs").NATIONAL_LEAGUES["UY"][5]["clubs"]
        )
        rivals = [
            t["name"] for t in game.league["teams"] if not t["is_player"]
        ]
        pool = clubs.NATIONAL_LEAGUES["UY"][5]["clubs"]
        self.assertEqual(len(rivals), 7)
        self.assertEqual(len(set(rivals)), 7)
        for name in rivals:
            self.assertIn(name, pool)
            self.assertNotEqual(name.lower(), "mi club")
        self.assertIn(
            "Primera División", game.get_state(1000.0)["division_name"]
        )
        self.assertIn("Uruguay", game.get_state(1000.0)["division_name"])

    def test_country_without_data_falls_back(self):
        game = Game(rng=random.Random(5))
        game.club["country"] = "BO"
        game.division = 7
        game.start_season()
        self.assertEqual(
            game.get_state(1000.0)["division_name"], "Liga Barrial"
        )
        from names import DIVISION_CLUBS
        places = DIVISION_CLUBS[7]["places"]
        for team in game.league["teams"][1:]:
            if not team.get("classic"):
                self.assertTrue(any(team["name"].endswith(p) for p in places))

    def test_old_save_keeps_current_season(self):
        game = Game(rng=random.Random(5))
        data = game.to_dict()
        data["league"].pop("label", None)
        loaded = Game.from_dict(data)
        self.assertEqual(
            [t["name"] for t in loaded.league["teams"]],
            [t["name"] for t in game.league["teams"]]
        )


class ScriptedRandom:
    """Devuelve valores en orden; si se pide de más, falla."""

    def __init__(self, values):
        self.values = list(values)
        self.calls = 0

    def random(self):
        self.calls += 1
        return self.values.pop(0)

    def randint(self, a, b):
        return a


class DivisionScaleTests(unittest.TestCase):

    def test_eight_divisions(self):

        self.assertEqual(LOWEST_DIVISION, 8)
        self.assertEqual(sorted(DIVISION_NAMES), list(range(1, 9)))
        self.assertEqual(sorted(CUP_NAMES), list(range(1, 9)))
        self.assertEqual(DIVISION_NAMES[8], "Liga del Baldío")
        self.assertEqual(DIVISION_NAMES[6], "Liga Regional")
        self.assertEqual(DIVISION_NAMES[4], "Liga de Oro")
        self.assertEqual(DIVISION_NAMES[1], "Liga Eterna")

    def test_original_names(self):

        banned = ("libertadores", "champions", "copa de oro", "mundial")

        for name in list(DIVISION_NAMES.values()) + list(CUP_NAMES.values()):
            for word in banned:
                self.assertNotIn(word, name.lower())

        self.assertEqual(len(set(CUP_NAMES.values())), 8)

    def test_base_strengths(self):

        self.assertEqual(
            [round(base_strength(d), 1) for d in range(8, 0, -1)],
            [9.0, 14.4, 23.0, 36.9, 59.0, 71.4, 86.4, 104.5]
        )

    def test_top_seasons_bonus_and_cap(self):

        base = base_strength(1)

        self.assertAlmostEqual(base_strength(1, 5), base * 1.10)
        self.assertAlmostEqual(
            base_strength(1, TOP_SEASON_CAP), base * 1.20
        )
        self.assertEqual(
            base_strength(1, TOP_SEASON_CAP), base_strength(1, 500)
        )

    def test_top_seasons_only_count_in_division_one(self):

        game = Game(rng=random.Random(1))
        game.division = 4
        game.start_season()
        game.league["finished"] = True
        game.season_result = {
            "position": 1, "outcome": "ascenso", "prize": 0,
            "new_division": 3, "champion": True
        }

        game.next_season()

        self.assertEqual(game.division, 3)
        self.assertEqual(game.top_seasons, 0)

    def test_scaled_tables(self):

        divisions = range(8, 0, -1)

        self.assertEqual(
            [match_reward("win", d) for d in divisions],
            [60, 96, 154, 246, 393, 629, 1007, 1611]
        )
        self.assertEqual(
            [season_prize(1, d) for d in divisions],
            [200, 320, 512, 819, 1311, 2097, 3355, 5369]
        )
        self.assertEqual(
            [cup_prize(2, True, d) for d in (8, 1)], [250, 6711]
        )
        self.assertEqual(
            [stadium_income(1, d) for d in (8, 4)],
            [0.02, 0.02 * 1.6 ** 4]
        )

    def test_idle_xp(self):

        self.assertEqual(idle_xp_per_sec(8), 1.0)
        self.assertEqual(idle_xp_per_sec(4), 3.0)
        self.assertEqual(idle_xp_per_sec(1), 4.5)

    def test_odds_sum_to_one(self):

        for division in range(1, 9):
            self.assertAlmostEqual(sum(MARKET_ODDS[division]), 1.0)
            self.assertAlmostEqual(sum(YOUTH_ODDS[division]), 1.0)

    def test_new_pools(self):

        for division in (1, 2, 3):
            self.assertEqual(len(DIVISION_CLUBS[division]["prefixes"]), 8)
            self.assertEqual(len(DIVISION_CLUBS[division]["places"]), 16)

        self.assertIn("Puerto Albatros", DIVISION_CLUBS[3]["places"])
        self.assertIn("Atlantia", DIVISION_CLUBS[2]["places"])
        self.assertIn("Lunaplena", DIVISION_CLUBS[1]["places"])

    def test_every_division_starts_a_season(self):

        for division in range(1, 9):

            game = Game(rng=random.Random(division))
            game.division = division
            game.start_season()

            self.assertEqual(len(game.league["teams"]), 8)
            self.assertEqual(game.cup["name"], CUP_NAMES[division])
            self.assertTrue(game.get_state(0.0)["cup"])


# ==========================================================
# TÍTULOS (v6)
# ==========================================================

def force_position(game, position):
    """Deja a tu club en el puesto pedido y cierra la temporada."""

    for team in game.league["teams"]:
        team["pts"] = 0

    game.league["teams"][0]["pts"] = 100 - position

    others = [t for t in game.league["teams"] if not t["is_player"]]

    for index, team in enumerate(others):
        team["pts"] = 100 - index if index < position - 1 else 10

    game.league["round"] = len(game.league["fixture"])
    game.finish_season()


class TrophyTests(unittest.TestCase):

    def test_first_in_lowest_division_wins_a_trophy(self):

        game = Game(rng=random.Random(1))

        force_position(game, 1)

        self.assertEqual(game.season_result["outcome"], "ascenso")
        self.assertTrue(game.season_result["champion"])
        self.assertEqual(game.titles, 1)
        self.assertEqual(game.trophies, [{
            "kind": "league", "division": 8,
            "name": "Liga del Baldío", "season": 1
        }])
        self.assertEqual(
            game.messages[-1],
            "¡Campeones de la Liga del Baldío! (temporada 1)"
        )

    def test_second_place_has_no_trophy(self):

        game = Game(rng=random.Random(1))

        force_position(game, 2)

        self.assertEqual(game.season_result["outcome"], "ascenso")
        self.assertFalse(game.season_result["champion"])
        self.assertEqual(game.titles, 0)
        self.assertEqual(game.trophies, [])

    def test_top_division_is_champion(self):

        game = Game(rng=random.Random(1))
        game.division = 1
        game.start_season()

        force_position(game, 1)

        self.assertEqual(game.season_result["outcome"], "campeon")
        self.assertEqual(game.trophies[0]["name"], "Liga Eterna")
        self.assertEqual(game.titles, 1)

    def test_titles_equal_trophies(self):

        game = cup_game(FixedRandom(0.99), league_round=11)

        force_position(game, 1)

        for now in (100.0, 200.0, 300.0):
            game.play_cup(now)

        state = game.get_state(0.0)

        self.assertEqual(game.titles, len(game.trophies))
        self.assertEqual(game.titles, 2)
        self.assertEqual(state["league_titles"], 1)
        self.assertEqual(state["cup_titles"], 1)

    def test_shelf_shape(self):

        game = Game(rng=random.Random(1))

        shelf = game.get_state(0.0)["trophies"]["shelf"]

        self.assertEqual(len(shelf), 16)

        for entry in shelf:
            self.assertEqual(
                set(entry),
                {"kind", "division", "name", "count", "last_season"}
            )
            self.assertEqual(entry["count"], 0)
            self.assertIsNone(entry["last_season"])

        self.assertEqual(shelf[0]["name"], "Liga del Baldío")
        self.assertEqual(shelf[1]["name"], "Copa del Potrero")
        self.assertEqual(shelf[-1]["name"], "Copa Eterna")

    def test_shelf_counts_and_recent(self):

        game = Game(rng=random.Random(1))

        for season in range(1, 13):
            game.season = season
            game.award_trophy("league")

        game.award_trophy("cup")

        state = game.get_state(0.0)["trophies"]
        baldio = state["shelf"][0]

        self.assertEqual(baldio["count"], 12)
        self.assertEqual(baldio["last_season"], 12)
        self.assertEqual(state["shelf"][1]["count"], 1)
        self.assertEqual(len(state["recent"]), 10)
        self.assertEqual(state["recent"][0]["kind"], "cup")


# ==========================================================
# COPA (v6)
# ==========================================================

def set_cup_ties(game, player_home=True):
    """Llaves fijas: (0,1) (2,3) (4,5) (6,7), con vos de local o visitante."""

    first = new_cup_tie(0, 1) if player_home else new_cup_tie(1, 0)

    game.cup["rounds"] = [[
        first, new_cup_tie(2, 3), new_cup_tie(4, 5), new_cup_tie(6, 7)
    ]]
    game.cup["stage"] = 0
    game.cup["status"] = "alive"
    game.cup["champion"] = None


def cup_game(rng, player_home=True, league_round=11):

    game = Game(rng=rng)
    game.tick(0)
    set_cup_ties(game, player_home)
    game.league["round"] = league_round

    # Premios simples: el clásico (paga doble) es un rival que nunca
    # te toca en estas llaves
    for team in game.league["teams"]:
        team.pop("classic", None)

    last = game.team_by_id(7)

    last["classic"] = True
    game.classic["name"] = last["name"]

    return game


class CupDrawTests(unittest.TestCase):

    def test_draw_is_stable_permutation(self):

        order = cup_draw(3, 6)

        self.assertEqual(sorted(order), list(range(8)))
        self.assertEqual(order, cup_draw(3, 6))
        self.assertNotEqual(order, cup_draw(4, 6))

    def test_start_cup_does_not_use_game_rng(self):

        game = Game(rng=random.Random(9))

        state = game.rng.getstate()

        game.start_cup()

        self.assertEqual(game.rng.getstate(), state)

    def test_start_cup_shape(self):

        game = Game(rng=random.Random(9))
        cup = game.cup

        self.assertEqual(cup["status"], "alive")
        self.assertEqual(cup["stage"], 0)
        self.assertEqual(cup["name"], "Copa del Potrero")
        self.assertEqual(len(cup["rounds"]), 1)

        ids = []

        for tie in cup["rounds"][0]:
            ids += [tie["home"], tie["away"]]
            self.assertIsNone(tie["winner"])

        self.assertEqual(sorted(ids), list(range(8)))

        order = cup_draw(1, 8)

        self.assertEqual(
            [(t["home"], t["away"]) for t in cup["rounds"][0]],
            [(order[0], order[1]), (order[2], order[3]),
             (order[4], order[5]), (order[6], order[7])]
        )


class CupPlayTests(unittest.TestCase):

    def test_locked_until_round_three(self):

        game = cup_game(FixedRandom(0.99), league_round=2)

        self.assertFalse(game.cup_unlocked())
        self.assertFalse(game.play_cup(100.0))
        self.assertEqual(
            game.messages[-1],
            "La Cuartos de final se habilita tras la fecha 3."
        )

        game.league["round"] = 3

        self.assertTrue(game.cup_unlocked())
        self.assertTrue(game.play_cup(100.0))

    def test_unlock_rounds(self):

        game = cup_game(FixedRandom(0.99), league_round=3)

        self.assertTrue(game.play_cup(100.0))
        self.assertFalse(game.cup_unlocked())

        game.league["round"] = 6
        self.assertFalse(game.cup_unlocked())

        game.league["round"] = 7
        self.assertTrue(game.cup_unlocked())

        self.assertTrue(game.play_cup(200.0))

        game.league["round"] = 10
        self.assertFalse(game.cup_unlocked())

        game.league["round"] = 11
        self.assertTrue(game.cup_unlocked())

    def test_shares_cooldown_with_league(self):

        game = cup_game(FixedRandom(0.99), league_round=3)

        self.assertTrue(game.play_cup(100.0))
        self.assertFalse(game.play_round(100.0 + MATCH_COOLDOWN / 2))
        self.assertFalse(game.play_cup(100.0 + MATCH_COOLDOWN / 2))
        self.assertEqual(game.next_match_at, 100.0 + MATCH_COOLDOWN)

        game.league["round"] = 7
        game.next_match_at = 0.0

        self.assertTrue(game.play_round(1000.0))
        self.assertFalse(game.play_cup(1000.0 + MATCH_COOLDOWN / 2))
        self.assertTrue(game.play_cup(1000.0 + MATCH_COOLDOWN))

    def test_play_round_does_not_touch_cup(self):

        game = Game(rng=random.Random(3))

        before = json.dumps(game.cup, sort_keys=True)

        play_season(game)

        self.assertEqual(json.dumps(game.cup, sort_keys=True), before)
        self.assertEqual(game.cup["status"], "alive")

    def test_shootout_with_no_goals_goes_to_home(self):

        game = Game(rng=FixedRandom(0.99))

        home = game.league["teams"][1]
        away = game.league["teams"][0]

        result = game.simulate_shootout(home, away, False)

        self.assertEqual((result["home"], result["away"]), (0, 0))
        self.assertEqual(result["winner"], "home")

    def test_shootout_with_all_goals_goes_to_home(self):

        game = Game(rng=FixedRandom(0.0))

        home = game.league["teams"][0]
        away = game.league["teams"][1]

        result = game.simulate_shootout(home, away, True)

        self.assertEqual(
            (result["home"], result["away"]),
            (5 + PENALTY_SUDDEN_MAX, 5 + PENALTY_SUDDEN_MAX)
        )
        self.assertEqual(result["winner"], "home")
        self.assertEqual(len(result["events"]), 2 * (5 + PENALTY_SUDDEN_MAX))

    def test_shootout_takers_go_back_to_front(self):

        game = Game(rng=FixedRandom(0.0))

        result = game.simulate_shootout(
            game.league["teams"][0], game.league["teams"][1], True
        )

        takers = [e["taker"] for e in result["events"] if e["is_player"]]

        self.assertEqual(takers[0], game.players[-1]["name"])
        self.assertEqual(takers[1], game.players[-2]["name"])
        self.assertEqual(takers[10], game.players[0]["name"])

    def test_shootout_five_pairs_always_complete(self):

        game = Game(rng=FixedRandom(0.5))
        game.rng = ScriptedRandom([0.0, 0.99] * 5)

        result = game.simulate_shootout(
            game.league["teams"][0], game.league["teams"][1], False
        )

        self.assertEqual(game.rng.calls, 10)
        self.assertEqual((result["home"], result["away"]), (5, 0))
        self.assertEqual(result["winner"], "home")

    def test_shootout_sudden_death(self):

        # 3-3 tras los 5 pares y en la muerte súbita gana el visitante
        values = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.99, 0.99, 0.99, 0.99]
        values += [0.99, 0.0]

        game = Game(rng=FixedRandom(0.5))
        game.rng = ScriptedRandom(values)

        result = game.simulate_shootout(
            game.league["teams"][0], game.league["teams"][1], False
        )

        self.assertEqual((result["home"], result["away"]), (3, 4))
        self.assertEqual(result["winner"], "away")
        self.assertEqual(game.rng.calls, 12)

    def test_eliminated_on_penalties_completes_bracket(self):

        game = cup_game(FixedRandom(0.99), player_home=False, league_round=3)

        coins = game.coins

        self.assertTrue(game.play_cup(100.0))

        cup = game.cup
        match = game.last_match

        self.assertEqual(cup["status"], "eliminated")
        self.assertEqual(cup["stage"], 3)
        self.assertEqual(len(cup["rounds"]), 3)
        self.assertIsNotNone(cup["champion"])
        self.assertNotEqual(cup["champion"], 0)
        self.assertEqual(cup["rounds"][2][0]["winner"], cup["champion"])

        for ties in cup["rounds"]:
            for tie in ties:
                self.assertIsNotNone(tie["winner"])

        self.assertEqual(match["competition"], "cup")
        self.assertEqual(match["cup_name"], "Copa del Potrero")
        self.assertEqual(match["stage"], 0)
        self.assertEqual(match["stage_name"], "Cuartos de final")
        self.assertEqual(match["result"], "loss")
        self.assertFalse(match["advanced"])
        self.assertEqual(match["penalties"], [0, 0])
        self.assertFalse(match["player_is_home"])
        self.assertEqual(match["reward"], CUP_LOSS_PRIZE)
        self.assertEqual(game.coins, coins + CUP_LOSS_PRIZE)
        self.assertEqual(len(match["penalty_events"]), 30)
        self.assertEqual(game.trophies, [])
        self.assertFalse(game.play_cup(1000.0))

    def test_champion_collects_prizes_and_trophy(self):

        game = cup_game(FixedRandom(0.99), league_round=11)

        coins = game.coins
        now = 100.0

        for stage in range(3):
            self.assertTrue(game.play_cup(now))
            self.assertEqual(game.last_match["stage"], stage)
            self.assertEqual(game.last_match["result"], "win")
            now += MATCH_COOLDOWN

        cup = game.cup

        self.assertEqual(cup["status"], "champion")
        self.assertEqual(cup["champion"], 0)
        self.assertEqual(game.coins, coins + sum(CUP_WIN_PRIZE))
        self.assertEqual(game.trophies, [{
            "kind": "cup", "division": 8,
            "name": "Copa del Potrero", "season": 1
        }])
        self.assertEqual(game.titles, 1)
        self.assertEqual(
            game.messages[-1],
            "¡Campeones de la Copa del Potrero! (temporada 1)"
        )
        self.assertFalse(game.play_cup(now + 100))

    def test_win_pays_goal_bonus_on_top(self):

        game = cup_game(FixedRandom(0.0), league_round=3)

        game.play_cup(100.0)

        match = game.last_match

        self.assertEqual(match["goal_bonus"], goal_bonus(90, 90, 8))
        self.assertEqual(
            match["reward"], cup_prize(0, True, 8) + match["goal_bonus"]
        )
        self.assertEqual(match["penalties"], [15, 15])

    def test_prizes_scale_by_division(self):

        game = Game(rng=FixedRandom(0.99))
        game.division = 1
        game.start_season()
        set_cup_ties(game)
        game.league["round"] = 3

        coins = game.coins

        game.play_cup(100.0)

        self.assertEqual(game.coins, coins + 1342)
        self.assertEqual(game.cup["name"], "Copa Eterna")

    def test_abandoned_on_next_season(self):

        game = Game(rng=random.Random(2))

        play_season(game)

        old = game.cup

        self.assertEqual(old["status"], "alive")

        coins = game.coins

        self.assertTrue(game.next_season())

        self.assertEqual(old["status"], "abandoned")
        self.assertEqual(game.coins, coins)
        self.assertIsNot(game.cup, old)
        self.assertEqual(game.cup["season"], 2)
        self.assertEqual(game.cup["status"], "alive")

    def test_playable_with_finished_league(self):

        game = Game(rng=random.Random(2))

        now = play_season(game)

        self.assertTrue(game.league["finished"])
        self.assertTrue(game.play_cup(now + 100))
        self.assertGreaterEqual(game.cup["stage"], 1)

    def test_cup_matches_count_for_waits(self):

        game = cup_game(FixedRandom(0.99), league_round=3)

        game.coins = 5000
        game.start_search("DEF")
        game.send_scout("asia", None)

        left = game.market_matches_left

        game.play_cup(100.0)

        self.assertEqual(game.market_matches_left, left - 1)
        self.assertEqual(game.searches[0]["matches_left"], 5)
        self.assertEqual(game.missions[0]["matches_left"], 13)

    def test_league_matches_count_for_waits(self):

        game = Game(rng=random.Random(5))
        game.tick(0)

        game.coins = 5000
        game.start_search("DEF")
        game.send_scout("asia", None)

        game.play_round(100.0)

        self.assertEqual(game.market_matches_left, MARKET_REFRESH_MATCHES - 1)
        self.assertEqual(game.searches[0]["matches_left"], 5)
        self.assertEqual(game.missions[0]["matches_left"], 13)

    def test_same_seed_same_cup(self):

        a = cup_game(random.Random(11), league_round=11)
        b = cup_game(random.Random(11), league_round=11)

        for game in (a, b):
            game.play_cup(100.0)
            game.play_cup(200.0)

        self.assertEqual(
            json.dumps(a.cup, sort_keys=True),
            json.dumps(b.cup, sort_keys=True)
        )

    def test_roundtrip_midway(self):

        game = cup_game(FixedRandom(0.99), league_round=11)

        game.play_cup(100.0)

        loaded = Game.from_dict(json.loads(json.dumps(game.to_dict())))

        self.assertEqual(
            json.dumps(game.get_state(110.0), sort_keys=True),
            json.dumps(loaded.get_state(110.0), sort_keys=True)
        )
        self.assertEqual(loaded.cup["stage"], 1)

    def test_cup_view_shape(self):

        game = cup_game(FixedRandom(0.99), league_round=3)

        view = game.get_state(0.0)["cup"]

        self.assertEqual(view["status"], "alive")
        self.assertEqual(view["stage_name"], "Cuartos de final")
        self.assertEqual(view["unlock_round"], 3)
        self.assertTrue(view["available"])
        self.assertIsNone(view["champion_name"])
        self.assertEqual([len(r) for r in view["rounds"]], [4, 2, 1])
        self.assertEqual(view["prizes"]["win"], list(CUP_WIN_PRIZE))
        self.assertEqual(view["prizes"]["loss"], CUP_LOSS_PRIZE)
        self.assertTrue(view["next_match"]["player_is_home"])
        self.assertEqual(view["next_match"]["prize"], CUP_WIN_PRIZE[0])

        self.assertTrue(view["rounds"][0][0]["has_player"])
        self.assertIsNone(view["rounds"][1][0]["home"])
        self.assertIsNone(view["rounds"][2][0]["winner"])

        game.play_cup(100.0)

        view = game.get_state(200.0)["cup"]

        self.assertEqual(view["stage_name"], "Semifinal")
        self.assertEqual(view["unlock_round"], 7)
        self.assertFalse(view["available"])
        self.assertIsNotNone(view["rounds"][0][0]["winner"])
        self.assertIsNotNone(view["rounds"][1][0]["home"])

    def test_finished_cup_view(self):

        game = cup_game(FixedRandom(0.99), player_home=False, league_round=3)

        game.play_cup(100.0)

        view = game.get_state(200.0)["cup"]

        self.assertEqual(view["status"], "eliminated")
        self.assertEqual(view["exit_stage_name"], "Cuartos de final")
        self.assertIsNone(view["next_match"])
        self.assertIsNone(view["unlock_round"])
        self.assertIsNotNone(view["champion_name"])


# ==========================================================
# ESPERAS EN PARTIDOS (v6)
# ==========================================================

class WaitTests(unittest.TestCase):

    def test_state_keys(self):

        game = market_game()

        market = game.get_state(0.0)["market"]

        self.assertEqual(market["refresh_matches"], MARKET_REFRESH_MATCHES)
        self.assertEqual(market["refresh_total"], MARKET_REFRESH_MATCHES)
        self.assertEqual(market["search_matches"], MARKET_SEARCH_MATCHES)
        self.assertEqual(market["freeze_slots"], MARKET_FREEZE_SLOTS)
        self.assertEqual(market["frozen_count"], 0)

        for old in ("refresh_in", "refresh_seconds", "search_seconds"):
            self.assertNotIn(old, market)

    def test_order_market_searches_missions(self):

        calls = []

        game = market_game()
        game.start_search("DEF")
        game.send_scout("asia", None)
        game.market_matches_left = 1

        def fake_refresh():
            calls.append("market")
            game.market_matches_left = 12

        game.refresh_market = fake_refresh
        game.resolve_searches = lambda: calls.append("searches") or 0
        game.resolve_missions = lambda: calls.append("missions") or []

        game.after_match()

        self.assertEqual(calls, ["market", "searches", "missions"])

    def test_after_match_counts_down(self):

        game = market_game()

        game.start_search("DEF")
        game.send_scout("asia", None)

        advance(game, 3)

        self.assertEqual(game.market_matches_left, MARKET_REFRESH_MATCHES - 3)
        self.assertEqual(game.searches[0]["matches_left"], 3)
        self.assertEqual(game.missions[0]["matches_left"], 11)

    def test_done_search_does_not_count(self):

        game = market_game()

        game.start_search("DEF")
        advance(game, MARKET_SEARCH_MATCHES)
        advance(game, 3)

        self.assertTrue(game.searches[0]["done"])
        self.assertEqual(game.searches[0]["matches_left"], 0)

    def test_tick_resolves_expired_waits(self):

        game = market_game()

        game.send_scout("asia", None)
        game.missions[0]["matches_left"] = 0
        game.market_matches_left = 0
        old_ids = [o["id"] for o in game.market]

        game.tick(10.0)

        self.assertEqual(len(game.academy), 1)
        self.assertFalse(set(old_ids) & {o["id"] for o in game.market})

    def test_offline_report_has_no_youths_or_searches(self):

        game = market_game()

        game.tick(5000.0)

        self.assertNotIn("youths", game.offline_report)
        self.assertNotIn("searches", game.offline_report)

    def test_after_match_is_last_in_play_round(self):

        game = Game(rng=random.Random(5))
        game.tick(0)

        game.market_matches_left = 1

        game.play_round(100.0)

        self.assertEqual(game.market_matches_left, MARKET_REFRESH_MATCHES)
        self.assertEqual(game.league["round"], 1)


# ==========================================================
# CONGELAR OFERTAS (v6)
# ==========================================================

class FreezeTests(unittest.TestCase):

    def test_offers_start_unfrozen(self):

        game = market_game()

        self.assertTrue(all(o["frozen"] is False for o in game.market))

    def test_limit_is_three(self):

        game = market_game()

        for offer in game.market[:3]:
            self.assertTrue(game.set_offer_frozen(offer["id"], True))

        self.assertFalse(game.set_offer_frozen(game.market[3]["id"], True))
        self.assertEqual(game.messages[-1], "Ya tenés 3 jugadores congelados.")
        self.assertEqual(game.frozen_count(), 3)

    def test_idempotent(self):

        game = market_game()

        offer = game.market[0]

        self.assertTrue(game.set_offer_frozen(offer["id"], True))
        self.assertTrue(game.set_offer_frozen(offer["id"], True))
        self.assertEqual(game.frozen_count(), 1)
        self.assertTrue(game.set_offer_frozen(offer["id"], False))
        self.assertTrue(game.set_offer_frozen(offer["id"], False))
        self.assertEqual(game.frozen_count(), 0)

    def test_missing_offer(self):

        game = market_game()

        self.assertFalse(game.set_offer_frozen(9999, True))
        self.assertEqual(game.messages[-1], "Esa oferta ya no está.")

    def test_no_rng(self):

        game = market_game(rng=random.Random(3))

        state = game.rng.getstate()

        game.set_offer_frozen(game.market[0]["id"], True)
        game.set_offer_frozen(game.market[0]["id"], False)

        self.assertEqual(game.rng.getstate(), state)

    def test_frozen_survive_refresh_in_order(self):

        a = market_game(rng=random.Random(5))
        b = market_game(rng=random.Random(5))

        kept = [a.market[1], a.market[3]]

        for offer in kept:
            a.set_offer_frozen(offer["id"], True)

        a.refresh_market()

        # La gemela genera solo los lugares libres
        fresh = [b.generate_offer() for _ in range(MARKET_SIZE - 2)]

        self.assertEqual(
            [o["id"] for o in a.market[:2]], [o["id"] for o in kept]
        )
        self.assertEqual(len(a.market), MARKET_SIZE)
        self.assertEqual(a.market[2:], fresh)
        self.assertEqual(a.market_matches_left, MARKET_REFRESH_MATCHES)

    def test_no_frozen_keeps_old_sequence(self):

        a = market_game(rng=random.Random(5))
        b = market_game(rng=random.Random(5))

        a.refresh_market()

        expected = [b.generate_offer() for _ in range(MARKET_SIZE)]

        self.assertEqual(a.market, expected)

    def test_price_is_fixed(self):

        game = market_game()

        offer = game.market[0]
        price = offer["price"]

        game.set_offer_frozen(offer["id"], True)

        for player in game.players:
            player["level"] = 30

        game.refresh_market()

        self.assertEqual(game.market[0]["id"], offer["id"])
        self.assertEqual(game.market[0]["price"], price)

    def test_buying_releases_slot(self):

        game = market_game()

        offer = game.market[0]

        game.set_offer_frozen(offer["id"], True)

        self.assertEqual(game.frozen_count(), 1)
        self.assertTrue(game.buy_player(offer["id"]))
        self.assertEqual(game.frozen_count(), 0)
        self.assertEqual(len(game.bench), 1)

    def test_counts_search_offers_and_blocks_clear(self):

        game = market_game()

        game.start_search("MED")
        advance(game, MARKET_SEARCH_MATCHES)

        search = game.searches[0]
        offer = search["offers"][0]

        self.assertTrue(game.set_offer_frozen(offer["id"], True))
        self.assertEqual(game.frozen_count(), 1)

        self.assertFalse(game.clear_search(search["id"]))
        self.assertEqual(
            game.messages[-1], "Descongelá a los jugadores primero."
        )
        self.assertEqual(len(game.searches), 1)

        game.set_offer_frozen(offer["id"], False)

        self.assertTrue(game.clear_search(search["id"]))

    def test_limit_counts_market_and_searches(self):

        game = market_game()

        game.start_search("MED")
        advance(game, MARKET_SEARCH_MATCHES)

        for offer in game.searches[0]["offers"]:
            self.assertTrue(game.set_offer_frozen(offer["id"], True))

        self.assertTrue(game.set_offer_frozen(game.market[0]["id"], True))
        self.assertFalse(game.set_offer_frozen(game.market[1]["id"], True))

    def test_division_change_respects_frozen(self):

        game = market_game(rng=random.Random(1))

        kept = game.market[0]

        game.set_offer_frozen(kept["id"], True)

        for player in game.players:
            player["level"] = 40

        play_season(game)
        game.next_season()

        self.assertEqual(game.market_matches_left, 0)

        game.tick(game.last_tick + 1)

        self.assertEqual(game.market[0]["id"], kept["id"])
        self.assertEqual(len(game.market), MARKET_SIZE)
        self.assertEqual(game.market_matches_left, MARKET_REFRESH_MATCHES)

    def test_offer_view_has_frozen(self):

        game = market_game()

        game.set_offer_frozen(game.market[0]["id"], True)

        market = game.get_state(0.0)["market"]

        self.assertTrue(market["offers"][0]["frozen"])
        self.assertFalse(market["offers"][1]["frozen"])
        self.assertEqual(market["frozen_count"], 1)


# ==========================================================
# MIGRACIÓN V5 -> V6
# ==========================================================

class MigrateV6Tests(unittest.TestCase):

    def v5_data(self):

        game = Game(rng=random.Random(6))
        game.tick(1000.0)
        game.coins = 5000

        game.start_search("DEF")
        game.start_search("MED")
        game.send_scout("sudamerica", None)
        game.send_scout("europa", None)
        game.send_scout("asia", None)

        data = json.loads(json.dumps(as_v5(game.to_dict())))

        data["division"] = 2
        data["titles"] = 2
        data["top_seasons"] = 4
        data["last_tick"] = 1000.0
        data["market_refresh_at"] = 1300.0

        # búsquedas: una a mitad de camino y otra terminada
        data["market_searches"][0]["started_at"] = 910.0
        data["market_searches"][0]["ready_at"] = 1090.0
        data["market_searches"][1]["done"] = True
        data["market_searches"][1]["ready_at"] = 900.0
        data["market_searches"][1]["offers"] = [{
            "id": 77, "name": "Prueba", "position": "MED", "talent": 1.0,
            "level": 1, "price": 90
        }]

        # misiones: a la mitad, con juvenil esperando y vencida
        missions = data["scout_missions"]

        missions[0]["started_at"] = 800.0
        missions[0]["ready_at"] = 1200.0
        missions[1]["started_at"] = 0.0
        missions[1]["ready_at"] = 900.0
        missions[1]["youth"] = {
            "id": 40, "name": "Juvenil", "position": "DEF", "talent": 1.0,
            "level": 1, "xp": 0.0, "age": 17, "region": "europa", "cost": 96
        }
        missions[2]["started_at"] = 0.0
        missions[2]["ready_at"] = 500.0

        return data

    def test_values(self):

        data = self.v5_data()
        before = json.dumps(data, sort_keys=True)

        migrated = migrate_save(data)

        self.assertEqual(json.dumps(data, sort_keys=True), before)
        self.assertEqual(migrated["version"], SAVE_VERSION)
        self.assertEqual(migrated["division"], 5)
        self.assertEqual(migrated["top_seasons"], 0)
        self.assertEqual(migrated["titles"], 2)
        self.assertEqual(migrated["trophies"], [{
            "kind": "league", "division": 4,
            "name": "Liga de Oro", "season": None
        }] * 2)
        self.assertIsNone(migrated["cup"])
        self.assertNotIn("market_refresh_at", migrated)
        self.assertEqual(migrated["market_matches_left"], 6)

        first, second = migrated["market_searches"]

        self.assertEqual(first["matches_left"], 3)
        self.assertEqual(first["matches_total"], MARKET_SEARCH_MATCHES)
        self.assertEqual(second["matches_left"], 0)
        self.assertNotIn("ready_at", first)
        self.assertNotIn("started_at", first)

        mid, waiting, expired = migrated["scout_missions"]

        self.assertEqual(mid["matches_total"], 24)
        self.assertEqual(mid["matches_left"], 12)
        self.assertEqual(waiting["matches_left"], 0)
        self.assertEqual(expired["matches_left"], 0)
        self.assertNotIn("ready_at", mid)
        self.assertNotIn("started_at", mid)

        offers = migrated["market"] + second["offers"]

        self.assertTrue(offers)
        self.assertTrue(all(o["frozen"] is False for o in offers))

    def test_division_shift_and_season_result(self):

        data = self.v5_data()
        data["season_result"] = {
            "position": 1, "outcome": "ascenso", "prize": 1,
            "new_division": 1
        }

        migrated = migrate_save(data)

        self.assertEqual(migrated["season_result"]["new_division"], 4)

    def test_game_from_v5(self):

        game = Game.from_dict(self.v5_data())

        self.assertEqual(game.division, 5)
        self.assertEqual(DIVISION_NAMES[game.division], "Liga Nacional")
        self.assertEqual(
            game.get_state(1000.0)["division_name"], "Liga Nacional"
        )
        self.assertEqual(game.titles, 2)
        self.assertEqual(len(game.trophies), 2)
        self.assertEqual(game.cup["division"], 5)
        self.assertEqual(game.cup["name"], "Copa Nacional")
        self.assertEqual(game.cup["season"], game.season)
        self.assertEqual(game.cup["status"], "alive")
        self.assertEqual(game.market_matches_left, 6)

    def test_expired_mission_arrives_on_tick(self):

        game = Game.from_dict(self.v5_data(), rng=random.Random(1))

        game.tick(1001.0)

        self.assertTrue(any(y["region"] == "asia" for y in game.academy))

    def test_last_match_gets_competition(self):

        data = self.v5_data()
        data["last_match"] = {"home": "A", "away": "B"}

        self.assertEqual(
            migrate_save(data)["last_match"]["competition"], "league"
        )

    def test_v1_chains_to_v8(self):

        game = Game.from_dict(SaveV2Tests().v1_data())

        data = game.to_dict()

        self.assertEqual(data["version"], 9)
        self.assertEqual(data["division"], 8)
        self.assertEqual(data["trophies"], [])
        self.assertIsNotNone(data["cup"])
        self.assertIn("market_matches_left", data)

    def test_future_version_rejected(self):

        data = Game(rng=random.Random(1)).to_dict()
        data["version"] = 10

        with self.assertRaises(ValueError):
            migrate_save(data)

    def test_invalid_division_rejected(self):

        for bad in (0, 9, "3", None):

            data = Game(rng=random.Random(1)).to_dict()
            data["division"] = bad

            with self.assertRaises(ValueError):
                Game.from_dict(data)

    def test_invalid_cup_rejected(self):

        game = Game(rng=random.Random(1))

        bad_cups = (
            {"status": "alive"},
            "copa",
            dict(game.cup, status="rara"),
            dict(game.cup, stage=7),
            dict(game.cup, rounds=[[1, 2, 3, 4]]),
            dict(game.cup, rounds=[]),
        )

        for bad in bad_cups:

            data = game.to_dict()
            data["cup"] = bad

            with self.assertRaises(ValueError):
                Game.from_dict(data)

    def test_roundtrip_v6(self):

        game = cup_game(FixedRandom(0.99), league_round=7)

        game.coins = 5000
        game.play_cup(100.0)
        game.award_trophy("league")
        game.start_search("ARQ")
        game.send_scout("africa", None)
        game.set_offer_frozen(game.market[0]["id"], True)

        loaded = Game.from_dict(json.loads(json.dumps(game.to_dict())))

        self.assertEqual(
            json.dumps(game.get_state(150.0), sort_keys=True),
            json.dumps(loaded.get_state(150.0), sort_keys=True)
        )

    REAL_SAVE = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "real_save_v5.json"
    )

    @unittest.skipUnless(os.path.exists(REAL_SAVE), "no hay save real v5")
    def test_real_save(self):

        with open(self.REAL_SAVE, "r", encoding="utf-8") as file:
            data = json.load(file)

        before = json.dumps(data, sort_keys=True)

        game = Game.from_dict(data)

        self.assertEqual(json.dumps(data, sort_keys=True), before)
        self.assertEqual(game.division, data["division"] + 3)
        self.assertEqual(game.season, data["season"])
        self.assertEqual(game.titles, data["titles"])
        self.assertEqual(len(game.trophies), data["titles"])
        self.assertIsNotNone(game.cup)

        for mission in game.missions:
            self.assertIn("matches_left", mission)
            self.assertNotIn("ready_at", mission)

        game.tick(game.last_tick + 60)
        game.get_state(game.last_tick)


# ======================================================
# IDENTIDAD DEL CLUB
# ======================================================

class ClubIdentityTests(unittest.TestCase):

    CREST = {
        "shape": "round", "pattern": 5, "primary": 1,
        "secondary": 4, "emblem": "star"
    }

    def make_game(self, seed=3):
        return Game(rng=random.Random(seed), now=1000.0)

    def test_defaults(self):

        game = self.make_game()

        self.assertEqual(game.club, default_club_identity())
        self.assertEqual(game.club["country"], "AR")
        self.assertIsNone(game.club["crest"])

        state = game.get_state(1000.0)

        self.assertEqual(state["club"]["country_name"], "Argentina")
        self.assertEqual(state["club"]["flag"]["dir"], "h")
        self.assertIsNone(state["club"]["crest"])
        self.assertEqual(len(state["countries"]), len(COUNTRIES))
        self.assertEqual(state["crest_options"]["colors"], 24)
        self.assertEqual(state["crest_options"]["patterns"], 35)

    def test_customize_all_fields(self):

        game = self.make_game()

        ok, message = game.customize_club({
            "name": "  Los Pibes ", "short": " lp ", "nickname": "El Ciclón",
            "stadium": "La Bombonerita", "country": "UY",
            "crest": dict(self.CREST)
        })

        self.assertTrue(ok)
        self.assertEqual(message, "Guardaste la identidad del club.")
        self.assertEqual(game.club_name, "Los Pibes")
        self.assertEqual(game.club["short"], "LP")
        self.assertEqual(game.club["nickname"], "El Ciclón")
        self.assertEqual(game.club["stadium"], "La Bombonerita")
        self.assertEqual(game.club["country"], "UY")
        self.assertEqual(game.club["crest"], self.CREST)
        self.assertEqual(game.messages[-1], message)

        ok, _ = game.customize_club({"crest": None})

        self.assertTrue(ok)
        self.assertIsNone(game.club["crest"])

    def test_invalid_changes_nothing(self):

        game = self.make_game()
        rival = game.league["teams"][1]["name"]
        before = json.dumps(game.to_dict(), sort_keys=True)

        crest = self.CREST

        cases = [
            {"country": "XX"},
            {"country": 5},
            {"short": "A!"},
            {"short": "ABCD"},
            {"name": "x" * 31},
            {"name": "   "},
            {"name": 7},
            {"name": rival.upper()},
            {"nickname": "n" * 25},
            {"stadium": "s" * 31},
            {"crest": dict(crest, primary=3, secondary=3)},
            {"crest": dict(crest, primary=True)},
            {"crest": dict(crest, pattern=35)},
            {"crest": dict(crest, shape="triangle")},
            {"crest": dict(crest, emblem="skull")},
            {"crest": dict(crest, secondary=24)},
            {"crest": "round"},
        ]

        for data in cases:

            # una parte válida no se aplica si otra falla
            data = dict(data, nickname=data.get("nickname", "Los Locos"))

            ok, message = game.customize_club(data)

            self.assertFalse(ok, data)
            self.assertTrue(message)
            self.assertEqual(
                json.dumps(game.to_dict(), sort_keys=True), before, data
            )

        ok, message = game.customize_club({"name": rival.upper()})

        self.assertEqual(message, "Ya hay un club con ese nombre en tu liga.")

        self.assertFalse(game.customize_club("hola")[0])

    def test_rename_propagates(self):

        game = self.make_game()
        old = game.club_name

        game.play_round(2000.0)

        self.assertIsNotNone(game.last_match)

        ok, _ = game.customize_club({"name": "Los Pibes"})

        self.assertTrue(ok)

        state = game.get_state(2000.0)
        names = [t["name"] for t in game.league["teams"]]
        table = [row["name"] for row in state["league"]["standings"]]

        self.assertEqual(game.league["teams"][0]["name"], "Los Pibes")
        self.assertTrue(game.league["teams"][0]["is_player"])
        self.assertEqual(game.league["teams"][0]["id"], 0)
        self.assertNotIn(old, names)
        self.assertIn("Los Pibes", table)
        self.assertNotIn(old, table)
        self.assertEqual(state["club_name"], "Los Pibes")

        match = state["league"]["next_match"]

        if match:
            self.assertIn("Los Pibes", (match["home"], match["away"]))

        last = state["last_match"]

        self.assertIn("Los Pibes", (last["home"], last["away"]))
        self.assertNotIn(old, json.dumps(state["last_round"]))
        self.assertNotIn(old, json.dumps(state["cup"]))
        self.assertIn("Los Pibes", json.dumps(state["cup"]))

    def test_rename_keeps_rng(self):

        game = self.make_game()
        twin = self.make_game()

        game.customize_club({"name": "Los Pibes", "short": "lp"})

        self.assertEqual(game.rng.random(), twin.rng.random())
        self.assertEqual(game.coins, twin.coins)
        self.assertEqual(len(game.players), 11)

    def test_roundtrip_keeps_club(self):

        game = self.make_game()

        game.customize_club({
            "short": "ab", "nickname": "Los Bichos", "stadium": "El Nido",
            "country": "BR", "crest": dict(self.CREST)
        })

        loaded = Game.from_dict(json.loads(json.dumps(game.to_dict())))

        self.assertEqual(loaded.club, game.club)
        self.assertEqual(game.to_dict()["version"], SAVE_VERSION)

    def test_old_save_without_club(self):

        data = self.make_game().to_dict()
        del data["club"]

        loaded = Game.from_dict(data)

        self.assertEqual(loaded.club, default_club_identity())

    def test_invalid_saved_club_is_sanitized(self):

        data = self.make_game().to_dict()

        data["club"] = {
            "short": "A!B", "nickname": "ok", "stadium": 5,
            "country": "ZZ",
            "crest": {
                "shape": "round", "pattern": True, "primary": 1,
                "secondary": 2, "emblem": "star"
            }
        }

        loaded = Game.from_dict(data)

        self.assertEqual(loaded.club["short"], "")
        self.assertEqual(loaded.club["nickname"], "ok")
        self.assertEqual(loaded.club["stadium"], "")
        self.assertEqual(loaded.club["country"], "AR")
        self.assertIsNone(loaded.club["crest"])

        data["club"] = "roto"

        self.assertEqual(Game.from_dict(data).club, default_club_identity())

    def test_start_season_avoids_rival_collision(self):

        probe = self.make_game()
        rival = probe.league["teams"][1]["name"]

        game = Game(rng=random.Random(3), now=1000.0, club_name=rival.lower())

        names = [t["name"] for t in game.league["teams"]]

        # Tu club se queda con el nombre: ningún rival lo repite
        self.assertEqual(names.count(rival.lower()), 1)
        self.assertNotIn(rival, names)
        self.assertEqual(len(set(n.lower() for n in names)), len(names))

    def test_real_save_loads_with_default_club(self):

        path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "saves", "real.json"
        )

        if not os.path.exists(path):
            self.skipTest("No hay saves/real.json")

        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        game = Game.from_dict(data)

        # el save real puede venir ya personalizado
        if "club" not in data:
            self.assertEqual(game.club, default_club_identity())

        self.assertIn(
            game.get_state(game.last_tick)["club"]["country"], COUNTRY_CODES
        )


# ==========================================================
# CUERPO TÉCNICO: AUTO-JUEGO (v7)
# ==========================================================

def auto_game(level=1, seed=3, enabled=True, season=True):
    """Partida con cuerpo técnico, jugando solo desde el tiempo 0."""

    game = Game(rng=random.Random(seed), now=0.0)

    game.facilities["staff"] = level
    game.set_auto(enabled, season)

    return game


class AutoPlayTests(unittest.TestCase):

    def test_constants(self):

        self.assertEqual(AUTO_INTERVALS, (None, 1800, 1500, 1200, 960, 720))
        self.assertEqual(FACILITIES["staff"]["max_level"], 5)
        self.assertEqual(
            [facility_cost("staff", level) for level in range(5)],
            [600, 1440, 3456, 8294, 19907]
        )

    def test_facility_effect_text(self):

        game = Game(rng=random.Random(1))

        self.assertEqual(
            game.facility_effect("staff", 1), "1 partido cada 30 min"
        )
        self.assertEqual(
            game.facility_effect("staff", 5), "1 partido cada 12 min"
        )

    def test_level_zero_never_plays(self):

        game = Game(rng=random.Random(3), now=0.0)

        game.auto["enabled"] = True
        game.tick(OFFLINE_CAP)

        self.assertEqual(game.league["round"], 0)
        self.assertEqual(game.tick_income["auto_matches"], 0)
        self.assertNotIn("auto", game.offline_report)

    def test_disabled_never_plays(self):

        game = auto_game(level=3, enabled=False)

        game.tick(OFFLINE_CAP)

        self.assertEqual(game.league["round"], 0)
        self.assertEqual(game.tick_income["auto_matches"], 0)

    def test_set_auto_needs_staff(self):

        game = Game(rng=random.Random(3))

        self.assertFalse(game.set_auto(True, True))
        self.assertEqual(
            game.messages[-1], "Primero construí el Cuerpo técnico."
        )
        self.assertFalse(game.auto["enabled"])

    def test_interval_per_level(self):

        for level in range(1, 6):

            game = auto_game(level=level)
            game.tick(OFFLINE_CAP)

            expected = OFFLINE_CAP // AUTO_INTERVALS[level]

            self.assertIn(
                game.tick_income["auto_matches"], (expected, expected + 1),
                level
            )

    def test_offline_cap(self):

        short = auto_game(level=2)
        short.tick(OFFLINE_CAP)

        long = auto_game(level=2)
        long.tick(30 * 3600.0)

        difference = (
            long.tick_income["auto_matches"]
            - short.tick_income["auto_matches"]
        )

        self.assertIn(difference, (0, 1))

    def test_manual_match_pushes_next_at(self):

        game = auto_game(level=2)

        self.assertEqual(game.auto["next_at"], 1500)

        game.play_round(100.0)

        self.assertEqual(game.auto["next_at"], 1600.0)

    def test_manual_match_without_auto_keeps_next_at(self):

        game = auto_game(level=2, enabled=False)

        game.play_round(100.0)

        self.assertEqual(game.auto["next_at"], 0.0)

    def test_upgrade_brings_next_match_forward(self):

        game = auto_game(level=1)
        game.coins = 10 ** 6

        self.assertEqual(game.auto["next_at"], 1800)

        game.upgrade_facility("staff")

        self.assertEqual(game.facilities["staff"], 2)
        self.assertEqual(game.auto["next_at"], 1500)

    def test_turning_on_schedules_from_last_tick(self):

        game = auto_game(level=1, enabled=False)
        game.last_tick = 500.0

        game.set_auto(True, True)

        self.assertEqual(game.auto["next_at"], 2300.0)

    def test_cup_is_played_when_unlocked(self):

        game = auto_game(level=1)

        play = 100.0

        for _ in range(3):
            game.play_round(play)
            play += MATCH_COOLDOWN + 1

        self.assertTrue(game.cup_unlocked())

        game.tick(game.auto["next_at"] + 5)

        self.assertEqual(game.last_match["competition"], "cup")
        self.assertTrue(game.last_match["auto"])
        self.assertEqual(game.offline_report["auto"]["cup_played"], 1)

    def test_season_end_waits_when_season_is_off(self):

        game = auto_game(level=5, season=False)

        play_season(game)

        game.tick(20000.0)

        self.assertTrue(game.league["finished"])
        self.assertEqual(game.season, 1)
        self.assertNotEqual(game.cup["status"], "alive")
        self.assertTrue(game.offline_report["auto"]["waiting"])
        self.assertTrue(game.get_state(20000.0)["auto"]["waiting"])

    def test_season_end_starts_next_season_when_on(self):

        game = auto_game(level=5, season=True)

        play_season(game)

        game.tick(20000.0)

        self.assertGreaterEqual(game.season, 2)
        self.assertGreaterEqual(game.offline_report["auto"]["seasons"], 1)

    def test_manual_next_season_schedules(self):

        game = auto_game(level=1)

        play_season(game)

        game.last_tick = 4000.0
        game.next_season()

        self.assertEqual(game.auto["next_at"], 5800.0)

    def test_reward_is_sixty_percent_of_a_manual_match(self):

        auto = auto_game(level=1, seed=11)
        manual = Game(rng=random.Random(11), now=0.0)

        auto.tick(0.0)
        manual.tick(0.0)

        auto.tick(1805.0)

        manual.tick(1800.0)
        manual.play_round(1800.0)

        a = auto.last_match
        m = manual.last_match

        self.assertTrue(a["auto"])
        self.assertFalse(m["auto"])

        for key in ("home_goals", "away_goals", "result", "round"):
            self.assertEqual(a[key], m[key])

        self.assertEqual(
            a["reward"], round((m["base_reward"] + m["goal_bonus"]) * 0.6)
        )
        self.assertEqual(a["reward"], a["base_reward"] + a["goal_bonus"])

    def test_auto_matches_advance_waits(self):

        game = auto_game(level=1)

        game.tick(0.0)
        game.start_search("ARQ")

        game.tick(OFFLINE_CAP)

        self.assertTrue(game.searches[0]["done"])

    def test_report_counts_match_the_season_table(self):

        game = auto_game(level=5)

        coins = game.coins

        game.tick(OFFLINE_CAP)

        report = game.offline_report["auto"]

        self.assertEqual(report["played"], game.tick_income["auto_matches"])
        self.assertEqual(
            report["won"] + report["drawn"] + report["lost"], report["played"]
        )
        self.assertEqual(report["coins"], game.tick_income["auto"])
        self.assertLessEqual(len(report["log"]), 12)
        self.assertGreater(report["coins"], 0)
        self.assertGreater(game.coins, coins + report["coins"] - 1)

    def test_report_log_lines(self):

        game = auto_game(level=5)

        game.tick(OFFLINE_CAP)

        line = game.offline_report["auto"]["log"][-1]

        self.assertRegex(line, r"^.+: \d+-\d+ a .+ \(\+\$\d+\)$")

    def test_reports_merge(self):

        game = auto_game(level=5)

        game.tick(7200.0)
        first = game.offline_report["auto"]["played"]

        game.tick(14400.0)

        self.assertGreater(game.offline_report["auto"]["played"], first)
        self.assertEqual(game.offline_report["seconds"], 14400)

    def test_online_polling_plays_without_report(self):

        game = auto_game(level=1)

        game.tick(1790.0)
        game.offline_report = None

        game.tick(1805.0)

        self.assertEqual(game.tick_income["auto_matches"], 1)
        self.assertIsNone(game.offline_report)

    def test_disabled_tick_equals_plain_tick(self):

        plain = Game(rng=random.Random(5), now=0.0)
        staff = Game(rng=random.Random(5), now=0.0)

        staff.facilities["staff"] = 3

        plain.tick(5000.0)
        staff.tick(5000.0)

        self.assertEqual(plain.coins, staff.coins)
        self.assertEqual(plain.coin_buffer, staff.coin_buffer)
        self.assertEqual(plain.players, staff.players)

    def test_auto_matches_have_no_narration(self):

        game = auto_game(level=1)

        game.tick(1805.0)

        for event in game.last_match["events"]:
            self.assertEqual(event["kind"], "goal")

    def test_max_per_tick(self):

        game = auto_game(level=5)

        with patch("game.AUTO_MAX_PER_TICK", 5):
            game.tick(OFFLINE_CAP)

        self.assertEqual(game.tick_income["auto_matches"], 5)

    def test_long_offline_is_fast(self):

        game = auto_game(level=5)

        started = time.perf_counter()
        game.tick(OFFLINE_CAP)

        self.assertLess(time.perf_counter() - started, 0.5)

    def test_save_round_trip_keeps_auto(self):

        game = auto_game(level=2, season=False)

        game.tick(3000.0)

        loaded = Game.from_dict(json.loads(json.dumps(game.to_dict())))

        self.assertEqual(loaded.auto, game.auto)
        self.assertFalse(loaded.auto_playing)
        self.assertEqual(loaded.auto_interval(), 1500)

    def test_invalid_auto_rejected(self):

        data = auto_game().to_dict()
        data["auto"] = {"enabled": "si", "season": True, "next_at": 0.0}

        with self.assertRaises(ValueError):
            Game.from_dict(data)


# ==========================================================
# GOLEADORES (v7)
# ==========================================================

class ScorerTests(unittest.TestCase):

    def test_table_matches_goals_for(self):

        game = Game(rng=random.Random(8))

        play_season(game)

        totals = {}

        for entry in game.league["scorers"].values():
            totals[entry["team_id"]] = (
                totals.get(entry["team_id"], 0) + entry["goals"]
            )

        for team in game.league["teams"]:
            self.assertEqual(
                totals.get(team["id"], 0), team["gf"], team["name"]
            )

    def test_career_and_season_counters(self):

        game = Game(rng=random.Random(8))

        game.play_round(100.0)

        mine = (
            game.last_match["home_goals"] if game.last_match["player_is_home"]
            else game.last_match["away_goals"]
        )

        self.assertEqual(sum(p["goals"] for p in game.players), mine)
        self.assertEqual(sum(p["season_goals"] for p in game.players), mine)

        for player in game.players:
            self.assertEqual(player["matches"], 1)
            self.assertEqual(player["season_matches"], 1)

    def test_bench_does_not_play(self):

        game = Game(rng=random.Random(8))
        game.coins = 10 ** 6

        game.tick(0.0)
        game.buy_player(game.market[0]["id"])

        game.play_round(100.0)

        self.assertEqual(game.bench[0]["matches"], 0)
        self.assertEqual(game.bench[0]["goals"], 0)

    def test_next_season_zeroes_only_season_counters(self):

        game = Game(rng=random.Random(8))

        # Sin lesiones: todos juegan las 14 fechas
        with patch.object(game_module, "INCIDENTS_ENABLED", False):
            play_season(game)

        goals = sum(p["goals"] for p in game.players)

        self.assertTrue(game.next_season())

        self.assertEqual(sum(p["goals"] for p in game.players), goals)

        for player in game.players:
            self.assertEqual(player["matches"], 14)
            self.assertEqual(player["season_matches"], 0)
            self.assertEqual(player["season_goals"], 0)

        self.assertEqual(game.league["scorers"], {})

    def test_cup_goals_count_for_career_not_for_league_table(self):

        game = cup_game(FixedRandom(0.0), league_round=11)

        before = dict(game.league["scorers"])

        game.play_cup(100.0)

        mine = (
            game.last_match["home_goals"] if game.last_match["player_is_home"]
            else game.last_match["away_goals"]
        )

        self.assertEqual(game.league["scorers"], before)
        self.assertEqual(sum(p["goals"] for p in game.players), mine)

    def test_goalkeeper_never_scores(self):

        game = Game(rng=random.Random(2))

        keeper = game.players[0]["id"]

        for _ in range(3):
            play_season(game)
            game.next_season()

        self.assertEqual(game.players[0]["goals"], 0)

        for key in game.league["scorers"]:
            self.assertNotEqual(key, f"0:{keeper}")

    def test_events_carry_the_scorer_id(self):

        game = Game(rng=random.Random(4))

        game.play_round(100.0)

        ids = [p["id"] for p in game.players]

        for event in game.last_match["events"]:
            if event["kind"] == "goal" and event["is_player"]:
                self.assertIn(event["scorer_id"], ids)
                self.assertNotEqual(event["scorer_id"], game.players[0]["id"])

    def test_rival_figures_are_deterministic(self):

        first = rival_figures(3, 5, 2, "Unión Mirasol")

        self.assertEqual(first, rival_figures(3, 5, 2, "Unión Mirasol"))
        self.assertEqual(len(set(first)), 3)
        self.assertNotEqual(first, rival_figures(3, 5, 3, "Unión Mirasol"))
        self.assertNotEqual(first, rival_figures(4, 5, 2, "Unión Mirasol"))

    def test_private_rng_is_stable(self):

        a = private_rng("x", 1, "y").random()

        self.assertEqual(a, private_rng("x", 1, "y").random())
        self.assertNotEqual(a, private_rng("x", 2, "y").random())

    def test_figure_generator_does_not_touch_game_rng(self):

        import game as game_module

        normal = Game(rng=random.Random(6))

        with patch.object(
            game_module, "rival_figures", lambda *args: ["A", "B", "C"]
        ):
            stubbed = Game(rng=random.Random(6))

        self.assertEqual(normal.rng.getstate(), stubbed.rng.getstate())

        for team in stubbed.league["teams"][1:]:
            self.assertEqual(team["scorers"], ["A", "B", "C"])

    def test_authors_do_not_touch_game_rng(self):

        import game as game_module

        normal = Game(rng=random.Random(6))
        other = Game(rng=random.Random(6))

        # La forma sí cambia los resultados: se congela en los dos (y sin
        # incidencias: sus tiradas también salen de un generador propio)
        with patch.object(Game, "update_form", lambda self: None), \
                patch.object(game_module, "INCIDENTS_ENABLED", False):
            play_season(normal)

            with patch.object(
                game_module, "private_rng", lambda *parts: random.Random(1)
            ):
                play_season(other)

        self.assertEqual(normal.rng.getstate(), other.rng.getstate())
        self.assertEqual(
            [t["pts"] for t in normal.league["teams"]],
            [t["pts"] for t in other.league["teams"]]
        )

    def test_rival_goal_events_name_the_figure(self):

        game = Game(rng=random.Random(1))

        for _ in range(8):

            game.play_round(100.0 * (game.league["round"] + 1))

            for event in game.last_match["events"]:

                if event["kind"] != "goal" or event["is_player"]:
                    continue

                rival = (
                    game.last_match["away"] if event["side"] == "away"
                    else game.last_match["home"]
                )
                team = next(
                    t for t in game.league["teams"] if t["name"] == rival
                )

                self.assertIn(event["scorer"], team["scorers"])
                self.assertEqual(
                    event["text"],
                    f"{event['minute']}' Gol de {event['scorer']} ({rival})."
                )

    def test_state_view(self):

        game = Game(rng=random.Random(8))

        play_season(game)

        view = game.get_state(0.0)["league"]["scorers"]

        goals = [row["goals"] for row in view["top"]]

        self.assertLessEqual(len(view["top"]), 10)
        self.assertEqual(goals, sorted(goals, reverse=True))
        self.assertEqual(view["top"][0]["pos"], 1)

        player = game.get_state(0.0)["players"][5]

        for key in ("matches", "goals", "season_matches", "season_goals"):
            self.assertIn(key, player)

        self.assertEqual(player["awards"], [])


class ScorerViewTests(unittest.TestCase):

    def test_mine_best_only_when_none_of_yours_is_in_the_top(self):

        game = Game(rng=random.Random(8))

        game.league["scorers"] = {
            f"{team}:{i}": {"name": f"R{team}{i}", "team_id": team, "goals": 9}
            for team in range(1, 5) for i in range(3)
        }

        game.league["scorers"]["0:2"] = {
            "name": "Tuyo", "team_id": 0, "goals": 1
        }

        view = game.get_state(0.0)["league"]["scorers"]

        self.assertEqual(len(view["top"]), 10)
        self.assertEqual(view["mine_best"]["name"], "Tuyo")
        self.assertEqual(view["mine_best"]["pos"], 13)

        game.league["scorers"]["0:2"]["goals"] = 20

        view = game.get_state(0.0)["league"]["scorers"]

        self.assertEqual(view["top"][0]["name"], "Tuyo")
        self.assertIsNone(view["mine_best"])


# ==========================================================
# PREMIOS DE TEMPORADA (v7)
# ==========================================================

def award_game(seed=3):

    game = Game(rng=random.Random(seed))

    game.league["round"] = len(game.league["fixture"])

    for team in game.league["teams"]:
        team["gc"] = 20
        team["gf"] = 20
        team["pts"] = 20

    return game


def by_key(awards):
    return {a["key"]: a for a in awards}


class AwardTests(unittest.TestCase):

    def test_boot_goes_to_your_player_on_a_tie(self):

        game = award_game()

        game.league["scorers"] = {
            "3:0": {"name": "Rival Uno", "team_id": 3, "goals": 9},
            "0:2": {"name": "Tuyo", "team_id": 0, "goals": 9}
        }

        boot = by_key(game.compute_awards(5))["boot"]

        self.assertTrue(boot["mine"])
        self.assertEqual(boot["player"], "Tuyo")
        self.assertEqual(boot["player_id"], 2)
        self.assertEqual(boot["reward"], AWARD_BOOT)
        self.assertEqual(boot["detail"], "9 goles")

    def test_boot_tie_between_rivals_uses_team_goals_then_name(self):

        game = award_game()

        game.team_by_id(5)["gf"] = 30

        game.league["scorers"] = {
            "3:0": {"name": "Zeta", "team_id": 3, "goals": 7},
            "5:1": {"name": "Beta", "team_id": 5, "goals": 7},
            "4:1": {"name": "Alfa", "team_id": 4, "goals": 7}
        }

        boot = by_key(game.compute_awards(5))["boot"]

        self.assertFalse(boot["mine"])
        self.assertEqual(boot["player"], "Beta")
        self.assertEqual(boot["reward"], 0)
        self.assertEqual(boot["club"], game.team_by_id(5)["name"])

        game.team_by_id(5)["gf"] = 20

        boot = by_key(game.compute_awards(5))["boot"]

        self.assertEqual(boot["player"], "Alfa")

    def test_goals_beat_every_tie_break(self):

        game = award_game()

        game.league["scorers"] = {
            "0:2": {"name": "Tuyo", "team_id": 0, "goals": 6},
            "3:0": {"name": "Rival", "team_id": 3, "goals": 7}
        }

        self.assertEqual(
            by_key(game.compute_awards(5))["boot"]["player"], "Rival"
        )

    def test_no_boot_without_goals(self):

        game = award_game()

        self.assertNotIn("boot", by_key(game.compute_awards(5)))

    def test_glove_with_tied_goals_against(self):

        game = award_game()

        for team in game.league["teams"]:
            team["gc"] = 12

        glove = by_key(game.compute_awards(5))["glove"]

        self.assertTrue(glove["mine"])
        self.assertEqual(glove["player"], game.players[0]["name"])
        self.assertEqual(glove["reward"], AWARD_GLOVE)
        self.assertEqual(glove["detail"], "12 goles en contra")

    def test_glove_goes_to_a_rival(self):

        game = award_game()

        game.team_by_id(2)["gc"] = 10

        glove = by_key(game.compute_awards(5))["glove"]

        self.assertFalse(glove["mine"])
        self.assertEqual(glove["club"], game.team_by_id(2)["name"])
        self.assertIsNone(glove["player"])
        self.assertEqual(glove["reward"], 0)

    def young(self, game, age=19, matches=8, goals=3):

        player = game.players[8]

        player.update({
            "age": age, "season_matches": matches, "season_goals": goals
        })

        return player

    def test_breakthrough_filters(self):

        game = award_game()
        player = self.young(game)

        award = by_key(game.compute_awards(4))["breakthrough"]

        self.assertTrue(award["mine"])
        self.assertEqual(award["player_id"], player["id"])
        self.assertEqual(award["reward"], AWARD_BREAKTHROUGH)

        # edad, partidos y puesto
        for change in ({"age": 22}, {"season_matches": 7}, {"age": None}):

            game = award_game()
            self.young(game).update(change)

            self.assertFalse(
                by_key(game.compute_awards(4))["breakthrough"]["mine"]
            )

        game = award_game()
        self.young(game)

        self.assertFalse(
            by_key(game.compute_awards(5))["breakthrough"]["mine"]
        )

    def test_breakthrough_also_looks_at_the_bench(self):

        game = award_game()

        game.bench.append({
            "id": 99, "name": "Pibe", "position": "DEL", "talent": 1.0,
            "level": 3, "xp": 0.0, "age": 17, "season_matches": 9,
            "season_goals": 1, "matches": 9, "goals": 1, "awards": []
        })

        self.assertEqual(
            by_key(game.compute_awards(2))["breakthrough"]["player_id"], 99
        )

    def test_breakthrough_best_player_wins(self):

        game = award_game()

        first = self.young(game, goals=2)
        second = game.players[9]

        second.update({"age": 20, "season_matches": 10, "season_goals": 5})

        award = by_key(game.compute_awards(3))["breakthrough"]

        self.assertEqual(award["player_id"], second["id"])
        self.assertNotEqual(first["id"], second["id"])

    def test_finish_season_pays_and_records(self):

        game = award_game()

        game.team_by_id(0)["pts"] = 99
        game.team_by_id(0)["gc"] = 5
        game.league["scorers"] = {
            f"0:{game.players[9]['id']}": {
                "name": game.players[9]["name"], "team_id": 0, "goals": 12
            }
        }
        self.young(game)

        coins = game.coins

        game.finish_season()

        result = game.season_result
        awards = by_key(result["awards"])

        paid = sum(a["reward"] for a in result["awards"] if a["mine"])

        self.assertEqual(
            paid, AWARD_BOOT + AWARD_GLOVE + AWARD_BREAKTHROUGH
        )
        bonus = result.get("board", {}).get("bonus", 0)

        self.assertEqual(game.coins, coins + result["prize"] + paid + bonus)
        self.assertEqual(
            game.players[9]["awards"], [{"key": "boot", "season": 1}]
        )
        self.assertEqual(
            game.players[0]["awards"], [{"key": "glove", "season": 1}]
        )
        self.assertEqual(
            game.players[8]["awards"], [{"key": "breakthrough", "season": 1}]
        )
        self.assertTrue(any("Premios:" in m for m in game.messages))
        self.assertEqual(len(game.award_history), 3)
        self.assertEqual(game.award_history[0]["season"], 1)
        self.assertEqual(game.award_history[0]["division"], 8)
        self.assertEqual(awards["boot"]["detail"], "12 goles")

        state_awards = game.get_state(0.0)["players"][9]["awards"]

        self.assertEqual(state_awards[0]["title"], "Botín de oro")

    def test_awards_scale_with_division(self):

        game = award_game()
        game.division = 4

        game.team_by_id(0)["gc"] = 1

        glove = by_key(game.compute_awards(5))["glove"]

        self.assertEqual(
            glove["reward"], round(AWARD_GLOVE * division_scale(4))
        )

    def test_history_keeps_the_last_30(self):

        game = award_game()

        for _ in range(40):
            game.team_by_id(0)["gc"] = 1
            game.pay_awards(game.compute_awards(5))

        self.assertEqual(len(game.award_history), 30)

    def test_real_season_has_three_awards(self):

        game = Game(rng=random.Random(5))

        play_season(game)

        self.assertEqual(len(game.season_result["awards"]), 3)


# ==========================================================
# RELATO EN VIVO (v7)
# ==========================================================

NARRATION_KINDS_ONLY = ("chance", "save", "post", "corner", "yellow")


def first_round_events(seed=4, auto=False):

    game = Game(rng=random.Random(seed))
    game.auto_playing = auto

    game.play_round(100.0)

    return game, game.last_match


class NarrationTests(unittest.TestCase):

    def test_same_match_same_events(self):

        for seed in range(1, 6):

            _, first = first_round_events(seed)
            _, second = first_round_events(seed)

            self.assertEqual(first["events"], second["events"])

    def test_goal_events_match_the_score(self):

        for seed in range(1, 10):

            _, match = first_round_events(seed)

            goals = [e for e in match["events"] if e["kind"] == "goal"]

            self.assertEqual(
                len(goals), match["home_goals"] + match["away_goals"]
            )
            self.assertEqual(
                sum(1 for e in goals if e["side"] == "home"),
                match["home_goals"]
            )

    def test_extra_events_count_and_kinds(self):

        for seed in range(1, 15):

            _, match = first_round_events(seed)

            extra = [
                e for e in match["events"] if e["kind"] in NARRATION_KINDS_ONLY
            ]

            self.assertGreaterEqual(len(extra), 5)
            self.assertLessEqual(len(extra), 8)

            kinds = {e["kind"] for e in match["events"]}

            self.assertTrue({"kickoff", "halftime", "fulltime"} <= kinds)

    def test_minutes_are_sorted_and_unique_for_the_story(self):

        for seed in range(1, 15):

            _, match = first_round_events(seed)

            minutes = [e["minute"] for e in match["events"]]

            self.assertEqual(minutes, sorted(minutes))

            story = [
                e["minute"] for e in match["events"] if e["kind"] != "goal"
            ]

            self.assertEqual(len(story), len(set(story)))

            for event in match["events"]:
                if event["kind"] in NARRATION_KINDS_ONLY:
                    self.assertTrue(2 <= event["minute"] <= 89)

            goal_minutes = {
                e["minute"] for e in match["events"] if e["kind"] == "goal"
            }

            for event in match["events"]:
                if event["kind"] in NARRATION_KINDS_ONLY:
                    self.assertNotIn(event["minute"], goal_minutes)

    def test_kickoff_and_fulltime_texts(self):

        game, match = first_round_events(4)

        self.assertEqual(match["events"][0]["kind"], "kickoff")
        self.assertEqual(match["events"][-1]["kind"], "fulltime")
        self.assertEqual(match["events"][-1]["text"], "90' Final del partido.")

        text = match["events"][0]["text"]

        if match["player_is_home"]:
            self.assertEqual(text, "Arranca el partido en el potrero.")
        else:
            self.assertEqual(
                text,
                f"Arranca el partido en la cancha de {match['home']}."
            )

    def test_kickoff_uses_your_stadium(self):

        game = Game(rng=random.Random(4))
        game.club["stadium"] = "La Bombonera Chica"

        home = game.league["teams"][0]
        away = game.league["teams"][1]

        result = game.simulate_match(home, away, True, "league", 1)
        events = game.build_narration(home, away, result, "league", 1)

        self.assertEqual(
            events[0]["text"], "Arranca el partido en La Bombonera Chica."
        )

    def test_halftime_matches_the_goals(self):

        for seed in range(1, 15):

            _, match = first_round_events(seed)

            before = [
                e for e in match["events"]
                if e["kind"] == "goal" and e["minute"] < 46
            ]

            home = sum(1 for e in before if e["side"] == "home")
            away = len(before) - home

            half = next(e for e in match["events"] if e["kind"] == "halftime")

            self.assertEqual(
                half["text"], f"45' Final del primer tiempo: {home}-{away}."
            )

    def test_no_narration_when_auto_playing(self):

        _, match = first_round_events(4, auto=True)

        self.assertTrue(match["auto"])

        for event in match["events"]:
            self.assertEqual(event["kind"], "goal")

    def test_narration_does_not_change_score_or_rng(self):

        manual, first = first_round_events(7)
        auto, second = first_round_events(7, auto=True)

        self.assertEqual(first["home_goals"], second["home_goals"])
        self.assertEqual(first["away_goals"], second["away_goals"])
        self.assertEqual(manual.rng.getstate(), auto.rng.getstate())

    def test_save_actor_is_the_keeper_who_defends(self):

        for seed in range(20):

            game = Game(rng=random.Random(seed))
            game.play_round(100.0)

            for event in game.last_match["events"]:

                if event["kind"] != "save":
                    continue

                if event["is_player"]:
                    self.assertIn(
                        game.players[0]["name"], event["text"]
                    )
                else:
                    self.assertIn("arquero de", event["text"])

    def test_cup_match_has_narration(self):

        game = cup_game(FixedRandom(0.99), league_round=11)

        game.play_cup(100.0)

        kinds = {e["kind"] for e in game.last_match["events"]}

        self.assertIn("kickoff", kinds)
        self.assertIn("fulltime", kinds)
        self.assertFalse(game.last_match["auto"])


# ==========================================================
# CLÁSICO RIVAL (v7)
# ==========================================================

def classic_next(game):
    """Hace clásico al rival de la próxima fecha."""

    pairs = game.league["fixture"][game.league["round"]]

    rival_id = next(
        b if a == 0 else a for a, b in pairs if 0 in (a, b)
    )

    for team in game.league["teams"]:
        team.pop("classic", None)

    rival = game.team_by_id(rival_id)

    rival["classic"] = True
    game.classic["name"] = rival["name"]

    return rival


class ClassicTests(unittest.TestCase):

    def test_new_game_has_a_classic(self):

        game = Game(rng=random.Random(5))

        flagged = [t for t in game.league["teams"] if t.get("classic")]

        self.assertEqual(len(flagged), 1)
        self.assertEqual(flagged[0]["id"], CLASSIC_SLOT)
        self.assertEqual(flagged[0]["name"], game.classic["name"])
        self.assertEqual(game.classic["played"], 0)

    def test_classic_does_not_change_the_draws(self):

        a = Game(rng=random.Random(5))
        b = Game(rng=random.Random(5))

        self.assertEqual(
            [t["name"] for t in a.league["teams"]],
            [t["name"] for t in b.league["teams"]]
        )

    def test_persists_across_seasons_and_divisions(self):

        game = Game(rng=random.Random(5))

        name = game.classic["name"]

        for division in (7, 6, 7):

            play_season(game)
            game.season_result["new_division"] = division

            self.assertTrue(game.next_season())

            flagged = [t for t in game.league["teams"] if t.get("classic")]

            self.assertEqual(game.division, division)
            self.assertEqual(len(flagged), 1)
            self.assertEqual(flagged[0]["name"], name)
            self.assertEqual(game.classic["name"], name)
            self.assertEqual(
                len({t["name"] for t in game.league["teams"]}), 8
            )

    def test_classic_is_kept_when_a_rival_already_has_the_name(self):

        game = Game(rng=random.Random(5))

        game.classic["name"] = game.team_by_id(2)["name"]

        game.assign_classic(game.league["teams"])

        flagged = [t for t in game.league["teams"] if t.get("classic")]

        self.assertIn(game.team_by_id(2), flagged)
        self.assertEqual(game.team_by_id(2)["name"], game.classic["name"])

    def test_rename_to_the_classic_name_is_rejected(self):

        game = Game(rng=random.Random(5))

        for name in (game.classic["name"], game.classic["name"].upper()):

            success, message = game.customize_club({"name": name})

            self.assertFalse(success)
            self.assertEqual(message, "Ese es el nombre de tu clásico rival.")

        self.assertTrue(game.customize_club({"name": "Club Nuevo"})[0])
        self.assertEqual(game.club_name, "Club Nuevo")

        flagged = [t for t in game.league["teams"] if t.get("classic")]

        self.assertEqual(len(flagged), 1)

    def test_league_reward_is_multiplied(self):

        game = Game(rng=random.Random(2))

        classic_next(game)

        game.play_round(100.0)

        match = game.last_match

        mine, theirs = (
            (match["home_goals"], match["away_goals"])
            if match["player_is_home"]
            else (match["away_goals"], match["home_goals"])
        )

        base = match_reward(match["result"], game.division)
        bonus = goal_bonus(mine, theirs, game.division)

        self.assertTrue(match["classic"])
        mult = CLASSIC_REWARD_MULT

        self.assertEqual(match["base_reward"], round(base * mult))
        self.assertEqual(match["goal_bonus"], round(bonus * mult))
        self.assertEqual(
            match["reward"], round(base * mult) + round(bonus * mult)
        )
        self.assertTrue(game.messages[-1].startswith("¡Clásico! Fecha 1"))

    def test_normal_rival_pays_normal(self):

        game = Game(rng=random.Random(2))

        classic_next(game)

        game.next_match_at = 0.0
        game.play_round(100.0)
        game.league["round"] = 1

        # la fecha 2 es contra otro rival
        game.play_round(200.0)

        self.assertFalse(game.last_match["classic"])
        self.assertEqual(
            game.last_match["reward"],
            game.last_match["base_reward"] + game.last_match["goal_bonus"]
        )

    def test_head_to_head_counters(self):

        game = Game(rng=random.Random(2))

        classic_next(game)

        game.play_round(100.0)

        match = game.last_match
        classic = game.classic

        mine, theirs = (
            (match["home_goals"], match["away_goals"])
            if match["player_is_home"]
            else (match["away_goals"], match["home_goals"])
        )

        self.assertEqual(classic["played"], 1)
        self.assertEqual(classic["gf"], mine)
        self.assertEqual(classic["gc"], theirs)
        self.assertEqual(
            classic["won"] + classic["drawn"] + classic["lost"], 1
        )
        self.assertEqual(
            classic["history"][0],
            {
                "season": 1, "division": 8, "competition": "league",
                "label": "Fecha 1", "home": match["player_is_home"],
                "mine": mine, "theirs": theirs, "penalties": None
            }
        )

    def test_history_keeps_the_last_twelve(self):

        game = Game(rng=random.Random(2))

        for _ in range(15):
            game.record_classic(
                "league", "Fecha 1", True, 1, 0, True, False, None
            )

        self.assertEqual(len(game.classic["history"]), 12)
        self.assertEqual(game.classic["won"], 15)

    def test_cup_reward_is_multiplied_and_penalties_decide(self):

        game = cup_game(FixedRandom(0.99), league_round=11)

        for team in game.league["teams"]:
            team.pop("classic", None)

        game.team_by_id(1)["classic"] = True
        game.classic["name"] = game.team_by_id(1)["name"]

        game.play_cup(100.0)

        match = game.last_match

        self.assertTrue(match["classic"])
        self.assertEqual(
            match["reward"], round(CUP_WIN_PRIZE[0] * CLASSIC_REWARD_MULT)
        )
        self.assertTrue(match["advanced"])
        self.assertEqual(game.classic["won"], 1)
        self.assertEqual(game.classic["drawn"], 0)

        item = game.classic["history"][0]

        self.assertEqual(item["competition"], "cup")
        self.assertEqual(item["label"], "Cuartos de final")
        self.assertEqual(item["penalties"], [0, 0])
        self.assertTrue(game.messages[-1].startswith("¡Clásico! "))

    def test_auto_reward_applies_after_the_classic_bonus(self):

        game = Game(rng=random.Random(2))

        classic_next(game)

        game.auto_playing = True
        game.play_round(100.0)

        match = game.last_match

        mine, theirs = (
            (match["home_goals"], match["away_goals"])
            if match["player_is_home"]
            else (match["away_goals"], match["home_goals"])
        )

        base = round(match_reward(match["result"], 8) * CLASSIC_REWARD_MULT)
        bonus = round(goal_bonus(mine, theirs, 8) * CLASSIC_REWARD_MULT)

        self.assertEqual(match["reward"], round((base + bonus) * 0.6))
        self.assertTrue(match["auto"])

    def test_state_views(self):

        game = Game(rng=random.Random(2))

        rival = classic_next(game)

        state = game.get_state(0.0)

        self.assertEqual(state["classic"]["name"], rival["name"])
        self.assertTrue(state["league"]["next_match"]["classic"])
        self.assertEqual(
            [r["name"] for r in state["league"]["standings"] if r["classic"]],
            [rival["name"]]
        )

        cup = state["cup"]["rounds"][0]

        self.assertTrue(all("classic" in tie for tie in cup))


# ==========================================================
# GUARDADO v7
# ==========================================================

def as_v6(data):
    """Baja un dict de la v7 (to_dict) a la forma de la v6."""

    data = copy.deepcopy(data)

    data["version"] = 6

    for key in ("auto", "classic", "award_history"):
        data.pop(key)

    data["facilities"].pop("staff")

    for player in data["players"] + data["bench"]:
        for key in new_player_stats():
            player.pop(key)

    for team in data["league"]["teams"]:
        team.pop("scorers", None)
        team.pop("classic", None)

    data["league"].pop("scorers")

    last = data["last_match"]

    if last:

        last.pop("auto")
        last.pop("classic")

        for event in last["events"]:
            event.pop("kind")
            event.pop("scorer_id")

    if data["season_result"]:
        data["season_result"].pop("awards")

    return data


class MigrateV7Tests(unittest.TestCase):

    def v6_data(self):

        game = Game(rng=random.Random(4))

        play_season(game)

        game.next_season()
        game.play_round(5000.0)

        return as_v6(json.loads(json.dumps(game.to_dict())))

    def test_save_version(self):

        self.assertEqual(SAVE_VERSION, 9)

    def test_v6_gets_the_new_keys(self):

        data = migrate_save(self.v6_data())

        self.assertEqual(data["version"], 9)
        self.assertEqual(
            data["auto"], {"enabled": False, "season": True, "next_at": 0.0}
        )
        self.assertEqual(data["facilities"]["staff"], 0)
        self.assertEqual(data["award_history"], [])
        self.assertEqual(data["league"]["scorers"], {})

        for player in data["players"] + data["bench"]:
            self.assertEqual(player["matches"], 0)
            self.assertEqual(player["goals"], 0)
            self.assertEqual(player["season_matches"], 0)
            self.assertEqual(player["season_goals"], 0)
            self.assertEqual(player["awards"], [])

        for event in data["last_match"]["events"]:
            self.assertEqual(event["kind"], "goal")
            self.assertIsNone(event["scorer_id"])

        self.assertFalse(data["last_match"]["auto"])
        self.assertFalse(data["last_match"]["classic"])

    def test_v6_gets_a_classic_and_figures(self):

        data = migrate_save(self.v6_data())

        rivals = [t for t in data["league"]["teams"] if not t["is_player"]]
        flagged = [t for t in rivals if t.get("classic")]

        self.assertEqual(len(flagged), 1)
        self.assertEqual(flagged[0]["id"], CLASSIC_SLOT)
        self.assertEqual(data["classic"]["name"], flagged[0]["name"])
        self.assertEqual(
            {k: v for k, v in data["classic"].items() if k != "name"},
            {"played": 0, "won": 0, "drawn": 0, "lost": 0,
             "gf": 0, "gc": 0, "history": []}
        )

        for team in rivals:
            self.assertEqual(
                team["scorers"],
                rival_figures(
                    data["season"], data["division"], team["id"], team["name"]
                )
            )

    def test_season_result_gets_awards(self):

        game = Game(rng=random.Random(4))

        play_season(game)

        data = migrate_save(as_v6(json.loads(json.dumps(game.to_dict()))))

        self.assertEqual(data["season_result"]["awards"], [])

    def test_load_is_idempotent(self):

        game = Game.from_dict(self.v6_data())

        once = json.loads(json.dumps(game.to_dict()))
        twice = Game.from_dict(copy.deepcopy(once)).to_dict()

        self.assertEqual(once["version"], 9)
        self.assertEqual(json.loads(json.dumps(twice)), once)
        self.assertTrue(game.get_state(game.last_tick))

    def test_missing_scorers_are_repaired(self):

        data = json.loads(json.dumps(Game(rng=random.Random(4)).to_dict()))

        del data["league"]["scorers"]

        for team in data["league"]["teams"]:
            team.pop("scorers", None)

        game = Game.from_dict(data)

        self.assertEqual(game.league["scorers"], {})

        for team in game.league["teams"][1:]:
            self.assertEqual(len(team["scorers"]), 3)

    def test_invalid_classic_rejected(self):

        data = Game(rng=random.Random(4)).to_dict()
        data["classic"]["name"] = ""

        with self.assertRaises(ValueError):
            Game.from_dict(data)

    def test_missing_classic_flag_is_repaired(self):

        data = json.loads(json.dumps(Game(rng=random.Random(4)).to_dict()))

        for team in data["league"]["teams"]:
            team.pop("classic", None)

        game = Game.from_dict(data)

        flagged = [t for t in game.league["teams"] if t.get("classic")]

        self.assertEqual(len(flagged), 1)
        self.assertEqual(flagged[0]["name"], game.classic["name"])

    def test_real_save_migrates(self):

        path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "saves", "real.json"
        )

        if not os.path.exists(path):
            self.skipTest("No hay saves/real.json")

        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        before = json.dumps(data, sort_keys=True)

        game = Game.from_dict(data)

        self.assertEqual(json.dumps(data, sort_keys=True), before)
        self.assertEqual(game.to_dict()["version"], 9)
        self.assertEqual(game.coins, data["coins"])
        self.assertEqual(game.league["round"], data["league"]["round"])
        self.assertEqual(game.cup, data["cup"])
        self.assertTrue(game.classic["name"])
        self.assertEqual(
            len([t for t in game.league["teams"] if t.get("classic")]), 1
        )

        state = game.get_state(game.last_tick)

        self.assertIn("auto", state)
        self.assertGreaterEqual(state["classic"]["played"], 0)

        game.tick(game.last_tick + 3600)


# ======================================================
# FASE B: TÁCTICAS, RASGOS, EDAD, SALÓN DE LA FAMA Y OFERTAS
# ======================================================

def bench_player(game, position, talent=1.1, level=10, **extra):
    """Suplente armado a mano (el banco arranca vacío)."""

    player_id = game.next_player_id
    game.next_player_id += 1

    name = f"Suplente {player_id}"

    player = {
        "id": player_id,
        "name": name,
        "position": position,
        "talent": talent,
        "level": level,
        "xp": 0.0,
        "income_progress": 0.0,
        "level_cap": level_cap_for(talent, level),
        **game_module.new_career(name, talent, 24, game.season),
        **new_player_stats()
    }

    player.update(extra)
    game.bench.append(player)

    return player


def legacy_power(game):
    """Copia de la cuenta de fuerza de la v7 (antes de las tácticas)."""

    attack_values = []
    defense_values = []
    total = 0.0

    for player in game.players:

        stats = game.player_stats(player)
        total += stats["overall"]

        if player["position"] in ("MED", "DEL"):
            attack_values.append(
                0.75 * stats["ataque"] + 0.25 * stats["fisico"]
            )

        if player["position"] in ("ARQ", "DEF", "MED"):
            defense_values.append(
                0.75 * stats["defensa"] + 0.25 * stats["fisico"]
            )

    strength = total / len(game.players)
    offense = sum(attack_values) / len(attack_values)
    defense = sum(defense_values) / len(defense_values)
    scale = strength / ((offense + defense) / 2)

    return {
        "offense": offense * scale,
        "defense": defense * scale,
        "strength": strength
    }


def leveled_game(seed=3, level=10):

    game = Game(rng=random.Random(seed), now=0.0)

    for index, player in enumerate(game.players):
        player["level"] = level + index
        player["level_cap"] = 100

    return game


class RealRollsCase(unittest.TestCase):
    """Las pruebas de la v8 usan los sorteos de verdad."""

    def setUp(self):

        use_real_rolls()
        self.addCleanup(use_plain_players)


class TacticsTests(RealRollsCase):

    def test_default_is_legacy_formula(self):

        import game as game_module
        self.addCleanup(setattr, game_module, "CHEMISTRY_CAP",
                        game_module.CHEMISTRY_CAP)
        game_module.CHEMISTRY_CAP = 0

        for seed in (1, 2, 3, 4):

            game = leveled_game(seed)

            for player in game.players:
                player["trait"] = None
                player["age"] = 24

            self.assertEqual(game.formation, "4-3-3")
            self.assertEqual(game.style, "equilibrado")
            self.assertEqual(game.team_power(), legacy_power(game))

    def test_formations_have_the_right_slots(self):

        for key, spec in game_module.FORMATIONS.items():

            slots = game_module.formation_slots(key)

            self.assertEqual(len(slots), 11)
            self.assertEqual(slots[0], "ARQ")
            self.assertEqual(
                tuple(slots.count(p) for p in ("DEF", "MED", "DEL")),
                spec["slots"]
            )

        self.assertEqual(
            game_module.formation_slots("4-3-3"), game_module.FORMATION
        )

    def fill_bench(self, game):

        for position in ("DEF", "DEF", "MED", "MED", "DEL"):
            bench_player(game, position, 1.1, 10)

    def test_equal_quality_same_strength_in_every_formation(self):

        game = Game(rng=random.Random(2))

        for player in game.players:
            player.update(talent=1.1, level=10, trait=None, age=24)

        self.fill_bench(game)

        for player in game.bench:
            player.update(talent=1.1, level=10, trait=None, age=24)

        base = game.team_power()["strength"]

        for key in game_module.FORMATION_ORDER:

            self.assertTrue(game.set_formation(key), key)
            self.assertAlmostEqual(game.team_power()["strength"], base)

            slots = game_module.formation_slots(key)

            self.assertEqual(
                [p["position"] for p in game.players], list(slots)
            )

    def test_tilt_keeps_offense_times_defense(self):

        game = leveled_game(5)
        self.fill_bench(game)

        for key in game_module.FORMATION_ORDER:

            game.set_formation(key)

            game.set_style("equilibrado")
            neutral = game.team_power()

            for style in game_module.STYLE_ORDER:

                game.set_style(style)
                power = game.team_power()
                # El estilo cambia ataque y defensa, nunca la fuerza
                self.assertEqual(power["strength"], neutral["strength"])

                self.assertAlmostEqual(
                    power["offense"] * power["defense"],
                    neutral["offense"] * neutral["defense"]
                )

                game.set_style("equilibrado")

                self.assertAlmostEqual(
                    power["offense"] / neutral["offense"]
                    / (game_module.STYLES[style]),
                    1.0
                )

    def test_style_only_moves_offense_and_defense(self):

        game = leveled_game(4)

        neutral = game.team_power()

        game.set_style("ofensivo")
        offensive = game.team_power()

        game.set_style("defensivo")
        defensive = game.team_power()

        self.assertEqual(offensive["strength"], neutral["strength"])
        self.assertEqual(defensive["strength"], neutral["strength"])
        self.assertGreater(offensive["offense"], neutral["offense"])
        self.assertLess(offensive["defense"], neutral["defense"])
        self.assertLess(defensive["offense"], neutral["offense"])
        self.assertGreater(defensive["defense"], neutral["defense"])

    def test_set_style_is_free_and_validated(self):

        game = Game(rng=random.Random(1))
        coins = game.coins

        self.assertTrue(game.set_style("ofensivo"))
        self.assertEqual(game.style, "ofensivo")
        self.assertEqual(game.coins, coins)
        self.assertFalse(game.set_style("kamikaze"))
        self.assertEqual(game.style, "ofensivo")

    def test_set_formation_swaps_players(self):

        game = leveled_game(6)
        mid = bench_player(game, "MED", 1.1, 10)

        worst = min(
            (p for p in game.players if p["position"] == "DEL"),
            key=game.overall_of
        )
        bench_before = len(game.bench)

        self.assertTrue(game.set_formation("4-4-2"))

        self.assertEqual(game.formation, "4-4-2")
        self.assertEqual(len(game.players), 11)
        self.assertEqual(len(game.bench), bench_before)
        self.assertIn(mid, game.players)
        self.assertIn(worst, game.bench)
        self.assertEqual(
            [p["position"] for p in game.players],
            list(game_module.formation_slots("4-4-2"))
        )
        self.assertEqual(game.players[-3], mid)
        self.assertEqual(
            game.messages[-1],
            f"Ahora jugás 4-4-2: entra {mid['name']}, sale {worst['name']}."
        )

    def test_set_formation_fails_atomically_without_bench(self):

        game = leveled_game(6)
        bench_player(game, "DEL", 1.1, 10)

        players = list(game.players)
        bench = list(game.bench)

        self.assertFalse(game.set_formation("4-4-2"))
        self.assertEqual(
            game.messages[-1], "Te falta un MED en el banco para jugar 4-4-2."
        )
        self.assertEqual(game.players, players)
        self.assertEqual(game.bench, bench)
        self.assertEqual(game.formation, "4-3-3")

    def test_set_formation_two_lines_at_once(self):

        game = leveled_game(7)

        bench_player(game, "MED")
        bench_player(game, "MED")

        self.assertTrue(game.set_formation("3-5-2"))

        slots = [p["position"] for p in game.players]

        self.assertEqual(slots.count("DEF"), 3)
        self.assertEqual(slots.count("MED"), 5)
        self.assertEqual(slots.count("DEL"), 2)
        self.assertEqual(len(game.bench), 2)
        self.assertEqual(
            sorted(p["position"] for p in game.bench), ["DEF", "DEL"]
        )

    def test_unknown_or_same_formation(self):

        game = Game(rng=random.Random(1))

        self.assertFalse(game.set_formation("9-9-9"))
        self.assertTrue(game.set_formation("4-3-3"))

    def test_tactics_view_marks_available(self):

        game = leveled_game(2)
        bench_player(game, "MED")

        view = game.get_state(0.0)["tactics"]
        rows = {f["key"]: f for f in view["formations"]}

        self.assertEqual(view["formation"], "4-3-3")
        self.assertTrue(rows["4-3-3"]["available"])
        self.assertTrue(rows["4-4-2"]["available"])
        self.assertFalse(rows["3-5-2"]["available"])
        self.assertEqual(rows["3-5-2"]["missing"], "MED")
        self.assertFalse(rows["5-3-2"]["available"])
        self.assertEqual(rows["5-3-2"]["missing"], "DEF")
        self.assertEqual(
            [s["key"] for s in view["styles"]],
            ["ofensivo", "equilibrado", "defensivo"]
        )

    def test_round_trip_keeps_tactics(self):

        game = leveled_game(8)
        bench_player(game, "MED")

        game.set_formation("4-4-2")
        game.set_style("defensivo")

        loaded = Game.from_dict(json.loads(json.dumps(game.to_dict())))

        self.assertEqual(loaded.formation, "4-4-2")
        self.assertEqual(loaded.style, "defensivo")
        self.assertEqual(loaded.team_power(), game.team_power())

    def test_from_dict_rejects_starters_not_matching_formation(self):

        game = leveled_game(8)
        data = json.loads(json.dumps(game.to_dict()))

        data["formation"] = "4-4-2"

        with self.assertRaises(ValueError):
            Game.from_dict(data)

        data["formation"] = "7-1-2"

        with self.assertRaises(ValueError):
            Game.from_dict(data)

        data["formation"] = "4-3-3"
        data["style"] = "loco"

        with self.assertRaises(ValueError):
            Game.from_dict(data)

    def test_swap_keeps_same_position_rule(self):

        game = leveled_game(8)
        bench_player(game, "MED")

        game.set_formation("4-4-2")

        starter = next(p for p in game.players if p["position"] == "DEL")
        sub = bench_player(game, "DEF")

        self.assertFalse(game.swap_players(starter["id"], sub["id"]))

    def test_formation_changes_goals_not_strength(self):

        game = leveled_game(9)
        game.set_style("ofensivo")

        rival = {"offense": 10.0, "defense": 10.0}
        power = game.team_power()

        offensive = game_module.expected_goals(
            power["offense"], rival["defense"], True
        )

        game.set_style("equilibrado")
        power = game.team_power()

        neutral = game_module.expected_goals(
            power["offense"], rival["defense"], True
        )

        self.assertGreater(offensive, neutral)


class TraitTests(RealRollsCase):

    def test_roll_is_deterministic(self):

        for index in range(50):

            name = f"Jugador {index}"

            self.assertEqual(
                game_module.roll_trait(name, 1.2, "DEL"),
                game_module.roll_trait(name, 1.2, "DEL")
            )

    def test_chance_by_rarity(self):

        middle = {
            "common": 0.95, "good": 1.11, "crack": 1.24, "legend": 1.35
        }

        for rarity, talent in middle.items():

            hits = sum(
                1 for index in range(2000)
                if game_module.roll_trait(
                    f"Nombre {index}", talent, "MED"
                ) is not None
            )

            self.assertAlmostEqual(
                hits / 2000, game_module.TRAIT_CHANCE[rarity], delta=0.03
            )

    def test_position_eligibility(self):

        for position in POSITIONS_FOR_TESTS:

            for index in range(600):

                trait = game_module.roll_trait(
                    f"Eligible {index}", 1.35, position
                )

                if trait is not None:
                    self.assertIn(
                        position, game_module.TRAITS[trait][1], trait
                    )

    def test_every_trait_appears(self):

        seen = set()

        for position in POSITIONS_FOR_TESTS:
            for index in range(400):
                seen.add(
                    game_module.roll_trait(f"Mix {index}", 1.35, position)
                )

        seen.discard(None)

        self.assertEqual(seen, set(game_module.TRAITS))

    def test_new_players_carry_traits_and_ages(self):

        game = Game(rng=random.Random(5))

        for player in game.players:

            self.assertIn("trait", player)
            self.assertTrue(18 <= player["age"] <= 26)
            self.assertTrue(35 <= player["retire_age"] <= 38)
            self.assertEqual(player["joined_season"], 1)
            self.assertEqual(player["titles"], 0)

        for offer in game.market:

            self.assertTrue(19 <= offer["age"] <= 30)
            self.assertIn("trait", offer)

    def test_no_self_rng_use(self):

        use_plain_players()
        plain = Game(rng=random.Random(11), now=0.0)

        use_real_rolls()
        real = Game(rng=random.Random(11), now=0.0)

        self.assertEqual(plain.rng.getstate(), real.rng.getstate())
        self.assertEqual(
            [(o["name"], o["talent"], o["level"]) for o in plain.market],
            [(o["name"], o["talent"], o["level"]) for o in real.market]
        )
        self.assertEqual(
            [(p["name"], p["talent"]) for p in plain.players],
            [(p["name"], p["talent"]) for p in real.players]
        )

        for game in (plain, real):
            game.play_round(100.0)

        self.assertEqual(plain.rng.getstate(), real.rng.getstate())

    def test_goleador_and_muralla_boost_stats(self):

        game = leveled_game(3)

        striker = next(p for p in game.players if p["position"] == "DEL")
        defender = next(p for p in game.players if p["position"] == "DEF")
        midfielder = next(p for p in game.players if p["position"] == "MED")

        for player in (striker, defender, midfielder):
            player.update(trait=None, age=24, level=60)

        base_striker = game.player_stats(striker)
        base_defender = game.player_stats(defender)
        base_mid = game.player_stats(midfielder)

        striker["trait"] = "goleador"
        defender["trait"] = "muralla"
        midfielder["trait"] = "motor"

        self.assertGreater(
            game.player_stats(striker)["ataque"], base_striker["ataque"]
        )
        self.assertEqual(
            game.player_stats(striker)["defensa"], base_striker["defensa"]
        )
        self.assertGreater(
            game.player_stats(defender)["defensa"], base_defender["defensa"]
        )
        self.assertGreater(
            game.player_stats(midfielder)["fisico"], base_mid["fisico"]
        )
        self.assertEqual(
            game.player_stats(midfielder)["ataque"], base_mid["ataque"]
        )

    def test_goleador_scores_more(self):

        game = leveled_game(3)

        for player in game.players:
            player.update(trait=None, age=24, level=30)

        forwards = [p for p in game.players if p["position"] == "DEL"]
        forwards[0]["trait"] = "goleador"

        counts = {p["id"]: 0 for p in forwards}

        for _ in range(3000):

            picked = game.pick_scorer()

            if picked["id"] in counts:
                counts[picked["id"]] += 1

        self.assertGreater(
            counts[forwards[0]["id"]], counts[forwards[1]["id"]] * 1.3
        )

    def test_leader_counts_once(self):

        game = leveled_game(3)

        for player in game.players:
            player.update(trait=None, age=24)

        neutral = game.team_power()

        game.players[1]["trait"] = "lider"
        one = game.team_power()

        game.players[2]["trait"] = "lider"
        two = game.team_power()

        self.assertAlmostEqual(one["offense"], neutral["offense"] * 1.02)
        self.assertAlmostEqual(one["defense"], neutral["defense"] * 1.02)
        self.assertEqual(one, two)

    def test_leader_on_bench_does_nothing(self):

        game = leveled_game(3)

        for player in game.players:
            player.update(trait=None, age=24)

        neutral = game.team_power()

        bench_player(game, "DEF", trait="lider")

        self.assertEqual(game.team_power(), neutral)

    def test_pibe_gets_more_xp(self):

        game = Game(rng=random.Random(2))

        a, b = game.players[1], game.players[2]

        for player in (a, b):
            player.update(level=1, xp=0.0, trait=None, level_cap=50)

        b["trait"] = "pibe"

        game.add_xp(a, 10.0)
        game.add_xp(b, 10.0)

        self.assertAlmostEqual(a["xp"], 10.0)
        self.assertAlmostEqual(b["xp"], 12.5)

    def test_pibe_youth_grows_faster(self):

        game = Game(rng=random.Random(2))

        game.academy = [
            {
                "id": 90 + i, "name": f"J{i}", "position": "MED",
                "talent": 1.0, "level": 1, "xp": 0.0, "age": 17,
                "region": "sudamerica", "cost": 50,
                "trait": "pibe" if i else None
            }
            for i in range(2)
        ]

        game.academy_grow(5.0)

        self.assertAlmostEqual(
            game.academy[1]["xp"] / game.academy[0]["xp"], 1.25
        )

    def test_taquillero_pays_more(self):

        game = Game(rng=random.Random(2))

        player = game.players[3]
        player["trait"] = None

        base = game.player_income_payout(player)

        player["trait"] = "taquillero"

        self.assertEqual(
            game.player_income_payout(player),
            max(base + 0.5, round(base * 2 * 1.5) * 0.5)
        )

        player.update(level=60)
        player["trait"] = None
        base = game.player_income_payout(player)
        player["trait"] = "taquillero"

        self.assertEqual(
            game.player_income_payout(player), round(base * 2 * 1.5) * 0.5
        )

    def test_value_ignores_traits(self):

        game = leveled_game(3)
        player = game.players[2]

        player["trait"] = None
        plain = game.player_view(player, True)

        player["trait"] = "taquillero"
        talented = game.player_view(player, True)

        self.assertEqual(plain["value"], talented["value"])
        self.assertEqual(plain["sell_value"], talented["sell_value"])

    def test_views_expose_traits(self):

        game = Game(rng=random.Random(2))

        game.refresh_market()
        game.players[0]["trait"] = "lider"

        view = game.player_view(game.players[0], True)

        self.assertEqual(view["trait"], "lider")
        self.assertEqual(view["trait_name"], "Líder")
        self.assertIn("ataque", view["trait_desc"])

        offer = game.offer_view(game.market[0])

        self.assertIn("trait_name", offer)
        self.assertIn("age", offer)

        plain = game.player_view(game.players[1], True)

        game.players[1]["trait"] = None

        self.assertIsNone(
            game.player_view(game.players[1], True)["trait_name"]
        )
        self.assertIn("trait", plain)

    def test_buy_and_promote_copy_trait(self):

        game = Game(rng=random.Random(2))
        game.coins = 10 ** 6
        game.refresh_market()

        offer = game.market[0]
        offer["trait"] = "motor"
        offer["age"] = 27

        game.buy_player(offer["id"])

        bought = game.bench[-1]

        self.assertEqual(bought["trait"], "motor")
        self.assertEqual(bought["age"], 27)
        self.assertEqual(bought["joined_season"], game.season)
        self.assertIsNotNone(bought["retire_age"])

        game.academy = [{
            "id": 99, "name": "Pibe Z", "position": "DEL", "talent": 1.2,
            "level": 3, "xp": 0.0, "age": 17, "region": "europa",
            "cost": 50, "trait": "goleador"
        }]

        game.promote_youth(99)

        promoted = game.bench[-1]

        self.assertEqual(promoted["trait"], "goleador")
        self.assertEqual(promoted["age"], 17)

    def test_market_age_price(self):

        game = Game(rng=random.Random(2))

        for age, mult in ((24, 1.0), (29, 0.9), (30, 0.8)):

            with patch.object(
                game_module, "roll_age", lambda n, t, lo, hi, a=age: a
            ):
                offer = game.generate_offer("DEL")

            self.assertEqual(
                offer["price"],
                round(player_value(offer["talent"], offer["level"]) * mult)
            )

    def test_migration_assigns_same_trait_twice(self):

        data = json.loads(json.dumps(Game(rng=random.Random(8)).to_dict()))
        data = game_module_as_v7(data)

        first = migrate_save(data)
        second = migrate_save(data)

        self.assertEqual(
            [p["trait"] for p in first["players"]],
            [p["trait"] for p in second["players"]]
        )
        self.assertEqual(first["players"], second["players"])


POSITIONS_FOR_TESTS = ("ARQ", "DEF", "MED", "DEL")


def game_module_as_v7(data):
    """Baja un dict de la v8 (to_dict) a la forma de la v7."""

    data = copy.deepcopy(data)

    data["version"] = 7

    for key in (
        "formation", "style", "hall_of_fame", "bids", "next_bid_id",
        "match_count"
    ):
        data.pop(key)

    for player in data["players"] + data["bench"]:
        for key in ("trait", "age", "retire_age", "joined_season", "titles"):
            player.pop(key, None)

    for offer in data["market"]:
        offer.pop("trait")
        offer.pop("age")

    for search in data["market_searches"]:
        for offer in search["offers"]:
            offer.pop("trait")
            offer.pop("age")

    for youth in data["academy"]:
        youth.pop("trait")

    return data


class AgingTests(RealRollsCase):

    def test_age_factor_table(self):

        self.assertEqual(game_module.age_factor(24, None), 1.0)
        self.assertEqual(game_module.age_factor(31, None), 1.0)
        self.assertAlmostEqual(game_module.age_factor(32, None), 0.97)
        self.assertAlmostEqual(game_module.age_factor(34, None), 0.91)
        self.assertAlmostEqual(game_module.age_factor(36, None), 0.85)
        self.assertEqual(game_module.age_factor(60, None), 0.70)
        self.assertEqual(game_module.age_factor(33, "longevo"), 1.0)
        self.assertAlmostEqual(game_module.age_factor(34, "longevo"), 0.97)

    def test_retire_age_range_and_longevo(self):

        ages = {
            game_module.roll_retire_age(f"Viejo {i}", 1.1 + i / 1000, None)
            for i in range(200)
        }

        self.assertEqual(ages, {35, 36, 37, 38})
        self.assertEqual(
            game_module.roll_retire_age("X", 1.2, "longevo"),
            game_module.roll_retire_age("X", 1.2, None) + 2
        )

    def test_decline_lowers_stats(self):

        game = leveled_game(4)
        player = game.players[5]

        player.update(trait=None, age=24, level=50)
        young = game.player_stats(player)["overall"]

        player["age"] = 36
        old = game.player_stats(player)["overall"]

        self.assertLess(old, young)

    def test_ages_advance_everywhere(self):

        game = Game(rng=random.Random(3), now=0.0)

        bench_player(game, "DEF")
        game.academy = [{
            "id": 90, "name": "Joven", "position": "MED", "talent": 1.0,
            "level": 1, "xp": 0.0, "age": 16, "region": "europa", "cost": 5,
            "trait": None
        }]
        game.missions = [{
            "id": 1, "region": "europa", "position": None, "matches_left": 0,
            "matches_total": 5, "cost": 5,
            "youth": {
                "id": 91, "name": "Otro", "position": "DEF", "talent": 1.0,
                "level": 1, "xp": 0.0, "age": 17, "region": "europa",
                "cost": 5, "trait": None
            }
        }]

        before = [p["age"] for p in game.all_players()]

        game.advance_ages()

        self.assertEqual(
            [p["age"] for p in game.all_players()], [a + 1 for a in before]
        )
        self.assertEqual(game.academy[0]["age"], 17)
        self.assertEqual(game.missions[0]["youth"]["age"], 18)

    def test_next_season_ages_everybody(self):

        game = Game(rng=random.Random(3), now=0.0)

        before = [p["age"] for p in game.players]

        play_season(game)
        game.next_season()

        self.assertEqual(
            [p["age"] for p in game.players], [a + 1 for a in before]
        )

    def test_retires_when_age_reaches_retire_age(self):

        game = Game(rng=random.Random(3), now=0.0)

        bench = bench_player(game, "DEF", age=33, retire_age=35)
        coins = game.coins

        game.advance_ages()

        self.assertEqual(game.retire_players(), [])
        self.assertIn(bench, game.bench)

        game.advance_ages()

        self.assertEqual(game.retire_players(), [bench["name"]])
        self.assertNotIn(bench, game.bench)
        self.assertEqual(
            game.coins, coins + sell_value(bench["talent"], bench["level"])
        )

    def test_starter_replaced_by_best_bench_same_position(self):

        game = leveled_game(3)

        old = game.players[2]
        old.update(age=34, retire_age=35)

        weak = bench_player(game, "DEF", 1.0, 3)
        strong = bench_player(game, "DEF", 1.2, 30)
        other = bench_player(game, "MED", 1.3, 40)

        game.advance_ages()

        self.assertEqual(game.retire_players(), [old["name"]])
        self.assertIs(game.players[2], strong)
        self.assertEqual(len(game.players), 11)
        self.assertIn(weak, game.bench)
        self.assertIn(other, game.bench)
        self.assertEqual(
            [p["position"] for p in game.players],
            list(game_module.formation_slots("4-3-3"))
        )

    def test_emergency_youth_when_no_replacement(self):

        game = leveled_game(3)

        old = game.players[0]
        old.update(age=34, retire_age=35, level=40)
        next_id = game.next_player_id

        game.advance_ages()
        game.retire_players()

        youth = game.players[0]

        self.assertEqual(youth["position"], "ARQ")
        self.assertEqual(youth["talent"], EMERGENCY_TALENT)
        self.assertEqual(youth["level"], round(40 * EMERGENCY_LEVEL_RATIO))
        self.assertEqual(youth["age"], 18)
        self.assertIsNone(youth["trait"])
        self.assertEqual(youth["id"], next_id)
        self.assertEqual(game.next_player_id, next_id + 1)
        self.assertEqual(
            youth["level_cap"],
            level_cap_for(EMERGENCY_TALENT, round(40 * EMERGENCY_LEVEL_RATIO))
        )
        self.assertTrue(
            any("Subió de apuro el pibe" in m for m in game.messages)
        )

    def test_emergency_youth_is_deterministic(self):

        names = []

        for _ in range(2):

            game = leveled_game(3)
            game.players[0].update(age=34, retire_age=35)
            game.advance_ages()
            game.retire_players()

            names.append(game.players[0]["name"])

        self.assertEqual(names[0], names[1])

    def test_retirement_does_not_use_self_rng(self):

        game = leveled_game(3)
        game.players[0].update(age=34, retire_age=35)

        state = game.rng.getstate()

        game.advance_ages()
        game.retire_players()

        self.assertEqual(game.rng.getstate(), state)

    def test_retired_bench_player_does_not_cover(self):

        game = leveled_game(3)

        game.players[2].update(age=34, retire_age=35)
        old_bench = bench_player(game, "DEF", age=34, retire_age=35)

        game.advance_ages()
        names = game.retire_players()

        self.assertEqual(len(names), 2)
        self.assertNotIn(old_bench, game.players)
        self.assertEqual(game.players[2]["age"], 18)

    def test_player_view_warns_before_retiring(self):

        game = Game(rng=random.Random(3))

        player = game.players[4]
        player.update(age=33, retire_age=34)

        view = game.player_view(player, True)

        self.assertEqual(view["retires_in"], 1)

        state = game.get_state(0.0)

        self.assertEqual(
            [r["id"] for r in state["retiring"]], [player["id"]]
        )

        player.update(age=32)

        self.assertEqual(game.player_view(player, True)["retires_in"], 2)
        self.assertEqual(game.get_state(0.0)["retiring"], [])

    def test_declining_flag(self):

        game = Game(rng=random.Random(3))
        player = game.players[4]

        player.update(age=31, trait=None)
        self.assertFalse(game.player_view(player, True)["declining"])

        player.update(age=33)
        self.assertTrue(game.player_view(player, True)["declining"])

    def test_titles_count_for_everyone(self):

        game = Game(rng=random.Random(3))
        bench_player(game, "DEF")

        game.award_trophy("league")

        self.assertTrue(all(p["titles"] == 1 for p in game.all_players()))

    def retire_with(self, **stats):

        game = leveled_game(3)

        veteran = bench_player(game, "DEF", age=34, retire_age=35)
        veteran.update(stats)

        game.advance_ages()
        game.retire_players()

        return game

    def test_hall_of_fame_criteria(self):

        self.assertEqual(self.retire_with(matches=10).hall_of_fame, [])
        self.assertEqual(len(self.retire_with(matches=60).hall_of_fame), 1)
        self.assertEqual(len(self.retire_with(goals=30).hall_of_fame), 1)
        self.assertEqual(len(self.retire_with(titles=3).hall_of_fame), 1)
        self.assertEqual(
            len(self.retire_with(
                awards=[{"key": "boot", "season": 1}]
            ).hall_of_fame), 1
        )

    def test_hall_of_fame_entry(self):

        game = self.retire_with(
            matches=70, goals=12, titles=2,
            awards=[{"key": "glove", "season": 2}], joined_season=3
        )

        entry = game.hall_of_fame[0]

        self.assertEqual(entry["score"], 70 + 24 + 20 + 15)
        self.assertEqual(entry["awards"], 1)
        self.assertEqual(entry["from_season"], 3)
        self.assertEqual(entry["to_season"], game.season - 1)
        self.assertEqual(entry["position"], "DEF")
        self.assertEqual(entry["rarity"], "good")
        self.assertTrue(
            any("entra al Salón de la Fama" in m for m in game.messages)
        )
        self.assertEqual(
            game.get_state(0.0)["hall_of_fame"][0]["rarity_name"], "Picante"
        )

    def test_hall_of_fame_is_sorted_and_capped(self):

        game = Game(rng=random.Random(3))

        for index in range(game_module.HALL_MAX + 5):

            veteran = bench_player(
                game, "DEF", age=34, retire_age=35, matches=60 + index
            )

            game.bench = [veteran]
            game.induct(veteran, 2)

        scores = [e["score"] for e in game.hall_of_fame]

        self.assertEqual(len(scores), game_module.HALL_MAX)
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(scores[0], 60 + game_module.HALL_MAX + 4)

    def test_sold_players_are_not_inducted(self):

        game = Game(rng=random.Random(3))

        sold = bench_player(game, "DEF", matches=500)

        game.sell_player(sold["id"])

        self.assertEqual(game.hall_of_fame, [])

    def test_retirement_inside_auto_play(self):

        game = auto_game(level=5, season=True)

        for player in game.players:
            player["age"] = 33
            player["retire_age"] = 34

        bench_player(game, "DEF", age=33, retire_age=34)

        play_season(game)

        game.tick(30000.0)

        self.assertGreaterEqual(game.season, 2)

        report = game.offline_report["auto"]

        self.assertGreaterEqual(len(report["retired"]), 11)
        self.assertEqual(
            len(game.players), 11
        )

    def test_hall_in_save_round_trip(self):

        game = self.retire_with(matches=80)

        loaded = Game.from_dict(json.loads(json.dumps(game.to_dict())))

        self.assertEqual(loaded.hall_of_fame, game.hall_of_fame)


class BidTests(RealRollsCase):

    def bid_game(self, seed=3):

        game = leveled_game(seed)
        bench_player(game, "DEF")
        bench_player(game, "MED")

        return game

    def force_bid(self, game, player, amount=None):

        player_id = player["id"]

        bid = {
            "id": game.next_bid_id,
            "player_id": player_id,
            "club": "Club de Prueba",
            "amount": amount or 5000,
            "matches_left": game_module.BID_DEADLINE_MATCHES
        }

        game.next_bid_id += 1
        game.bids.append(bid)

        return bid

    def test_check_cadence(self):

        game = self.bid_game()

        with patch.object(game, "create_bid") as create:

            for _ in range(16):
                game.after_match()

        self.assertEqual(create.call_count, 2)
        self.assertEqual(game.match_count, 16)

    def test_bids_eventually_arrive_with_bounds(self):

        arrived = 0

        for seed in range(1, 25):

            game = self.bid_game(seed)
            game.season = seed

            for _ in range(8 * 6):
                game.after_match()

                for bid in game.bids:

                    player = game.find_player(bid["player_id"])
                    value = player_value(player["talent"], player["level"])

                    self.assertGreaterEqual(
                        bid["amount"],
                        round(
                            1.2 * sell_value(player["talent"], player["level"])
                        )
                    )
                    self.assertLessEqual(bid["amount"], 0.8 * value + 1)
                    self.assertLessEqual(len(game.bids), 2)
                    self.assertNotIn(
                        bid["club"], [t["name"] for t in game.league["teams"]]
                    )

            arrived += game.next_bid_id - 1

        self.assertGreater(arrived, 20)

    def test_slot_limit(self):

        game = self.bid_game()

        for player in game.bench:
            self.force_bid(game, player)

        before = list(game.bids)

        game.match_count = 7
        game.after_match()

        self.assertEqual(game.bids[0]["id"], before[0]["id"])
        self.assertEqual(len(game.bids), 2)

    def test_creation_is_deterministic(self):

        results = []

        for _ in range(2):

            game = self.bid_game(5)

            for _ in range(48):
                game.after_match()

            results.append(game.bids)

        self.assertEqual(results[0], results[1])

    def test_creation_does_not_use_self_rng(self):

        game = self.bid_game()
        game.market_matches_left = 10 ** 6

        state = game.rng.getstate()

        for _ in range(48):
            game.after_match()

        self.assertEqual(game.rng.getstate(), state)

    def test_bid_expires(self):

        game = self.bid_game()
        bid = self.force_bid(game, game.bench[0])

        name = game.bench[0]["name"]

        for _ in range(game_module.BID_DEADLINE_MATCHES - 1):
            game.after_match()

        self.assertEqual(len(game.bids), 1)
        self.assertEqual(game.bids[0]["matches_left"], 1)

        game.after_match()

        self.assertEqual(game.bids, [])
        self.assertEqual(
            game.messages[-1], f"Club de Prueba retiró la oferta por {name}."
        )
        self.assertIn(bid["player_id"], [p["id"] for p in game.bench])

    def test_accept_bench_bid(self):

        game = self.bid_game()
        player = game.bench[0]

        bid = self.force_bid(game, player, 7777)
        coins = game.coins

        self.assertTrue(game.accept_bid(bid["id"]))
        self.assertEqual(game.coins, coins + 7777)
        self.assertNotIn(player, game.bench)
        self.assertEqual(game.bids, [])

    def test_accept_starter_bid_with_replacement(self):

        game = self.bid_game()

        starter = game.players[2]
        strong = bench_player(game, "DEF", 1.2, 25)
        bid = self.force_bid(game, starter, 9000)

        self.assertTrue(game.accept_bid(bid["id"]))
        self.assertIs(game.players[2], strong)
        self.assertNotIn(starter, game.all_players())
        self.assertEqual(len(game.players), 11)

    def test_accept_starter_bid_without_replacement(self):

        game = self.bid_game()

        starter = game.players[0]
        bid = self.force_bid(game, starter, 9000)

        view = game.get_state(0.0)["bids"][0]

        self.assertTrue(view["needs_replacement"])

        coins = game.coins

        self.assertFalse(game.accept_bid(bid["id"]))
        self.assertEqual(
            game.messages[-1],
            "No tenés reemplazo en el banco para ese puesto."
        )
        self.assertEqual(game.coins, coins)
        self.assertIs(game.players[0], starter)
        self.assertEqual(len(game.bids), 1)

    def test_reject_bid(self):

        game = self.bid_game()
        bid = self.force_bid(game, game.bench[0])

        self.assertTrue(game.reject_bid(bid["id"]))
        self.assertEqual(game.bids, [])
        self.assertFalse(game.reject_bid(bid["id"]))

    def test_selling_or_retiring_drops_the_bid(self):

        game = self.bid_game()

        sold = game.bench[0]
        self.force_bid(game, sold)
        game.sell_player(sold["id"])

        self.assertEqual(game.bids, [])

        retiring = game.bench[0]
        retiring.update(age=34, retire_age=35)
        self.force_bid(game, retiring)

        game.advance_ages()
        game.retire_players()

        self.assertEqual(game.bids, [])

    def test_orphan_bids_are_dropped_on_load(self):

        game = self.bid_game()
        self.force_bid(game, game.bench[0])

        data = json.loads(json.dumps(game.to_dict()))
        data["bids"].append({
            "id": 50, "player_id": 9999, "club": "X", "amount": 10,
            "matches_left": 3
        })
        data["bids"].append("basura")

        loaded = Game.from_dict(data)

        self.assertEqual(len(loaded.bids), 1)
        self.assertGreater(loaded.next_bid_id, 1)

    def test_view_shape(self):

        game = self.bid_game()
        self.force_bid(game, game.bench[0], 4321)

        view = game.get_state(0.0)["bids"][0]

        self.assertEqual(view["amount"], 4321)
        self.assertEqual(view["club"], "Club de Prueba")
        self.assertEqual(view["player"]["position"], game.bench[0]["position"])
        self.assertFalse(view["player"]["is_starter"])
        self.assertFalse(view["needs_replacement"])
        self.assertIn("sell_value", view)

    def test_age_factor_for_bids(self):

        self.assertEqual(game_module.bid_age_factor(24), 1.0)
        self.assertEqual(game_module.bid_age_factor(30), 0.85)
        self.assertEqual(game_module.bid_age_factor(32), 0.60)
        self.assertEqual(game_module.bid_age_factor(36), 0.40)


class MigrateV8Tests(RealRollsCase):

    def v7_data(self, seed=6):

        game = Game(rng=random.Random(seed), now=0.0)

        for _ in range(3):
            game.play_round(1000.0 + _ * 20)

        return game_module_as_v7(json.loads(json.dumps(game.to_dict())))

    def test_migrates_to_v8(self):

        data = migrate_save(self.v7_data())

        self.assertEqual(data["version"], 9)
        self.assertEqual(data["formation"], "4-3-3")
        self.assertEqual(data["style"], "equilibrado")
        self.assertEqual(data["hall_of_fame"], [])
        self.assertEqual(data["bids"], [])
        self.assertEqual(data["next_bid_id"], 1)
        self.assertEqual(data["match_count"], 0)

        for player in data["players"] + data["bench"]:

            self.assertTrue(20 <= player["age"] <= 27)
            self.assertIsNone(player["joined_season"])
            self.assertEqual(player["titles"], 0)
            self.assertIn("trait", player)

        for offer in data["market"]:
            self.assertTrue(19 <= offer["age"] <= 30)

    def test_keeps_existing_age_and_prices(self):

        data = self.v7_data()

        data["players"][0]["age"] = 19
        data["market"][0]["price"] = 1234

        migrated = migrate_save(data)

        self.assertEqual(migrated["players"][0]["age"], 19)
        self.assertEqual(migrated["market"][0]["price"], 1234)

    def test_migration_is_stable(self):

        game = Game.from_dict(self.v7_data())

        once = json.loads(json.dumps(game.to_dict()))
        twice = Game.from_dict(copy.deepcopy(once)).to_dict()

        self.assertEqual(json.loads(json.dumps(twice)), once)

    def test_loaded_game_keeps_playing(self):

        game = Game.from_dict(self.v7_data())

        game.tick(game.last_tick + 3600)

        self.assertTrue(game.get_state(game.last_tick))

    def test_real_save_keeps_squad_and_does_not_retire(self):

        path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "saves", "real.json"
        )

        if not os.path.exists(path):
            self.skipTest("No hay saves/real.json")

        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if data.get("version", 0) >= 8:
            self.skipTest("El save real ya tiene edades (v8 o más)")

        first = Game.from_dict(data)
        second = Game.from_dict(data)

        self.assertEqual(
            [(p["id"], p["level"], p["talent"]) for p in first.players],
            [(p["id"], p["level"], p["talent"]) for p in data["players"]]
        )

        for player in first.all_players():
            self.assertTrue(20 <= player["age"] <= 27)

        self.assertEqual(
            [p["trait"] for p in first.all_players()],
            [p["trait"] for p in second.all_players()]
        )

        power = first.team_power()
        before = Game.from_dict(data).team_power()["strength"]

        for _ in range(3):

            first.league["finished"] = True
            first.season_result = {
                "outcome": "permanece", "new_division": first.division,
                "position": 4, "prize": 0, "champion": False, "awards": []
            }
            first.next_season()

        self.assertEqual(first.last_retired, [])
        self.assertEqual(len(first.players), 11)
        self.assertGreaterEqual(
            first.team_power()["strength"], 0.95 * before
        )
        self.assertGreater(power["strength"], 0)


if __name__ == "__main__":
    unittest.main()
