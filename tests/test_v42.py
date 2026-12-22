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
    BOARD_FIRST_TARGET, BOARD_PENALTY, CONTRACT_MAX, CONTRACT_RENEW_SEASONS,
    DREAM_CAP_BONUS, ERA_INCOME_MULT, FANS_START, LOAN_MATCHES,
    LOAN_SLOTS, MAX_LEVEL, MATCH_COOLDOWN, REAL_PLAYER_BY_ID, Game,
    clean_board, clean_dream, clean_fans, contract_default, contract_left,
    never_retires, pick_dream, player_form, rarity_of, stadium_income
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


def make_youth(game, age=17, position="DEL", level=5):
    youth = game.generate_youth(
        {"region": "sudamerica", "position": position, "cost": 100},
        rng=random.Random(9)
    )
    youth["age"] = age
    youth["level"] = level
    youth["xp"] = 0.0
    youth["talent"] = 1.0
    youth.pop("trained_talent", None)
    youth.pop("trait", None)
    game.academy.append(youth)

    return youth


# ======================================================
# CONTRATOS
# ======================================================

class ContractTests(unittest.TestCase):

    def test_default_is_lazy_deterministic_and_staggered(self):
        game = make()

        for player in game.all_players():
            self.assertNotIn("contract", player)
            self.assertTrue(2 <= contract_left(player) <= 4)
            self.assertEqual(contract_left(player), contract_default(player))

        again = make()
        self.assertEqual(
            [contract_left(p) for p in game.all_players()],
            [contract_left(p) for p in again.all_players()]
        )
        self.assertGreater(
            len({contract_left(p) for p in game.all_players()}), 1
        )

    def test_new_signings_get_three_seasons(self):
        game = make()
        youth = make_youth(game)

        self.assertTrue(game.promote_youth(youth["id"]))
        self.assertEqual(game.bench[-1]["contract"], 3)

    def test_season_change_takes_one_year(self):
        game = make()

        for player in game.all_players():
            player["contract"] = 3

        game.process_contracts()

        for player in game.all_players():
            self.assertEqual(player["contract"], 2)

    def test_full_season_decrements_through_next_season(self):
        game = make()

        for player in game.all_players():
            player["contract"] = 3
            player["retire_age"] = 99

        finish_league(game)
        self.assertTrue(game.next_season())

        for player in game.all_players():
            self.assertEqual(player["contract"], 2)

    def test_renew_costs_by_rarity_and_adds_seasons(self):
        game = make()
        player = game.players[3]
        player["contract"] = 1
        player["talent"] = 0.95
        before = game.coins
        cost = game.renew_cost(player)

        self.assertEqual(cost, game_module.CONTRACT_RENEW_MULT[0]
                         * game.win_unit())
        self.assertTrue(game.renew_contract(player["id"]))
        self.assertEqual(game.coins, before - cost)
        self.assertEqual(player["contract"], 1 + CONTRACT_RENEW_SEASONS)

        player["talent"] = 1.35
        self.assertEqual(rarity_of(player["talent"]), "legend")
        self.assertEqual(
            game.renew_cost(player),
            round(game_module.CONTRACT_RENEW_MULT[3] * game.win_unit())
        )

    def test_cannot_renew_early_or_without_coins(self):
        game = make()
        player = game.players[3]
        player["contract"] = 3

        self.assertFalse(game.renew_contract(player["id"]))
        self.assertEqual(player["contract"], 3)

        player["contract"] = 1
        game.coins = 0

        self.assertFalse(game.renew_contract(player["id"]))
        self.assertEqual(player["contract"], 1)
        self.assertFalse(game.renew_contract(99999))

    def test_contract_never_exceeds_max(self):
        game = make()
        player = game.players[3]
        player["contract"] = 1
        game.extend_contract(player)
        game.extend_contract(player)
        game.extend_contract(player)

        self.assertEqual(player["contract"], CONTRACT_MAX)

    def test_expired_without_renewal_wants_out_with_a_bid(self):
        game = make()
        player = game.bench[0] if game.bench else game.players[3]
        player["contract"] = 1
        game.coins = 0
        value = game_module.player_value(player["talent"], player["level"])

        game.process_contracts()

        self.assertTrue(player["wants_out"])
        self.assertEqual(player_form(player), "bad")

        bids = [b for b in game.bids if b["player_id"] == player["id"]]

        self.assertEqual(len(bids), 1)
        self.assertTrue(bids[0]["forced"])
        self.assertGreaterEqual(
            bids[0]["amount"],
            round(game_module.BID_MIN_OVER_SELL
                  * game_module.sell_value(player["talent"],
                                           player["level"]))
        )
        self.assertLessEqual(
            bids[0]["amount"], round(value * game_module.WANTS_OUT_BID_MULT)
            + 1
        )

        view = game.bid_view(bids[0])
        self.assertTrue(view["wants_out"])

    def test_wants_out_stays_bad_and_cannot_be_motivated(self):
        game = make()
        player = game.players[3]
        player["contract"] = 1
        game.coins = 0
        game.process_contracts()

        for _ in range(30):
            game.update_form()
            self.assertEqual(player_form(player), "bad")

        view = game.player_view(player, True)
        self.assertTrue(view["wants_out"])
        self.assertFalse(view["can_motivate"])
        self.assertTrue(view["can_renew"])

        game.coins = 10 ** 6
        self.assertFalse(game.motivate_player(player["id"]))

    def test_forced_bid_does_not_use_common_slots(self):
        game = make()
        game.coins = 0

        for index in range(4):
            game.players[index]["contract"] = 1

        game.process_contracts()
        forced = [b for b in game.bids if b.get("forced")]

        self.assertEqual(len(forced), 4)
        self.assertGreater(len(forced), game_module.BID_SLOTS)

        game.match_count = game_module.BID_CHECK_MATCHES - 1
        game.update_bids()

        self.assertEqual(
            len([b for b in game.bids if b.get("forced")]), 4
        )

    def test_renewing_a_wants_out_clears_everything(self):
        game = make()
        player = game.players[3]
        player["contract"] = 1
        game.coins = 0
        game.process_contracts()
        game.coins = 10 ** 6

        self.assertTrue(game.renew_contract(player["id"]))
        self.assertNotIn("wants_out", player)
        self.assertNotEqual(player_form(player), "bad")
        self.assertEqual(
            [b for b in game.bids if b["player_id"] == player["id"]], []
        )
        self.assertEqual(player["contract"], CONTRACT_RENEW_SEASONS)

    def test_accepting_the_bid_sells_and_clears_state(self):
        game = make()
        player = game.bench[0] if game.bench else None

        if player is None:
            youth = make_youth(game)
            game.promote_youth(youth["id"])
            player = game.bench[0]

        player["contract"] = 1
        game.coins = 0
        game.process_contracts()
        bid = next(b for b in game.bids if b["player_id"] == player["id"])

        self.assertTrue(game.accept_bid(bid["id"]))
        self.assertIsNone(game.find_player(player["id"]))
        self.assertEqual(game.coins, bid["amount"])
        self.assertEqual(game.bids, [])

    def test_selling_a_wants_out_drops_its_bid(self):
        game = make()
        youth = make_youth(game)
        game.promote_youth(youth["id"])
        player = game.bench[0]
        player["contract"] = 1
        game.coins = 0
        game.process_contracts()

        self.assertTrue(game.sell_player(player["id"]))
        self.assertEqual(game.bids, [])

    def test_auto_mode_renews_when_affordable(self):
        game = make()
        game.auto_playing = True

        for player in game.all_players():
            player["contract"] = 1

        count = len(game.all_players())
        game.process_contracts()

        self.assertEqual(game.bids, [])

        for player in game.all_players():
            self.assertNotIn("wants_out", player)
            self.assertEqual(player["contract"], CONTRACT_RENEW_SEASONS)

        self.assertLess(game.coins, 10 ** 9)
        self.assertEqual(count, len(game.all_players()))

    def test_auto_mode_without_coins_lets_them_go(self):
        game = make()
        game.auto_playing = True
        game.coins = 0

        for player in game.all_players():
            player["contract"] = 1

        game.process_contracts()

        self.assertTrue(all(p.get("wants_out") for p in game.all_players()))

    def test_manual_play_does_not_renew_for_you(self):
        game = make()

        for player in game.all_players():
            player["contract"] = 1

        game.process_contracts()

        self.assertTrue(all(p.get("wants_out") for p in game.all_players()))
        self.assertEqual(game.coins, 10 ** 9)

    def test_renew_all_goes_by_value_within_coins(self):
        game = make()
        game.coins = game.win_unit() * 2

        for player in game.players[:4]:
            player["contract"] = 1
            player["talent"] = 0.9

        self.assertEqual(game.renew_expiring(), 2)
        self.assertEqual(game.coins, 0)

    def test_stars_and_idols_have_contracts_but_are_not_sold_silently(self):
        game = make()
        star_id = next(iter(REAL_PLAYER_BY_ID))
        star = game.players[9]
        star["real_player_id"] = star_id
        idol = game.players[8]
        idol["eternal"] = True

        self.assertTrue(never_retires(star))
        self.assertTrue(never_retires(idol))
        self.assertIsNotNone(contract_left(star))
        self.assertIsNotNone(contract_left(idol))
        self.assertEqual(
            game.renew_cost(star),
            round(game_module.CONTRACT_RENEW_MULT[-1] * game.win_unit())
        )

        star["contract"] = 1
        idol["contract"] = 1
        game.coins = 0
        game.process_contracts()

        self.assertTrue(star["wants_out"] and idol["wants_out"])
        self.assertIsNotNone(game.find_player(star["id"]))
        self.assertIsNotNone(game.find_player(idol["id"]))

        # la oferta existe pero hay que aceptarla a mano
        self.assertEqual(
            {b["player_id"] for b in game.bids}, {star["id"], idol["id"]}
        )

        game.coins = 10 ** 6
        self.assertTrue(game.renew_contract(star["id"]))
        self.assertNotIn("wants_out", star)

    def test_expiring_list_and_view(self):
        game = make()
        game.players[0]["contract"] = 1
        game.players[1]["contract"] = 3
        view = game.get_state(0.0)["contracts"]

        ids = [row["id"] for row in view["expiring"]]

        self.assertIn(game.players[0]["id"], ids)
        self.assertNotIn(game.players[1]["id"], ids)

    def test_raise_event_prefers_excellent_players(self):
        game = make()

        with patch.object(
            Game, "performance_score",
            lambda self, p: 0.9 if p is game.players[5] else 0.1
        ):
            game.rng = random.Random(1)
            pool = game.event_targets("angry", "motivated")
            stars = [
                p for p in pool
                if game_module.performance_label(game.performance_score(p))
                == "Excelente"
            ]

        self.assertEqual(stars, [game.players[5]])


