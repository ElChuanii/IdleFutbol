import copy
import glob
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
    HALFTIME_MAX_SUBS, HALFTIME_TIMEOUT, MATCH_COOLDOWN, PENALTY_KICKS,
    PENALTY_SUDDEN_MAX, RED_LAMBDA_CARDED, RED_LAMBDA_OTHER, Game,
    RecordingRng, TapeRng, unavailable
)

SAVES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "saves"
)


class FixedRandom:

    def __init__(self, roll, high=False):
        self.roll = roll
        self.high = high

    def random(self):
        return self.roll

    def randint(self, a, b):
        return b if self.high else a


def make(seed=7, coins=10 ** 9):
    game = Game(rng=random.Random(seed))
    game.coins = coins
    return game


def add_bench(game, position, **extra):
    """Suplente de un puesto (el banco arranca vacío)."""

    base = next(p for p in game.players if p["position"] == position)
    sub = dict(base, id=game.next_player_id, name=f"Suplente {position}")

    for key in ("special_training", "played_as", "injured", "suspended"):
        sub.pop(key, None)

    sub.update(extra)
    game.next_player_id += 1
    game.bench.append(sub)

    return sub


def snapshot(game):
    return json.dumps(game.to_dict(), sort_keys=True)


def drive(game, mode, steps, now=1000.0):
    """Juega `steps` partidos (liga y copa) de una de tres formas."""

    for i in range(steps):

        now += MATCH_COOLDOWN + 5

        if game.league["finished"]:
            game.next_season()

        play = game.play_cup if (game.cup_unlocked() and i % 2 == 0) \
            else game.play_round

        if mode == "sim":
            play(now)
            continue

        play(now, halftime=True, watch=True)

        if game.pending_match is not None:
            assert game.pending_match["phase"] == "halftime"
            assert game.resume_match(now, manual=False)

        assert game.pending_match is None

    return now


class EquivalenceTests(unittest.TestCase):

    def test_halftime_without_changes_matches_simular(self):

        for seed in (1, 2, 3, 4):

            sim = make(seed)
            watch = make(seed)

            drive(sim, "sim", 70)
            drive(watch, "ht", 70)

            self.assertEqual(snapshot(sim), snapshot(watch), seed)

    def test_step_by_step_identical(self):

        sim = make(5)
        watch = make(5)
        now = 1000.0

        for i in range(25):

            now += MATCH_COOLDOWN + 5

            if sim.league["finished"]:
                sim.next_season()
                watch.next_season()

            before = watch.league["round"]

            sim.play_round(now)
            watch.play_round(now, halftime=True, watch=True)

            self.assertEqual(watch.pending_match["phase"], "halftime")
            self.assertEqual(watch.league["round"], before)

            watch.resume_match(now)

            self.assertEqual(snapshot(sim), snapshot(watch), i)

    def test_manual_penalties_resolved_by_timeout_match_simular(self):

        for seed in (1, 2, 3):

            sim = make(seed)
            watch = make(seed)

            with patch.object(Game, "match_lambdas", lambda s, h, a: (0, 0)):
                now = 1000.0

                for _ in range(30):

                    now += MATCH_COOLDOWN + 5

                    if sim.league["finished"]:
                        sim.next_season()
                        watch.next_season()

                    if sim.cup_unlocked():
                        sim.play_cup(now)
                        watch.play_cup(now, watch=True)
                    else:
                        sim.play_round(now)
                        watch.play_round(now, watch=True)

                    if watch.pending_match is not None:
                        self.assertEqual(
                            watch.pending_match["phase"], "shootout"
                        )
                        watch.resolve_pending(now)

                    self.assertIsNone(watch.pending_match)

            self.assertEqual(snapshot(sim), snapshot(watch), seed)

    def test_fixed_random_works(self):

        for roll in (0.0, 0.5, 0.999):

            sim = Game(rng=FixedRandom(roll))
            watch = Game(rng=FixedRandom(roll))

            sim.play_round(1000.0)
            watch.play_round(1000.0, halftime=True, watch=True)
            watch.resume_match(1000.0)

            self.assertEqual(snapshot(sim), snapshot(watch))

    def test_tournament_and_confines(self):

        sim = make(3)
        watch = make(3)

        for game in (sim, watch):
            now = 1000.0

            while game.season < 2:
                while not game.league["finished"]:
                    now += MATCH_COOLDOWN + 1
                    game.play_round(now)

                game.next_season()

        now = 9000.0

        for kind in sorted(sim.tournaments):

            for game, ht in ((sim, False), (watch, True)):

                n = now

                while game.tournaments[kind]["status"] == "alive":

                    n += MATCH_COOLDOWN + 1

                    if ht:
                        self.assertTrue(game.play_tournament(
                            kind, n, halftime=True, watch=True
                        ))

                        if game.pending_match is not None:
                            game.resume_match(n, manual=False)
                    else:
                        self.assertTrue(game.play_tournament(kind, n))

            self.assertEqual(snapshot(sim), snapshot(watch))


