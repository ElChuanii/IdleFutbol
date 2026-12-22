"""Simulador de balance de Potrero Eterno.

Corre sesiones completas (offline largo + varias fechas) con un bot que
juega de una forma fija y reporta cómo progresa el club. No usa Flask y
no toca la carpeta saves/.

Ejemplos:
    python tools/simulate.py --policy full --seed 1 --sessions 12
    python tools/simulate.py --policy full --seed 1-5 --sessions 12
    python tools/simulate.py --policy full --seed 1-60 --no-player-income
    python tools/simulate.py --policy full --seed 1-60 --no-v4
    python tools/simulate.py --policy full --seed 1-60 --no-cap
    python tools/simulate.py --policy full --seed 1-60 --sessions 40 \\
        --offline-hours 2 --rounds 20
    python tools/simulate.py --policy full --seed 1-60 --no-cup --no-freeze
    python tools/simulate.py --policy full --seed 1-60 --no-auto
    python tools/simulate.py --policy full --seed 1-60 --no-tactics
    python tools/simulate.py --policy full --seed 1-60 --no-bids
    python tools/simulate.py --policy full --seed 1-60 \\
        --no-objectives --no-events --no-confines
    python tools/simulate.py --policy full --seed 1-60 \\
        --no-tournaments --no-rivals --no-windows
    python tools/simulate.py --policy full --seed 1-20 --sessions 36 \\
        --prestige 2

Las esperas (mercado, búsquedas y ojeadores) cuentan partidos de tu club (a
mano o del cuerpo técnico) y el tiempo offline solo las avanza si el cuerpo
técnico juega: la cadencia de partidos de cada sesión (--rounds)
es la que las hace pasar. h_oro es el tiempo estimado hasta la Liga de Oro
(división 4, la cima de la v5) y h_top hasta la Liga Eterna (división 1).
"""

import argparse
import ast
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import game as game_module  # noqa: E402
from game import (  # noqa: E402
    Game, FACILITIES, STAT_GROWTH, NATURAL_MAX_LEVEL, MATCH_COOLDOWN,
    stadium_income,
    POSITIONS, REGION_ORDER, MARKET_SEARCH_SLOTS, SCOUT_SLOTS,
    market_search_cost, scout_cost, LOWEST_DIVISION, MARKET_FREEZE_SLOTS,
    BENCH_SIZE, unavailable
)


# ======================================================
# CONSTANTES
# ======================================================

PAYBACK_SECONDS = 6 * 3600
UPGRADE_COIN_SHARE = 0.30
CEILING_GAIN = 1.08
TALENT_TARGET = 1.30
SESSION_EXTRA_HOURS = 0.3
V4_COIN_SHARE = 0.25
BENCH_KEEP = 3
OLD_OFFER_AGE = 29
OLD_OFFER_FACTOR = 0.9
LATE_SESSION = 9
RETIRE_WARNING = 3
COVER_COIN_SHARE = 0.7
EVENT_PAY_SHARE = 0.10
GLORY_ORDER = (
    "mistica", "socios", "herencia", "mistica", "socios", "obra", "aguante",
    "mistica", "socios", "herencia", "obra", "mistica", "socios", "aguante",
    "semillero", "mistica", "socios", "obra", "herencia", "atajo"
)


# ======================================================
# TECHO
# ======================================================

def ceiling(talent, level_cap):
    """Fuerza potencial: talento por el crecimiento hasta el techo."""
    return talent * (1 + STAT_GROWTH * (level_cap - 1))


def player_ceiling(player):
    return ceiling(player["talent"], player["level_cap"])


def offer_ceiling(offer):

    value = ceiling(
        offer["talent"],
        game_module.level_cap_for(offer["talent"], offer["level"])
    )

    # Los veteranos del mercado duran menos
    if offer.get("age", 0) >= OLD_OFFER_AGE:
        value *= OLD_OFFER_FACTOR

    return value


# ======================================================
# POLÍTICAS
# ======================================================

YOUTH_TRAIN = {"on": False}
YOUTH_LOANS = {"on": True}
RENEW_SHARE = 0.5
RIVAL_BIDS = {"on": False}
YOUTH_TRAIN_SHARE = 0.10


def years_left(player):
    """Temporadas hasta el retiro (estrellas e ídolos: nunca)."""

    if player.get("retire_age") is None:
        return 10 ** 6

    return player["retire_age"] - player["age"]