# ======================================================
# CESIONES
# ======================================================

class LoanTests(unittest.TestCase):

    def test_loan_lifecycle(self):
        game = make()
        youth = make_youth(game)

        self.assertTrue(game.loan_youth(youth["id"]))
        self.assertEqual(youth["loan"]["matches_left"], LOAN_MATCHES)
        self.assertEqual(youth["loan"]["xp_mult"], 2.0)
        self.assertTrue(youth["loan"]["club"])

        for _ in range(LOAN_MATCHES - 1):
            game.after_match()

        self.assertIn("loan", youth)
        self.assertEqual(youth["loan"]["matches_left"], 1)

        game.after_match()
        self.assertNotIn("loan", youth)

    def test_return_gives_a_bit_of_talent_within_room(self):
        game = make()
        youth = make_youth(game)
        youth["talent"] = 1.0
        game.loan_youth(youth["id"])

        for _ in range(LOAN_MATCHES):
            game.after_match()

        self.assertAlmostEqual(youth["talent"], 1.01, places=5)
        self.assertAlmostEqual(youth["trained_talent"], 0.01, places=5)

    def test_return_bonus_is_clamped_by_room(self):
        game = make()
        youth = make_youth(game)
        youth["talent"] = game_module.RARITIES[-1][3] - 0.004
        game.loan_youth(youth["id"])

        for _ in range(LOAN_MATCHES):
            game.after_match()

        self.assertLessEqual(youth["talent"], game_module.RARITIES[-1][3])
        self.assertAlmostEqual(
            youth["talent"], game_module.RARITIES[-1][3], places=5
        )

    def test_recall_gives_nothing(self):
        game = make()
        youth = make_youth(game)
        game.loan_youth(youth["id"])

        self.assertTrue(game.recall_youth(youth["id"]))
        self.assertNotIn("loan", youth)
        self.assertEqual(youth["talent"], 1.0)
        self.assertFalse(game.recall_youth(youth["id"]))

    def test_rules_age_and_slots(self):
        game = make()
        small = make_youth(game, age=16)

        self.assertFalse(game.loan_youth(small["id"]))

        first = make_youth(game)
        second = make_youth(game)
        third = make_youth(game)

        self.assertTrue(game.loan_youth(first["id"]))
        self.assertFalse(game.loan_youth(first["id"]))
        self.assertTrue(game.loan_youth(second["id"]))
        self.assertEqual(LOAN_SLOTS, 2)
        self.assertFalse(game.loan_youth(third["id"]))
        self.assertFalse(game.loan_youth(99999))

    def test_xp_doubles_while_away(self):
        game = make()
        home = make_youth(game, level=1)
        away = make_youth(game, level=1)
        game.loan_youth(away["id"])

        self.assertAlmostEqual(
            game.youth_xp_rate(away), 2 * game.youth_xp_rate(home)
        )

        game.academy_grow(100)

        self.assertGreater(away["level"] + away["xp"] / 1000,
                           home["level"] + home["xp"] / 1000)

        view = game.youth_view(away)
        self.assertAlmostEqual(
            view["xp_per_sec"], round(game.youth_xp_rate(away), 4)
        )
        self.assertFalse(view["can_loan"])
        self.assertIsNotNone(view["loan"])

    def test_away_youth_cannot_train_promote_or_sell(self):
        game = make()
        youth = make_youth(game)
        game.loan_youth(youth["id"])
        coins = game.coins

        self.assertFalse(game.train_youth(youth["id"])[0])
        self.assertFalse(game.promote_youth(youth["id"]))
        self.assertFalse(
            game.promote_youth(youth["id"], game.players[9]["id"])
        )
        self.assertFalse(game.sell_youth(youth["id"]))
        self.assertFalse(game.youth_can_improve(youth))
        self.assertEqual(game.coins, coins)
        self.assertIn(youth, game.academy)

    def test_loans_survive_season_change(self):
        game = make()
        youth = make_youth(game)
        game.loan_youth(youth["id"])
        game.complete_season_processes()

        self.assertIn("loan", youth)

    def test_loan_roundtrip_in_save(self):
        game = make()
        youth = make_youth(game)
        game.loan_youth(youth["id"])
        game.after_match()

        loaded = Game.from_dict(copy.deepcopy(game.to_dict()))
        saved = next(y for y in loaded.academy if y["id"] == youth["id"])

        self.assertEqual(saved["loan"]["matches_left"], LOAN_MATCHES - 1)

        data = game.to_dict()
        data["academy"][0]["loan"] = {"club": 5, "matches_left": "x"}
        loaded = Game.from_dict(data)

        self.assertNotIn("loan", loaded.academy[0])