class PendingTests(unittest.TestCase):

    def pending(self, seed=2):

        game = make(seed)
        game.play_round(1000.0, halftime=True, watch=True)

        return game

    def test_state_before_commit(self):

        game = self.pending()

        self.assertEqual(game.pending_match["phase"], "halftime")
        self.assertEqual(game.league["round"], 0)
        self.assertEqual(game.match_count, 0)
        self.assertIsNone(game.last_match)
        self.assertEqual(
            [t["pj"] for t in game.league["teams"]], [0] * 8
        )

        view = game.get_state(1001.0)["pending_match"]

        self.assertEqual(view["phase"], "halftime")
        self.assertEqual(view["max_subs"], HALFTIME_MAX_SUBS)
        self.assertTrue(
            all(e["minute"] <= 45 for e in view["match"]["events"])
        )

        timeline = game.pending_timeline()

        self.assertIsNotNone(timeline)

    def test_survives_to_dict_from_dict(self):

        game = self.pending()
        data = json.loads(json.dumps(game.to_dict()))
        loaded = Game.from_dict(data)

        self.assertEqual(loaded.pending_match, game.pending_match)

        self.assertTrue(game.resume_match(1000.0))
        self.assertTrue(loaded.resume_match(1000.0))

        self.assertEqual(game.last_match, loaded.last_match)
        self.assertEqual(
            game.league["teams"], loaded.league["teams"]
        )

    def test_old_saves_and_bad_pending_load(self):

        game = make()
        data = game.to_dict()
        data.pop("pending_match")
        data.pop("halftime_decide")

        loaded = Game.from_dict(data)

        self.assertIsNone(loaded.pending_match)
        self.assertFalse(loaded.halftime_decide)

        for junk in ("x", 5, {}, {"phase": "halftime"},
                     {"phase": "nope", "kind": "league"}):

            data["pending_match"] = junk

            self.assertIsNone(Game.from_dict(data).pending_match)

    def test_timeout_resolves_on_tick(self):

        game = self.pending()

        game.tick(1000.0 + HALFTIME_TIMEOUT - 1)

        self.assertIsNotNone(game.pending_match)

        game.tick(1000.0 + HALFTIME_TIMEOUT)

        self.assertIsNone(game.pending_match)
        self.assertEqual(game.league["round"], 1)

    def test_auto_play_and_next_season_resolve(self):

        game = self.pending()
        game.auto_step(2000.0, game_module.new_auto_summary())

        self.assertIsNone(game.pending_match)
        self.assertGreaterEqual(game.league["round"], 1)

        game = self.pending()
        game.league["finished"] = True
        game.next_season()

        self.assertIsNone(game.pending_match)

    def test_pending_blocks_other_matches(self):

        game = self.pending()

        self.assertFalse(game.play_round(2000.0))
        self.assertFalse(game.play_cup(2000.0))

    def test_unchanged_resume_equals_changed_only_in_second_half(self):

        sim = make(4)
        sim.play_round(1000.0)

        game = make(4)
        game.play_round(1000.0, halftime=True, watch=True)

        first = [
            e for e in game.pending_match["ht"]["events"]
            if e["kind"] == "goal"
        ]

        # Cambiar el estilo no toca lo que ya pasó
        game.resume_match(1000.0, style="ofensivo")

        goals = [
            e for e in game.last_match["events"]
            if e["kind"] == "goal" and e["minute"] <= 45
        ]

        self.assertEqual(
            [(e["minute"], e["side"]) for e in first],
            [(e["minute"], e["side"]) for e in goals]
        )
        self.assertEqual(game.style, "ofensivo")

    def test_subs_and_validation(self):

        game = self.pending()

        starter = next(p for p in game.players if p["position"] == "DEL")
        sub = add_bench(game, "DEL")
        wrong = add_bench(game, "ARQ")

        before = copy.deepcopy(game.players)

        self.assertFalse(
            game.resume_match(1000.0, subs=[(starter["id"], wrong["id"])])
        )
        self.assertIsNotNone(game.pending_match)
        self.assertEqual(game.players, before)

        too_many = [(starter["id"], sub["id"])] * (HALFTIME_MAX_SUBS + 1)

        self.assertFalse(game.resume_match(1000.0, subs=too_many))

        self.assertTrue(
            game.resume_match(1000.0, subs=[(starter["id"], sub["id"])])
        )
        self.assertIsNone(game.pending_match)
        self.assertTrue(any(p["id"] == sub["id"] for p in game.players))

    def test_guard_and_routes(self):

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        app_module.app.config["SAVE_PATH"] = os.path.join(
            tmp.name, "partida.json"
        )
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)

        clock = [1000.0]
        patcher = patch.object(app_module, "now", lambda: clock[0])
        patcher.start()
        self.addCleanup(patcher.stop)

        client = app_module.app.test_client()

        state = client.get("/api/state").get_json()

        self.assertFalse(state["halftime_decide"])
        self.assertIsNone(state["pending_match"])

        response = client.post(
            "/api/settings/halftime", json={"enabled": True}
        )

        self.assertTrue(response.get_json()["game"]["halftime_decide"])

        clock[0] += 10

        data = client.post(
            "/api/match", json={"watch": True, "halftime": True}
        ).get_json()

        self.assertTrue(data["success"])
        self.assertTrue(data["paused"])
        self.assertEqual(
            data["game"]["pending_match"]["phase"], "halftime"
        )
        self.assertIsNotNone(data["timeline"])

        # Guardado en disco con el partido en pausa
        with open(app_module.current_save_path(), encoding="utf-8") as file:
            self.assertEqual(
                json.load(file)["pending_match"]["phase"], "halftime"
            )

        for url in ("/api/match", "/api/cup", "/api/train",
                    "/api/next-season", "/api/lineup/best"):
            refused = client.post(url, json={"player_id": 1})

            self.assertEqual(refused.status_code, 400, url)
            self.assertIn("pausa", refused.get_json()["message"])

        self.assertEqual(
            client.post("/api/match/resume", json={"subs": [1]}).status_code,
            400
        )
        self.assertEqual(
            client.post("/api/match/penalty", json={"shot": "X"}).status_code,
            400
        )

        resumed = client.post("/api/match/resume", json={}).get_json()

        self.assertTrue(resumed["success"])
        self.assertIsNone(resumed["game"]["pending_match"])
        self.assertIsNotNone(resumed["timeline"])
        self.assertEqual(resumed["game"]["last_match"]["round"], 1)

        self.assertEqual(
            client.post("/api/train", json={"player_id": 1}).status_code, 200
        )


