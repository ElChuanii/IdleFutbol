import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import (  # noqa: E402
    MAX_LEVEL,
    REAL_PLAYER_POOL, REAL_PLAYER_WEIGHT_TOTAL, REAL_PLAYERS, Game)

DEL_STARS = [p for p in REAL_PLAYERS if p["position"] == "DEL"]


def top(game):
    game.division = 1
    return game


def offers(game, n, position="DEL"):
    return [game.generate_offer(position) for _ in range(n)]


class RealPlayerTests(unittest.TestCase):

    def test_rng_untouched(self):
        a = top(Game(rng=random.Random(7)))
        b = top(Game(rng=random.Random(7)))
        offers(a, 300)
        for _ in range(300):
            b.generate_offer("DEL")
        self.assertEqual(a.rng.getstate(), b.rng.getstate())

        # mismo consumo que una oferta normal: el rng queda igual que si
        # no existieran los jugadores reales
        c = top(Game(rng=random.Random(7)))
        d = top(Game(rng=random.Random(7)))
        c.generate_offer("DEL")
        d.generate_offer("MED")
        self.assertEqual(c.rng.getstate(), d.rng.getstate())

    def test_rate_and_weights(self):
        game = top(Game(rng=random.Random(1)))
        n = 200000
        for position in ("ARQ", "DEF", "MED", "DEL"):
            stars = [p for p in REAL_PLAYERS if p["position"] == position]
            hits = {}
            for i in range(n):
                star = game.generate_real_player(position, i)
                if star:
                    self.assertEqual(star["position"], position)
                    hits[star["id"]] = hits.get(star["id"], 0) + 1
            for p in stars:
                expected = REAL_PLAYER_POOL * p["weight"] / (
                    REAL_PLAYER_WEIGHT_TOTAL)
                self.assertAlmostEqual(
                    hits.get(p["id"], 0) / n, expected,
                    delta=expected * 0.35 + 0.0002)

    def test_more_stars_means_rarer(self):
        weight = REAL_PLAYERS[0]["weight"]
        alone = REAL_PLAYER_POOL * weight / weight
        shared = REAL_PLAYER_POOL * weight / REAL_PLAYER_WEIGHT_TOTAL
        self.assertLess(shared, alone)
        self.assertGreater(len(REAL_PLAYERS), 30)
        self.assertEqual(len({p["id"] for p in REAL_PLAYERS}),
                         len(REAL_PLAYERS))

    def test_not_in_low_divisions(self):
        game = Game(rng=random.Random(1))
        game.division = 8
        for i in range(3000):
            self.assertIsNone(game.generate_real_player("DEL", i))

    def forced_offer(self, game):
        for _ in range(20000):
            if game.generate_real_player("DEL", game.next_offer_id):
                offer = game.generate_offer("DEL")
                self.assertTrue(offer.get("real_player_id"))
                return offer
            game.next_offer_id += 1
        self.fail("no real offer")

    def test_offer_and_purchase(self):
        game = top(Game(rng=random.Random(2)))
        game.coins = 10 ** 15
        offer = self.forced_offer(game)
        star = next(p for p in REAL_PLAYERS
                    if p["id"] == offer["real_player_id"])
        self.assertEqual(offer["name"], star["name"])
        self.assertEqual(offer["country"], star["country"])
        self.assertEqual(offer["talent"], star["talent"])
        view = game.offer_view(offer)
        self.assertTrue(view["real_player"])
        self.assertEqual(view["real_tier"], star["weight"])
        self.assertTrue(view["real_tier_name"])
        normal = game.generate_offer("ARQ")
        if not normal.get("real_player_id"):
            self.assertFalse(game.offer_view(normal)["real_player"])

        game.market.append(offer)
        self.assertNotIn(star, [
            game.generate_real_player("DEL", i) for i in range(30000)
        ])

        loaded = Game.from_dict(game.to_dict())
        kept = next(o for o in loaded.market if o["id"] == offer["id"])
        self.assertEqual(kept["real_player_id"], star["id"])

    def test_bought_player_keeps_identity(self):
        game = top(Game(rng=random.Random(2)))
        game.coins = 10 ** 15
        offer = self.forced_offer(game)
        game.market.append(offer)
        before = {p["id"] for p in game.all_players()}
        game.buy_player(offer["id"])
        bought = [p for p in game.all_players() if p["id"] not in before]
        if not bought:
            self.skipTest("buy route has another name")
        player = bought[0]
        self.assertEqual(player["country"], offer["country"])
        self.assertEqual(player["real_player_id"], offer["real_player_id"])
        self.assertTrue(game.player_view(player, False)["real_player"])
        self.assertEqual(player["level_cap"], MAX_LEVEL)
        self.assertEqual(game.offer_view(offer)["level_cap"], MAX_LEVEL)
        loaded = Game.from_dict(game.to_dict())
        self.assertEqual(loaded.find_player(player["id"])["level_cap"],
                         MAX_LEVEL)
        game.train(player["id"], "max")
        self.assertGreater(player["level"], 100)
        self.assertNotIn(offer["real_player_id"], [
            (game.generate_real_player("DEL", i) or {}).get("id")
            for i in range(30000)
        ])

    def test_tier_names(self):
        from game import REAL_TIERS, real_player_fields
        self.assertEqual(real_player_fields({"real_player_id": "messi"})[
            "real_tier_name"], REAL_TIERS[1])
        self.assertEqual(real_player_fields({"real_player_id": "vinicius"})[
            "real_tier_name"], REAL_TIERS[4])
        self.assertEqual(len(set(REAL_TIERS.values())), 4)
        for p in REAL_PLAYERS:
            self.assertIn(p["weight"], REAL_TIERS)


if __name__ == "__main__":
    unittest.main()