# ======================================================
# SUEÑOS
# ======================================================

class DreamTests(unittest.TestCase):

    def test_promote_assigns_a_deterministic_dream(self):
        first = make()
        second = make()
        a = make_youth(first)
        b = make_youth(second)

        first.promote_youth(a["id"])
        second.promote_youth(b["id"])

        dream = first.bench[-1]["dream"]

        self.assertEqual(dream, second.bench[-1]["dream"])
        self.assertIn(dream["key"], game_module.DREAM_KINDS)
        self.assertEqual(dream["progress"], 0)
        self.assertFalse(dream["done"])
        self.assertEqual(dream["target"],
                         game_module.DREAM_KINDS[dream["key"]][1])

    def test_dream_does_not_touch_the_game_rng(self):
        game = make()
        youth = make_youth(game)
        state = game.rng.getstate()
        game.promote_youth(youth["id"])

        self.assertEqual(game.rng.getstate(), state)

    def test_defenders_and_keepers_do_not_dream_of_goals(self):
        for number in range(60):
            for position in ("ARQ", "DEF"):
                dream = pick_dream({
                    "id": number, "name": "N%d" % number,
                    "position": position
                })
                self.assertNotEqual(dream["key"], "goals")

        kinds = {
            pick_dream({"id": n, "name": "X%d" % n, "position": "DEL"})["key"]
            for n in range(80)
        }
        self.assertEqual(kinds, set(game_module.DREAM_KINDS))

    def test_fulfilment_raises_cap_and_form(self):
        game = make()
        player = game.players[3]
        player["level_cap"] = 50
        player["dream"] = {"key": "matches", "target": 30, "progress": 29,
                           "done": False}
        player["form"] = "bad"

        game.feed_dream("matches", [player])

        self.assertTrue(player["dream"]["done"])
        self.assertEqual(player["level_cap"], 50 + DREAM_CAP_BONUS)
        self.assertEqual(player_form(player), "good")

        # no se cumple dos veces
        game.feed_dream("matches", [player])
        self.assertEqual(player["level_cap"], 50 + DREAM_CAP_BONUS)

    def test_cap_bonus_is_clamped_to_max_level(self):
        game = make()
        player = game.players[3]
        player["level_cap"] = MAX_LEVEL - 2
        player["dream"] = {"key": "title", "target": 1, "progress": 0,
                           "done": False}

        game.feed_dream("title", [player])

        self.assertEqual(player["level_cap"], MAX_LEVEL)

    def test_only_matching_kind_progresses(self):
        game = make()
        player = game.players[9]
        player["dream"] = {"key": "goals", "target": 10, "progress": 0,
                           "done": False}

        game.feed_dream("matches", [player])
        self.assertEqual(player["dream"]["progress"], 0)

        game.register_stats([player["id"]])
        self.assertEqual(player["dream"]["progress"], 1)

    def test_matches_feed_from_register_stats(self):
        game = make()
        player = game.players[3]
        player["dream"] = {"key": "matches", "target": 2, "progress": 0,
                           "done": False}
        player["level_cap"] = 40

        game.register_stats([])
        self.assertEqual(player["dream"]["progress"], 1)
        game.register_stats([])
        self.assertTrue(player["dream"]["done"])
        self.assertEqual(player["level_cap"], 40 + DREAM_CAP_BONUS)

    def test_classic_and_title_dreams(self):
        game = make()
        classic = game.players[3]
        classic["dream"] = {"key": "classic", "target": 1, "progress": 0,
                            "done": False}
        champion = game.bench[0] if game.bench else game.players[4]
        champion["dream"] = {"key": "title", "target": 1, "progress": 0,
                             "done": False}

        game.classic = {"name": "X", "played": 0, "won": 0, "drawn": 0,
                        "lost": 0, "gf": 0, "gc": 0, "history": []}
        game.record_classic("league", "Fecha 1", True, 1, 0, True, False,
                            None)

        self.assertTrue(classic["dream"]["done"])

        game.award_trophy("league")

        self.assertTrue(champion["dream"]["done"])

    def test_clean_dream(self):
        self.assertIsNone(clean_dream(None))
        self.assertIsNone(clean_dream({"key": "nope"}))
        self.assertIsNone(
            clean_dream({"key": "goals", "progress": "x", "done": False})
        )
        self.assertEqual(
            clean_dream({"key": "goals", "progress": 99, "done": False}),
            {"key": "goals", "target": 10, "progress": 10, "done": False}
        )

    def test_dream_view(self):
        game = make()
        player = game.players[3]

        self.assertIsNone(game.player_view(player, True)["dream"])

        player["dream"] = pick_dream(player)
        view = game.player_view(player, True)["dream"]

        self.assertEqual(view["bonus"], DREAM_CAP_BONUS)
        self.assertFalse(view["done"])