class IncidentTests(unittest.TestCase):

    def test_red_card_changes_lambda_from_that_minute(self):

        game = make()
        home = game.league["teams"][0]
        away = game.league["teams"][1]

        red_home = [{"kind": "red", "side": "home", "minute": 30}]
        shifts = game.incident_shifts(red_home)

        self.assertEqual(
            shifts, {30: (RED_LAMBDA_CARDED, RED_LAMBDA_OTHER)}
        )

        red_away = [{"kind": "red", "side": "away", "minute": 60}]

        self.assertEqual(
            game.incident_shifts(red_away),
            {60: (RED_LAMBDA_OTHER, RED_LAMBDA_CARDED)}
        )

        with patch.object(game, "rng", FixedRandom(0.999)):

            end = game.simulate_span(
                home, away, 1.0, 1.0, 1, 45, [], [0, 0], False, shifts
            )

            self.assertEqual(end, (RED_LAMBDA_CARDED, RED_LAMBDA_OTHER))

            early = game.simulate_span(
                home, away, 1.0, 1.0, 1, 29, [], [0, 0], False, shifts
            )

            self.assertEqual(early, (1.0, 1.0))

    def test_red_cards_hurt_the_carded_side(self):

        game = make()
        home = game.league["teams"][0]
        away = game.league["teams"][1]

        def total(shifts):
            goals = 0

            for seed in range(300):
                game.rng = random.Random(seed)
                score = [0, 0]
                game.simulate_span(
                    home, away, 2.0, 2.0, 1, 90, [], score, False, shifts
                )
                goals += score[0] - score[1]

            return goals

        carded = total({20: (RED_LAMBDA_CARDED, RED_LAMBDA_OTHER)})

        self.assertLess(carded, total(None))

    def test_incidents_are_deterministic_and_mine_only(self):

        game = make()
        first = game.match_incidents(
            game.league["teams"][0], game.league["teams"][1], "league", 1
        )

        again = game.match_incidents(
            game.league["teams"][0], game.league["teams"][1], "league", 1
        )

        self.assertEqual(first, again)

        with patch.object(game_module, "RED_CARD_CHANCE", 1.0), \
                patch.object(game_module, "INJURY_CHANCE", 1.0):

            events = game.match_incidents(
                game.league["teams"][0], game.league["teams"][1],
                "league", 1
            )

        kinds = sorted(e["kind"] for e in events)

        self.assertEqual(kinds, ["injury", "red", "red"])
        self.assertTrue(
            all(e["is_player"] for e in events if e["kind"] == "injury")
        )

        # Otros partidos de la fecha: nada
        a, b = game.league["teams"][2], game.league["teams"][3]

        self.assertEqual(game.match_incidents(a, b, "league", 1), [])

    def play_forced(self):
        """Una fecha con roja para vos y lesión garantizadas."""

        game = make(9)

        with patch.object(game_module, "RED_CARD_CHANCE", 1.0), \
                patch.object(game_module, "INJURY_CHANCE", 1.0):
            game.play_round(1000.0)

        return game

    def test_cards_and_injuries_are_applied(self):

        game = self.play_forced()

        events = game.last_match["events"]

        self.assertEqual(
            sorted(
                e["kind"] for e in events if e["kind"] in ("red", "injury")
            ),
            ["injury", "red", "red"]
        )

        mine = [
            e for e in events
            if e["kind"] in ("red", "injury") and e["is_player"]
        ]

        for event in mine:

            player = game.find_player(event["scorer_id"])

            if event["kind"] == "red":
                self.assertEqual(player["suspended"], 1)
            else:
                self.assertEqual(player["injured"], event["matches"])

        # Los que no pueden jugar salen del once si hay cambio de su puesto
        for player in game.players:

            if unavailable(player):
                self.assertFalse(any(
                    b["position"] == player["position"]
                    and not unavailable(b)
                    for b in game.bench
                ), player["name"])

    def test_incident_events_in_timeline_and_narration(self):

        game = self.play_forced()

        kinds = {e["kind"] for e in game.last_match["events"]}

        self.assertTrue({"red", "injury", "kickoff", "halftime"} <= kinds)

        timeline = game.match_timeline(game.watch_lineup())

        self.assertIsNotNone(timeline)
        self.assertEqual(
            sum(s["reds"] for s in timeline["stats"]), 2
        )

        half = next(
            e for e in game.last_match["events"] if e["kind"] == "halftime"
        )
        goals = [
            e for e in game.last_match["events"]
            if e["kind"] == "goal" and e["minute"] <= 45
        ]
        home = sum(1 for e in goals if e["side"] == "home")

        self.assertIn(f"{home}-{len(goals) - home}", half["text"])

    def test_unavailable_never_in_best_xi(self):

        game = make()
        star = add_bench(game, "DEL", level=60, talent=1.5)
        star["injured"] = 2

        starters, _, changes = game.best_xi_plan()

        self.assertFalse(any(p is star for p in starters))
        self.assertFalse(any(c[1] is star for c in changes))

        del star["injured"]
        star["suspended"] = 1

        starters, _, _ = game.best_xi_plan()

        self.assertFalse(any(p is star for p in starters))

    def test_unavailable_starter_counts_as_zero_and_cannot_swap_in(self):

        game = make()
        before = game.team_power()["strength"]

        game.players[3]["injured"] = 2

        self.assertLess(game.team_power()["strength"], before)

        slot = game.players[0]
        bench = add_bench(game, slot["position"], suspended=1)

        self.assertFalse(game.swap_players(slot["id"], bench["id"]))

    def test_unavailable_countdown_and_sheet(self):

        game = make()
        player = game.players[1]
        player["injured"] = 2

        view = game.player_view(player, True)

        self.assertTrue(view["unavailable"])
        self.assertEqual(view["injured"], 2)
        self.assertEqual(view["unavailable_reason"], "Lesionado")
        self.assertGreater(view["heal_cost"], 0)

        game.after_match()
        self.assertEqual(player.get("injured"), 1)

        game.after_match()
        self.assertNotIn("injured", player)

    def test_heal(self):

        game = make()
        player = game.players[2]
        player["injured"] = 3

        cost = game.heal_cost(player)
        coins = game.coins

        self.assertTrue(game.heal_player(player["id"]))
        self.assertEqual(game.coins, coins - cost)
        self.assertNotIn("injured", player)

        self.assertFalse(game.heal_player(player["id"]))

        player["injured"] = 1
        game.coins = 0

        self.assertFalse(game.heal_player(player["id"]))
        self.assertEqual(player["injured"], 1)

        self.assertFalse(game.heal_player(99999))

    def test_stars_and_idols_not_exempt(self):

        game = make()
        player = game.players[5]
        player["eternal"] = True
        player["injured"] = 1

        self.assertTrue(unavailable(player))

    def test_incident_does_not_change_rng_consumption(self):

        sim = make(11)
        flat = make(11)

        with patch.object(game_module, "INCIDENTS_ENABLED", False):
            flat.play_round(1000.0)

        sim.play_round(1000.0)

        # Mismo flujo de self.rng salvo por el efecto de rojas en lambda:
        # sin incidencias en esa fecha es idéntico al bit
        if not any(
            e["kind"] in ("red", "injury")
            for e in sim.last_match["events"]
        ):
            self.assertEqual(snapshot(sim), snapshot(flat))

    def test_route_heal(self):

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        app_module.app.config["SAVE_PATH"] = os.path.join(
            tmp.name, "partida.json"
        )
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)

        patcher = patch.object(app_module, "now", lambda: 1000.0)
        patcher.start()
        self.addCleanup(patcher.stop)

        client = app_module.app.test_client()
        client.get("/api/state")

        current = app_module.current_game()
        current.players[0]["injured"] = 2
        current.coins = 10 ** 6
        player_id = current.players[0]["id"]

        self.assertEqual(
            client.post("/api/player/heal", json={}).status_code, 400
        )

        data = client.post(
            "/api/player/heal", json={"player_id": player_id}
        ).get_json()

        self.assertTrue(data["success"])
        self.assertNotIn("injured", current.players[0])