class Bot:

    def __init__(self, game, policy, buy_shop=True, v4=True, freeze=True,
                 auto=True, tactics=True, bids=True, objectives=True,
                 events=True, prestige=0, captain=True):
        self.game = game
        self.captain = captain
        self.objectives = objectives
        self.events = events
        self.prestige_left = prestige
        self.refounds_done = 0
        self.glory_step = 0
        self.meta = {"objetivos": 0, "logros": 0, "eventos": 0, "confines": 0}
        self.tactics = tactics
        self.bids = bids
        self.bids_accepted = 0
        self.bid_coins = 0
        self.auto = auto
        self.policy = policy
        self.buy_shop = buy_shop
        self.v4 = v4
        self.freeze = freeze
        self.freezes = 0
        self.sales = 0
        self.search_turn = 0
        self.scout_turn = 0
        self.seen_youths = set()
        self.arrived = 0
        self.promoted = 0
        self.searches = 0

    def weakest_level_id(self):

        starters = [
            p for p in self.game.players
            if p["level"] < p["level_cap"]
        ]

        if not starters:
            return None

        return min(starters, key=lambda p: p["level"])["id"]

    def spend_on_training(self):

        game = self.game

        while True:

            player_id = self.weakest_level_id()

            if player_id is None:
                return

            if game.train(player_id, 1) == 0:
                return

    def spend_on_stadium(self):

        game = self.game

        while True:

            level = game.facilities["stadium"]

            if level >= FACILITIES["stadium"]["max_level"]:
                return

            cost = game.facility_price("stadium", level)

            gain = (
                stadium_income(level + 1, game.division)
                - stadium_income(level, game.division)
            )

            if cost > game.coins or cost / gain >= PAYBACK_SECONDS:
                return

            game.upgrade_facility("stadium")

    def spend_on_facilities(self):

        game = self.game

        keys = ["gym", "training", "scouting"]

        if self.buy_shop:
            keys.append("shop")

        if self.auto:
            keys.append("staff")

        for key in keys:

            while True:

                level = game.facilities[key]

                if level >= FACILITIES[key]["max_level"]:
                    break

                cost = game.facility_price(key, level)

                if (
                    cost > game.coins
                    or cost >= UPGRADE_COIN_SHARE * game.coins
                ):
                    break

                game.upgrade_facility(key)

        # Apenas hay cuerpo técnico, lo deja jugando solo
        if (
            self.auto
            and game.facilities["staff"] >= 1
            and not game.auto["enabled"]
        ):
            game.set_auto(True, True)

    def spend_on_market(self):

        game = self.game

        offers = list(game.market)

        for search in game.searches:
            offers += search["offers"]

        offers.sort(key=offer_ceiling, reverse=True)

        for offer in offers:

            worst = self.worst_starter(offer["position"])

            if offer_ceiling(offer) < CEILING_GAIN * player_ceiling(worst):
                continue

            if offer["price"] > game.coins:
                continue

            if game.buy_player(offer["id"], worst["id"]):
                self.keep_bench()

        self.cover_retirements()

    def uncovered_positions(self):
        """Posiciones de titulares que se retiran pronto y no tienen un
        suplente que los cubra (con repetición: una por cada hueco)."""

        game = self.game

        soon = [
            p["position"] for p in game.players
            if years_left(p) <= RETIRE_WARNING
        ]

        for player in game.bench:

            if (
                player["position"] in soon
                and years_left(player) > RETIRE_WARNING
            ):
                soon.remove(player["position"])

        return soon

    def cover_retirements(self):
        """Compra al banco un reemplazo para el que se va a retirar."""

        game = self.game

        for position in self.uncovered_positions():

            if len(game.bench) >= BENCH_SIZE:
                return

            offers = [
                o for o in game.market + [
                    x for s in game.searches for x in s["offers"]
                ]
                if o["position"] == position
                and o["price"] <= COVER_COIN_SHARE * game.coins
                and o["age"] <= 29
            ]

            if offers:

                best = max(offers, key=offer_ceiling)

                game.buy_player(best["id"])

    def keep_bench(self):
        """Sin ofertas vende al desplazado en el acto; con ofertas guarda
        hasta BENCH_KEEP suplentes y vende al de menor potencial."""

        game = self.game

        limit = BENCH_KEEP if self.bids else 0

        while len(game.bench) > limit:

            needed = self.uncovered_positions()

            # Primero se va el que no cubre a un titular por retirarse
            displaced = min(
                game.bench,
                key=lambda p: (
                    p["position"] in needed
                    and years_left(p) > RETIRE_WARNING,
                    player_ceiling(p)
                )
            )

            before = game.coins

            game.sell_player(displaced["id"])

            self.sales += game.coins - before

    def renew_contracts(self, everyone=False):
        """v42: renueva a los titulares que están en su último año (o que
        ya quieren irse) si cuesta menos de la mitad de las monedas. Los
        suplentes se dejan ir: la oferta segura los paga entera."""

        game = self.game

        for player in game.expiring_players():

            if not game.is_starter(player["id"]):
                continue

            if not everyone and not player.get("wants_out"):
                continue

            if game.renew_cost(player) <= RENEW_SHARE * game.coins:
                game.renew_contract(player["id"])

    def accept_bids(self):
        """Acepta toda oferta por un suplente y ninguna por un titular."""

        game = self.game

        for bid in list(game.bids):

            if game.is_starter(bid["player_id"]):
                continue

            before = game.coins

            if game.accept_bid(bid["id"]):
                self.bids_accepted += 1
                self.bid_coins += game.coins - before

    def next_rival_strength(self):

        game = self.game

        if game.cup_unlocked():

            tie = game.player_cup_tie()

            if tie is not None:

                rival = tie["away"] if tie["home"] == 0 else tie["home"]

                return game.team_by_id(rival)["strength"]

        if game.league["finished"]:
            return None

        for home_id, away_id in game.league["fixture"][game.league["round"]]:

            if home_id == 0 or away_id == 0:

                rival = away_id if home_id == 0 else home_id

                return game.team_by_id(rival)["strength"]

        return None

    def pick_captain(self):
        """Capitán: el mejor titular (v41). Se cambia si se fue o si hay
        uno claramente mejor (más de 3 de OVR)."""

        if not self.captain:
            return

        game = self.game
        ready = [p for p in game.players if not unavailable(p)]

        if not ready:
            return

        best = max(ready, key=game.overall_of)
        current = game.captain_player()

        if current is None or (
            game.overall_of(best) - game.overall_of(current) > 3
        ):
            game.set_captain(best["id"])

    def pick_style(self):
        """Ofensivo si es más fuerte que el próximo rival, si no defensivo."""

        if not self.tactics:
            return

        rival = self.next_rival_strength()

        if rival is None:
            return

        mine = self.game.team_power()["strength"]

        self.game.set_style("ofensivo" if mine >= rival else "defensivo")

    def desirable(self, offer):

        worst = self.worst_starter(offer["position"])

        return offer_ceiling(offer) >= CEILING_GAIN * player_ceiling(worst)

    def freeze_offers(self):
        """Congela lo deseable que todavía no puede pagar y suelta lo que
        dejó de servir."""

        game = self.game

        offers = list(game.market)

        for search in game.searches:
            offers += search["offers"]

        for offer in offers:
            if offer["frozen"] and not self.desirable(offer):
                game.set_offer_frozen(offer["id"], False)

        wanted = [
            o for o in offers
            if not o["frozen"]
            and self.desirable(o)
            and o["price"] > game.coins
        ]

        wanted.sort(key=offer_ceiling, reverse=True)

        for offer in wanted:

            if game.frozen_count() >= MARKET_FREEZE_SLOTS:
                return

            if game.set_offer_frozen(offer["id"], True):
                self.freezes += 1

    def worst_starter(self, position):

        same = [p for p in self.game.players if p["position"] == position]

        return min(same, key=player_ceiling)

    def spend_on_searches(self):

        game = self.game

        for search in list(game.searches):
            if search["done"] and not any(
                o["frozen"] for o in search["offers"]
            ):
                game.clear_search(search["id"])

        while len(game.searches) < MARKET_SEARCH_SLOTS:

            if market_search_cost(game.division) > V4_COIN_SHARE * game.coins:
                return

            # Posiciones ordenadas por su peor titular, rotando entre ellas
            order = sorted(
                POSITIONS,
                key=lambda pos: player_ceiling(self.worst_starter(pos))
            )

            # Primero buscan al que va a hacer falta cuando se retire alguien
            needed = [p for p in order if p in self.uncovered_positions()]

            if needed:
                position = needed[0]
            else:
                position = order[self.search_turn % len(order)]
                self.search_turn += 1

            if game.start_search(position):
                self.searches += 1

    def spend_on_academy(self):

        game = self.game

        for youth in list(game.academy):

            worst = self.worst_starter(youth["position"])

            full_level = max(youth["level"], game.academy_level_cap())

            potential = ceiling(
                youth["talent"],
                game_module.level_cap_for(youth["talent"], full_level)
            )

            if potential < CEILING_GAIN * player_ceiling(worst):
                game.sell_youth(youth["id"])
                continue

            ready = youth["level"] >= game.academy_level_cap()

            # v42: los que todavía no están listos se ceden a ganar rodaje
            if (
                not ready and YOUTH_LOANS["on"] and not youth.get("loan")
                and youth["age"] >= game_module.LOAN_MIN_AGE
            ):
                game.loan_youth(youth["id"])

            if ready and game.promote_youth(youth["id"], worst["id"]):

                self.promoted += 1
                self.keep_bench()

        while len(game.missions) < SCOUT_SLOTS:

            region = REGION_ORDER[self.scout_turn % len(REGION_ORDER)]

            if scout_cost(game.division, region) > V4_COIN_SHARE * game.coins:
                return

            self.scout_turn += 1

            game.send_scout(region, None)

    def train_best_youth(self):
        """Con --youth-train: gasta como mucho el 10% de las monedas en
        entrenar al mejor juvenil que todavía puede mejorar."""

        game = self.game

        if not YOUTH_TRAIN["on"]:
            return

        options = [y for y in game.academy if game.youth_can_improve(y)]

        if not options:
            return

        best = max(options, key=lambda y: y["talent"])
        cost = game.youth_train_cost(best)

        times = int(YOUTH_TRAIN_SHARE * game.coins // cost)

        if times >= 1:
            game.train_youth(best["id"], times)

    def spend_on_rivals(self):
        """Con --rival-bids: ofrece la oferta "Justa" por el jugador de un
        rival cuyo potencial supera en 8% al de su peor titular."""

        game = self.game

        if not RIVAL_BIDS["on"]:
            return

        if (
            len(game.bench) >= BENCH_SIZE
            or len(game.rival_state()["bought"])
            >= game_module.RIVAL_BUYS_PER_SEASON
        ):
            return

        best = None

        for team in game.league["teams"]:

            if team["is_player"] or team.get("classic"):
                continue

            for player in game.rival_squad(team):

                if game.rival_player_status(team, player) != "available":
                    continue

                worst = self.worst_starter(player["position"])

                potential = ceiling(player["talent"], player["level_cap"])

                if potential < CEILING_GAIN * player_ceiling(worst):
                    continue

                price = round(player["price"] * 1.4)

                if price > game.coins:
                    continue

                if best is None or potential > best[0]:
                    best = (potential, team, player, worst)

        if best is None:
            return

        _, team, player, worst = best

        known = {p["id"] for p in game.bench}

        if game.bid_rival_player(team["id"], player["id"], "fair"):

            fresh = next(p for p in game.bench if p["id"] not in known)

            game.swap_players(worst["id"], fresh["id"])
            self.keep_bench()

    def count_arrivals(self):

        game = self.game

        youths = list(game.academy)
        youths += game.pending_youths()

        for youth in youths:
            if youth["id"] not in self.seen_youths:
                self.seen_youths.add(youth["id"])
                self.arrived += 1

    def claim_goals(self):
        """Cobra todo lo que se puede de objetivos y logros."""

        game = self.game

        if not self.objectives:
            return

        before = game.coins

        for index in range(3):
            game.claim_objective(index)

        game.claim_objective_bonus()

        self.meta["objetivos"] += game.coins - before

        before = game.coins

        for key in game_module.ACHIEVEMENT_KEYS:
            while game.claim_achievement(key):
                pass

        self.meta["logros"] += game.coins - before

    def resolve_event(self):
        """Paga la opción cara si cuesta menos del 10% de sus monedas; si
        no, la que viene por defecto."""

        game = self.game

        if not self.events or game.event is None:
            return

        choice = game.event["default"]

        for option in game.event_view()["choices"]:

            if (
                option["cost"] > 0
                and option["enabled"]
                and option["cost"] < EVENT_PAY_SHARE * game.coins
            ):
                choice = option["key"]
                break

        before = game.coins

        game.resolve_event(choice)

        self.meta["eventos"] += max(0, game.coins - before)

    def spend_gloria(self):
        """Gasta la Gloria en un orden fijo, pero solo después de refundar:
        la Gloria de los logros de la primera era no cuenta en el balance
        de una sola era."""

        game = self.game

        if self.refounds_done == 0:
            return

        while self.glory_step < len(GLORY_ORDER):

            if not game.buy_glory_upgrade(GLORY_ORDER[self.glory_step]):
                break

            self.glory_step += 1

    def act(self):

        self.claim_goals()
        self.resolve_event()
        self.spend_gloria()

        if self.v4:
            self.count_arrivals()

        self.pick_style()
        self.pick_captain()

        self.renew_contracts()

        if self.bids:
            self.accept_bids()

        if self.policy == "full":
            self.spend_on_stadium()
            self.spend_on_facilities()
            self.spend_on_market()

            if self.v4:
                self.spend_on_searches()
                self.spend_on_academy()
                self.train_best_youth()
                self.spend_on_rivals()

            if self.freeze:
                self.freeze_offers()

        elif self.policy == "facilities":
            self.spend_on_stadium()
            self.spend_on_facilities()

        self.spend_on_training()


# ======================================================
# SIMULACIÓN
# ======================================================

def average(values):
    return sum(values) / len(values)


def cup_trophies(game):
    """Copas ganadas, también las que ganó el cuerpo técnico."""
    return sum(1 for t in game.trophies if t["kind"] == "cup")


def run(seed, policy, sessions, offline_hours, rounds, player_income=True,
        v4=True, cup=True, freeze=True, auto=True, tactics=True, bids=True,
        objectives=True, events=True, confines=True, prestige=0,
        captain=True, tournaments=True):

    game = Game(rng=random.Random(seed), now=0.0)
    bot = Bot(
        game, policy, buy_shop=player_income, v4=v4, freeze=freeze, auto=auto,
        tactics=tactics, bids=bids, objectives=objectives, events=events,
        prestige=prestige, captain=captain
    )

    # Plata de eventos que se cobra dentro de un partido (el patrocinio) y
    # partidos de los Confines en la cima, para los criterios de balance
    tally = {"events": 0, "entries_top": 0}

    original_sponsor = game.track_sponsor
    original_build = game.build_confines
    original_apply = game.apply_event

    def counted_sponsor(won):

        before = game.coins
        original_sponsor(won)
        tally["events"] += game.coins - before
        bot.meta["eventos"] += game.coins - before

    def counted_build():

        if game.division == 1:
            tally["entries_top"] += 1

        return original_build()

    def counted_apply(choice, forced):

        # Los que se resuelven solos (plazo vencido) también cuentan
        before = game.coins
        ok = original_apply(choice, forced)

        if forced and ok:
            gain = max(0, game.coins - before)
            tally["events"] += gain
            bot.meta["eventos"] += gain

        return ok

    game.track_sponsor = counted_sponsor
    game.build_confines = counted_build
    game.apply_event = counted_apply

    # Retiros y descensos de la cima, para la guarda de frustración
    progress = {"session": 0}
    retirements = []
    top_relegations = []
    top_seasons_played = []

    original_retire = game.retire_players
    original_finish = game.finish_season

    def counted_retire():

        names = original_retire()
        retirements.append((progress["session"], game.season, len(names)))

        return names

    def counted_finish():

        original_finish()

        if game.division == 1:

            top_seasons_played.append((progress["session"], game.season))

            if game.season_result["outcome"] == "descenso":
                top_relegations.append((progress["session"], game.season))

    game.retire_players = counted_retire
    game.finish_season = counted_finish

    now = 0.0

    cup_matches = 0
    auto_matches = 0

    origin = {
        "matches": 0, "cups": 0, "auto": 0, "stadium": 0, "players": 0,
        "sales": 0, "bids": 0, "objetivos": 0, "logros": 0, "eventos": 0,
        "confines": 0
    }
    reached = {}
    eras = [{"start": 0, "reached": {}}]
    glory_gained = 0
    rows = []
    talent_first_target = None
    talent_at_div2 = None

    game.tick(now)

    for session in range(1, sessions + 1):

        progress["session"] = session

        now += offline_hours * 3600

        game.tick(now)
        origin["stadium"] += game.tick_income["stadium"]
        origin["players"] += game.tick_income["players"]
        origin["auto"] += game.tick_income["auto"]
        auto_matches += game.tick_income["auto_matches"]

        bot.act()

        played = 0

        while played < rounds:

            now += MATCH_COOLDOWN + 1

            game.tick(now)
            origin["stadium"] += game.tick_income["stadium"]
            origin["players"] += game.tick_income["players"]
            origin["auto"] += game.tick_income["auto"]
            auto_matches += game.tick_income["auto_matches"]

            before = game.coins
            events_before = tally["events"]

            bot.pick_style()

            # Los Confines y la copa se juegan apenas se puede (cada partido
            # suma un cooldown)
            # Los torneos (Supercopa, Verano, Mundial) van primero, como
            # en el cuerpo técnico
            tournament = game.next_tournament() if tournaments else None

            if tournament is not None:

                ok = game.play_tournament(tournament, now)
                origin["cups"] += game.coins - before - (
                    tally["events"] - events_before
                )

            elif confines and game.confines_unlocked():

                ok = game.play_confines(now)
                origin["confines"] += game.coins - before - (
                    tally["events"] - events_before
                )

            elif cup and game.cup_unlocked():

                ok = game.play_cup(now)
                origin["cups"] += game.coins - before - (
                    tally["events"] - events_before
                )

                if ok:
                    cup_matches += 1

            elif game.league["finished"]:

                bot.renew_contracts(everyone=True)
                game.next_season()
                ok = False

            else:

                ok = game.play_round(now)
                origin["matches"] += game.coins - before - (
                    tally["events"] - events_before
                )

            if ok:
                played += 1

            bot.act()

        origin["sales"] = bot.sales
        origin["bids"] = bot.bid_coins

        for key in ("objetivos", "logros", "eventos"):
            origin[key] = bot.meta[key]

        talent = average([p["talent"] for p in game.players])

        if talent_at_div2 is None and game.division <= 5:
            talent_at_div2 = talent

        if talent_first_target is None and talent >= TALENT_TARGET:
            talent_first_target = session

        for division in range(LOWEST_DIVISION - 1, 0, -1):

            if game.division <= division and division not in reached:
                reached[division] = session

            if (
                game.division <= division
                and division not in eras[-1]["reached"]
            ):
                eras[-1]["reached"][division] = session

        # La era "llega a la cima" cuando ya jugó una temporada completa
        # en la Liga Eterna (lo que habilita refundar)
        if game.refound_unlocked() and "unlock" not in eras[-1]:
            eras[-1]["unlock"] = session

        # Refundación: apenas se puede, hasta el tope pedido
        if bot.prestige_left > 0 and game.refound_unlocked():

            gain = game.refound_gain()["total"]

            if game.refound("REFUNDAR"):

                glory_gained += gain
                bot.prestige_left -= 1
                bot.refounds_done += 1
                bot.seen_youths = set()
                eras.append({"start": session, "reached": {}})

        total = sum(origin.values()) or 1

        rows.append({
            "session": session,
            "division": game.division,
            "season": game.season,
            "level": average([p["level"] for p in game.players]),
            "talent": talent,
            "strength": game.team_power()["strength"],
            "coins": game.coins,
            "share": {k: 100 * v / total for k, v in origin.items()},
            "facilities": dict(game.facilities),
            "top_seasons": game.top_seasons,
            "arrived": bot.arrived,
            "promoted": bot.promoted,
            "searches": bot.searches,
            "titles": game.titles,
            "cup_titles": cup_trophies(game)
        })

    def hours_to(division):

        if division in reached:
            return reached[division] * (offline_hours + SESSION_EXTRA_HOURS)

        return sessions * (offline_hours + SESSION_EXTRA_HOURS)

    late = [r for r in retirements if r[0] >= LATE_SESSION]
    late_seasons = sorted({r[1] for r in late})
    waves = {r[1] for r in late if r[2] >= 3}
    late_relegations = [t for t in top_relegations if t[0] >= LATE_SESSION]

    return {
        "retirements": sum(r[2] for r in retirements),
        "late_retirements": sum(r[2] for r in late),
        "late_seasons": len(late_seasons),
        "waves": len(waves),
        "late_top_seasons": len(
            [t for t in top_seasons_played if t[0] >= LATE_SESSION]
        ),
        "late_wave_seasons": len(
            [t for t in top_seasons_played
             if t[0] >= LATE_SESSION and t[1] in waves]
        ),
        "late_top_relegations": len(late_relegations),
        "wave_relegations": len(
            [t for t in late_relegations if t[1] in waves]
        ),
        "hall_size": len(game.hall_of_fame),
        "avg_age": average([p["age"] for p in game.players]),
        "bids_accepted": bot.bids_accepted,
        "bid_share": 100 * origin["bids"] / (sum(origin.values()) or 1),
        "rows": rows,
        "eras": [
            {
                "top": (
                    (e["unlock"] - e["start"])
                    * (offline_hours + SESSION_EXTRA_HOURS)
                    if "unlock" in e else None
                ),
                "oro": (
                    (e["reached"][4] - e["start"])
                    * (offline_hours + SESSION_EXTRA_HOURS)
                    if 4 in e["reached"] else None
                )
            }
            for e in eras
        ],
        "glory_gained": glory_gained,
        "confines_top_entries": tally["entries_top"],
        "confines_top_titles": sum(
            1 for t in game.trophies
            if t["kind"] == "confines" and t["division"] == 1
        ),
        "confines_titles": sum(
            1 for t in game.trophies if t["kind"] == "confines"
        ),
        "shares": {
            k: 100 * v / (sum(origin.values()) or 1)
            for k, v in origin.items()
        },
        "hours_oro": hours_to(4),
        "hours_top": hours_to(1),
        "cup_matches": cup_matches,
        "auto_matches": auto_matches,
        "auto_share": 100 * origin["auto"] / (sum(origin.values()) or 1),
        "cup_titles": cup_trophies(game),
        "league_titles": game.titles - cup_trophies(game),
        "cup_share": 100 * origin["cups"] / (sum(origin.values()) or 1),
        "freezes": bot.freezes,
        "reached": reached,
        "talent_at_div2": talent_at_div2,
        "talent_first_target": talent_first_target,
        "top_seasons": max(row["top_seasons"] for row in rows),
        "arrived": bot.arrived,
        "promoted": bot.promoted,
        "searches": bot.searches,
        "stadium_share_early": rows[min(2, len(rows) - 1)]["share"]["stadium"],
        "players_share_early": rows[min(2, len(rows) - 1)]["share"]["players"]
    }


# ======================================================
# SALIDA
# ======================================================

def print_rows(result):

    print(
        "ses div temp  nivel talento fuerza    monedas  "
        "%part %copa %auto %estad %jug %vent  est gim ent oje tie cue  "
        "jov sub bus  tit copa"
    )

    for row in result["rows"]:

        share = row["share"]
        fac = row["facilities"]

        print(
            f"{row['session']:>3} {row['division']:>3} {row['season']:>4} "
            f"{row['level']:>6.1f} {row['talent']:>7.3f} "
            f"{row['strength']:>6.1f} {row['coins']:>10} "
            f"{share['matches']:>5.0f} {share['cups']:>5.0f} "
            f"{share['auto']:>5.0f} {share['stadium']:>6.0f} "
            f"{share['players']:>4.0f} {share['sales']:>5.0f} "
            f"{fac['stadium']:>4} {fac['gym']:>3} "
            f"{fac['training']:>3} {fac['scouting']:>3} {fac['shop']:>3} "
            f"{fac['staff']:>3} "
            f"{row['arrived']:>4} {row['promoted']:>3} {row['searches']:>3} "
            f"{row['titles']:>4} {row['cup_titles']:>4}"
        )

    print("Ascensos (sesión):", result["reached"])


def parse_seeds(text):

    if "-" in text:
        low, high = text.split("-")
        return list(range(int(low), int(high) + 1))

    return [int(x) for x in text.split(",")]


def main():

    parser = argparse.ArgumentParser(description="Simulador de balance")
    parser.add_argument("--sessions", type=int, default=12)
    parser.add_argument("--offline-hours", type=float, default=8.0)
    parser.add_argument("--rounds", type=int, default=45)
    parser.add_argument("--seed", default="1")
    parser.add_argument(
        "--policy", choices=("v1", "facilities", "full"), default="full"
    )
    parser.add_argument(
        "--no-player-income", action="store_true",
        help="apaga el cobro de jugadores y no compra la tienda (v2)"
    )
    parser.add_argument(
        "--no-cap", action="store_true",
        help="sin techo de nivel (balance de la v4)"
    )
    parser.add_argument(
        "--no-v4", action="store_true",
        help="el bot no usa búsquedas ni ojeadores (balance de la v3)"
    )
    parser.add_argument(
        "--no-cup", action="store_true",
        help="el bot no juega la copa (balance de la v5 en este aspecto)"
    )
    parser.add_argument(
        "--no-freeze", action="store_true",
        help="el bot no congela ofertas"
    )
    parser.add_argument(
        "--no-auto", action="store_true",
        help="el bot no compra el cuerpo técnico (balance de la v6)"
    )
    parser.add_argument(
        "--no-tactics", action="store_true",
        help="el bot no cambia el estilo de juego"
    )
    parser.add_argument(
        "--set", action="append", default=[], metavar="NOMBRE=VALOR",
        help="pisa una constante de game.py (por ejemplo RETIRE_BASE=35)"
    )
    parser.add_argument(
        "--no-aging", action="store_true",
        help="nadie declina ni se retira (el balance sin la edad)"
    )
    parser.add_argument(
        "--no-bids", action="store_true",
        help="el bot vende al desplazado en el acto y ignora las ofertas"
    )
    parser.add_argument(
        "--no-objectives", action="store_true",
        help="el bot no cobra objetivos ni logros"
    )
    parser.add_argument(
        "--no-events", action="store_true",
        help="no aparecen eventos aleatorios (EVENT_CHANCE=0)"
    )
    parser.add_argument(
        "--no-confines", action="store_true",
        help="no hay Copa de los Confines (CONFINES_EVERY enorme)"
    )
    parser.add_argument(
        "--no-captain", action="store_true",
        help="el bot no elige capitán (v41)"
    )
    parser.add_argument(
        "--chem-cap", type=float, default=None, metavar="X",
        help="tope de la química (0 la apaga; por defecto el del juego)"
    )
    parser.add_argument(
        "--prestige", type=int, default=0, metavar="N",
        help="el bot refunda hasta N veces apenas puede"
    )
    parser.add_argument(
        "--no-contracts", action="store_true",
        help="apaga los contratos y renovaciones (v42)"
    )
    parser.add_argument(
        "--no-loans", action="store_true",
        help="el bot no cede juveniles (v42)"
    )
    parser.add_argument(
        "--no-dreams", action="store_true",
        help="apaga los sueños de los canteranos (v42)"
    )
    parser.add_argument(
        "--no-fans", action="store_true",
        help="apaga la hinchada (v42)"
    )
    parser.add_argument(
        "--no-board", action="store_true",
        help="apaga el objetivo de la directiva (v42)"
    )
    parser.add_argument(
        "--no-tournaments", action="store_true",
        help="apaga Supercopa, Torneo de Verano y Mundial de Clubes (v43)"
    )
    parser.add_argument(
        "--no-rivals", action="store_true",
        help="los rivales de primera no se refuerzan (v43)"
    )
    parser.add_argument(
        "--no-windows", action="store_true",
        help="sin ventanas de pases ni ofertas especiales (v43)"
    )
    parser.add_argument(
        "--no-incidents", action="store_true",
        help="sin lesiones ni rojas (v44); el bot nunca decide en el "
             "entretiempo ni patea penales a mano"
    )
    parser.add_argument(
        "--youth-train", action="store_true",
        help="el bot entrena juveniles (máx. 10%% de sus monedas por sesión)"
    )
    parser.add_argument(
        "--rival-bids", action="store_true",
        help="el bot ficha jugadores de rivales con la oferta Justa"
    )
    args = parser.parse_args()

    if args.chem_cap is not None:
        game_module.CHEMISTRY_CAP = args.chem_cap

    RIVAL_BIDS["on"] = args.rival_bids
    YOUTH_LOANS["on"] = not args.no_loans

    for flag, name in (
        (args.no_contracts, "CONTRACTS_ENABLED"),
        (args.no_dreams, "DREAMS_ENABLED"),
        (args.no_fans, "FANS_ENABLED"),
        (args.no_board, "BOARD_ENABLED"),
        (args.no_tournaments, "TOURNAMENTS_ENABLED"),
        (args.no_rivals, "RIVALS_ENABLED"),
        (args.no_windows, "WINDOWS_ENABLED")
    ):
        if flag:
            setattr(game_module, name, 0)

    YOUTH_TRAIN["on"] = args.youth_train

    if args.no_incidents:
        game_module.INCIDENTS_ENABLED = False

    if args.no_events:
        game_module.EVENT_CHANCE = 0.0

    if args.no_confines:
        game_module.CONFINES_EVERY = 10 ** 9

    if args.no_cap:
        game_module.level_cap_for = (
            lambda talent, start_level: NATURAL_MAX_LEVEL
        )

    if args.no_player_income:
        Game.collect_player_income = lambda self, counted: 0

    for item in args.set:
        name, value = item.split("=")
        current = getattr(game_module, name)

        if isinstance(current, (tuple, dict)):
            parsed = ast.literal_eval(value)
        else:
            parsed = type(current)(value)

        setattr(game_module, name, parsed)

    if args.no_aging:
        game_module.RETIRE_BASE = 99
        game_module.AGE_DECLINE_START = 99

    seeds = parse_seeds(args.seed)

    results = []

    for seed in seeds:

        result = run(
            seed, args.policy, args.sessions, args.offline_hours, args.rounds,
            player_income=not args.no_player_income, v4=not args.no_v4,
            cup=not args.no_cup, freeze=not args.no_freeze,
            auto=not args.no_auto, tactics=not args.no_tactics,
            bids=not args.no_bids, objectives=not args.no_objectives,
            events=not args.no_events, confines=not args.no_confines,
            prestige=args.prestige, captain=not args.no_captain,
            tournaments=not args.no_tournaments
        )
        results.append(result)

        if len(seeds) == 1:
            print_rows(result)

    print()
    print(
        f"Política: {args.policy}  sesiones: {args.sessions}  "
        f"horas offline: {args.offline_hours:g}  rondas: {args.rounds}  "
        f"cobro de jugadores: {'no' if args.no_player_income else 'sí'}  "
        f"v4: {'no' if args.no_v4 else 'sí'}  "
        f"techo: {'no' if args.no_cap else 'sí'}  "
        f"copa: {'no' if args.no_cup else 'sí'}  "
        f"congelar: {'no' if args.no_freeze else 'sí'}  "
        f"auto: {'no' if args.no_auto else 'sí'}  "
        f"tácticas: {'no' if args.no_tactics else 'sí'}  "
        f"ofertas: {'no' if args.no_bids else 'sí'}  "
        f"edad: {'no' if args.no_aging else 'sí'}  "
        f"objetivos: {'no' if args.no_objectives else 'sí'}  "
        f"eventos: {'no' if args.no_events else 'sí'}  "
        f"confines: {'no' if args.no_confines else 'sí'}"
    )
    print(
        "semilla  ses@oro ses@top  h_oro  h_top  %estadio(3 ses)  "
        "%jug(3 ses)  talento@nac  ses talento>=1.30  max_top_seasons  "
        "jov sub bus  ligas copas  part.copa  %copa  cong  p.auto  %auto  "
        "retiros  salón  edad  ofertas  %ofertas"
    )

    for seed, result in zip(seeds, results):

        reached = result["reached"]

        def cell(division):
            return f"{reached.get(division, '-'):>7}"

        talent = result["talent_at_div2"]
        first = result["talent_first_target"]

        print(
            f"{seed:>7} {cell(4)} {cell(1)}  "
            f"{result['hours_oro']:>5.1f}  {result['hours_top']:>5.1f}  "
            f"{result['stadium_share_early']:>14.0f}  "
            f"{result['players_share_early']:>10.0f}  "
            f"{'-' if talent is None else format(talent, '.3f'):>11}  "
            f"{'-' if first is None else first:>17}  "
            f"{result['top_seasons']:>15}  "
            f"{result['arrived']:>3} {result['promoted']:>3} "
            f"{result['searches']:>3}  "
            f"{result['league_titles']:>5} {result['cup_titles']:>5}  "
            f"{result['cup_matches']:>9}  {result['cup_share']:>5.1f}  "
            f"{result['freezes']:>4}  {result['auto_matches']:>6}  "
            f"{result['auto_share']:>5.1f}  "
            f"{result['retirements']:>7}  {result['hall_size']:>5}  "
            f"{result['avg_age']:>4.1f}  {result['bids_accepted']:>7}  "
            f"{result['bid_share']:>8.1f}"
        )

    hours_oro = [result["hours_oro"] for result in results]
    hours_top = [result["hours_top"] for result in results]
    at_oro = sum(1 for result in results if 4 in result["reached"])
    at_top = sum(1 for result in results if 1 in result["reached"])

    print()
    print(
        f"h_oro promedio: {average(hours_oro):.2f}  "
        f"(llegaron a la Liga de Oro: {at_oro}/{len(results)})"
    )
    print(
        f"h_top promedio: {average(hours_top):.2f}  "
        f"(llegaron a la cima: {at_top}/{len(results)})"
    )
    print(
        f"juveniles llegados: {average([r['arrived'] for r in results]):.1f}  "
        f"subidos: {average([r['promoted'] for r in results]):.1f}  "
        f"búsquedas: {average([r['searches'] for r in results]):.1f}  "
        f"congelados: {average([r['freezes'] for r in results]):.1f}"
    )
    print(
        f"ligas ganadas: "
        f"{average([r['league_titles'] for r in results]):.1f}  "
        f"copas ganadas: {average([r['cup_titles'] for r in results]):.1f}  "
        f"partidos de copa: "
        f"{average([r['cup_matches'] for r in results]):.1f}  "
        f"%copa de la plata: {average([r['cup_share'] for r in results]):.1f}"
    )
    print(
        f"partidos del cuerpo técnico: "
        f"{average([r['auto_matches'] for r in results]):.1f}  "
        f"%auto de la plata: "
        f"{average([r['auto_share'] for r in results]):.1f}"
    )
    late_seasons = sum(r["late_seasons"] for r in results)
    late_retirements = sum(r["late_retirements"] for r in results)
    print(
        f"retiros: {average([r['retirements'] for r in results]):.1f}  "
        f"salón: {average([r['hall_size'] for r in results]):.1f}  "
        f"edad de titulares: {average([r['avg_age'] for r in results]):.1f}  "
        f"ofertas aceptadas: "
        f"{average([r['bids_accepted'] for r in results]):.1f}  "
        f"%ofertas de la plata: "
        f"{average([r['bid_share'] for r in results]):.1f}"
    )
    print(
        f"guarda (sesiones {LATE_SESSION}+): retiros por temporada "
        f"{late_retirements / max(1, late_seasons):.2f}  "
        f"olas de 3 o más retiros: {sum(r['waves'] for r in results)}  "
        f"descensos de la cima: "
        f"{sum(r['late_top_relegations'] for r in results)}  "
        f"de ellos en una temporada con ola: "
        f"{sum(r['wave_relegations'] for r in results)}  "
        f"(temporadas en la cima: "
        f"{sum(r['late_top_seasons'] for r in results)}, con ola: "
        f"{sum(r['late_wave_seasons'] for r in results)})"
    )
    shares = {
        key: average([r["shares"][key] for r in results])
        for key in ("objetivos", "logros", "eventos", "confines")
    }
    print(
        f"%objetivos: {shares['objetivos']:.2f}  "
        f"%logros: {shares['logros']:.2f}  "
        f"%eventos: {shares['eventos']:.2f}  "
        f"%confines: {shares['confines']:.2f}  "
        f"copas de los Confines: "
        f"{average([r['confines_titles'] for r in results]):.2f}"
    )

    entries = sum(r["confines_top_entries"] for r in results)
    titles = sum(r["confines_top_titles"] for r in results)

    if entries:
        print(
            f"Confines en la cima: {entries} ediciones, {titles} títulos "
            f"({100 * titles / entries:.1f}%)"
        )

    if args.prestige:

        for era in range(args.prestige + 1):

            tops = [
                r["eras"][era]["top"] for r in results
                if len(r["eras"]) > era and r["eras"][era]["top"] is not None
            ]
            started = sum(1 for r in results if len(r["eras"]) > era)

            if tops:
                print(
                    f"era {era + 1}: h_top {average(tops):.2f}  "
                    f"(llegaron a la cima {len(tops)}/{started})"
                )
            else:
                print(
                    f"era {era + 1}: nadie llegó a la cima "
                    f"({started} semillas)"
                )

        print(
            f"Gloria ganada por refundar: "
            f"{average([r['glory_gained'] for r in results]):.1f}"
        )

    print(
        f"%estadio(3 ses) promedio: "
        f"{average([r['stadium_share_early'] for r in results]):.1f}  "
        f"%jug(3 ses) promedio: "
        f"{average([r['players_share_early'] for r in results]):.1f}"
    )


if __name__ == "__main__":
    main()