# ======================================================
# HINCHADA
# ======================================================

class FansTests(unittest.TestCase):

    def test_default_and_bounds(self):
        game = make()

        self.assertEqual(game.fans, FANS_START)

        game.change_fans(500)
        self.assertEqual(game.fans, 100)
        game.change_fans(-500)
        self.assertEqual(game.fans, 0)

    def test_results_move_the_fans(self):
        game = make()

        game.update_fans("win", False)
        self.assertEqual(game.fans, 53)
        game.update_fans("win", True)
        self.assertEqual(game.fans, 59)
        game.update_fans("draw", False)
        self.assertEqual(game.fans, 59)
        game.update_fans("loss", False)
        self.assertEqual(game.fans, 56)
        game.update_fans("loss", True)
        self.assertEqual(game.fans, 51)

    def test_count_match_updates_fans(self):
        game = make()
        game.count_match(2, 0, "win", 10, False)
        self.assertEqual(game.fans, FANS_START + game_module.FANS_WIN)
        game.count_match(0, 2, "loss", 0, False)
        self.assertEqual(game.fans, FANS_START)

    def test_title_gives_ten(self):
        game = make()
        game.award_trophy("league")

        self.assertEqual(game.fans, FANS_START + game_module.FANS_TITLE)

    def test_drift_to_neutral_at_season_start(self):
        game = make()
        game.fans = 90
        game.drift_fans()
        self.assertEqual(game.fans, 70)
        game.fans = 10
        game.drift_fans()
        self.assertEqual(game.fans, 30)
        game.fans = 50
        game.drift_fans()
        self.assertEqual(game.fans, 50)

    def test_income_factor_in_every_view(self):
        game = make()
        base = stadium_income(game.facilities["stadium"], game.division)

        self.assertAlmostEqual(game.coins_per_sec(), base)

        game.facilities["stadium"] = 3
        base = stadium_income(3, game.division)
        game.fans = 100
        factor = 1 + game_module.FANS_INCOME_SPAN * 0.5

        self.assertAlmostEqual(game.fans_income_mult(), factor)
        self.assertAlmostEqual(game.coins_per_sec(), base * factor)

        state = game.get_state(0.0)

        self.assertAlmostEqual(state["coins_per_sec"],
                               game.inc(base * factor))
        self.assertAlmostEqual(state["income"]["stadium"],
                               game.inc(base * factor))

        effect = game.facility_effect("stadium", 3)
        self.assertIn("%.2f" % game.inc(base * factor), effect)

        game.fans = 0
        self.assertAlmostEqual(
            game.coins_per_sec(),
            base * (1 - game_module.FANS_INCOME_SPAN * 0.5)
        )

    def test_income_is_actually_earned(self):
        game = make()
        game.facilities["stadium"] = 5
        game.fans = 100
        game.coin_buffer = 0.0
        totals = {"xp": 0.0, "levels": 0, "stadium": 0, "players": 0}

        with patch.object(Game, "collect_player_income", lambda s, c: 0):
            game.accrue(1000.0, totals)

        expected = 1000.0 * game.coins_per_sec()

        self.assertAlmostEqual(totals["stadium"], expected, delta=1.0)

    def test_neutral_fans_change_nothing(self):
        game = make()

        self.assertEqual(game.fans_attack_mult(), 1.0)
        self.assertEqual(game.fans_income_mult(), 1.0)

    def test_home_offense_only_in_your_home_games(self):
        game = make()
        game.fans = 100
        seen = []
        real = game_module.expected_goals

        def spy(offense, defense, home):
            seen.append((offense, home))
            return real(offense, defense, home)

        mine = next(t for t in game.league["teams"] if t["is_player"])
        other = [t for t in game.league["teams"] if not t["is_player"]]

        with patch.object(game_module, "expected_goals", spy):
            game.simulate_match(mine, other[0], False)
            home_mine = seen[0][0]
            game.fans = FANS_START
            seen.clear()
            game.simulate_match(mine, other[0], False)
            home_neutral = seen[0][0]
            self.assertAlmostEqual(
                home_mine / home_neutral, 1 + game_module.FANS_ATTACK
            )

            # visitante: sin bono
            game.fans = 100
            seen.clear()
            game.simulate_match(other[0], mine, False)
            away_hi = seen[1][0]
            game.fans = FANS_START
            seen.clear()
            game.simulate_match(other[0], mine, False)
            away_lo = seen[1][0]
            self.assertAlmostEqual(away_hi, away_lo)

            # partido ajeno: sin bono
            game.fans = 100
            seen.clear()
            game.simulate_match(other[0], other[1], False)
            hi = seen[0][0]
            game.fans = FANS_START
            seen.clear()
            game.simulate_match(other[0], other[1], False)
            self.assertAlmostEqual(hi, seen[0][0])

    def test_low_fans_hurt_at_home(self):
        game = make()
        game.fans = 0

        self.assertAlmostEqual(
            game.fans_attack_mult(), 1 - game_module.FANS_ATTACK
        )

    def test_clean_fans(self):
        self.assertEqual(clean_fans(None), FANS_START)
        self.assertEqual(clean_fans("x"), FANS_START)
        self.assertEqual(clean_fans(True), FANS_START)
        self.assertEqual(clean_fans(250), 100)
        self.assertEqual(clean_fans(-4), 0)
        self.assertEqual(clean_fans(float("nan")), FANS_START)
        self.assertEqual(clean_fans(61.4), 61)

    def test_view(self):
        game = make()
        game.fans = 85
        view = game.get_state(0.0)["fans"]

        self.assertEqual(view["value"], 85)
        self.assertEqual(view["label"], "En llamas")
        self.assertGreater(view["income_pct"], 0)


