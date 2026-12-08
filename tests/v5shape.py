import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import MARKET_REFRESH_MATCHES  # noqa: E402


def as_v5(data):
    """Baja un dict de la v6 (to_dict) a la forma de la v5: tres divisiones
    menos, sin copa ni trofeos y con las esperas en segundos."""

    data = copy.deepcopy(data)
    tick = data["last_tick"]

    data["version"] = 5
    data["division"] -= 3

    if isinstance(data.get("season_result"), dict):
        data["season_result"]["new_division"] -= 3
        data["season_result"].pop("champion", None)

    if isinstance(data.get("last_match"), dict):
        data["last_match"].pop("competition", None)

    data.pop("cup", None)
    data.pop("trophies", None)

    left = data.pop("market_matches_left")
    data["market_refresh_at"] = tick + 600.0 * left / MARKET_REFRESH_MATCHES

    for search in data["market_searches"]:

        ready_at = tick + 180.0 * search.pop("matches_left") / 6
        search.pop("matches_total")

        search["ready_at"] = ready_at
        search["started_at"] = ready_at - 180.0

    for mission in data["scout_missions"]:

        total = mission.pop("matches_total")
        ready_at = tick + 100.0 * mission.pop("matches_left")

        mission["ready_at"] = ready_at
        mission["started_at"] = ready_at - 100.0 * total

    offers = list(data["market"])

    for search in data["market_searches"]:
        offers += search["offers"]

    for offer in offers:
        offer.pop("frozen", None)

    return data