class ShootoutTests(unittest.TestCase):

    def drawn_pending(self, seed=3, kind="cup"):
        """Una copa donde tu llave termina empatada (sin goles)."""

        game = make(seed)
        now = 1000.0

        while not game.cup_unlocked():
            now += MATCH_COOLDOWN + 1
            game.play_round(now)

        now += MATCH_COOLDOWN + 1

        with patch.object(Game, "match_lambdas", lambda s, h, a: (0, 0)):
            self.assertTrue(game.play_cup(now, watch=True))

        return game, now

    def test_manual_shootout_terminates_and_is_deterministic(self):

        outcomes = []

        for _ in range(2):

            game, now = self.drawn_pending()

            self.assertEqual(game.pending_match["phase"], "shootout")

            pairs = 0

            while game.pending_match is not None:
                self.assertTrue(game.take_penalty(now, "L", "R"))
                pairs += 1
                self.assertLessEqual(
                    pairs, PENALTY_KICKS + PENALTY_SUDDEN_MAX
                )

            self.assertGreaterEqual(pairs, PENALTY_KICKS)

            match = game.last_match

            self.assertIsNotNone(match["penalties"])
            self.assertEqual(
                len(match["penalty_events"]), 2 * pairs
            )
            self.assertEqual(match["competition"], "cup")

            outcomes.append(
                (match["penalties"], match["advanced"],
                 [e["scored"] for e in match["penalty_events"]])
            )

        self.assertEqual(outcomes[0], outcomes[1])

    def test_choices_matter(self):

        results = set()

        for shot in "LCR":
            for dive in "LCR":

                game, now = self.drawn_pending()

                while game.pending_match is not None:
                    game.take_penalty(now, shot, dive)

                results.add(tuple(
                    e["scored"] for e in game.last_match["penalty_events"]
                ))

        self.assertGreater(len(results), 1)

    def test_pair_validation(self):

        game, now = self.drawn_pending()

        self.assertFalse(game.take_penalty(now, "X", "L"))
        self.assertFalse(game.take_penalty(now, "L", None))
        self.assertEqual(game.pending_match["shootout"]["pairs"], 0)

        game.take_penalty(now, "C", "C")

        self.assertEqual(game.pending_match["shootout"]["pairs"], 1)

        view = game.get_state(now)["pending_match"]

        self.assertEqual(view["phase"], "shootout")
        self.assertEqual(len(view["shootout"]["events"]), 2)
        self.assertFalse(view["shootout"]["done"])

    def test_timeout_finishes_with_baseline_or_fallback(self):

        base, now = self.drawn_pending()
        baseline = copy.deepcopy(base.pending_match["baseline"]["shootout"])

        base.tick(now + HALFTIME_TIMEOUT)

        self.assertIsNone(base.pending_match)
        self.assertEqual(
            base.last_match["penalty_events"], baseline["events"]
        )

        partial, now = self.drawn_pending()
        partial.take_penalty(now, "L", "L")
        partial.tick(now + HALFTIME_TIMEOUT)

        self.assertIsNone(partial.pending_match)
        self.assertGreaterEqual(
            len(partial.last_match["penalty_events"]), 2 * PENALTY_KICKS
        )

    def test_works_for_tournaments_and_confines(self):

        game = make(3)
        now = 1000.0

        while game.season < 2:
            while not game.league["finished"]:
                now += MATCH_COOLDOWN + 1
                game.play_round(now)

            game.next_season()

        now += MATCH_COOLDOWN + 1

        with patch.object(Game, "match_lambdas", lambda s, h, a: (0, 0)):
            self.assertTrue(game.play_tournament(
                "summer", now, halftime=True, watch=True
            ))

        self.assertEqual(game.pending_match["phase"], "halftime")
        self.assertEqual(game.pending_match["kind"], "summer")

        self.assertTrue(game.resume_match(now))
        self.assertEqual(game.pending_match["phase"], "shootout")

        while game.pending_match is not None:
            self.assertTrue(game.take_penalty(now, "C", "L"))

        self.assertEqual(game.last_match["competition"], "summer")
        self.assertIsNotNone(game.last_match["penalties"])

    def test_league_never_goes_to_penalties(self):

        game = make(3)

        with patch.object(Game, "match_lambdas", lambda s, h, a: (0, 0)):
            game.play_round(1000.0, halftime=True, watch=True)
            game.resume_match(1000.0)

        self.assertIsNone(game.pending_match)
        self.assertEqual(game.last_match["result"], "draw")

    def test_route_penalty(self):

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        app_module.app.config["SAVE_PATH"] = os.path.join(
            tmp.name, "partida.json"
        )
        app_module.app.config["TESTING"] = True
        app_module.reset_cache()
        self.addCleanup(app_module.reset_cache)

        clock = [1000.0]
        patcher = patch.object(app_module, "now", lambda: clock[0])
        patcher.start()
        self.addCleanup(patcher.stop)

        client = app_module.app.test_client()
        client.get("/api/state")

        current = app_module.current_game()
        current.league["round"] = 3
        current.league["round"] = 3
        clock[0] += 10

        with patch.object(Game, "match_lambdas", lambda s, h, a: (0, 0)):
            data = client.post("/api/cup", json={"watch": True}).get_json()

        self.assertTrue(data["success"], data["message"])
        self.assertEqual(data["game"]["pending_match"]["phase"], "shootout")

        last = None

        for _ in range(PENALTY_KICKS + PENALTY_SUDDEN_MAX):

            last = client.post(
                "/api/match/penalty", json={"shot": "R", "dive": "C"}
            ).get_json()

            self.assertTrue(last["success"])

            if last["game"]["pending_match"] is None:
                break

        self.assertIsNone(last["game"]["pending_match"])
        self.assertIsNotNone(last["game"]["last_match"]["penalties"])


class TapeTests(unittest.TestCase):

    def test_recording_and_tape(self):

        source = random.Random(5)
        recorder = RecordingRng(source)
        values = [recorder.random() for _ in range(4)]

        tape = TapeRng(recorder.tape, random.Random(1))

        self.assertEqual([tape.random() for _ in range(4)], values)

        # Se acabó la cinta: sigue el generador de reserva
        self.assertEqual(tape.random(), random.Random(1).random())

    def test_every_save_loads(self):

        loaded = 0

        for path in sorted(glob.glob(os.path.join(SAVES, "*.json"))):

            try:
                with open(path, encoding="utf-8") as file:
                    data = json.load(file)
            except ValueError:
                continue

            if not isinstance(data, dict) or "players" not in data:
                continue

            if "corrupta" in os.path.basename(path):
                continue

            game = Game.from_dict(data)
            loaded += 1

            self.assertIsNone(game.pending_match)
            self.assertEqual(
                len(game.get_state(10 ** 9)["players"]), len(game.players)
            )

        self.assertGreater(loaded, 0)


if __name__ == "__main__":
    unittest.main()