# ======================================================
# DIRECTIVA
# ======================================================

class BoardTests(unittest.TestCase):

    def test_first_target_and_view(self):
        game = make()

        self.assertEqual(game.board["season"], 1)
        self.assertEqual(game.board["target_position"], BOARD_FIRST_TARGET)
        self.assertIsNone(game.board["met"])

        view = game.get_state(0.0)["board"]

        self.assertEqual(view["target"], BOARD_FIRST_TARGET)
        self.assertEqual(view["reward"], game.inc(game.board["reward"]))

    def test_target_follows_last_position(self):
        game = make()
        game.history = [{
            "season": 0, "era": 1, "division": game.division, "position": 4,
            "points": 0, "gf": 0, "ga": 0, "scorer": None,
            "scorer_goals": 0, "league": False, "cup": False,
            "confines": False
        }]
        game.season = 1
        game.history[0]["season"] = 0

        self.assertEqual(game.board_target(), 3)

        game.history[0]["position"] = 1
        self.assertEqual(game.board_target(), game_module.PROMOTION_SLOTS)

        game.history[0]["position"] = 8
        self.assertEqual(game.board_target(), game_module.BOARD_MAX_TARGET)

        # venías de una categoría más baja (ascendiste): hay que salvarse
        game.history[0]["division"] = game.division + 1
        self.assertEqual(game.board_target(),
                         game_module.LEAGUE_SIZE
                         - game_module.RELEGATION_SLOTS)

        # venías de arriba (descendiste): se pide volver a pelear arriba
        game.history[0]["division"] = game.division - 1
        self.assertEqual(game.board_target(),
                         game_module.BOARD_RELEGATED_TARGET)

        game.history[0]["era"] = 2
        self.assertEqual(game.board_target(), BOARD_FIRST_TARGET)

    def test_met_pays_bonus_through_earn(self):
        game = make()
        game.era = 2
        game.set_board_goal()
        reward = game.board["reward"]
        game.board["target_position"] = 8

        with patch.object(Game, "earn", wraps=game.earn) as earn:
            finish_league(game)

        calls = [c.args[0] for c in earn.call_args_list]

        self.assertIn(reward, calls)
        self.assertTrue(game.board["met"])
        self.assertEqual(
            game.season_result["board"]["bonus"], reward * ERA_INCOME_MULT
        )

    def test_missed_cuts_ten_percent_of_the_prize(self):
        met = make()
        met.board["target_position"] = 8
        missed = make()
        missed.board["target_position"] = 1

        for game in (met, missed):
            game.league["teams"][0]["pts"] = 0

        finish_league(met)
        finish_league(missed)

        # misma temporada con la misma semilla: el puesto es el mismo
        position = met.season_result["position"]

        self.assertEqual(position, missed.season_result["position"])

        if position == 1:
            self.skipTest("quedó primero: la directiva no falla")

        base = met.scaled_prize(
            game_module.season_prize(position, met.division)
        )

        self.assertEqual(met.season_result["prize"], base)
        self.assertEqual(
            missed.season_result["prize"],
            base - round(base * BOARD_PENALTY)
        )
        self.assertFalse(missed.board["met"])
        self.assertEqual(missed.season_result["board"]["bonus"], 0)
        self.assertEqual(missed.season_result["board"]["cut"],
                         round(base * BOARD_PENALTY))

    def test_penalty_never_below_zero(self):
        game = make()
        game.board["target_position"] = 1

        with patch.object(Game, "scaled_prize", lambda s, v: 0):
            finish_league(game)

        self.assertGreaterEqual(game.season_result["prize"], 0)

        game = make()
        game.board["target_position"] = 1

        with patch.object(Game, "scaled_prize", lambda s, v: 1):
            finish_league(game)

        self.assertGreaterEqual(game.season_result["prize"], 0)

    def test_settled_once(self):
        game = make()
        game.board["target_position"] = 8
        self.assertIsNotNone(game.settle_board(3))
        self.assertIsNone(game.settle_board(3))

    def test_next_season_sets_a_new_goal(self):
        game = make()
        finish_league(game)
        position = game.season_result["position"]
        game.next_season()

        self.assertEqual(game.board["season"], 2)
        self.assertIsNone(game.board["met"])
        self.assertIn(
            game.board["target_position"],
            (position - 1, game_module.PROMOTION_SLOTS,
             game_module.LEAGUE_SIZE - game_module.RELEGATION_SLOTS,
             game_module.BOARD_RELEGATED_TARGET,
             game_module.BOARD_MAX_TARGET)
        )

    def test_clean_board(self):
        self.assertIsNone(clean_board(None))
        self.assertIsNone(clean_board({"season": 1}))
        self.assertIsNone(
            clean_board({"season": 1, "target_position": 99, "reward": 5})
        )
        self.assertEqual(
            clean_board({"season": 2, "target_position": 3, "reward": 5,
                         "met": "x"}),
            {"season": 2, "target_position": 3, "reward": 5, "met": None}
        )


# ======================================================
# GUARDADOS, REFUNDACIÓN Y RUTAS
# ======================================================

class SaveTests(unittest.TestCase):

    def test_roundtrip(self):
        game = make()
        game.fans = 77
        game.players[2]["contract"] = 5
        game.players[3]["wants_out"] = True
        game.players[4]["dream"] = {"key": "goals", "target": 10,
                                    "progress": 4, "done": False}
        loaded = Game.from_dict(copy.deepcopy(game.to_dict()))

        self.assertEqual(loaded.fans, 77)
        self.assertEqual(loaded.board, game.board)
        self.assertEqual(loaded.players[2]["contract"], 5)
        self.assertTrue(loaded.players[3]["wants_out"])
        self.assertEqual(loaded.players[4]["dream"]["progress"], 4)

    def test_old_save_without_keys_loads(self):
        game = make()
        data = copy.deepcopy(game.to_dict())

        for key in ("fans", "board"):
            data.pop(key)

        for group in ("players", "bench"):
            for player in data[group]:
                for key in ("contract", "wants_out", "dream"):
                    player.pop(key, None)

        loaded = Game.from_dict(data)

        self.assertEqual(loaded.fans, FANS_START)
        self.assertIsNotNone(loaded.board)
        self.assertEqual(loaded.board["season"], loaded.season)
        self.assertEqual(
            [contract_left(p) for p in loaded.all_players()],
            [contract_left(p) for p in game.all_players()]
        )
        self.assertEqual(loaded.coins_per_sec(), game.coins_per_sec())
        loaded.get_state(0.0)

    def test_bad_values_are_cleaned(self):
        game = make()
        data = copy.deepcopy(game.to_dict())
        data["fans"] = "mucha"
        data["board"] = {"season": "x"}
        data["players"][0]["contract"] = -4
        data["players"][1]["contract"] = 999
        data["players"][2]["wants_out"] = "si"
        data["players"][3]["dream"] = {"key": "nope"}
        loaded = Game.from_dict(data)

        self.assertEqual(loaded.fans, FANS_START)
        self.assertEqual(loaded.board["season"], loaded.season)
        self.assertNotIn("contract", loaded.players[0])
        self.assertNotIn("contract", loaded.players[1])
        self.assertNotIn("wants_out", loaded.players[2])
        self.assertNotIn("dream", loaded.players[3])

    def test_refound_resets_fans_board_and_contracts(self):
        game = make()
        game.division = 1
        game.start_season()
        game.era_top_seasons = 1
        game.fans = 95
        game.players[0]["wants_out"] = True
        game.players[0]["contract"] = 1
        game.bids.append({"id": 77, "player_id": game.players[0]["id"],
                          "club": "X", "amount": 5, "matches_left": 3,
                          "forced": True})

        self.assertTrue(game.refound("REFUNDAR"))

        self.assertEqual(game.fans, FANS_START)
        self.assertEqual(game.bids, [])
        self.assertEqual(game.board["target_position"], BOARD_FIRST_TARGET)
        self.assertEqual(game.board["season"], game.season)

        for player in game.all_players():
            self.assertNotIn("wants_out", player)

    def test_kept_idol_loses_contract_state(self):
        game = make()
        game.division = 1
        game.start_season()
        game.era_top_seasons = 1
        game.glory_upgrades["idolo"] = 1
        idol = game.players[9]
        idol["contract"] = 1
        idol["wants_out"] = True
        idol["dream"] = {"key": "title", "target": 1, "progress": 0,
                         "done": False}

        self.assertTrue(game.refound("REFUNDAR", keep_id=idol["id"]))

        kept = next(p for p in game.players if p.get("eternal"))

        for key in ("contract", "wants_out", "dream"):
            self.assertNotIn(key, kept)

    def test_state_shape(self):
        state = make().get_state(0.0)

        self.assertTrue(state["contracts"]["enabled"])
        self.assertIn("fans", state)
        self.assertIn("board", state)

        for player in state["players"]:
            for key in ("contract", "wants_out", "renew_cost", "can_renew",
                        "dream"):
                self.assertIn(key, player)


class RouteTests(unittest.TestCase):

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app_module.app.config["SAVE_PATH"] = os.path.join(
            tmp.name, "partida.json")
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)
        patcher = patch.object(app_module, "now", lambda: 1000.0)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.client = app_module.app.test_client()

    def test_renew_route(self):
        current = app_module.current_game()
        player = current.players[3]
        player["contract"] = 1
        current.coins = 10 ** 6

        reply = self.client.post(
            "/api/squad/renew", json={"player_id": player["id"]}
        ).get_json()

        self.assertTrue(reply["success"])
        self.assertEqual(
            app_module.current_game().players[3]["contract"],
            1 + CONTRACT_RENEW_SEASONS
        )

        for body in ({}, {"player_id": "x"}, {"player_id": 99999}):
            reply = self.client.post("/api/squad/renew", json=body)
            self.assertEqual(reply.status_code, 400)

        reply = self.client.post("/api/squad/renew", json={
            "player_id": app_module.current_game().players[3]["id"]
        }).get_json()
        self.assertFalse(reply["success"])

    def test_renew_all_route(self):
        current = app_module.current_game()
        current.coins = 10 ** 6
        current.players[0]["contract"] = 1
        current.players[1]["contract"] = 1

        reply = self.client.post(
            "/api/squad/renew", json={"all": True}
        ).get_json()

        self.assertTrue(reply["success"])
        self.assertEqual(reply["game"]["contracts"]["expiring"], [])

        reply = self.client.post(
            "/api/squad/renew", json={"all": True}
        ).get_json()
        self.assertFalse(reply["success"])

    def test_loan_route(self):
        current = app_module.current_game()
        youth = make_youth(current)

        reply = self.client.post(
            "/api/academy/loan", json={"youth_id": youth["id"]}
        ).get_json()
        self.assertTrue(reply["success"])

        reply = self.client.post(
            "/api/academy/loan",
            json={"youth_id": youth["id"], "action": "recall"}
        ).get_json()
        self.assertTrue(reply["success"])

        for body in ({}, {"youth_id": 99999},
                     {"youth_id": youth["id"], "action": "x"}):
            reply = self.client.post("/api/academy/loan", json=body)
            self.assertEqual(reply.status_code, 400)


if __name__ == "__main__":
    unittest.main()
