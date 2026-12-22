import copy
import math
import random
import zlib

from names import (
    FIRST_NAMES, LAST_NAMES, TEAM_PREFIXES, TEAM_PLACES, DIVISION_NAMES,
    DIVISION_CLUBS, CUP_NAMES,
    REGION_NAMES, CONFINES_CLUBS, SURNAME_COUNTRIES
)
from crests import club_crest
from clubs import (
    club_pool, tier_label, national_tier, NATIONAL_LEAGUES, team_country
)


# ======================================================
# CONSTANTES
# ======================================================

SAVE_VERSION = 9

FORMATION = (
    "ARQ", "DEF", "DEF", "DEF", "DEF",
    "MED", "MED", "MED", "DEL", "DEL", "DEL"
)

POSITIONS = ("ARQ", "DEF", "MED", "DEL")

# (ataque, defensa, fisico)
BASE_STATS = {
    "ARQ": (2, 13, 9),
    "DEF": (4, 11, 9),
    "MED": (8, 8, 8),
    "DEL": (13, 3, 8)
}

OVERALL_WEIGHTS = {
    "ARQ": (0.10, 0.60, 0.30),
    "DEF": (0.15, 0.55, 0.30),
    "MED": (0.35, 0.35, 0.30),
    "DEL": (0.60, 0.10, 0.30)
}

STAT_GROWTH = 0.10
MAX_LEVEL = 200
# Techo natural (talento, fichajes, rivales): solo el entrenamiento
# especial lo supera, hasta MAX_LEVEL.
NATURAL_MAX_LEVEL = 100
OVR_MAX = 200
# Tope de entrenamientos en una sola compra ("Max")
TRAIN_MAX_STEPS = 10000
START_COINS = 50
LOWEST_DIVISION = 8

# Las 4 divisiones de abajo escalan x1.6 por escalón; las de arriba
# (Continental, Leyendas, Eterna) solo suben la fuerza de los rivales.
CLASSIC_TIERS = 4
TOP_STRENGTH_STEP = 1.21
TOP_SEASON_BONUS = 0.02
TOP_SEASON_CAP = 10
LEAGUE_SIZE = 8
PROMOTION_SLOTS = 2
RELEGATION_SLOTS = 2
OFFLINE_CAP = 8 * 3600
OFFLINE_THRESHOLD = 60
MATCH_COOLDOWN = 1

# ======================================================
# PRÉSTAMOS
# ======================================================

LOAN_MAX_ACTIVE = 3
LOAN_INCOME_CUT = 0.20
ERA_INCOME_MULT = 3           # desde la 2da era todo ingreso vale x3
LOAN_INTEREST = 0.25
LOAN_MIN_BASE = 300
LOAN_ROUND = 100
LOAN_SIZES = (
    ("small", "Chico", 1.0),
    ("medium", "Mediano", 2.5),
    ("large", "Grande", 5.0)
)
HOME_BONUS = 1.10
GOAL_BONUS = 10            # por cada gol propio (escala por división)
MARGIN_BONUS = 5           # por cada gol de diferencia al ganar
GOAL_BONUS_CAP = 8         # tope de goles que cuentan
OFFENSE_LINES = ("MED", "DEL")
DEFENSE_LINES = ("ARQ", "DEF", "MED")
RIVAL_SPREAD_MIN = 0.80    # el rival más flojo de la liga
RIVAL_SPREAD_MAX = 1.10    # el más fuerte (antes 1.20)

RIVAL_COUNT = LEAGUE_SIZE - 1

BENCH_SIZE = 11
MARKET_SIZE = 4
MARKET_REFRESH_MATCHES = 12     # partidos de tu club entre vidrieras

# Búsquedas pagas del mercado
MARKET_SEARCH_SLOTS = 3
MARKET_SEARCH_MATCHES = 6
MARKET_FREEZE_SLOTS = 3
MARKET_SEARCH_BASE = 40
MARKET_REROLL_MULT = 3       # volver a ojear: renueva la vidriera ya
MARKET_SEARCH_OFFERS = 2
MARKET_SEARCH_OFFERS_ANY = 3

SELL_RATIO = 0.25
VALUE_BASE = 120
MARKET_LEVEL_MIN = 0.85
MARKET_LEVEL_SPREAD = 0.15
SCOUT_BONUS = 0.015
STADIUM_COEF = 0.02
GYM_COEF = 0.05
TALENT_SLOPE = 3.0

# Cobro de jugadores: cada uno deja monedas cada tanto
INCOME_INTERVAL_BASE = 30.0
INCOME_INTERVAL_STEP = 0.25
INCOME_INTERVAL_MIN = 10.0
# Nadie espera más de esto entre cobros (tampoco el banco)
INCOME_INTERVAL_MAX = 30.0
# Los ciclos son el doble de rápidos: cada uno paga esta fracción, con
# decimales acumulados en income_frac
PLAYER_PAY_SCALE = 0.5
INCOME_PAYOUT_GROWTH = 0.04
INCOME_BENCH_SLOWDOWN = 2.0
SHOP_COEF = 0.03
INCOME_RARITY = {"common": 1.0, "good": 1.25, "crack": 1.5, "legend": 2.0}
FORM_SIZE = 5

# (clave, nombre, talento mínimo, talento máximo)
RARITIES = (
    ("common", "Del montón", 0.85, 1.05),
    ("good", "Picante", 1.05, 1.18),
    ("crack", "Crack", 1.18, 1.30),
    ("legend", "Fenómeno", 1.30, 1.40)
)

# Techo de nivel por rareza: cuánto puede crecer según su talento
LEVEL_CAP_MULT = {"common": 1.35, "good": 1.65, "crack": 1.95, "legend": 2.30}
LEVEL_CAP_FLOOR = {"common": 12, "good": 16, "crack": 20, "legend": 25}
LEVEL_CAP_TALENT_BONUS = 3

# Chances de (common, good, crack, legend) según la división
MARKET_ODDS = {
    8: (0.80, 0.20, 0.00, 0.00),
    7: (0.65, 0.30, 0.05, 0.00),
    6: (0.50, 0.35, 0.13, 0.02),
    5: (0.38, 0.37, 0.20, 0.05),
    4: (0.25, 0.40, 0.25, 0.10),
    3: (0.18, 0.37, 0.30, 0.15),
    2: (0.12, 0.33, 0.35, 0.20),
    1: (0.08, 0.27, 0.40, 0.25)
}

# ======================================================
# JUGADORES REALES
# ======================================================

REAL_PLAYER_PRICE_MULT = 3.0

# Bolsa total de estrellas: cada una sale con REAL_PLAYER_POOL x su peso
# / la suma de todos los pesos, en cada oferta de su puesto. Cuantas más
# estrellas haya en la lista, menos sale cada una.
REAL_PLAYER_POOL = 0.08

# Peso: 1 ícono (rarísimo), 2 súper estrella, 3 y 4 estrellas
REAL_PLAYERS = tuple(
    {
        "id": key, "name": name, "position": position,
        "talent": talent, "weight": weight, "country": country
    }
    for key, name, position, talent, weight, country in (
        ("messi", "Lionel Messi", "DEL", 1.40, 1, "AR"),
        ("cristiano_ronaldo", "Cristiano Ronaldo", "DEL", 1.40, 1, "PT"),
        ("mbappe", "Kylian Mbappe", "DEL", 1.39, 2, "FR"),
        ("haaland", "Erling Haaland", "DEL", 1.39, 2, "NO"),
        ("neymar", "Neymar Jr.", "DEL", 1.38, 2, "BR"),
        ("yamal", "Lamine Yamal", "DEL", 1.38, 2, "ES"),
        ("salah", "Mohamed Salah", "DEL", 1.37, 3, "EG"),
        ("kane", "Harry Kane", "DEL", 1.37, 3, "ENG"),
        ("lewandowski", "Robert Lewandowski", "DEL", 1.36, 3, "PL"),
        ("suarez", "Luis Suárez", "DEL", 1.36, 3, "UY"),
        ("vinicius", "Vinicius Jr.", "DEL", 1.38, 4, "BR"),
        ("lautaro", "Lautaro Martínez", "DEL", 1.35, 4, "AR"),
        ("julian_alvarez", "Julián Álvarez", "DEL", 1.35, 4, "AR"),
        ("son", "Son Heung-min", "DEL", 1.34, 4, "KR"),
        ("modric", "Luka Modric", "MED", 1.38, 2, "HR"),
        ("de_bruyne", "Kevin De Bruyne", "MED", 1.38, 2, "BE"),
        ("bellingham", "Jude Bellingham", "MED", 1.38, 2, "ENG"),
        ("rodri", "Rodri Hernández", "MED", 1.37, 3, "ES"),
        ("pedri", "Pedri González", "MED", 1.36, 3, "ES"),
        ("valverde", "Federico Valverde", "MED", 1.36, 3, "UY"),
        ("musiala", "Jamal Musiala", "MED", 1.36, 3, "DE"),
        ("enzo", "Enzo Fernández", "MED", 1.34, 4, "AR"),
        ("ramos", "Sergio Ramos", "DEF", 1.38, 2, "ES"),
        ("van_dijk", "Virgil van Dijk", "DEF", 1.37, 3, "NL"),
        ("hakimi", "Achraf Hakimi", "DEF", 1.35, 4, "MA"),
        ("ruben_dias", "Rúben Dias", "DEF", 1.35, 4, "PT"),
        ("araujo", "Ronald Araújo", "DEF", 1.34, 4, "UY"),
        ("saliba", "William Saliba", "DEF", 1.34, 4, "FR"),
        ("marquinhos", "Marquinhos Aoás", "DEF", 1.33, 4, "BR"),
        ("alisson", "Alisson Becker", "ARQ", 1.35, 3, "BR"),
        ("courtois", "Thibaut Courtois", "ARQ", 1.35, 3, "BE"),
        ("dibu", "Emiliano Martínez", "ARQ", 1.34, 4, "AR"),
        ("donnarumma", "Gianluigi Donnarumma", "ARQ", 1.34, 4, "IT"),
    )
)

REAL_PLAYER_WEIGHT_TOTAL = sum(p["weight"] for p in REAL_PLAYERS)
REAL_PLAYER_BY_ID = {p["id"]: p for p in REAL_PLAYERS}

# Categoría según el peso (1 es la más rara)
REAL_TIERS = {
    1: "Ícono mundial",
    2: "Súper estrella",
    3: "Estrella",
    4: "Figura internacional"
}


def start_level_cap(person, level):
    """Techo con el que llega un jugador: las estrellas reales arrancan con
    el techo máximo (200); el resto, el de su talento."""

    if person.get("real_player_id") in REAL_PLAYER_BY_ID:
        return MAX_LEVEL

    return level_cap_for(person["talent"], level)


def never_retires(person):
    """Ídolos eternos y estrellas reales: no se retiran ni sufren el
    declive por edad."""

    return bool(
        person.get("eternal")
        or person.get("real_player_id") in REAL_PLAYER_BY_ID
    )


def real_player_fields(person):
    """Datos de la estrella para la vista (vacíos si no es real)."""

    real = REAL_PLAYER_BY_ID.get(person.get("real_player_id"))

    if real is None:
        return {"real_player": False, "real_tier": None,
                "real_tier_name": None}

    return {
        "real_player": True,
        "real_tier": real["weight"],
        "real_tier_name": REAL_TIERS.get(real["weight"], "Estrella")
    }


# Costo de pasar de level a level + 1
FACILITIES = {
    "stadium": {
        "name": "Estadio", "max_level": 20,
        "base_cost": 100, "growth": 1.5
    },
    "gym": {
        "name": "Gimnasio", "max_level": 20,
        "base_cost": 150, "growth": 1.7
    },
    "training": {
        "name": "Centro de entrenamiento", "max_level": 10,
        "base_cost": 250, "growth": 2.0
    },
    "scouting": {
        "name": "Oficina de ojeadores", "max_level": 10,
        "base_cost": 300, "growth": 1.8
    },
    "shop": {
        "name": "Tienda del club", "max_level": 10,
        "base_cost": 200, "growth": 1.8
    },
    "staff": {
        "name": "Cuerpo técnico", "max_level": 5,
        "base_cost": 600, "growth": 2.4
    }
}

FACILITY_ORDER = ("stadium", "gym", "training", "scouting", "shop", "staff")

# Cuerpo técnico: juega las fechas solo (segundos entre partidos por nivel)
AUTO_INTERVALS = (None, 1800, 1500, 1200, 960, 720)
AUTO_REWARD_RATIO = 0.6       # las fechas automáticas pagan el 60%
AUTO_MAX_PER_TICK = 60        # red de seguridad (8 h / 720 s = 40)
AUTO_LOG_SIZE = 12

# Cantera y ojeadores
ACADEMY_SIZE = 6
ACADEMY_XP_MULT = 1.5
ACADEMY_CAP_RATIO = 0.80
ACADEMY_MIN_CAP = 5
YOUTH_TRAIN_COST_MULT = 3
YOUTH_TRAIN_TALENT_STEP = 0.004
YOUTH_TRAIN_TALENT_MAX = 0.08

# Fichajes a rivales (desde el detalle de un equipo)
RIVAL_BUYS_PER_SEASON = 2
RIVAL_BUY_DROP = 0.03
RIVAL_FIGURE_PRICE = 1.5
RIVAL_STARTER_SPREAD = (-0.03, 0.10)
RIVAL_SUB_SPREAD = (-0.10, 0.02)
RIVAL_SUBS = ("ARQ", "DEF", "DEF", "MED", "DEL")
# (clave, nombre, multiplicador del precio, chance de aceptar)
RIVAL_BID_TIERS = (
    ("low", "Baja", 1.0, 0.25),
    ("fair", "Justa", 1.4, 0.60),
    ("high", "Irresistible", 2.0, 0.95)
)
SCOUT_SLOTS = 3
SCOUT_COST_BASE = 60
SCOUT_BASE_MATCHES = 24
SCOUT_TIME_COEF = 0.03
SCOUT_ANY_BONUS = 0.02

# Cuántos juveniles trae un ojeador (1 a 4). Probabilidades base en %.
# Cada nivel de la oficina de ojeadores mueve SCOUT_COUNT_SHIFT puntos
# desde "1 juvenil" hacia "3" y "4" (mitad y mitad).
SCOUT_COUNT_BASE = (40, 30, 20, 10)
SCOUT_COUNT_SHIFT = 2

# Los juveniles extra (2º en adelante) salen con menos talento
EXTRA_YOUTH_PENALTY = 0.04
PROMOTE_FEE_RATIO = 0.5

YOUTH_AGE_LEVEL = {16: 0.35, 17: 0.45, 18: 0.55}
YOUTH_AGE_BONUS = {16: 0.02, 17: 0.01, 18: 0.0}

# Cuánto del costo de la misión paga vender un juvenil, según rareza
YOUTH_SELL = {"common": 0.25, "good": 0.5, "crack": 1.0, "legend": 1.5}

# Chances de (common, good, crack, legend) de un juvenil según la división
YOUTH_ODDS = {
    8: (0.72, 0.25, 0.03, 0.00),
    7: (0.62, 0.30, 0.07, 0.01),
    6: (0.52, 0.33, 0.12, 0.03),
    5: (0.42, 0.36, 0.17, 0.05),
    4: (0.32, 0.40, 0.21, 0.07),
    3: (0.25, 0.40, 0.25, 0.10),
    2: (0.18, 0.38, 0.30, 0.14),
    1: (0.12, 0.35, 0.35, 0.18)
}

# ======================================================
# COPAS
# ======================================================
# Eliminación directa a partido único entre vos y tus 7 rivales de liga:
# cuartos, semifinal y final. Se juega aparte de la liga.

CUP_STAGE_NAMES = ("Cuartos de final", "Semifinal", "Final")
CUP_UNLOCK_ROUNDS = (3, 7, 11)     # fecha de liga que habilita cada ronda
CUP_WIN_PRIZE = (50, 100, 250)
CUP_LOSS_PRIZE = 15
CUP_DRAW_SEED = 7919
PENALTY_CHANCE = 0.75
PENALTY_KICKS = 5
PENALTY_SUDDEN_MAX = 10

# ==== V44: lesiones, rojas, entretiempo y penales a mano ====
INCIDENTS_ENABLED = True
RED_CARD_CHANCE = 0.04          # por lado y partido
RED_MINUTE_MIN = 20
RED_MINUTE_MAX = 85
RED_LAMBDA_CARDED = 0.75        # el que se queda con diez
RED_LAMBDA_OTHER = 1.25         # el que juega contra diez
INJURY_CHANCE = 0.03            # solo tu lado
INJURY_MINUTE_MIN = 5
INJURY_MINUTE_MAX = 85
INJURY_MATCHES_MIN = 1
INJURY_MATCHES_MAX = 3
SUSPENSION_MATCHES = 1
HEAL_COST = 1.5                 # premios de victoria por partido que falta
HALFTIME_ENABLED = True
HALFTIME_TIMEOUT = 600          # segundos: pasado esto se sigue sin cambios
HALFTIME_MAX_SUBS = 3
MANUAL_PENALTIES = True
PEN_SIDES = ("L", "C", "R")
PEN_SHOT_OPEN = 0.90            # tu tiro: el arquero se tira a otro lado
PEN_SHOT_COVERED = 0.30         # tu tiro: el arquero adivinó
PEN_THEIR_OPEN = 0.90
PEN_THEIR_COVERED = 0.35
CUP_STATUSES = ("alive", "eliminated", "champion", "abandoned")
TROPHY_RECENT = 10


REGION_ORDER = ("sudamerica", "europa", "africa", "asia", "norteamerica")

# cost/time: multiplicadores de la misión; talent/level: sesgo de los juveniles
# style: multiplicador de (ataque, defensa, físico); weights: posición;
# position_talent: bonus a la tirada de rareza según la posición del juvenil
SPECIALTY_MIN = 0.08
REGIONS = {
    "sudamerica": {
        "name": "Sudamérica", "tagline": "Gambeta de potrero",
        "cost": 1.0, "time": 1.0, "talent": 0.04, "level": 0.0, "xp": 1.0,
        "style": (1.08, 0.96, 1.00), "weights": (4, 1, 2, 5),
        "position_talent": {
            "ARQ": 0.08, "DEF": -0.03, "MED": 0.0, "DEL": 0.08
        },
        "age_min": 16
    },
    "europa": {
        "name": "Europa", "tagline": "Escuela táctica",
        "cost": 1.6, "time": 0.75, "talent": 0.0, "level": 0.15, "xp": 1.0,
        "style": (1.00, 1.06, 0.98), "weights": (1, 5, 5, 1),
        "position_talent": {
            "ARQ": 0.0, "DEF": 0.08, "MED": 0.08, "DEL": -0.03
        },
        "age_min": 16
    },
    "africa": {
        "name": "África", "tagline": "Diamantes en bruto",
        "cost": 0.7, "time": 1.5, "talent": 0.06, "level": -0.10, "xp": 1.0,
        "style": (1.02, 0.96, 1.10), "weights": (1, 3, 2, 5),
        "position_talent": {
            "ARQ": -0.03, "DEF": 0.04, "MED": 0.0, "DEL": 0.08
        },
        "age_min": 16
    },
    "asia": {
        "name": "Asia", "tagline": "Disciplina y velocidad",
        "cost": 0.9, "time": 0.6, "talent": -0.04, "level": 0.0, "xp": 1.25,
        "style": (1.02, 1.02, 1.02), "weights": (1, 2, 3, 5),
        "position_talent": {
            "ARQ": -0.03, "DEF": 0.0, "MED": 0.04, "DEL": 0.08
        },
        "age_min": 16
    },
    "norteamerica": {
        "name": "Norteamérica", "tagline": "Atletas universitarios",
        "cost": 1.2, "time": 1.2, "talent": 0.0, "level": 0.05, "xp": 1.0,
        "style": (0.96, 1.04, 1.06), "weights": (2, 2, 5, 1),
        "position_talent": {
            "ARQ": 0.04, "DEF": 0.0, "MED": 0.08, "DEL": -0.03
        },
        "age_min": 18
    }
}

FACILITY_DESCRIPTIONS = {
    "stadium": "Las entradas y el buffet te dejan monedas todo el tiempo.",
    "gym": "Tus jugadores ganan experiencia más rápido, incluso offline.",
    "training": "Entrenar a tus jugadores te sale más barato.",
    "scouting": (
        "Mejores jugadores en el mercado y en la cantera, "
        "y tus ojeadores viajan más rápido."
    ),
    "shop": "Vendés camisetas y tus jugadores cobran más seguido.",
    "staff": "Juega las fechas solo cada tanto, también con la página cerrada."
}

# ======================================================
# GOLEADORES, PREMIOS, RELATO Y CLÁSICO
# ======================================================

RIVAL_SCORER_WEIGHTS = (5, 3, 2)   # peso de las 3 figuras de cada rival
SCORER_ARQ_WEIGHT = 0              # el arquero no hace goles
SCORERS_TOP = 10

AWARD_BOOT = 40
AWARD_GLOVE = 25
AWARD_BREAKTHROUGH = 15
BREAKTHROUGH_MAX_AGE = 21
BREAKTHROUGH_MIN_MATCHES = 8
BREAKTHROUGH_MAX_POSITION = 4
AWARD_HISTORY = 30

# Premios individuales ganados por jugadores de tu club (para la vitrina)
AWARD_LOG = 200
AWARD_SHOWCASE = ("boot", "glove", "breakthrough")
AWARD_VIEW_MAX = 20

AWARD_TITLES = {
    "boot": "Botín de oro",
    "glove": "Guante de oro",
    "breakthrough": "Revelación juvenil"
}

NARRATION_MIN = 5
NARRATION_MAX = 8
NARRATION_KINDS = (
    ("chance", 4), ("save", 3), ("post", 1), ("corner", 2), ("yellow", 2)
)
NARRATION_HOME_EDGE = 1.2

# Partido en vivo: la línea de tiempo que mueve el visor (V33)
TIMELINE_VERSION = 2
TIMELINE_PHASES = 36
TIMELINE_MAX_EVENTS = 40
TIMELINE_PLAYS = ("goal", "chance", "post", "corner", "save")

NARRATION_TEXTS = {
    "chance": (
        "{m}' ¡Uh! {name} la tuvo y se fue apenas ancha.",
        "{m}' {name} probó de afuera y la sacó cerca.",
        "{m}' ¡Casi! {name} se perdió una situación clarísima."
    ),
    "post": (
        "{m}' Palo de {name}.",
        "{m}' ¡Al travesaño! El remate de {name} pegó arriba.",
        "{m}' ¡Qué mala suerte! {name} la clavó en el palo."
    ),
    "save": (
        "{m}' ¡Tapadón de {name}!",
        "{m}' {name} le ataja el remate.",
        "{m}' ¡Qué manos las de {name}!"
    ),
    "save_anon": (
        "{m}' ¡Tapadón del arquero de {team}!",
        "{m}' El arquero de {team} le ataja el remate.",
        "{m}' ¡Qué manos las del arquero de {team}!"
    ),
    "yellow": (
        "{m}' Amarilla para {name}.",
        "{m}' {name} ve la amarilla por una falta fuerte.",
        "{m}' Tarjeta amarilla para {name}, protestó de más."
    ),
    "corner": (
        "{m}' Córner para {team}.",
        "{m}' {team} gana un córner y se viene el centro.",
        "{m}' Tiro de esquina para {team}."
    )
}

CLASSIC_SLOT = 4
CLASSIC_REWARD_MULT = 1.25     # el plan decía 2: el simulador pidió bajarlo
CLASSIC_HISTORY = 12


# ======================================================
# TÁCTICAS, RASGOS, EDAD, SALÓN DE LA FAMA Y OFERTAS
# ======================================================

# (DEF, MED, DEL) y un sesgo: más de 1 es más ataque y menos defensa
FORMATIONS = {
    "4-3-3": {"slots": (4, 3, 3), "tilt": 1.00},
    "4-4-2": {"slots": (4, 4, 2), "tilt": 0.98},
    "3-5-2": {"slots": (3, 5, 2), "tilt": 1.02},
    "3-4-3": {"slots": (3, 4, 3), "tilt": 1.05},
    "5-3-2": {"slots": (5, 3, 2), "tilt": 0.95}
}
FORMATION_ORDER = ("4-3-3", "4-4-2", "3-5-2", "3-4-3", "5-3-2")
DEFAULT_FORMATION = "4-3-3"

STYLES = {"ofensivo": 1.08, "equilibrado": 1.0, "defensivo": 1 / 1.08}
STYLE_ORDER = ("ofensivo", "equilibrado", "defensivo")
STYLE_NAMES = {
    "ofensivo": "Ofensivo",
    "equilibrado": "Equilibrado",
    "defensivo": "Defensivo"
}
STYLE_HINTS = {
    "ofensivo": "Más goles a favor y en contra",
    "equilibrado": "Equilibrado",
    "defensivo": "Partidos más cerrados"
}
DEFAULT_STYLE = "equilibrado"

# Pesos fijos de cada línea (los de la 4-3-3): una formación no cambia
# la fuerza del equipo, solo el reparto entre ataque y defensa
LINE_WEIGHTS = {"ARQ": 1, "DEF": 4, "MED": 3, "DEL": 3}

TRAIT_CHANCE = {"common": 0.10, "good": 0.20, "crack": 0.35, "legend": 0.50}

# clave: (nombre, posiciones, peso del sorteo, descripción)
TRAITS = {
    "goleador": (
        "Goleador", ("MED", "DEL"), 3,
        "+8% ataque y más chances de convertir"
    ),
    "muralla": ("Muralla", ("ARQ", "DEF"), 3, "+8% defensa"),
    "motor": ("Motor", POSITIONS, 2, "+10% físico"),
    "lider": (
        "Líder", POSITIONS, 1,
        "De titular, +2% al ataque y la defensa del equipo"
    ),
    "pibe": ("Pibe de oro", POSITIONS, 2, "Gana 25% más de XP"),
    "taquillero": ("Taquillero", POSITIONS, 2, "Cobra 50% más"),
    "longevo": ("Longevo", POSITIONS, 1, "Se retira 2 años más tarde")
}
TRAIT_ORDER = tuple(TRAITS)

TRAIT_SCORER_WEIGHT = 1.5
TRAIT_ATTACK_MULT = 1.08
TRAIT_DEFENSE_MULT = 1.08
TRAIT_PHYSICAL_MULT = 1.10
TRAIT_LEADER_MULT = 1.02
TRAIT_XP_MULT = 1.25
TRAIT_INCOME_MULT = 1.5

AGE_INITIAL = (18, 26)
AGE_MARKET = (19, 30)
AGE_LEGACY = (20, 27)
AGE_DECLINE_START = 32
AGE_DECLINE_STEP = 0.03
AGE_DECLINE_FLOOR = 0.70
IDOL_AGE = 14               # el Ídolo eterno renace a esta edad
RETIRE_BASE = 35
RETIRE_SPREAD = 3
LONGEVO_YEARS = 2
MARKET_AGE_PRICE = {29: 0.90, 30: 0.80}
YOUTH_AGE_CAP = 30

EMERGENCY_TALENT = 1.1
EMERGENCY_LEVEL_RATIO = 0.9
EMERGENCY_AGE = 18

HALL_MAX = 40
HALL_MIN_MATCHES = 60
HALL_MIN_GOALS = 30
HALL_MIN_TITLES = 3
HALL_MIN_AWARDS = 1

# ==== V41: capitán, química, puestos secundarios y DT leyenda ====
CAPTAIN_MULT = 1.01
CAPTAIN_FORM_SHIFT = 0.05

# La química sale de las temporadas que llevan juntos los titulares y de
# los compatriotas del once; con CHEMISTRY_CAP = 0 no cuenta nada
CHEMISTRY_CAP = 0.03
CHEMISTRY_SEASON_STEP = 0.004
CHEMISTRY_SEASON_MAX = 4
CHEMISTRY_GROUP_STEP = 0.002
CHEMISTRY_GROUP_FREE = 3

# Puesto secundario: 25% de los jugadores, siempre en una línea vecina
SECONDARY_SHARE = 25
SECONDARY_OPTIONS = {
    "DEF": ("MED",), "MED": ("DEF", "DEL"), "DEL": ("MED",)
}
SECONDARY_STAT_FACTOR = 0.95

# DT leyenda: un jugador del Salón de la Fama entrena una línea
COACH_BONUS = 0.02
COACH_OFFENSE_SHARE = 0.5
COACH_GLORY_COST = 5

BID_SLOTS = 2
BID_CHECK_MATCHES = 8
BID_CHANCE = 0.35
BID_DEADLINE_MATCHES = 6
BID_MULT = (0.45, 0.80)
BID_AGE = ((28, 1.0), (30, 0.85), (32, 0.60), (99, 0.40))
BID_MIN_OVER_SELL = 1.2
BID_BENCH_WEIGHT = 3
BID_STARTER_WEIGHT = 1
BID_RARE_MULT = 2


# ======================================================
# METAS: OBJETIVOS, LOGROS, EVENTOS, CONFINES Y REFUNDACIÓN
# ======================================================

# Contadores de por vida (clave `stats` del guardado)
STAT_KEYS = (
    "matches", "wins", "draws", "losses", "goals_for", "goals_against",
    "clean_sheets", "big_wins", "cup_ties_won", "classic_wins", "trainings",
    "signings", "legend_signings", "youth_promotions", "facility_upgrades",
    "seasons", "promotions", "unbeaten_leagues", "doubles", "boots",
    "retirements", "objectives_done", "events_done", "match_coins",
    "refounds", "legends_200",
    # V42: más metas
    "away_wins", "hat_tricks", "captain_wins", "stars_signed",
    "icons_signed", "coaches_hired", "special_trainings", "motivations",
    "searches", "youths_scouted", "bids_accepted", "levels_gained",
    "chem_best"
)
BIG_WIN_MARGIN = 5
OBJ_BIG_MARGIN = 3

# Objetivos diarios: medianoche rioplatense (UTC-3), sin locale
OBJ_DAY_OFFSET = -3 * 3600
OBJ_COUNT = 3
OBJ_REWARD = {"easy": 2, "hard": 4}     # en partidos ganados (W)
OBJ_BONUS = 6
OBJ_CHALLENGE_REWARD = 3                # el desafío del día paga 3 W

# clave, texto, (fácil, difícil), contadores que lo alimentan
OBJECTIVES = (
    ("play", "Jugá {n} partidos", (8, 14), ("matches",)),
    ("win", "Ganá {n} partidos", (3, 6), ("wins",)),
    ("goals", "Metele {n} goles", (6, 12), ("goals_for",)),
    ("clean", "Terminá {n} partido[s] con la valla invicta", (1, 3),
     ("clean_sheets",)),
    ("train", "Entrená {n} veces", (10, 30), ("trainings",)),
    ("cup", "Ganá {n} cruce[s] de copa", (1, 2), ("cup_ties_won",)),
    ("sign", "Fichá o subí de la cantera {n} jugador[es]", (1, 2),
     ("signings", "youth_promotions")),
    ("build", "Mejorá {n} instalación[es]", (1, 2), ("facility_upgrades",)),
    ("cash", "Ganá ${n} en partidos", (5, 10), ("match_coins",)),
    ("big", "Ganá {n} partido[s] por 3 o más goles", (1, 2), ("big3",)),
    # V42: más objetivos diarios
    ("motivate", "Motivá a {n} jugador[es] en mal momento", (1, 3),
     ("motivations",)),
    ("away_win", "Ganá {n} partido[s] de visitante", (1, 3),
     ("away_wins",)),
    ("away_clean", "Ganá {n} partido[s] de visitante sin recibir goles",
     (1, 2), ("away_clean_wins",)),
    ("narrow", "Ganá {n} partido[s] por la mínima (1 gol de diferencia)",
     (1, 3), ("narrow_wins",)),
    ("sell", "Vendé {n} jugador[es] o aceptá ofertas por ellos", (1, 2),
     ("sales",)),
    ("search", "Mandá {n} búsqueda[s] al mercado", (1, 3), ("searches",)),
    ("scout", "Mandá {n} ojeador[es] a buscar juveniles", (1, 2),
     ("scouts_sent",)),
    ("levels", "Subí {n} niveles entre todos tus jugadores", (4, 10),
     ("levels_gained",))
)
OBJECTIVE_KEYS = tuple(o[0] for o in OBJECTIVES)

# V40: el desafío del día (un casillero extra al lado de los 3 objetivos).
# clave, texto; se cumple de una sola vez, en un partido
CHALLENGES = (
    ("away_clean", "Ganá de visitante sin recibir goles"),
    ("comeback", "Dalo vuelta: ganá un partido que ibas perdiendo"),
    ("brace", "Que un mismo jugador tuyo meta 2 goles en un partido"),
    ("four", "Metele 4 goles o más a un rival en un partido"),
    ("classic", "Ganale al clásico rival"),
    ("cup", "Ganá un cruce de copa"),
    # V42: más desafíos de un solo partido
    ("big5", "Ganá por 5 goles de diferencia o más"),
    ("hattrick", "Que un mismo jugador tuyo meta 3 goles (hat-trick)"),
    ("narrow", "Ganá 1 a 0"),
    ("captain", "Que tu capitán meta un gol"),
    ("star", "Que una estrella real de tu plantel meta un gol"),
    ("down2", "Remontada épica: ganá un partido que perdías por 2 goles")
)
CHALLENGE_KEYS = tuple(c[0] for c in CHALLENGES)

# V40: récords e historia del club
HISTORY_CAP = 60
RECORDS_TOP = 10

# Logros: clave, nombre, texto, fuente del valor, escalones, Gloria al final
# el plan decía (5, 10, 20): ver README (balance)
ACH_REWARD = (1, 2, 4)
ACHIEVEMENTS = (
    ("debut", "Primera alegría", "Partidos ganados: {n}", "wins",
     (1,), 0),
    ("partidos", "Mil batallas", "Partidos jugados: {n}", "matches",
     (50, 250, 1000), 0),
    ("goles", "Fábrica de goles", "Goles a favor: {n}", "goals_for",
     (100, 500, 2000), 0),
    ("goleada", "Baile", "Goleadas por 5 o más: {n}", "big_wins",
     (1, 10), 0),
    ("vallas", "Candado", "Vallas invictas: {n}", "clean_sheets",
     (10, 50, 200), 0),
    ("ascensos", "Escalera al cielo", "Ascensos: {n}", "promotions",
     (1, 4, 7), 0),
    ("cima", "Eternos", "Llegar a la Liga Eterna", "reached_top", (1,), 1),
    ("campeon", "Dueños de la Eterna", "Títulos de la Liga Eterna: {n}",
     "eternal_titles", (1, 3), 2),
    ("copero", "Coperos", "Copas ganadas: {n}", "cup_titles",
     (1, 5, 15), 0),
    ("doblete", "Doblete", "Liga y copa en la misma temporada: {n}",
     "doubles", (1,), 1),
    ("invicto", "Invencibles", "Ligas sin perder: {n}",
     "unbeaten_leagues", (1,), 1),
    ("clasico", "Papá del barrio", "Clásicos ganados: {n}",
     "classic_wins", (1, 10, 30), 0),
    ("cantera", "Semillero", "Juveniles subidos de la cantera: {n}",
     "youth_promotions", (1, 5, 15), 0),
    ("fenomeno", "Lo trajimos nosotros", "Fenómenos fichados o criados: {n}",
     "legend_signings", (1,), 0),
    ("botin", "Artillero", "Botines de oro: {n}", "boots", (1, 5), 0),
    ("salon", "Glorias del club", "Glorias en el Salón de la Fama: {n}",
     "hall", (1, 5, 15), 0),
    ("obras", "Club modelo", "Todas las instalaciones al máximo", "all_built",
     (1,), 1),
    ("ahorro", "Caja fuerte", "Monedas en la caja: ${n}", "coins",
     (10000, 100000, 1000000), 0),
    ("diario", "Cumplidor", "Objetivos diarios cobrados: {n}",
     "objectives_done", (10, 50, 200), 0),
    ("confines", "Hasta los confines", "Copas de los Confines: {n}",
     "confines_titles", (1, 3), 2),
    ("refundador", "Volver a empezar", "Refundaciones: {n}", "refounds",
     (1, 3, 5), 0),
    ("leyendas", "Leyendas de 200", "Jugadores que llegaron al nivel 200: {n}",
     "legends_200", (1, 3, 5), 2),
    # V42: logros de las funciones nuevas
    ("estrellas", "Figuritas de carne y hueso",
     "Estrellas reales fichadas: {n}", "stars", (1, 3, 8), 1),
    ("icono", "Ícono mundial", "Íconos mundiales fichados: {n}", "icons",
     (1,), 2),
    ("idolos", "Ídolos eternos", "Ídolos eternos en el plantel: {n}",
     "idols", (1, 3), 1),
    ("dt", "Pizarrón de leyenda", "DTs leyenda contratados: {n}",
     "coaches_hired", (1, 5), 0),
    ("capitan", "Con la cinta en el brazo",
     "Partidos ganados con capitán: {n}", "captain_wins", (10, 50, 200), 1),
    ("quimica", "Una familia", "Química del once: {n}%", "chem_best",
     (50, 100), 1),
    ("camiseta", "Look ganador", "Diseñar las camisetas del club", "kit",
     (1,), 0),
    ("racha", "Racha imparable", "Victorias seguidas: {n}", "best_streak",
     (5, 10, 20), 1),
    ("veteranos", "Siempre presentes", "Temporadas jugadas: {n}", "seasons",
     (5, 25, 100), 0),
    ("especial", "Doctor del gimnasio",
     "Entrenamientos especiales completados: {n}", "special_trainings",
     (1, 10, 50), 0),
    ("motivador", "Palabra de DT", "Jugadores motivados: {n}",
     "motivations", (10, 50, 200), 0),
    ("busquedas", "Ojo clínico", "Búsquedas de mercado: {n}", "searches",
     (5, 25, 100), 0),
    ("ojeados", "Cazatalentos", "Juveniles que trajeron tus ojeadores: {n}",
     "youths_scouted", (10, 50, 200), 0),
    ("vendedor", "Buen vendedor", "Ofertas aceptadas: {n}",
     "bids_accepted", (1, 10, 40), 0),
    ("triplete", "Pelota de oro", "Hat-tricks de un jugador tuyo: {n}",
     "hat_tricks", (1, 10, 50), 0),
    ("bolsa", "Multimillonarios", "Monedas en la caja: ${n}", "coins",
     (10 ** 9, 10 ** 12), 1),
    ("niveles", "Subiendo escalones", "Niveles subidos entre todos: {n}",
     "levels_gained", (100, 1000, 10000), 0),
    ("cruces", "Matagigantes", "Cruces de copa ganados: {n}",
     "cup_ties_won", (10, 50, 200), 0),
    ("visitante", "Locales en todos lados", "Victorias de visitante: {n}",
     "away_wins", (10, 50, 200), 0)
)
ACHIEVEMENT_KEYS = tuple(a[0] for a in ACHIEVEMENTS)

# Eventos aleatorios con decisiones
EVENT_MIN_GAP = 10
EVENT_CHANCE = 0.25
EVENT_DEADLINE = 6
EVENT_KEYS = ("tv", "donation", "sponsor", "raise", "knock", "fair", "tip")
EVENT_WEIGHTS = {
    "tv": 2, "donation": 2, "sponsor": 2, "raise": 1, "knock": 1,
    "fair": 1, "tip": 2
}
EVENT_DONATION_COINS = 3        # en W
EVENT_DONATION_XP = 0.20        # de xp_needed(level)
EVENT_SPONSOR_PRIZE = 5         # en W
EVENT_SPONSOR_MATCHES = 5
EVENT_SPONSOR_WINS = 3
EVENT_RAISE_COST = 2
EVENT_ANGRY_MATCHES = 5
EVENT_MOTIVATED_MATCHES = 10
EVENT_MOTIVATED_XP = 1.5
EVENT_KNOCK_COST = 1.5
EVENT_KNOCK_MULT = 0.90
EVENT_KNOCK_MATCHES = 3
EVENT_FAIR_COST = 2
EVENT_FAIR_MATCHES = 8
EVENT_TIP_COINS = 1
EFFECT_KEYS = (
    "tv", "sponsor", "angry", "motivated", "knock", "fair"
)
EFFECT_LABELS = {
    "tv": "Partido televisado: paga doble",
    "sponsor": "Desafío del sponsor",
    "angry": "Enojado",
    "motivated": "Motivado",
    "knock": "Molestia",
    "fair": "Kermés: cobran el doble"
}

# Copa de los Confines (intercontinental, entre campeones de liga)
CONFINES_NAME = "Copa de los Confines"
CONFINES_EVERY = 4
CONFINES_UNLOCK = (5, 9, 13)
CONFINES_WIN_PRIZE = (150, 300, 800)
CONFINES_LOSS_PRIZE = 30
CONFINES_GLORY = 1
# Gloria por cada jugador que llega al nivel máximo (una vez por jugador)
LEGEND_LEVEL_GLORY = 5
# Gloria por un equipo de leyenda: la Fuerza del once (con la forma)
# llega a 200. Una vez por era (se puede volver a ganar al refundar)
TEAM_STRENGTH_GOAL = 200
TEAM_STRENGTH_GLORY = 20
# el plan decía 1,00: ver README (criterio de balance)
CONFINES_BASE = 0.90
CONFINES_STEP = 0.02      # el plan decía 0,05
CONFINES_JITTER = (0.97, 1.03)

# V43: torneos, rivales que se refuerzan y ventanas de pases (cada uno se
# apaga con su bandera: el simulador las usa)
TOURNAMENTS_ENABLED = 1
RIVALS_ENABLED = 1
WINDOWS_ENABLED = 1

TOURNAMENT_ORDER = ("supercup", "summer", "worlds")
# size: equipos; stage_names: una por ronda; unlock: fecha de liga que
# habilita cada ronda; deadline: ultima fecha jugada con la que todavia se
# puede jugar (None: hasta el final); win/loss: premio en unidades de
# victoria (lo que paga ganar una fecha de liga); rivals: fuerza de los
# rivales respecto de la base de tu categoria
TOURNAMENTS = {
    "supercup": {
        "name": "Supercopa",
        "article": "la",
        "size": 2,
        "stage_names": ("Final",),
        "unlock": (0,),
        "deadline": 0,
        "win": (3,),
        "loss": 0.5,
        "rivals": (0.95, 1.15),
        "pool": "league",
        "info": (
            "Una final contra un rival de la liga, antes de la fecha 1. "
            "Juegan los que salieron campeones de liga o de copa la "
            "temporada pasada."
        )
    },
    "summer": {
        "name": "Torneo de Verano",
        "article": "el",
        "size": 4,
        "stage_names": ("Semifinal", "Final"),
        "unlock": (0, 0),
        "deadline": 1,
        "win": (1.5, 4),
        "loss": 0.5,
        "rivals": (0.95, 1.15),
        "pool": "league",
        "info": (
            "Semifinal y final con tres rivales de la liga, antes de la "
            "fecha 2. Juega todo el mundo, todos los años."
        )
    },
    "worlds": {
        "name": "Mundial de Clubes",
        "article": "el",
        "size": 8,
        "stage_names": CUP_STAGE_NAMES,
        "unlock": CONFINES_UNLOCK,
        "deadline": None,
        "win": (3, 6, 15),
        "loss": 1,
        "rivals": (1.0, 1.3),
        "pool": "world",
        "every": 4,
        "offset": 2,
        "info": (
            "Cuartos, semifinal y final contra siete campeones del mundo. "
            "Cada 4 temporadas, para los clubes de las dos primeras "
            "categorías o con un título de los Confines. Se juega tras las "
            "fechas 5, 9 y 13."
        )
    }
}
TOURNAMENT_MIN_SEASON = 2      # la primera temporada es solo de liga y copa
TOURNAMENT_FANS = 5            # hinchada por un título (Mundial: FANS_TITLE)
TOURNAMENT_TITLES_CAP = 60
# el sueño "salir campeón" cuenta estos torneos (la Supercopa es un solo
# partido: no alcanza)
DREAM_TOURNAMENTS = ("summer", "worlds")

# Rivales de primera: los tres de arriba se refuerzan, los dos de abajo se
# aflojan. Es un multiplicador sobre su fuerza (sin tocar self.rng)
RIVAL_BOOST_UP = 0.015
RIVAL_BOOST_DOWN = 0.01
RIVAL_BOOST_CAP = 0.12
RIVAL_TOP = 3
RIVAL_BOTTOM = 2
RIVAL_CLUBS_CAP = 40

# Ventanas de pases: tras jugar las fechas 1 y 8 llegan ofertas especiales
WINDOWS = (
    ("summer", "de verano", 1, 3),
    ("winter", "de invierno", 8, 10)
)
WINDOW_OFFERS = 2
WINDOW_DISCOUNT = 0.25
WINDOW_MATCHES = 3

# Refundación (prestigio) y Gloria
REFOUND_WORD = "REFUNDAR"
REFOUND_BASE = 10
REFOUND_ETERNAL = 5
REFOUND_CONFINES = 3
REFOUND_OTHER_CAP = 10
REFOUND_HALL_CAP = 5
GLORY_UPGRADES = (
    # clave, nombre, efecto por nivel, nivel máximo, costo base
    ("mistica", "Mística", "+40% de XP idle", 10, 2),
    (
        "socios", "Socios vitalicios",
        "+40% en premios de partidos, copas y temporada", 10, 2
    ),
    ("herencia", "Herencia", "+400 monedas al empezar", 5, 1),
    ("obra", "Mano de obra", "-5% en el costo de las instalaciones", 5, 2),
    (
        "semillero", "Semillero",
        "+1 punto de chance de mejores jugadores", 5, 3
    ),
    ("aguante", "Aguante", "+1 hora de tope offline", 4, 3),
    ("atajo", "Atajo", "Arrancás una división más arriba", 2, 5),
    (
        "cuerpo", "Cuerpo técnico vitalicio",
        "El cuerpo técnico sobrevive a la refundación", 1, 8
    ),
    ("idolo", "Ídolo eterno", "Un jugador se queda al refundar", 1, 6)
)
GLORY_SPEC = {u[0]: u for u in GLORY_UPGRADES}
GLORY_XP_STEP = 0.40         # el plan decía 0,10: ver README (balance)
GLORY_PRIZE_STEP = 0.40
GLORY_COINS_STEP = 400
GLORY_FACILITY_STEP = 0.05
GLORY_SCOUT_STEP = 0.01
GLORY_OFFLINE_STEP = 3600


# ======================================================
# IDENTIDAD DEL CLUB
# ======================================================

DEFAULT_COUNTRY = "AR"


def _flag(direction, stripes, dot=None, diamond=None, shapes=None):
    flag = {
        "dir": direction, "stripes": list(stripes),
        "dot": dot, "diamond": diamond
    }

    # Formas extra sobre las franjas (cruces, estrellas, cantón...)
    if shapes:
        flag["shapes"] = [dict(shape) for shape in shapes]

    return flag


def _cross(color, width, x=15, y=10, length=None):
    shape = {"t": "cross", "color": color, "width": width, "x": x, "y": y}

    if length is not None:
        shape["len"] = length

    return shape


def _star(color, x, y, r):
    return {"t": "star", "color": color, "x": x, "y": y, "r": r}


def _disc(color, x, y, r):
    return {"t": "disc", "color": color, "x": x, "y": y, "r": r}


def _rect(color, x, y, w, h):
    return {"t": "rect", "color": color, "x": x, "y": y, "w": w, "h": h}


def _poly(color, points):
    return {"t": "poly", "color": color, "points": points}


def _crescent(color, cut, x, y, r):
    return {
        "t": "crescent", "color": color, "cut": cut,
        "x": x, "y": y, "r": r
    }


def _canton(color, w, h):
    return {"t": "canton", "color": color, "w": w, "h": h}


COUNTRIES = (
    ("AR", "Argentina", _flag(
        "h", ("#74acdf", "#ffffff", "#74acdf"), "#f6b40e"
    )),
    ("UY", "Uruguay", _flag(
        "h",
        ("#ffffff", "#0038a8", "#ffffff", "#0038a8", "#ffffff"),
        "#fcd116"
    )),
    ("CL", "Chile", _flag("h", ("#ffffff", "#d52b1e"), shapes=[
        _canton("#0039a6", 10, 10), _star("#ffffff", 5, 5, 3)
    ])),
    ("PY", "Paraguay", _flag("h", ("#d52b1e", "#ffffff", "#0038a8"))),
    ("BO", "Bolivia", _flag("h", ("#d52b1e", "#f9e300", "#007934"))),
    ("PE", "Perú", _flag("v", ("#d91023", "#ffffff", "#d91023"))),
    ("CO", "Colombia", _flag(
        "h", ("#fcd116", "#fcd116", "#003893", "#ce1126")
    )),
    ("VE", "Venezuela", _flag("h", ("#fcd116", "#00247d", "#cf142b"))),
    ("EC", "Ecuador", _flag(
        "h", ("#fcd116", "#fcd116", "#034ea2", "#ed1c24")
    )),
    ("BR", "Brasil", _flag("h", ("#009c3b",), "#002776", "#ffdf00")),
    ("MX", "México", _flag("v", ("#006847", "#ffffff", "#ce1126"))),
    ("CR", "Costa Rica", _flag("h", (
        "#002b7f", "#ffffff", "#ce1126", "#ce1126", "#ffffff", "#002b7f"
    ))),
    ("ES", "España", _flag("h", ("#aa151b", "#f1bf00", "#f1bf00", "#aa151b"))),
    ("IT", "Italia", _flag("v", ("#009246", "#ffffff", "#ce2b37"))),
    ("FR", "Francia", _flag("v", ("#0055a4", "#ffffff", "#ef4135"))),
    ("DE", "Alemania", _flag("h", ("#000000", "#dd0000", "#ffce00"))),
    ("NL", "Países Bajos", _flag("h", ("#ae1c28", "#ffffff", "#21468b"))),
    ("PT", "Portugal", _flag(
        "v", ("#006600", "#ff0000", "#ff0000"), "#ffcc00"
    )),
    ("BE", "Bélgica", _flag("v", ("#000000", "#fdda24", "#ef3340"))),
    ("IE", "Irlanda", _flag("v", ("#169b62", "#ffffff", "#ff883e"))),
    ("NG", "Nigeria", _flag("v", ("#008751", "#ffffff", "#008751"))),
    ("JP", "Japón", _flag("h", ("#ffffff",), "#bc002d")),
    ("ENG", "Inglaterra", _flag(
        "h", ("#ffffff",), shapes=[_cross("#cf081f", 4)]
    )),
    ("SCO", "Escocia", _flag("h", ("#0065bd",), shapes=[
        {"t": "saltire", "color": "#ffffff", "width": 3}
    ])),
    ("WAL", "Gales", _flag("h", ("#ffffff", "#00b140"), "#d30731")),
    ("CN", "China", _flag("h", ("#de2910",), shapes=[
        _star("#ffde00", 6, 5.5, 3.6), _star("#ffde00", 11.5, 2.2, 1),
        _star("#ffde00", 13.5, 4.6, 1), _star("#ffde00", 13.5, 7.6, 1),
        _star("#ffde00", 11.5, 9.8, 1)])),
    ("RU", "Rusia", _flag("h", ("#ffffff", "#0039a6", "#d52b1e"))),
    ("US", "Estados Unidos", _flag("h", (
        "#b22234", "#ffffff", "#b22234", "#ffffff", "#b22234", "#ffffff",
        "#b22234"
    ), shapes=[_canton("#3c3b6e", 13, 11), _star("#ffffff", 6.5, 5.5, 3)])),
    ("CA", "Canadá", _flag(
        "v", ("#d52b1e", "#ffffff", "#ffffff", "#d52b1e"),
        shapes=[_star("#d52b1e", 15, 10.5, 4.2)]
    )),
    ("AU", "Australia", _flag("h", ("#00247d",), shapes=[
        {"t": "jack", "w": 15, "h": 10}, _star("#ffffff", 7.5, 15.5, 2.8),
        _star("#ffffff", 22, 4, 1.5), _star("#ffffff", 26, 9, 1.5),
        _star("#ffffff", 22, 16, 1.5), _star("#ffffff", 18, 10.5, 1.5)])),
    ("KR", "Corea del Sur", _flag(
        "h", ("#ffffff",), "#cd2e3a",
        shapes=[_disc("#0047a0", 15, 12.6, 2.4)]
    )),
    ("SA", "Arabia Saudita", _flag("h", ("#006c35",), shapes=[
        _rect("#ffffff", 7, 6.5, 16, 2.6),
        _rect("#ffffff", 7, 12.5, 16, 1.4)
    ])),
    ("QA", "Catar", _flag("h", ("#8d1b3d",), shapes=[
        _rect("#ffffff", 0, 0, 8, 20),
        _poly(
            "#ffffff",
            "8,0 12,2 8,4 12,6 8,8 12,10 8,12 12,14 8,16 12,18 8,20"
        )
    ])),
    ("IR", "Irán", _flag("h", ("#239f40", "#ffffff", "#da0000"), "#da0000")),
    ("IN", "India", _flag(
        "h", ("#ff9933", "#ffffff", "#138808"),
        shapes=[_disc("#000080", 15, 10, 2.4)]
    )),
    ("TR", "Turquía", _flag("h", ("#e30a17",), shapes=[
        _crescent("#ffffff", "#e30a17", 11, 10, 5.4),
        _star("#ffffff", 17.5, 10, 2.4)
    ])),
    ("GR", "Grecia", _flag("h", (
        "#0d5eaf", "#ffffff", "#0d5eaf", "#ffffff", "#0d5eaf",
        "#ffffff", "#0d5eaf", "#ffffff", "#0d5eaf"
    ), shapes=[
        _canton("#0d5eaf", 11.2, 11.2),
        _cross("#ffffff", 2.4, 5.6, 5.6, 5.6)
    ])),
    ("HR", "Croacia", _flag("h", ("#ff0000", "#ffffff", "#171796"), shapes=[
        _rect("#ff0000", 12.5, 6.5, 5, 6.5),
        _rect("#ffffff", 12.5, 8.1, 2.5, 1.6),
        _rect("#ffffff", 15, 11.3, 2.5, 1.6)])),
    ("RS", "Serbia", _flag("h", ("#c6363c", "#0c4076", "#ffffff"), shapes=[
        _rect("#c6363c", 6, 6, 4.5, 6.5)])),
    ("PL", "Polonia", _flag("h", ("#ffffff", "#dc143c"))),
    ("UA", "Ucrania", _flag("h", ("#0057b7", "#ffd700"))),
    ("CH", "Suiza", _flag(
        "h", ("#d52b1e",), shapes=[_cross("#ffffff", 4.6, 15, 10, 6.5)]
    )),
    ("AT", "Austria", _flag("h", ("#ed2939", "#ffffff", "#ed2939"))),
    ("CZ", "Chequia", _flag(
        "h", ("#ffffff", "#d7141a"),
        shapes=[_poly("#11457e", "0,0 14,10 0,20")]
    )),
    ("DK", "Dinamarca", _flag(
        "h", ("#c8102e",), shapes=[_cross("#ffffff", 3, 10, 10)]
    )),
    ("SE", "Suecia", _flag(
        "h", ("#006aa7",), shapes=[_cross("#fecc00", 3.6, 10, 10)]
    )),
    ("NO", "Noruega", _flag("h", ("#ba0c2f",), shapes=[
        _cross("#ffffff", 5, 10, 10), _cross("#00205b", 2.4, 10, 10)])),
    ("FI", "Finlandia", _flag(
        "h", ("#ffffff",), shapes=[_cross("#003580", 4.4, 10, 10)]
    )),
    ("MA", "Marruecos", _flag(
        "h", ("#c1272d",), shapes=[_star("#006233", 15, 10.4, 5)]
    )),
    ("EG", "Egipto", _flag(
        "h", ("#ce1126", "#ffffff", "#000000"),
        shapes=[_disc("#c09300", 15, 10, 1.7)]
    )),
    ("DZ", "Argelia", _flag("v", ("#006233", "#ffffff"), shapes=[
        _crescent("#d21034", "#ffffff", 20.5, 10, 4.6),
        _star("#d21034", 23.5, 10, 2)
    ])),
    ("TN", "Túnez", _flag("h", ("#e70013",), shapes=[
        _disc("#ffffff", 15, 10, 6),
        _crescent("#e70013", "#ffffff", 14.2, 10, 4),
        _star("#e70013", 16.4, 10, 1.9)])),
    ("SN", "Senegal", _flag(
        "v", ("#00853f", "#fdef42", "#e31b23"),
        shapes=[_star("#00853f", 15, 10.4, 3.2)]
    )),
    ("GH", "Ghana", _flag(
        "h", ("#ce1126", "#fcd116", "#006b3f"),
        shapes=[_star("#000000", 15, 10.2, 3.2)]
    )),
    ("CM", "Camerún", _flag(
        "v", ("#007a5e", "#ce1126", "#fcd116"),
        shapes=[_star("#fcd116", 15, 10.4, 3.2)]
    )),
    ("CI", "Costa de Marfil", _flag("v", ("#f77f00", "#ffffff", "#009e60"))),
    ("ZA", "Sudáfrica", _flag(
        "h", ("#de3831", "#de3831", "#002395", "#002395"), shapes=[
            _poly("#ffffff", "0,0 14,10 0,20"),
            _rect("#007a4d", 9, 8.4, 21, 3.2),
            _poly("#007a4d", "0,1.8 11,10 0,18.2"),
            _poly("#000000", "0,5.5 6,10 0,14.5")
        ]
    )),
    ("KE", "Kenia", _flag("h", ("#000000", "#bb0000", "#006600"))),
    ("TZ", "Tanzania", _flag("h", ("#1eb53a",), shapes=[
        _poly("#00a3dd", "30,0 30,20 0,20"),
        _poly("#000000", "0,17 0,20 4,20 30,3 30,0 26,0")
    ])),
    ("RW", "Ruanda", _flag("h", ("#00a1de", "#00a1de", "#fad201", "#20603d"))),
    ("CD", "R. D. del Congo", _flag("h", ("#007fff",), shapes=[
        _poly("#ce1021", "0,18 0,20 3,20 30,2 30,0 27,0"),
        _star("#f7d618", 5, 4.5, 2.6)
    ])),
    ("ML", "Mali", _flag("v", ("#14b53a", "#fcd116", "#ce1126"))),
    ("GN", "Guinea", _flag("v", ("#ce1126", "#fcd116", "#009460"))),
    ("HN", "Honduras", _flag("h", ("#0073cf", "#ffffff", "#0073cf"))),
    ("GT", "Guatemala", _flag("v", ("#4997d0", "#ffffff", "#4997d0"))),
    ("PA", "Panamá", _flag("h", ("#ffffff",), shapes=[
        _rect("#d21034", 15, 0, 15, 10), _rect("#005293", 0, 10, 15, 10),
        _star("#005293", 7.5, 5, 2.6), _star("#d21034", 22.5, 15, 2.6)
    ])),
    ("JM", "Jamaica", _flag("h", ("#000000",), shapes=[
        _poly("#009b3a", "0,0 30,0 15,10"),
        _poly("#009b3a", "0,20 30,20 15,10"),
        {"t": "saltire", "color": "#fed100", "width": 3}
    ])),
    ("DO", "Rep. Dominicana", _flag("h", ("#002d62",), shapes=[
        _rect("#ce1126", 15, 0, 15, 10), _rect("#ce1126", 0, 10, 15, 10),
        _cross("#ffffff", 3)
    ])),
    ("AE", "Emiratos Árabes", _flag(
        "h", ("#00732f", "#ffffff", "#000000"),
        shapes=[_rect("#ff0000", 0, 0, 8, 20)]
    )),
    ("NZ", "Nueva Zelanda", _flag("h", ("#00247d",), shapes=[
        {"t": "jack", "w": 15, "h": 10}, _star("#cc142b", 22, 4, 1.5),
        _star("#cc142b", 26, 9, 1.5), _star("#cc142b", 22, 16, 1.5),
        _star("#cc142b", 18, 10.5, 1.5)
    ])),
)

COUNTRY_CODES = tuple(code for code, _, _ in COUNTRIES)

COUNTRY_NAME = {code: name for code, name, _ in COUNTRIES}

# Continente de cada país
COUNTRY_CONTINENT = {}

for _continent, _codes in (
    ("sudamerica", "AR UY CL PY BO PE CO VE EC BR"),
    ("norteamerica", "MX CR HN GT PA JM DO US CA"),
    ("europa", "ES IT FR DE NL PT BE IE ENG SCO WAL RU GR HR RS PL UA CH "
               "AT CZ DK SE NO FI TR"),
    ("africa", "NG MA EG DZ TN SN GH CM CI ZA KE TZ RW CD ML GN"),
    ("asia", "JP CN KR SA QA IR IN AE"),
    ("oceania", "AU NZ")
):
    for _code in _codes.split():
        COUNTRY_CONTINENT[_code] = _continent

# Región de cara (faceSpec) por continente: Oceanía no sesga nada
COUNTRY_FACE_REGION = {
    "sudamerica": "sudamerica", "norteamerica": "norteamerica",
    "europa": "europa", "africa": "africa", "asia": "asia"
}

# Nombres rioplatenses: este porcentaje juega con el país del club, el
# resto sale de otros países del mismo continente
HOME_COUNTRY_SHARE = 60


def country_hash(*parts):
    """Hash estable (crc32) para elegir sin tocar ningún rng."""

    return zlib.crc32("|".join(str(p) for p in parts).encode("utf-8"))


def guess_country(name, region=None, home="AR"):
    """Nacionalidad determinista de un jugador a partir de su nombre.

    Apellido de un pozo regional: uno de los países de ese apellido.
    Nombre rioplatense: 60% el país del club (home) y 40% otro país del
    mismo continente. Función pura: no usa rng ni estado."""

    if home not in COUNTRY_CODES:
        home = "AR"

    last = str(name).split(" ")[-1]
    options = SURNAME_COUNTRIES.get(last)

    if options:
        return options[country_hash("country", name) % len(options)]

    roll = country_hash("country", name) % 100

    if roll < HOME_COUNTRY_SHARE:
        return home

    continent = COUNTRY_CONTINENT.get(home)
    others = [
        code for code, _, _ in COUNTRIES
        if code != home and COUNTRY_CONTINENT.get(code) == continent
    ]

    if not others:
        return home

    return others[country_hash("country2", name) % len(others)]


def country_fields(code):
    """Lo que muestran las vistas: país, nombre y región de cara."""

    return {
        "country": code,
        "country_name": COUNTRY_NAME.get(code),
        "country_region": COUNTRY_FACE_REGION.get(
            COUNTRY_CONTINENT.get(code)
        )
    }


CREST_SHAPES = (
    "classic", "round", "french", "modern",
    "badge", "oval", "hexagon", "banner", "iberian", "diamond"
)
CREST_PATTERNS = tuple(range(35))
CREST_EMBLEMS = (
    "initials", "star", "ball", "sun", "crown", "none",
    "tower", "anchor", "bolt", "wings", "tree", "mountain",
    "shieldcross", "laurel", "ship", "bull", "flame", "wave",
    "eagle", "horse", "lion", "key", "trophy", "heart", "compass",
    "gate", "hammer", "swords"
)
CREST_COLOR_COUNT = 24
CREST_MAX_STARS = 5
CREST_RIBBONS = ("none", "straight", "curved", "top", "scroll")
CREST_WREATHS = ("none", "laurel", "fern", "palm", "wheat", "oak")
CREST_NAME_TEXTS = (
    "none", "diag_up", "diag_down", "arc_top", "arc_bottom", "horizontal"
)
CREST_TOPPERS = (
    "none", "crown", "star", "ball", "laurel_crown", "three_stars"
)
CREST_BORDERS = ("single", "double", "thick", "gold", "dashed", "none")
CREST_WREATH_DEFAULT_COLOR = 15
CREST_TEXT_MAX = 12
CREST_YEAR_MIN = 1850
CREST_YEAR_MAX = 2026

CLUB_NAME_MAX = 30
CLUB_SHORT_MAX = 3
CLUB_NICKNAME_MAX = 24
CLUB_STADIUM_MAX = 30

# V40: camisetas (titular y alternativa). Los colores son índices de la
# paleta del escudo.
KIT_PATTERNS = ("liso", "rayas", "franja", "banda", "mitades")


def default_club_identity():
    return {
        "short": "",
        "nickname": "",
        "stadium": "",
        "country": DEFAULT_COUNTRY,
        "crest": None
    }


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def clean_crest(crest):
    """Devuelve el escudo normalizado, o None si no es válido."""

    if not isinstance(crest, dict):
        return None

    shape = crest.get("shape")
    pattern = crest.get("pattern")
    primary = crest.get("primary")
    secondary = crest.get("secondary")
    emblem = crest.get("emblem")

    if (
        not isinstance(shape, str) or shape not in CREST_SHAPES
        or not _is_int(pattern) or pattern not in CREST_PATTERNS
        or not _is_int(primary) or not 0 <= primary < CREST_COLOR_COUNT
        or not _is_int(secondary) or not 0 <= secondary < CREST_COLOR_COUNT
        or primary == secondary
        or not isinstance(emblem, str) or emblem not in CREST_EMBLEMS
    ):
        return None

    clean = {
        "shape": shape, "pattern": pattern, "primary": primary,
        "secondary": secondary, "emblem": emblem
    }

    # Claves opcionales (los escudos viejos no las tienen)
    if "tertiary" in crest and crest["tertiary"] is not None:
        tertiary = crest["tertiary"]

        if (
            not _is_int(tertiary)
            or not 0 <= tertiary < CREST_COLOR_COUNT
            or tertiary in (primary, secondary)
        ):
            return None

        clean["tertiary"] = tertiary

    if "stars" in crest:
        stars = crest["stars"]

        if not _is_int(stars) or not 0 <= stars <= CREST_MAX_STARS:
            return None

        if stars:
            clean["stars"] = stars

    if "ribbon" in crest:

        if not isinstance(crest["ribbon"], bool):
            return None

        if crest["ribbon"]:
            clean["ribbon"] = True

    return _clean_crest_extras(crest, clean)


def clean_kit_side(side):
    """Una camiseta {"pattern", "c1", "c2"} normalizada, o None."""

    if not isinstance(side, dict):
        return None

    pattern = side.get("pattern")
    c1 = side.get("c1")
    c2 = side.get("c2")

    if (
        not isinstance(pattern, str) or pattern not in KIT_PATTERNS
        or not _is_int(c1) or not 0 <= c1 < CREST_COLOR_COUNT
        or not _is_int(c2) or not 0 <= c2 < CREST_COLOR_COUNT
        or c1 == c2
    ):
        return None

    return {"pattern": pattern, "c1": c1, "c2": c2}


def clean_kit(kit):
    """Las dos camisetas del club normalizadas, o None si no son válidas
    (los guardados viejos no las tienen)."""

    if not isinstance(kit, dict):
        return None

    home = clean_kit_side(kit.get("home"))
    away = clean_kit_side(kit.get("away"))

    if home is None or away is None:
        return None

    return {"home": home, "away": away}


def _clean_crest_text(value):
    """Texto del escudo: letras, números y espacios, hasta 12."""

    if not isinstance(value, str):
        return None

    kept = "".join(c for c in value if c.isalnum() or c == " ")

    return " ".join(kept.split())[:CREST_TEXT_MAX].strip()


def _clean_crest_extras(crest, clean):
    """Claves opcionales de decoración (V16). None si alguna es inválida."""

    choices = (
        ("ribbon_style", CREST_RIBBONS, "none"),
        ("wreath", CREST_WREATHS, "none"),
        ("name_text", CREST_NAME_TEXTS, "none"),
        ("topper", CREST_TOPPERS, "none"),
        ("border", CREST_BORDERS, "single")
    )

    for key, allowed, default in choices:
        if key not in crest:
            continue

        value = crest[key]

        if not isinstance(value, str) or value not in allowed:
            return None

        if value != default:
            clean[key] = value

    style = clean.pop("ribbon_style", None)

    if "ribbon_style" in crest:
        # El estilo manda sobre el viejo booleano
        clean.pop("ribbon", None)

        if style == "straight":
            clean["ribbon"] = True
        elif style:
            clean["ribbon_style"] = style

    if "wreath_color" in crest:
        color = crest["wreath_color"]

        if not _is_int(color) or not 0 <= color < CREST_COLOR_COUNT:
            return None

        if color != CREST_WREATH_DEFAULT_COLOR:
            clean["wreath_color"] = color

    if "text" in crest and crest["text"] is not None:
        text = _clean_crest_text(crest["text"])

        if text is None:
            return None

        if text:
            clean["text"] = text

    if "year" in crest and crest["year"] is not None:
        year = crest["year"]

        if (
            not _is_int(year)
            or not CREST_YEAR_MIN <= year <= CREST_YEAR_MAX
        ):
            return None

        clean["year"] = year

    return clean


def clean_club_text(value, limit):
    """Texto recortado, o None si no es un string o se pasa del largo."""

    if not isinstance(value, str):
        return None

    value = value.strip()

    if len(value) > limit:
        return None

    return value


def replace_name(value, old, new):
    """Reemplaza, en profundidad, los strings iguales a `old`."""

    if isinstance(value, str):
        return new if value == old else value

    if isinstance(value, dict):
        return {k: replace_name(v, old, new) for k, v in value.items()}

    if isinstance(value, list):
        return [replace_name(v, old, new) for v in value]

    return value


# ======================================================
# FÓRMULAS PURAS
# ======================================================

def xp_needed(level):
    return round(40 * level ** 1.6)


def train_cost(level):
    # Exponencial hasta el nivel 100; de ahí en más sigue lineal con la
    # pendiente del 100 para que 101-200 no explote la economía.
    if level <= NATURAL_MAX_LEVEL:
        return round(10 * 1.07 ** (level - 1))

    top = 10 * 1.07 ** (NATURAL_MAX_LEVEL - 1)
    return round(top * (1 + 0.07 * (level - NATURAL_MAX_LEVEL)))


def train_xp(level):
    return max(10, round(0.25 * xp_needed(level)))


def division_tier(division):
    return LOWEST_DIVISION - division


def division_scale(division):
    return 1.6 ** division_tier(division)


def idle_xp_per_sec(division):
    return 1.0 + 0.5 * division_tier(division)


def facility_cost(key, level):
    spec = FACILITIES[key]
    return round(spec["base_cost"] * spec["growth"] ** level)


def stadium_income(level, division):
    return STADIUM_COEF * level * division_scale(division)


def gym_multiplier(level):
    return 1 + GYM_COEF * level


def training_discount(level):
    return 0.03 * level


def scouting_bonus(level):
    return SCOUT_BONUS * level


def shop_multiplier(level):
    return 1 - SHOP_COEF * level


def rarity_of(talent):
    for key, name, low, high in RARITIES:
        if talent < high:
            return key
    return RARITIES[-1][0]


def level_cap_for(talent, start_level):
    """Techo de nivel de un jugador: depende de la rareza, del talento
    dentro de la rareza y del nivel con el que llega. No usa rng."""

    key = rarity_of(talent)
    low, high = next((lo, hi) for k, _, lo, hi in RARITIES if k == key)

    share = max(0.0, min(1.0, (talent - low) / (high - low)))

    bonus = min(
        LEVEL_CAP_TALENT_BONUS,
        int(share * (LEVEL_CAP_TALENT_BONUS + 1) + 1e-9)
    )

    base = max(
        LEVEL_CAP_FLOOR[key],
        int(start_level * LEVEL_CAP_MULT[key] + 0.5)
    )

    return min(NATURAL_MAX_LEVEL, max(start_level, base + bonus))


def rarity_name(key):
    for rarity_key, name, low, high in RARITIES:
        if rarity_key == key:
            return name
    return key


def talent_mult(talent):
    return max(0.25, 0.25 + TALENT_SLOPE * (talent - 0.85))


def income_interval(level, shop_level=0, starter=True):
    base = max(
        INCOME_INTERVAL_MIN,
        INCOME_INTERVAL_BASE - INCOME_INTERVAL_STEP * (level - 1)
    )
    slowdown = 1 if starter else INCOME_BENCH_SLOWDOWN
    cycle = min(INCOME_INTERVAL_MAX, base * slowdown)
    return cycle * shop_multiplier(shop_level)


def income_payout(level, talent):
    growth = 1 + INCOME_PAYOUT_GROWTH * (level - 1)
    return max(1, round(growth * INCOME_RARITY[rarity_of(talent)]))


def initial_income_progress(index):
    return (index * 4 % 11) / 11


def _build_train_totals():
    totals = [0, 0]
    for level in range(1, MAX_LEVEL):
        totals.append(totals[-1] + 4 * train_cost(level))
    return totals


# TRAIN_TOTALS[n] = lo que cuesta llegar al nivel n sin descuentos
TRAIN_TOTALS = _build_train_totals()


def train_total(level):
    return TRAIN_TOTALS[max(1, min(MAX_LEVEL, level))]


def player_value(talent, level):
    return round((VALUE_BASE + train_total(level)) * talent_mult(talent))


def sell_value(talent, level):
    return round(SELL_RATIO * player_value(talent, level))


def market_search_cost(division):
    return round(MARKET_SEARCH_BASE * division_scale(division))


def scout_cost(division, region):
    return round(
        SCOUT_COST_BASE
        * division_scale(division)
        * REGIONS[region]["cost"]
    )


def scout_matches(region, office_level):
    return max(1, int(
        SCOUT_BASE_MATCHES
        * REGIONS[region]["time"]
        * (1 - SCOUT_TIME_COEF * office_level)
        + 0.5
    ))


def promote_cost(talent, level):
    return round(PROMOTE_FEE_RATIO * player_value(talent, level))


def youth_sell_value(cost, talent):
    return round(cost * YOUTH_SELL[rarity_of(talent)])


def base_strength(division, top_seasons=0):
    tier = division_tier(division)
    return (
        9.0
        * 1.6 ** min(tier, CLASSIC_TIERS)
        * TOP_STRENGTH_STEP ** max(0, tier - CLASSIC_TIERS)
        * (1 + TOP_SEASON_BONUS * min(top_seasons, TOP_SEASON_CAP))
    )


def match_reward(result, division):
    base = {"win": 60, "draw": 30, "loss": 15}[result]
    return round(base * division_scale(division))


def goal_bonus(goals_for, goals_against, division):
    # Cada gol propio suma plata, y si ganaste, cada gol de
    # diferencia suma un extra: un 6-2 paga mucho más que un 1-0.
    counted = min(goals_for, GOAL_BONUS_CAP)
    margin = min(max(0, goals_for - goals_against), GOAL_BONUS_CAP)
    return round(
        (GOAL_BONUS * counted + MARGIN_BONUS * margin)
        * division_scale(division)
    )


def cup_prize(stage, won, division):
    base = CUP_WIN_PRIZE[stage] if won else CUP_LOSS_PRIZE
    return round(base * division_scale(division))


def cup_draw(season, division):
    """Sorteo de la copa: orden de los 8 equipos (ids 0 a 7). Usa su propio
    generador, así que no toca el rng del juego y siempre da lo mismo para
    la misma temporada y división."""

    order = list(range(LEAGUE_SIZE))
    random.Random(CUP_DRAW_SEED * season + division).shuffle(order)

    return order


def season_prize(position, division):
    return round(
        200
        * division_scale(division)
        * (LEAGUE_SIZE - position + 1)
        / LEAGUE_SIZE
    )


def expected_goals(offense, defense, home):
    lam = 1.35 * (offense / defense) ** 1.5 * (HOME_BONUS if home else 1.0)
    return max(0.15, min(6.0, lam))


def generate_fixture(team_ids):
    """Doble round robin (método del círculo). Devuelve una lista de fechas;
    cada fecha es una lista de (home_id, away_id)."""

    teams = list(team_ids)
    count = len(teams)
    half = count // 2

    first_leg = []

    for r in range(count - 1):

        round_pairs = []

        for i in range(half):

            a = teams[i]
            b = teams[count - 1 - i]

            # El primer par alterna localía; el resto queda fijo
            if i == 0 and r % 2 == 1:
                round_pairs.append((b, a))
            else:
                round_pairs.append((a, b))

        first_leg.append(round_pairs)

        # Rotar todos menos el primero
        teams = [teams[0]] + [teams[-1]] + teams[1:-1]

    second_leg = [
        [(away, home) for (home, away) in round_pairs]
        for round_pairs in first_leg
    ]

    return first_leg + second_leg


def new_cup_tie(home, away):
    return {
        "home": home,
        "away": away,
        "home_goals": None,
        "away_goals": None,
        "penalties": None,
        "winner": None
    }


def new_team_record(team_id, name, is_player, strength=None,
                    offense=None, defense=None):
    return {
        "id": team_id,
        "name": name,
        "is_player": is_player,
        "strength": strength,
        "offense": offense,
        "defense": defense,
        "pj": 0,
        "g": 0,
        "e": 0,
        "p": 0,
        "gf": 0,
        "gc": 0,
        "pts": 0,
        "form": []
    }


# ESTADO DE FORMA
FORM_FACTOR = {"good": 1.08, "medium": 1.0, "bad": 0.92}
FORM_NAMES = {
    "good": "En forma", "medium": "Normal", "bad": "Mal momento"
}
FORM_LOSE_CHANCE = 0.20
FORM_RECOVER_CHANCE = 0.35
FORM_BAD_TO_MEDIUM = 0.30
MOTIVATE_PER_MATCH = 2

# Entrenamiento especial: uno de 24 años o menos que llegó a su techo
# deja de jugar unos partidos y vuelve con el techo más alto. El costo es
# 15 veces lo que sale un entrenamiento común (que ya trae el descuento
# del predio): con el techo recién alcanzado equivale a unos 15
# entrenamientos, una inversión fuerte pero sin ser prohibitiva.
SPECIAL_TRAINING_MAX_AGE = 24
SPECIAL_TRAINING_MATCHES = 5
SPECIAL_TRAINING_CAP_MIN = 3
SPECIAL_TRAINING_CAP_MAX = 15
SPECIAL_TRAINING_COST_MULT = 15
# Rendimiento: peso de la temporada actual y de la anterior
PERFORMANCE_CURRENT_WEIGHT = 0.6
PERFORMANCE_LAST_WEIGHT = 0.4
# Goles por partido que se consideran "excelentes" según la posición
PERFORMANCE_GOALS_REF = {"DEL": 0.6, "MED": 0.3}
PERFORMANCE_FORM_BONUS = 0.1


def player_form(player):
    form = player.get("form")
    return form if form in FORM_FACTOR else "medium"


def performance_label(score):
    if score >= 0.75:
        return "Excelente"
    if score >= 0.5:
        return "Bueno"
    if score >= 0.3:
        return "Regular"
    return "Flojo"


def in_special_training(player):
    return player.get("special_training", 0) > 0


def unavailable(player):
    """No juega: entrenamiento especial, lesión o suspensión."""

    return (
        player.get("special_training", 0) > 0
        or player.get("injured", 0) > 0
        or player.get("suspended", 0) > 0
    )


def unavailable_reason(player):
    """Texto corto de por qué no juega (o None)."""

    if player.get("injured", 0) > 0:
        return "Lesionado"

    if player.get("suspended", 0) > 0:
        return "Suspendido"

    if in_special_training(player):
        return "Entrenamiento especial"

    return None


class RecordingRng:
    """Reenvía random() al generador real y anota cada tirada (la cinta
    del segundo tiempo, para repetirla si no hay cambios)."""

    def __init__(self, rng):
        self.rng = rng
        self.tape = []

    def random(self):
        value = self.rng.random()
        self.tape.append(value)
        return value

    def randint(self, low, high):
        return self.rng.randint(low, high)


class TapeRng:
    """Repite una cinta de random(); si se acaba sigue con `fallback`."""

    def __init__(self, tape, fallback):
        self.tape = list(tape)
        self.pos = 0
        self.fallback = fallback

    def random(self):

        if self.pos < len(self.tape):
            value = self.tape[self.pos]
            self.pos += 1
            return value

        return self.fallback.random()

    def randint(self, low, high):
        return self.fallback.randint(low, high)


def private_rng(*parts):
    """Generador propio y determinista para lo que no puede tocar el rng
    del juego. No usa hash(): cambia entre procesos."""

    key = "|".join(str(part) for part in parts)

    return random.Random(zlib.crc32(key.encode("utf-8")))


# ==== V41: puestos secundarios, química y DT leyenda ====

def secondary_position(player):
    """Puesto secundario de un jugador (o None): sale de un hash del
    nombre y el id, solo en una línea vecina y nunca el arco."""

    options = SECONDARY_OPTIONS.get(player.get("position"))

    if not options:
        return None

    key = zlib.crc32(
        f"pos2|{player.get('name')}|{player.get('id')}".encode("utf-8")
    )

    if key % 100 >= SECONDARY_SHARE:
        return None

    return options[(key // 100) % len(options)]


def slot_position(player):
    """Línea en la que juega hoy: su puesto, o el secundario si lo
    pusieron ahí (clave opcional played_as)."""

    played = player.get("played_as")

    if played in POSITIONS and played != "ARQ":
        return played

    return player["position"]


def chemistry(starters, season):
    """Química del once (0 a CHEMISTRY_CAP): temporadas juntos en el
    club (hasta 4 de promedio) y compatriotas a partir de 4 del mismo
    país. Función pura de los titulares que le pasan."""

    if CHEMISTRY_CAP <= 0 or not starters:
        return 0.0

    tenure = 0
    countries = {}

    for player in starters:

        joined = player.get("joined_season")

        if not isinstance(joined, int) or isinstance(joined, bool):
            joined = season

        tenure += min(CHEMISTRY_SEASON_MAX, max(0, season - joined))

        code = player.get("country")

        if isinstance(code, str):
            countries[code] = countries.get(code, 0) + 1

    group = max(countries.values()) if countries else 0

    value = (
        CHEMISTRY_SEASON_STEP * tenure / len(starters)
        + CHEMISTRY_GROUP_STEP * max(0, group - CHEMISTRY_GROUP_FREE)
    )

    return min(CHEMISTRY_CAP, value)


def clean_legend_coach(saved):
    """DT leyenda guardado: lo inválido se descarta (opcional)."""

    if not isinstance(saved, dict):
        return None

    name = saved.get("name")
    position = saved.get("position")
    season = saved.get("season")

    if (
        not isinstance(name, str) or not name or len(name) > 60
        or position not in POSITIONS
        or not isinstance(season, int) or isinstance(season, bool)
        or season < 0
    ):
        return None

    coach = {"name": name, "position": position, "season": season}

    if isinstance(saved.get("country"), str):
        coach["country"] = saved["country"]

    return coach


# ======================================================
# V42: CONTRATOS, CESIONES, SUEÑOS, HINCHADA Y OBJETIVO DE LA DIRECTIVA
# ======================================================

# Cada novedad se puede apagar con su bandera (el simulador las usa)
CONTRACTS_ENABLED = 1
LOANS_ENABLED = 1
DREAMS_ENABLED = 1
FANS_ENABLED = 1
BOARD_ENABLED = 1

# Contratos: temporadas que le quedan (la actual cuenta). Sin sueldos: renovar
# cuesta una vez, en unidades de victoria. Los guardados viejos reciben
# 2 a 4 por un hash, así el plantel no se vence junto. Los ídolos eternos y
# las estrellas reales también firman, pero nunca se van sin que lo decidas:
# la oferta por ellos hay que aceptarla a mano.
CONTRACT_MIN = 2
CONTRACT_SPREAD = 3
CONTRACT_NEW = 3
CONTRACT_RENEW_SEASONS = 3
CONTRACT_MAX = 6
CONTRACT_LAST_YEAR = 1
CONTRACT_RENEW_MULT = (1.0, 1.5, 2.0, 3.0)
# La oferta segura por el que no renovó: parte de su valor (la venta directa
# paga 25%, las ofertas comunes 45% a 80%). Con 100% el simulador sacaba plata
# de más soltando suplentes
WANTS_OUT_BID_MULT = 0.6
RARITY_INDEX = {key: i for i, (key, _, _, _) in enumerate(RARITIES)}

# Cesiones de juveniles
LOAN_MATCHES = 20
LOAN_XP_MULT = 2.0
LOAN_MIN_AGE = 17
LOAN_SLOTS = 2
LOAN_TALENT_BONUS = 0.01

# Sueños de los canteranos que suben al plantel
DREAM_CAP_BONUS = 5
DREAM_KINDS = {
    "classic": ("Jugar un clásico", 1),
    "goals": ("Hacer 10 goles con el club", 10),
    "matches": ("Jugar 30 partidos", 30),
    "title": ("Salir campeón", 1)
}
DREAM_ORDER = ("classic", "goals", "matches", "title")

# Hinchada 0-100 (50 = neutra)
FANS_START = 50
FANS_WIN = 3
FANS_CLASSIC_WIN = 6
FANS_LOSS = -3
FANS_CLASSIC_LOSS = -5
FANS_TITLE = 10
FANS_DRIFT = 0.5
FANS_INCOME_SPAN = 0.15  # 0 -> x0.925, 50 -> x1, 100 -> x1.075
FANS_ATTACK = 0.02
FANS_LABELS = (
    (20, "Enojada"), (40, "Fría"), (60, "Tranquila"),
    (80, "Entusiasmada"), (101, "En llamas")
)

# Objetivo de la directiva
BOARD_REWARD_W = 4
BOARD_PENALTY = 0.10
BOARD_FIRST_TARGET = 5
BOARD_MAX_TARGET = 6
BOARD_RELEGATED_TARGET = 3


def is_plain_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def contract_default(player):
    """Contrato de un jugador sin dato: 2 a 4 temporadas, fijo por hash."""

    key = f"{player.get('id')}:{player.get('name')}".encode("utf-8")

    return CONTRACT_MIN + zlib.crc32(key) % CONTRACT_SPREAD


def has_contract(player):
    return bool(CONTRACTS_ENABLED)


def contract_left(player):
    """Temporadas de contrato que le quedan (la actual cuenta) o None si
    los contratos están apagados."""

    if not has_contract(player):
        return None

    value = player.get("contract")

    if is_plain_int(value) and 0 <= value <= CONTRACT_MAX:
        return value

    return contract_default(player)


def pick_dream(player):
    """El sueño de un canterano que sube: sale de un generador propio.
    Los arqueros y defensores no sueñan con goles."""

    kinds = [
        k for k in DREAM_ORDER
        if k != "goals" or player["position"] in ("MED", "DEL")
    ]
    rng = private_rng("dream", player["id"], player["name"])
    key = kinds[rng.randint(0, len(kinds) - 1)]

    return {"key": key, "target": DREAM_KINDS[key][1], "progress": 0,
            "done": False}


def clean_dream(saved):
    """Sueño guardado: lo inválido se descarta (opcional)."""

    if not isinstance(saved, dict) or saved.get("key") not in DREAM_KINDS:
        return None

    target = DREAM_KINDS[saved["key"]][1]
    progress = saved.get("progress")
    done = saved.get("done")

    if not is_plain_int(progress) or not isinstance(done, bool):
        return None

    return {"key": saved["key"], "target": target,
            "progress": max(0, min(target, progress)), "done": done}


def clean_youth_loan(saved):
    """Cesión guardada de un juvenil (opcional)."""

    if not isinstance(saved, dict):
        return None

    club = saved.get("club")
    left = saved.get("matches_left")

    if (
        not isinstance(club, str) or not club or len(club) > 60
        or not is_plain_int(left) or left < 1
    ):
        return None

    return {"club": club, "matches_left": min(left, LOAN_MATCHES),
            "xp_mult": LOAN_XP_MULT}


def clean_fans(saved):
    if not isinstance(saved, (int, float)) or isinstance(saved, bool):
        return FANS_START

    if saved != saved:
        return FANS_START

    return int(max(0, min(100, round(saved))))


def clean_rival_clubs(saved):
    """{club: {"boost", "streak"}}: lo inválido se descarta y el refuerzo
    queda entre 0 y el tope."""

    result = {}

    if not isinstance(saved, dict):
        return result

    for name, entry in saved.items():

        if (
            not isinstance(name, str) or not name
            or not isinstance(entry, dict)
        ):
            continue

        boost = entry.get("boost")
        streak = entry.get("streak")

        if (
            isinstance(boost, bool) or not isinstance(boost, (int, float))
            or boost != boost
        ):
            continue

        result[name[:CLUB_NAME_MAX]] = {
            "boost": float(max(0.0, min(RIVAL_BOOST_CAP, boost))),
            "streak": (
                streak if _is_int(streak) and streak >= 0 else 0
            )
        }

        if len(result) >= RIVAL_CLUBS_CAP:
            break

    return result


def clean_pending(saved):
    """Partido en pausa guardado: si algo no cierra se descarta (la fecha
    queda sin jugar, como antes de patear)."""

    if not isinstance(saved, dict):
        return None

    try:

        if saved.get("phase") not in ("halftime", "shootout"):
            return None

        if not isinstance(saved.get("kind"), str):
            return None

        if not isinstance(saved.get("competition"), str):
            return None

        if not isinstance(saved.get("kickoff_at"), (int, float)):
            return None

        if (
            isinstance(saved.get("round_number"), bool)
            or not isinstance(saved.get("round_number"), int)
        ):
            return None

        items = saved.get("items")

        if not isinstance(items, list) or not items:
            return None

        if sum(1 for i in items if isinstance(i, dict) and i.get("mine")) != 1:
            return None

        for item in items:
            if (
                not isinstance(item, dict)
                or not isinstance(item.get("home"), int)
                or not isinstance(item.get("away"), int)
            ):
                return None

        if not isinstance(saved.get("lineup"), list):
            return None

        if saved["phase"] == "halftime":

            ht = saved.get("ht")

            if not isinstance(ht, dict):
                return None

            for key, kind in (
                ("lam", list), ("score", list), ("events", list),
                ("tape", list), ("incidents", list)
            ):
                if not isinstance(ht.get(key), kind):
                    return None

            if len(ht["lam"]) != 2 or len(ht["score"]) != 2:
                return None

        else:

            if not isinstance(saved.get("result"), dict):
                return None

            so = saved.get("shootout")

            if not isinstance(so, dict) or not isinstance(
                so.get("events"), list
            ):
                return None

        if not isinstance(saved.get("baseline"), dict):
            return None

        return copy.deepcopy(saved)

    except (TypeError, ValueError, KeyError):

        return None


def clean_window(saved):
    """Ventanas de pases ya abiertas esta temporada (o None)."""

    if not isinstance(saved, dict) or not _is_int(saved.get("season")):
        return None

    return {
        "season": saved["season"],
        "summer": saved.get("summer") is True,
        "winter": saved.get("winter") is True
    }


def clean_tournament_titles(saved):
    """Títulos de torneos: {"kind", "season", "division", "name"}."""

    rows = []

    if not isinstance(saved, list):
        return rows

    for row in saved:

        if (
            not isinstance(row, dict) or row.get("kind") not in TOURNAMENTS
            or not _is_int(row.get("season")) or row["season"] < 1
            or row.get("division") not in DIVISION_NAMES
        ):
            continue

        rows.append({
            "kind": row["kind"],
            "season": row["season"],
            "division": row["division"],
            "name": TOURNAMENTS[row["kind"]]["name"]
        })

    return rows[-TOURNAMENT_TITLES_CAP:]


def valid_special_offer(offer):
    """Una oferta especial guardada: le tienen que quedar partidos y el
    precio rebajado tiene que ser un entero."""

    return (
        _is_int(offer.get("special_left")) and offer["special_left"] > 0
        and _is_int(offer.get("list_price")) and _is_int(offer.get("price"))
        and offer["price"] > 0
    )


def clean_board(saved):
    """Objetivo de la directiva guardado (opcional)."""

    if not isinstance(saved, dict):
        return None

    season = saved.get("season")
    target = saved.get("target_position")
    reward = saved.get("reward")

    if (
        not is_plain_int(season) or season < 1
        or not is_plain_int(target) or not 1 <= target <= LEAGUE_SIZE
        or not is_plain_int(reward) or reward < 0
    ):
        return None

    met = saved.get("met")

    return {"season": season, "target_position": target, "reward": reward,
            "met": met if isinstance(met, bool) else None}


def fans_label(fans):
    for limit, label in FANS_LABELS:
        if fans < limit:
            return label

    return FANS_LABELS[-1][1]


# ---- V34: jugadas del visor (centros, córners, faltas, contras...) ----

PLAY_WEIGHTS_GOAL = {
    "DEL": (("banda", 3), ("filtrado", 2), ("contra", 2), ("gambeta", 1.5),
            ("corner", 1)),
    "MED": (("distancia", 3), ("falta", 2), ("filtrado", 1), ("gambeta", 1)),
    "DEF": (("corner", 4), ("falta", 0.5))
}
PLAY_WEIGHTS_EVENT = {
    "chance": (("distancia", 3), ("banda", 2.5), ("filtrado", 2),
               ("gambeta", 1.5), ("contra", 1.5), ("falta", 1)),
    "post": (("distancia", 3), ("falta", 1.5), ("gambeta", 1),
             ("filtrado", 1), ("contra", 1), ("banda", 1)),
    "save": (("atajada", 2.5), ("distancia", 2.5), ("filtrado", 1.5),
             ("contra", 1.5), ("banda", 1.5), ("falta", 1), ("gambeta", 1))
}
PLAY_WEIGHTS_FILL = (
    ("tiki", 3), ("banda", 3), ("contra", 1.5), ("filtrado", 1.5),
    ("distancia", 1), ("gambeta", 1.5), ("falta", 1), ("saque_arco", 1),
    ("saque_lateral", 1), ("despeje", 1)
)
PLAY_FILL_OUTCOMES = {
    "tiki": (("keep", 3), ("clear", 1)),
    "banda": (("clear", 4), ("keep", 1), ("wide", 1)),
    "contra": (("clear", 3), ("wide", 2), ("keep", 1)),
    "filtrado": (("clear", 3), ("wide", 1), ("keep", 1)),
    "distancia": (("wide", 4), ("clear", 2)),
    "gambeta": (("keep", 2), ("clear", 2)),
    "falta": (("keep", 2), ("clear", 2)),
    "saque_arco": (("keep", 2), ("clear", 2)),
    "saque_lateral": (("keep", 1),),
    "despeje": (("clear", 1),)
}
PLAY_CORNER_OUTCOMES = (("clear", 5), ("keep", 2), ("wide", 2))
PLAY_SPAN = {"corner": 6, "falta": 6, "contra": 5, "banda": 5, "tiki": 5}
PLAY_SPAN_DEFAULT = 4
PLAY_ROLES = {
    # tipo: (posiciones del protagonista, posiciones de apoyo)
    "banda": (("DEL", "MED"), ("MED", "DEL", "DEF")),
    "corner": (("DEL", "DEF"), ("MED", "DEL")),
    "falta": (("MED", "DEL"), ("DEL", "MED")),
    "contra": (("DEL", "MED"), ("MED", "DEF")),
    "filtrado": (("DEL", "MED"), ("MED", "DEF")),
    "distancia": (("MED", "DEL"), ("MED", "DEL")),
    "gambeta": (("DEL", "MED"), ("MED", "DEL")),
    "tiki": (("MED", "DEL"), ("DEF", "MED")),
    "saque_arco": (("DEL", "MED"), ("DEF", "MED")),
    "saque_lateral": (("DEF", "MED"), ("MED", "DEL")),
    "despeje": (("MED", "DEL"), ("DEF", "MED")),
    "atajada": (("DEL", "MED"), ("MED", "DEL"))
}
PLAY_GOAL_TEXTS = {
    "banda": "De cabeza, tras el centro.",
    "corner": "De cabeza, tras el córner.",
    "falta": "De tiro libre.",
    "contra": "Tras una contra fulminante.",
    "filtrado": "Tras un pase filtrado.",
    "distancia": "Golazo de media distancia.",
    "gambeta": "Tras una gran gambeta."
}
PLAY_RIVAL_SHIRTS = {
    "DEF": (2, 3, 4, 5), "MED": (6, 7, 8, 9), "DEL": (10, 11)
}
PLAY_MAX_TEXTS = 6


def timeline_plays(events, phases, lineup, mine_side, club_names, rng):
    """Las jugadas del visor: una por cada evento (centro, córner, falta,
    contra...) y de relleno entre medio, sin pisarse. Usa solo `rng`."""

    by_pos = {"ARQ": [], "DEF": [], "MED": [], "DEL": []}
    names = {}

    for player in lineup:
        by_pos.setdefault(player["position"], []).append(player["id"])
        names[player["id"]] = player["name"]

    position_of = {
        p["id"]: p["position"] for p in lineup
    }

    def weighted(options):
        return rng.choices(
            [o[0] for o in options], [o[1] for o in options]
        )[0]

    def pool(side, positions):
        if side == mine_side and lineup:
            found = [i for pos in positions for i in by_pos.get(pos, [])]
            return found or [p["id"] for p in lineup if p["position"] != "ARQ"]

        return [s for pos in positions for s in PLAY_RIVAL_SHIRTS[pos]]

    def actors(side, kind, first=None):
        mains, helpers = PLAY_ROLES[kind]
        picked = [first] if first is not None else [
            rng.choice(pool(side, mains))
        ]

        count = 2 if kind != "tiki" else 3

        if kind == "gambeta":
            count = 1

        for _ in range(8):

            if len(picked) >= count:
                break

            candidate = rng.choice(pool(side, helpers))

            if candidate not in picked:
                picked.append(candidate)

        return picked

    def phase_side(minute):
        side = phases[0]["side"] if phases else "home"

        for phase in phases:

            if phase["m"] <= minute:
                side = phase["side"]

        return side

    plays = []
    texts = [0]
    state = {"cursor": 0, "last": None}

    def add(start, end, side, kind, outcome, event=None, who=None,
            text=None):

        entry = {
            "m": start, "end": end, "side": side, "type": kind,
            "outcome": outcome, "event": event, "actors": who or []
        }

        if text:
            entry["text"] = text

        plays.append(entry)
        state["cursor"] = end
        state["last"] = kind

    def filler_text(side, kind, outcome, who):

        if texts[0] >= PLAY_MAX_TEXTS or rng.random() > 0.7:
            return None

        club = club_names[side]
        helper = who[1] if len(who) > 1 else who[0]
        name = names.get(helper) if side == mine_side else None
        name = name or club

        if kind == "banda":
            return {
                "clear": "Centro de %s, despeja la defensa." % name,
                "keep": "Centro de %s y el arquero la bloquea." % name,
                "wide": "Centro de %s, nadie llega y se va larga." % name
            }[outcome]

        if kind == "falta":
            fouled = names.get(who[-1]) if side == mine_side else None

            if fouled:
                return "Falta sobre %s: tiro libre peligroso." % fouled

            return "Falta a favor de %s: tiro libre peligroso." % club

        if kind == "contra":
            return "Contra rápida de %s." % club

        if kind == "filtrado" and outcome == "clear":
            return "Pase filtrado de %s, pero cierra la defensa." % name

        return None

    def fill(start, end):

        if end - start < 2:
            return

        count = max(1, round((end - start) / 4.5))
        count = min(count, (end - start) // 2)
        size, extra = divmod(end - start, count)
        cursor = start

        for index in range(count):

            length = size + (1 if index < extra else 0)
            side = phase_side(cursor)
            options = [
                o for o in PLAY_WEIGHTS_FILL if o[0] != state["last"]
            ]

            if cursor <= 1 or cursor == 45:
                kind = "tiki"
            else:
                kind = weighted(options)

            outcome = weighted(PLAY_FILL_OUTCOMES[kind])
            who = actors(side, kind)
            text = filler_text(side, kind, outcome, who)

            if text:
                texts[0] += 1

            add(cursor, cursor + length, side, kind, outcome, None, who,
                text)
            cursor += length

    def fill_to(limit):

        if state["cursor"] < 45 < limit:
            fill(state["cursor"], 45)
            state["cursor"] = max(state["cursor"], 45)

        fill(state["cursor"], limit)

    def choose_goal(event, side):

        scorer = event.get("scorer_id")
        first = None
        position = None

        if side == mine_side and scorer in position_of:
            first = scorer
            position = position_of[scorer]
        else:
            position = rng.choices(
                ("DEL", "MED", "DEF"), (0.5, 0.35, 0.15)
            )[0]

            if side != mine_side:
                first = rng.choice(PLAY_RIVAL_SHIRTS[position])

        if position not in PLAY_WEIGHTS_GOAL:
            position = "MED"

        kind = weighted(PLAY_WEIGHTS_GOAL[position])

        return kind, first

    for index, event in enumerate(events):

        kind = event.get("kind")
        side = event.get("side")

        if kind in (
            "kickoff", "halftime", "fulltime", "red", "injury"
        ) or side is None:
            continue

        minute = event["minute"]
        attack = side

        if kind in ("save", "yellow"):
            attack = "away" if side == "home" else "home"

        first = None

        if kind == "goal":
            play, first = choose_goal(event, attack)
            outcome = "goal"
        elif kind == "corner":
            play, outcome = "corner", weighted(PLAY_CORNER_OUTCOMES)
        elif kind == "yellow":
            play, outcome = "falta", "card"
        else:
            play = weighted(PLAY_WEIGHTS_EVENT[kind])
            outcome = {"chance": "wide"}.get(kind, kind)

            if attack == mine_side:
                for pid, name in names.items():
                    if name in event.get("text", ""):
                        first = pid

        who = actors(attack, play, first)

        span = PLAY_SPAN.get(play, PLAY_SPAN_DEFAULT)
        wanted = max(state["cursor"], minute - span)

        if minute > 45:
            wanted = max(wanted, 45)

        fill_to(wanted)

        if minute > 45:
            state["cursor"] = max(state["cursor"], 45)

        text = PLAY_GOAL_TEXTS.get(play) if kind == "goal" else None

        add(state["cursor"], minute, attack, play, outcome, index, who,
            text)

    fill_to(90)

    return plays


def scout_count_odds(office_level):
    """Probabilidades (en %) de que el ojeador traiga 1, 2, 3 o 4 juveniles.

    Base 40/30/20/10. Por cada nivel de la oficina se sacan
    SCOUT_COUNT_SHIFT puntos de "1" (hasta dejarlo en 5%) y se reparten
    mitad a "3" y mitad a "4"."""

    base = list(SCOUT_COUNT_BASE)

    moved = min(SCOUT_COUNT_SHIFT * max(0, office_level), base[0] - 5)

    base[0] -= moved
    base[2] += moved / 2
    base[3] += moved / 2

    return base


def roll_scout_count(odds, rng):

    roll = rng.random() * sum(odds)
    accumulated = 0

    for index, chance in enumerate(odds):

        accumulated += chance

        if roll < accumulated:
            return index + 1

    return len(odds)


def rival_figures(season, division, team_id, team_name):
    """Los 3 nombres que hacen los goles de un rival (sin tocar self.rng)."""

    rng = private_rng("fig", season, division, team_id, team_name)

    names = []

    while len(names) < 3:

        first = FIRST_NAMES[rng.randint(0, len(FIRST_NAMES) - 1)]
        last = LAST_NAMES[rng.randint(0, len(LAST_NAMES) - 1)]

        name = f"{first} {last}"

        if name not in names:
            names.append(name)

    return names


def new_player_stats():
    return {
        "matches": 0,
        "goals": 0,
        "season_matches": 0,
        "season_goals": 0,
        "awards": []
    }


def new_auto():
    return {"enabled": False, "season": True, "next_at": 0.0}


def new_auto_summary():
    return {
        "played": 0,
        "won": 0,
        "drawn": 0,
        "lost": 0,
        "cup_played": 0,
        "coins": 0,
        "seasons": 0,
        "promotions": 0,
        "relegations": 0,
        "trophies": [],
        "retired": [],
        "log": [],
        "waiting": False
    }


def new_stats():
    return {key: 0 for key in STAT_KEYS}


def new_records():
    return {
        "biggest_win": None, "worst_loss": None, "top_score_match": None,
        "best_streak": 0, "streak": 0
    }


def clean_match_record(saved):
    """Un partido récord {"season", "competition", "rival", "mine",
    "theirs", "home"} o None si el guardado trae cualquier cosa."""

    if not isinstance(saved, dict):
        return None

    season = saved.get("season")
    mine = saved.get("mine")
    theirs = saved.get("theirs")
    rival = saved.get("rival")
    competition = saved.get("competition")

    if (
        not _is_int(season) or season < 1
        or not _is_int(mine) or mine < 0
        or not _is_int(theirs) or theirs < 0
        or not isinstance(rival, str)
        or not isinstance(competition, str)
        or not isinstance(saved.get("home"), bool)
    ):
        return None

    return {
        "season": season, "competition": competition[:40],
        "rival": rival[:CLUB_NAME_MAX], "mine": mine, "theirs": theirs,
        "home": saved["home"]
    }


def clean_records(saved):
    """Récords del club: lo inválido vuelve a cero (los guardados viejos
    no los tienen)."""

    records = new_records()

    if not isinstance(saved, dict):
        return records

    for key in ("biggest_win", "worst_loss", "top_score_match"):
        records[key] = clean_match_record(saved.get(key))

    for key in ("best_streak", "streak"):
        value = saved.get(key)

        if _is_int(value) and value >= 0:
            records[key] = value

    records["best_streak"] = max(records["best_streak"], records["streak"])

    return records


def clean_history(saved):
    """Filas de temporadas cerradas: lo inválido se descarta, tope 60."""

    rows = []

    if not isinstance(saved, list):
        return rows

    numbers = ("season", "era", "division", "position", "points", "gf", "ga")

    for row in saved:

        if (
            not isinstance(row, dict)
            or not all(_is_int(row.get(k)) and row[k] >= 0 for k in numbers)
            or row["season"] < 1
            or row["division"] not in DIVISION_NAMES
        ):
            continue

        clean = {k: row[k] for k in numbers}
        name = row.get("scorer")
        goals = row.get("scorer_goals")

        clean["scorer"] = (
            name[:CLUB_NAME_MAX] if isinstance(name, str) else None
        )
        clean["scorer_goals"] = goals if _is_int(goals) and goals >= 0 else 0

        for key in ("league", "cup", "confines"):
            clean[key] = row.get(key) is True

        tournaments = [
            k for k in TOURNAMENT_ORDER
            if isinstance(row.get("tournaments"), list)
            and k in row["tournaments"]
        ]

        if tournaments:
            clean["tournaments"] = tournaments

        rows.append(clean)

    return rows[-HISTORY_CAP:]


def count_text(template, n):
    """Texto con número y plural: `[s]` y `[es]` se escriben solo si n != 1."""

    # Los miles con punto (10.000), como en el resto del juego
    text = template.replace("{n}", f"{n:,}".replace(",", "."))

    for marker in ("[es]", "[s]"):
        text = text.replace(marker, marker[1:-1] if n != 1 else "")

    return text


def cup_stage_names(cup):
    """Nombres de las rondas de una copa: los de siempre (cuartos, semi y
    final) o los del torneo."""

    names = cup.get("stage_names")

    return tuple(names) if names else CUP_STAGE_NAMES


def tournament_the(kind):
    """"la Supercopa", "el Torneo de Verano": con artículo."""

    spec = TOURNAMENTS[kind]

    return f"{spec['article']} {spec['name']}"


def tournament_of(kind):
    """"de la Supercopa", "del Torneo de Verano"."""

    spec = TOURNAMENTS[kind]

    return (
        f"{'de la' if spec['article'] == 'la' else 'del'} {spec['name']}"
    )


def cup_unlock_rounds(cup):

    if cup.get("kind") == "confines":
        return CONFINES_UNLOCK

    spec = TOURNAMENTS.get(cup.get("kind"))

    if spec is not None:
        return spec["unlock"]

    return CUP_UNLOCK_ROUNDS


def cup_stage_prize(cup, stage, won, division):
    """Premio de una llave de copa (la de la temporada, los Confines o un
    torneo)."""

    spec = TOURNAMENTS.get(cup.get("kind"))

    if spec is not None:

        units = spec["win"][stage] if won else spec["loss"]

        return round(units * match_reward("win", division))

    if cup.get("kind") == "confines":

        base = CONFINES_WIN_PRIZE[stage] if won else CONFINES_LOSS_PRIZE

        return round(base * division_scale(division))

    return cup_prize(stage, won, division)


def new_classic(name):
    return {
        "name": name,
        "played": 0,
        "won": 0,
        "drawn": 0,
        "lost": 0,
        "gf": 0,
        "gc": 0,
        "history": []
    }


def formation_slots(key):
    """Las 11 posiciones de una formación, en orden de línea."""

    defenders, midfielders, forwards = FORMATIONS[key]["slots"]

    return (
        ("ARQ",)
        + ("DEF",) * defenders
        + ("MED",) * midfielders
        + ("DEL",) * forwards
    )


def roll_trait(name, talent, position):
    """Rasgo de un jugador (uno o ninguno). Generador propio: no toca el
    rng del juego y da siempre lo mismo para el mismo jugador."""

    rng = private_rng("trait", name, position, round(talent * 1e6))

    if rng.random() >= TRAIT_CHANCE[rarity_of(talent)]:
        return None

    keys = [k for k in TRAIT_ORDER if position in TRAITS[k][1]]
    total = sum(TRAITS[k][2] for k in keys)

    roll = rng.random() * total
    accumulated = 0

    for key in keys:

        accumulated += TRAITS[key][2]

        if roll < accumulated:
            return key

    return keys[-1]


def roll_age(name, talent, low, high):
    return private_rng("age", name, round(talent * 1e6)).randint(low, high)


def roll_retire_age(name, talent, trait):

    base = RETIRE_BASE + private_rng(
        "ret", name, round(talent * 1e6)
    ).randint(0, RETIRE_SPREAD)

    return base + (LONGEVO_YEARS if trait == "longevo" else 0)


def age_factor(age, trait):
    """Declive por edad: desde los 32 (34 con Longevo) -3% por año."""

    over = max(
        0,
        age - (AGE_DECLINE_START - 1)
        - (LONGEVO_YEARS if trait == "longevo" else 0)
    )

    return max(AGE_DECLINE_FLOOR, 1 - AGE_DECLINE_STEP * over)


def trait_name(trait):
    return TRAITS[trait][0] if trait in TRAITS else None


def trait_desc(trait):
    return TRAITS[trait][3] if trait in TRAITS else None


def bid_age_factor(age):

    if not isinstance(age, int):
        return 1.0

    for limit, factor in BID_AGE:
        if age <= limit:
            return factor

    return BID_AGE[-1][1]


def new_career(name, talent, age, season, trait=None):
    """Lo que un jugador del plantel guarda de su carrera en el club."""

    return {
        "trait": trait,
        "age": age,
        "retire_age": roll_retire_age(name, talent, trait),
        "joined_season": season,
        "titles": 0,
        "contract": CONTRACT_NEW
    }


def scorer_sort_key(entry, team_gf):
    """Orden del Botín de oro: goles, tu jugador primero, goles del
    equipo y nombre."""

    return (
        -entry["goals"],
        0 if entry["team_id"] == 0 else 1,
        -team_gf.get(entry["team_id"], 0),
        entry["name"]
    )


# ======================================================
# MIGRACIÓN DE GUARDADOS
# ======================================================

def migrate_save(data):
    """Devuelve una copia del guardado llevada a SAVE_VERSION.
    No modifica el original."""

    if (
        not isinstance(data, dict)
        or data.get("version") not in (1, 2, 3, 4, 5, 6, 7, 8, 9)
    ):
        raise ValueError("Versión de guardado no compatible.")

    data = copy.deepcopy(data)

    if data["version"] == 1:

        players = data.get("players")
        ids = []

        if isinstance(players, list):
            ids = [
                p["id"] for p in players
                if isinstance(p, dict) and isinstance(p.get("id"), int)
            ]

        data["facilities"] = {key: 0 for key in FACILITY_ORDER}
        data["coin_buffer"] = 0.0
        data["bench"] = []
        data["next_player_id"] = max(ids, default=0) + 1
        data["market"] = []
        data["market_refresh_at"] = 0.0
        data["market_rerolls"] = 0
        data["next_offer_id"] = 1

        if isinstance(data.get("offline_report"), dict):
            data["offline_report"].setdefault("coins", 0)

        data["version"] = 2

    if data["version"] == 2:

        players = data.get("players")

        if isinstance(players, list):
            for index, player in enumerate(players):
                if isinstance(player, dict):
                    player.setdefault(
                        "income_progress", initial_income_progress(index)
                    )

        bench = data.get("bench")

        if isinstance(bench, list):
            for player in bench:
                if isinstance(player, dict):
                    player.setdefault("income_progress", 0.0)

        if isinstance(data.get("facilities"), dict):
            data["facilities"].setdefault("shop", 0)

        league = data.get("league")

        if isinstance(league, dict) and isinstance(league.get("teams"), list):
            for team in league["teams"]:
                if isinstance(team, dict):
                    team.setdefault("form", [])

        if isinstance(data.get("offline_report"), dict):
            data["offline_report"].setdefault("player_coins", 0)

        data["version"] = 3

    if data["version"] == 3:

        data.pop("market_rerolls", None)

        data.setdefault("market_searches", [])
        data.setdefault("next_search_id", 1)
        data.setdefault("scout_missions", [])
        data.setdefault("next_mission_id", 1)
        data.setdefault("academy", [])

        if isinstance(data.get("offline_report"), dict):
            data["offline_report"].setdefault("youths", 0)
            data["offline_report"].setdefault("searches", 0)

        data["version"] = 4

    if data["version"] == 4:

        for group in ("players", "bench"):

            members = data.get(group)

            if not isinstance(members, list):
                continue

            for player in members:

                if (
                    isinstance(player, dict)
                    and isinstance(player.get("talent"), (int, float))
                    and isinstance(player.get("level"), int)
                ):
                    player.setdefault(
                        "level_cap",
                        level_cap_for(player["talent"], player["level"])
                    )

        data["version"] = 5

    if data["version"] == 5:
        migrate_v5_to_v6(data)

    if data["version"] == 6:
        migrate_v6_to_v7(data)

    if data["version"] == 7:
        migrate_v7_to_v8(data)

    if data["version"] == 8:
        migrate_v8_to_v9(data)

    return data


def migrate_v5_to_v6(data):
    """v6: tres divisiones nuevas arriba (todo se corre 3), títulos con
    nombre, copa y esperas medidas en partidos. Modifica `data`."""

    # 1 y 2. La división se corre 3 y la racha de la cima se reinicia
    if isinstance(data.get("division"), int):
        data["division"] += 3

    result = data.get("season_result")

    if (
        isinstance(result, dict)
        and isinstance(result.get("new_division"), int)
    ):
        result["new_division"] += 3

    data["top_seasons"] = 0

    # 3. Los títulos viejos eran de la Liga de Oro (ahora división 4)
    titles = data.get("titles")

    if not isinstance(titles, int) or isinstance(titles, bool):
        titles = 0
        data["titles"] = 0

    data["trophies"] = [
        {
            "kind": "league",
            "division": 4,
            "name": DIVISION_NAMES[4],
            "season": None
        }
        for _ in range(max(0, titles))
    ]

    # 4. La copa de la temporada en curso la crea from_dict
    data["cup"] = None

    # 5. Los partidos viejos eran de liga
    if isinstance(data.get("last_match"), dict):
        data["last_match"].setdefault("competition", "league")

    # 6. Vidriera: 600 s equivalían a 12 partidos
    tick = data.get("last_tick")

    if not isinstance(tick, (int, float)):
        tick = 0.0

    refresh_at = data.pop("market_refresh_at", 0.0)

    if not isinstance(refresh_at, (int, float)):
        refresh_at = 0.0

    market = data.get("market")

    if isinstance(market, list) and market:
        left = math.ceil(
            MARKET_REFRESH_MATCHES * (refresh_at - tick) / 600
        )
        data["market_matches_left"] = max(0, min(MARKET_REFRESH_MATCHES, left))
    else:
        data["market_matches_left"] = 0

    # 7. Búsquedas: 180 s equivalían a 6 partidos
    searches = data.get("market_searches")

    if isinstance(searches, list):

        for search in searches:

            if not isinstance(search, dict):
                continue

            ready_at = search.pop("ready_at", 0.0)
            search.pop("started_at", None)

            if search.get("done") or not isinstance(ready_at, (int, float)):
                left = 0
            else:
                left = math.ceil(
                    MARKET_SEARCH_MATCHES * (ready_at - tick) / 180
                )
                left = max(1, min(MARKET_SEARCH_MATCHES, left))

            search["matches_left"] = left
            search["matches_total"] = MARKET_SEARCH_MATCHES

    # 8. Misiones: proporcional al tiempo que les quedaba
    missions = data.get("scout_missions")
    facilities = data.get("facilities")
    office = 0

    if (
        isinstance(facilities, dict)
        and isinstance(facilities.get("scouting"), int)
    ):
        office = facilities["scouting"]

    if isinstance(missions, list):

        for mission in missions:

            if not isinstance(mission, dict):
                continue

            region = mission.get("region")

            total = (
                scout_matches(region, office)
                if isinstance(region, str) and region in REGIONS
                else SCOUT_BASE_MATCHES
            )

            ready_at = mission.pop("ready_at", 0.0)
            started_at = mission.pop("started_at", 0.0)

            valid = (
                isinstance(ready_at, (int, float))
                and isinstance(started_at, (int, float))
            )

            if mission.get("youth") is not None or not valid:
                left = 0
            elif ready_at <= tick or ready_at <= started_at:
                left = 0
            else:
                left = math.ceil(
                    total * (ready_at - tick) / (ready_at - started_at)
                )
                left = max(1, min(total, left))

            mission["matches_left"] = left
            mission["matches_total"] = total

    # 9. Nada viene congelado
    offers = list(market) if isinstance(market, list) else []

    if isinstance(searches, list):
        for search in searches:
            if (
                isinstance(search, dict)
                and isinstance(search.get("offers"), list)
            ):
                offers += search["offers"]

    for offer in offers:
        if isinstance(offer, dict):
            offer["frozen"] = False

    # 10
    data["version"] = 6


def migrate_v6_to_v7(data):
    """v7: cuerpo técnico, goleadores y premios, relato y clásico.
    Modifica `data`."""

    # 1. Auto-juego apagado y cuerpo técnico sin construir
    data["auto"] = new_auto()

    if isinstance(data.get("facilities"), dict):
        data["facilities"].setdefault("staff", 0)

    # 2. Estadísticas de carrera en cero
    for group in ("players", "bench"):

        members = data.get(group)

        if not isinstance(members, list):
            continue

        for player in members:
            if isinstance(player, dict):
                player.update(new_player_stats())

    # 3. Clásico y figuras de los rivales
    league = data.get("league")
    data["classic"] = None

    if isinstance(league, dict) and isinstance(league.get("teams"), list):

        teams = [t for t in league["teams"] if isinstance(t, dict)]
        rivals = [t for t in teams if not t.get("is_player")]

        chosen = next(
            (t for t in rivals if t.get("id") == CLASSIC_SLOT),
            rivals[0] if rivals else None
        )

        if chosen is not None:
            chosen["classic"] = True
            data["classic"] = new_classic(chosen.get("name", ""))

        for team in rivals:
            team["scorers"] = rival_figures(
                data.get("season"), data.get("division"),
                team.get("id"), team.get("name")
            )

        league["scorers"] = {}

    # 4. Partidos y resultado de temporada
    last = data.get("last_match")

    if isinstance(last, dict):

        last["auto"] = False
        last["classic"] = False

        for event in last.get("events") or []:
            if isinstance(event, dict):
                event.setdefault("kind", "goal")
                event.setdefault("scorer_id", None)

    if isinstance(data.get("season_result"), dict):
        data["season_result"].setdefault("awards", [])

    # 5
    data["award_history"] = []
    data["version"] = 7


def migrate_v7_to_v8(data):
    """v8: tácticas, rasgos, edad y retiro, Salón de la Fama y ofertas por
    tus jugadores. Modifica `data`."""

    # 1. Formación y estilo por defecto
    data["formation"] = DEFAULT_FORMATION
    data["style"] = DEFAULT_STYLE

    # 2. Rasgo, edad y retiro de cada jugador (los guardados viejos quedan
    # jóvenes: nadie declina ni se retira en varias temporadas)
    for group in ("players", "bench"):

        members = data.get(group)

        if not isinstance(members, list):
            continue

        for player in members:

            if not isinstance(player, dict):
                continue

            name = player.get("name")
            talent = player.get("talent")
            position = player.get("position")

            if not (
                isinstance(name, str)
                and isinstance(talent, (int, float))
                and position in POSITIONS
            ):
                continue

            trait = roll_trait(name, talent, position)
            age = player.get("age")

            if not _is_int(age):
                age = roll_age(name, talent, *AGE_LEGACY)

            player["trait"] = trait
            player["age"] = age
            player["retire_age"] = roll_retire_age(name, talent, trait)
            player["joined_season"] = None
            player["titles"] = 0

    # 3. Ofertas del mercado y de las búsquedas: rasgo y edad
    offers = list(data.get("market") or [])

    for search in data.get("market_searches") or []:
        if isinstance(search, dict):
            offers += list(search.get("offers") or [])

    for offer in offers:

        if not (
            isinstance(offer, dict)
            and isinstance(offer.get("name"), str)
            and isinstance(offer.get("talent"), (int, float))
            and offer.get("position") in POSITIONS
        ):
            continue

        offer["trait"] = roll_trait(
            offer["name"], offer["talent"], offer["position"]
        )
        offer["age"] = roll_age(offer["name"], offer["talent"], *AGE_MARKET)

    # 4. Juveniles de la cantera y de las misiones: rasgo
    youths = list(data.get("academy") or [])

    for mission in data.get("scout_missions") or []:
        if (
            isinstance(mission, dict)
            and isinstance(mission.get("youth"), dict)
        ):
            youths.append(mission["youth"])

    for youth in youths:

        if (
            isinstance(youth, dict)
            and isinstance(youth.get("name"), str)
            and isinstance(youth.get("talent"), (int, float))
            and youth.get("position") in POSITIONS
        ):
            youth["trait"] = roll_trait(
                youth["name"], youth["talent"], youth["position"]
            )

    # 5
    data["hall_of_fame"] = []
    data["bids"] = []
    data["next_bid_id"] = 1
    data["match_count"] = 0
    data["version"] = 8


def migrate_v8_to_v9(data):
    """v9: contadores, objetivos y logros, eventos, Copa de los Confines y
    refundación. El historial viejo no se reconstruye: los contadores
    arrancan con lo que se puede deducir. Modifica `data`."""

    members = []

    for group in ("players", "bench"):
        if isinstance(data.get(group), list):
            members += [p for p in data[group] if isinstance(p, dict)]

    def whole(value, default=0):
        return value if _is_int(value) and value >= 0 else default

    division = whole(data.get("division"), LOWEST_DIVISION)
    season = whole(data.get("season"), 1)
    trophies = [
        t for t in (data.get("trophies") or []) if isinstance(t, dict)
    ]

    # 1. Contadores (lo que se puede deducir)
    stats = new_stats()

    stats["goals_for"] = sum(whole(p.get("goals")) for p in members)
    stats["matches"] = whole(data.get("match_count"))
    stats["seasons"] = max(0, season - 1)
    stats["promotions"] = max(0, LOWEST_DIVISION - division)
    stats["retirements"] = len(data.get("hall_of_fame") or [])
    stats["boots"] = sum(
        1 for a in (data.get("award_history") or [])
        if isinstance(a, dict) and a.get("key") == "boot" and a.get("mine")
    )

    data["stats"] = stats

    # 2. Logros, objetivos, efectos y eventos
    best = division

    for trophy in trophies:
        if (
            trophy.get("kind") == "league"
            and trophy.get("division") in DIVISION_NAMES
        ):
            best = min(best, trophy["division"])

    data["best_division"] = best
    data["achievements"] = {}
    data["objectives"] = None
    data["effects"] = []
    data["event"] = None
    data["event_gap"] = 0
    data["next_event_id"] = 1

    # 3. Copa de los Confines
    data["confines"] = None
    data["confines_ticket"] = any(
        t.get("kind") == "league"
        and _is_int(t.get("season"))
        and t["season"] >= season - CONFINES_EVERY
        for t in trophies
    )

    # 4. Refundación
    data["gloria"] = 0
    data["glory_upgrades"] = {}
    data["era"] = 1
    data["era_start"] = {"season": 1, "trophies": 0, "hall": 0}
    data["era_top_seasons"] = (
        whole(data.get("top_seasons")) if division == 1 else 0
    )
    data["version"] = 9


# ======================================================
# JUEGO
# ======================================================

class Game:

    def __init__(self, rng=None, now=0.0, club_name="Club Atlético Potrero"):

        # ALEATORIEDAD
        self.rng = rng or random.Random()

        # CLUB
        self.club_name = club_name
        self.club = default_club_identity()
        self.coins = START_COINS
        self.players = []
        self.bench = []
        self.next_player_id = 12

        # INSTALACIONES
        self.facilities = {key: 0 for key in FACILITY_ORDER}
        self.coin_buffer = 0.0
        self.tick_income = {
            "stadium": 0, "players": 0, "auto": 0, "auto_matches": 0
        }

        # PRÉSTAMOS
        self.loans = []
        self.next_loan_id = 1
        self.loan_buffer = 0.0
        self.loan_withheld = 0.0

        # AUTO-JUEGO
        self.auto = new_auto()
        self.auto_playing = False

        # MERCADO
        self.market = []
        self.market_matches_left = 0
        self.next_offer_id = 1
        self.searches = []
        self.next_search_id = 1

        # CANTERA
        self.missions = []
        self.next_mission_id = 1
        self.academy = []

        # CARRERA
        self.division = LOWEST_DIVISION
        self.season = 1
        self.titles = 0
        self.trophies = []
        self.top_seasons = 0

        # TIEMPO
        self.last_tick = now
        self.next_match_at = 0.0
        self.offline_report = None

        # LIGA
        self.league = None
        self.last_match = None
        self.last_round = []
        self.season_result = None
        self.cup = None
        self.classic = None
        self.award_history = []
        self.award_log = []

        # TÁCTICAS, SALÓN DE LA FAMA Y OFERTAS
        self.formation = DEFAULT_FORMATION
        self.style = DEFAULT_STYLE
        self.hall_of_fame = []
        self.bids = []
        self.next_bid_id = 1
        self.match_count = 0
        self.motivations_used = 0
        self.strength_glory_era = 0
        self.last_retired = []

        # METAS: contadores, objetivos, eventos, Confines y refundación
        self.stats = new_stats()
        self.effects = []
        self.objectives = None
        self.achievements = {}
        self.best_division = LOWEST_DIVISION
        self.event = None
        self.event_gap = 0
        self.next_event_id = 1
        self.confines = None
        self.confines_ticket = False
        self.rival_transfers = None
        self.gloria = 0
        self.glory_upgrades = {}
        self.era = 1
        self.era_start = {"season": 1, "trophies": 0, "hall": 0}
        self.era_top_seasons = 0

        # V40: récords e historia del club
        self.records = new_records()
        self.history = []

        # V41: capitán y DT leyenda
        self.captain_id = None
        self.legend_coach = None

        # V42: hinchada y objetivo de la directiva
        self.fans = FANS_START
        self.board = None

        # V43: torneos, rivales reforzados y ventanas de pases
        self.tournaments = {}
        self.tournament_titles = []
        self.rival_clubs = {}
        self.window = None

        # V44: partido en pausa (entretiempo o penales) y su ajuste
        self.pending_match = None
        self.halftime_decide = False

        self.messages = []
        self.add_message("¡Arranca la historia del club en el potrero!")

        self.create_squad()
        self.next_player_id = len(self.players) + 1
        self.start_season()

    # ======================================================
    # UTILIDADES
    # ======================================================

    def add_message(self, message):
        self.messages.append(message)
        self.messages = self.messages[-20:]

    def all_players(self):
        return self.players + self.bench

    def home_country(self):
        """País del club (los guardados viejos sin identidad: Argentina)."""

        club = getattr(self, "club", None)

        return (club or {}).get("country") or "AR"

    def ensure_country(self, person, home=None):
        """Nacionalidad del jugador (o juvenil/oferta/entrada del Salón).
        Si no la tiene la deduce con guess_country y la deja guardada, así
        no cambia más. No usa self.rng."""

        code = person.get("country")

        if code not in COUNTRY_CODES:
            code = guess_country(
                person["name"], person.get("region"),
                home or self.home_country()
            )
            person["country"] = code

        return code

    def ensure_all_countries(self):
        """Al cargar: todos los jugadores de un guardado viejo reciben
        su nacionalidad (se guarda y queda fija)."""

        groups = [self.players, self.bench, self.market, self.academy]
        groups.append(self.hall_of_fame)

        for search in self.searches:
            groups.append(search["offers"])

        for mission in self.missions:
            groups.append(mission.get("waiting") or [])

            if mission.get("youth") is not None:
                groups.append([mission["youth"]])

        for group in groups:
            for person in group:
                if isinstance(person, dict) and isinstance(
                    person.get("name"), str
                ):
                    self.ensure_country(person)

    def find_player(self, player_id):
        for player in self.all_players():
            if player["id"] == player_id:
                return player
        return None

    def is_starter(self, player_id):
        return any(p["id"] == player_id for p in self.players)

    # ======================================================
    # PLANTEL
    # ======================================================

    def create_squad(self):

        self.players = []

        for index, position in enumerate(FORMATION):

            first = FIRST_NAMES[self.rng.randint(0, len(FIRST_NAMES) - 1)]
            last = LAST_NAMES[self.rng.randint(0, len(LAST_NAMES) - 1)]

            self.players.append({
                "id": index + 1,
                "name": f"{first} {last}",
                "position": position,
                "talent": 0.90 + 0.20 * self.rng.random(),
                "level": 1,
                "xp": 0.0,
                "income_progress": initial_income_progress(index),
                **new_player_stats()
            })

            player = self.players[-1]
            talent = player["talent"]
            player["level_cap"] = level_cap_for(talent, 1)

            # Rasgo y edad salen de generadores propios: no tocan self.rng
            trait = roll_trait(player["name"], talent, position)

            player.update(new_career(
                player["name"], talent,
                roll_age(player["name"], talent, *AGE_INITIAL),
                self.season, trait
            ))

            # V42: el plantel inicial vence escalonado (contract_default)
            player.pop("contract", None)

            player["country"] = guess_country(
                player["name"], None, self.home_country()
            )

    def player_stats(self, player, as_position=None):

        slot = as_position or slot_position(player)

        base = BASE_STATS[slot]
        weights = OVERALL_WEIGHTS[slot]

        factor = player["talent"] * (1 + STAT_GROWTH * (player["level"] - 1))

        # Fuera de su puesto (juega en el secundario): -5%
        if slot != player["position"]:
            factor *= SECONDARY_STAT_FACTOR

        trait = player.get("trait")

        # Molestia muscular: -10% unos partidos (solo a un titular)
        if self.effects and any(p is player for p in self.players):
            factor *= self.effect_mult("knock", player["id"])

        # Después de los 31 se pierde un 3% por año (más tarde con Longevo)
        ageless = never_retires(player)

        if isinstance(player.get("age"), int) and not ageless:
            factor *= age_factor(player["age"], trait)

        # Leyenda: en el nivel máximo las tres estadísticas llegan a
        # OVR_MAX en cualquier puesto (solo la edad y las molestias bajan)
        if player["level"] >= MAX_LEVEL:
            legend = factor / max(
                1e-9,
                player["talent"] * (1 + STAT_GROWTH * (player["level"] - 1))
            )
            value = min(OVR_MAX, int(OVR_MAX * legend))

            return {
                "ataque": value,
                "defensa": value,
                "fisico": value,
                "overall": float(value)
            }

        style = (1.0, 1.0, 1.0)

        if player.get("region") in REGIONS:
            style = REGIONS[player["region"]]["style"]

        raw_attack = base[0] * factor * style[0]
        raw_defense = base[1] * factor * style[1]
        raw_physical = base[2] * factor * style[2]

        if trait == "goleador":
            raw_attack *= TRAIT_ATTACK_MULT
        elif trait == "muralla":
            raw_defense *= TRAIT_DEFENSE_MULT
        elif trait == "motor":
            raw_physical *= TRAIT_PHYSICAL_MULT

        attack = min(OVR_MAX, int(raw_attack))
        defense = min(OVR_MAX, int(raw_defense))
        physical = min(OVR_MAX, int(raw_physical))

        overall = round(
            weights[0] * attack
            + weights[1] * defense
            + weights[2] * physical,
            1
        )
        overall = min(float(OVR_MAX), overall)

        return {
            "ataque": attack,
            "defensa": defense,
            "fisico": physical,
            "overall": overall
        }

    def team_power(self):

        # La fuerza es el promedio de OVR de los 11. El ataque sale
        # de mediocampistas y delanteros, y la defensa del arquero,
        # los defensores y los mediocampistas: cada línea aporta lo
        # que le corresponde. Después se escalan para que su promedio
        # coincida con la fuerza.

        if self.formation == DEFAULT_FORMATION:
            power = self.legacy_power()
        else:
            power = self.line_power()

        # La formación y el estilo inclinan el partido sin tocar la fuerza
        tilt = FORMATIONS[self.formation]["tilt"] * STYLES[self.style]

        if tilt != 1.0:
            power["offense"] *= tilt
            power["defense"] /= tilt

        if any(p.get("trait") == "lider" for p in self.players):
            power["offense"] *= TRAIT_LEADER_MULT
            power["defense"] *= TRAIT_LEADER_MULT

        # V41: capitán y química (solo si cambian algo: la cuenta de
        # siempre queda igual al bit)
        bonus = 1.0

        if self.captain_player() is not None:
            bonus *= CAPTAIN_MULT

        glue = chemistry(self.players, self.season)

        if glue:
            bonus *= 1.0 + glue

        if bonus != 1.0:
            power["offense"] *= bonus
            power["defense"] *= bonus

        coach_offense, coach_defense = self.coach_factors()

        if coach_offense != 1.0:
            power["offense"] *= coach_offense

        if coach_defense != 1.0:
            power["defense"] *= coach_defense

        return power

    def legacy_power(self):
        """Fuerza de la 4-3-3: la cuenta de siempre, al bit."""

        attack_values = []
        defense_values = []
        overall_total = 0.0

        for player in self.players:

            # En entrenamiento especial el puesto juega vacío: cuenta
            # como un jugador de valor cero en su línea
            line = slot_position(player)

            if unavailable(player):
                if line in OFFENSE_LINES:
                    attack_values.append(0.0)
                if line in DEFENSE_LINES:
                    defense_values.append(0.0)
                continue

            stats = self.player_stats(player)
            mult = FORM_FACTOR[player_form(player)]
            overall_total += stats["overall"] * mult

            if line in OFFENSE_LINES:
                attack_values.append(
                    (0.75 * stats["ataque"] + 0.25 * stats["fisico"])
                    * mult
                )

            if line in DEFENSE_LINES:
                defense_values.append(
                    (0.75 * stats["defensa"] + 0.25 * stats["fisico"])
                    * mult
                )

        strength = overall_total / len(self.players)

        offense = sum(attack_values) / max(1, len(attack_values))
        defense = sum(defense_values) / max(1, len(defense_values))

        scale = strength / max(1e-9, (offense + defense) / 2)

        return {
            "offense": offense * scale,
            "defense": defense * scale,
            "strength": strength
        }

    def line_power(self):
        """Fuerza de cualquier formación: promedios por línea con los
        pesos fijos de la 4-3-3, así tener más jugadores en una línea no
        la hace valer más ni menos."""

        lines = {position: [] for position in POSITIONS}

        for player in self.players:

            if unavailable(player):
                lines[slot_position(player)].append((0.0, 0.0, 0.0))
                continue

            stats = self.player_stats(player)
            mult = FORM_FACTOR[player_form(player)]

            lines[slot_position(player)].append((
                stats["overall"] * mult,
                (0.75 * stats["ataque"] + 0.25 * stats["fisico"]) * mult,
                (0.75 * stats["defensa"] + 0.25 * stats["fisico"]) * mult
            ))

        def mean(position, index):
            values = [entry[index] for entry in lines[position]]
            return sum(values) / max(1, len(values))

        strength = sum(
            LINE_WEIGHTS[position] * mean(position, 0)
            for position in POSITIONS
        ) / sum(LINE_WEIGHTS.values())

        offense = 0.5 * mean("MED", 1) + 0.5 * mean("DEL", 1)

        defense = (
            LINE_WEIGHTS["ARQ"] * mean("ARQ", 2)
            + LINE_WEIGHTS["DEF"] * mean("DEF", 2)
            + LINE_WEIGHTS["MED"] * mean("MED", 2)
        ) / (
            LINE_WEIGHTS["ARQ"] + LINE_WEIGHTS["DEF"] + LINE_WEIGHTS["MED"]
        )

        scale = strength / max(1e-9, (offense + defense) / 2)

        return {
            "offense": offense * scale,
            "defense": defense * scale,
            "strength": strength
        }

    # ======================================================
    # EXPERIENCIA E IDLE
    # ======================================================

    def check_level_glory(self, player):
        """Gloria la primera vez que un jugador llega al nivel máximo."""

        if player["level"] < MAX_LEVEL or player.get("glory_200"):
            return False

        player["glory_200"] = True
        self.gloria += LEGEND_LEVEL_GLORY
        self.bump("legends_200")
        self.add_message(
            f"¡{player['name']} llegó al nivel {MAX_LEVEL}! "
            f"+{LEGEND_LEVEL_GLORY} de Gloria."
        )

        return True

    def unlock_idol_caps(self):
        """En la Liga Eterna los ídolos eternos pasan a tener techo 200
        (y lo conservan aunque después bajes). No usa rng."""

        if self.division != 1:
            return []

        names = []

        for player in self.all_players():

            if not player.get("eternal"):
                continue

            if player.get("level_cap", NATURAL_MAX_LEVEL) >= MAX_LEVEL:
                continue

            player["level_cap"] = MAX_LEVEL
            names.append(player["name"])

            self.add_message(
                f"¡{player['name']}, ídolo eterno, en la Liga Eterna! "
                f"Su techo ahora es el nivel {MAX_LEVEL}."
            )

        return names

    def check_strength_glory(self):
        """Gloria la primera vez en la era que la Fuerza del once llega
        a TEAM_STRENGTH_GOAL."""

        if self.strength_glory_era == self.era:
            return False

        strength = round(self.team_power()["strength"], 1)

        if strength < TEAM_STRENGTH_GOAL:
            return False

        self.strength_glory_era = self.era
        self.gloria += TEAM_STRENGTH_GLORY
        self.add_message(
            f"¡Equipo de leyenda! La fuerza del once llegó a "
            f"{TEAM_STRENGTH_GOAL}: +{TEAM_STRENGTH_GLORY} de Gloria."
        )

        return True

    def add_xp(self, player, amount):

        gained = 0
        cap = player.get("level_cap", NATURAL_MAX_LEVEL)

        self.check_level_glory(player)

        if player["level"] >= cap:
            player["xp"] = 0.0
            return 0

        if player.get("trait") == "pibe":
            amount *= TRAIT_XP_MULT

        if self.effects:
            amount *= self.effect_mult("motivated", player["id"])

        player["xp"] += amount

        while (
            player["level"] < cap
            and player["xp"] >= xp_needed(player["level"])
        ):
            player["xp"] -= xp_needed(player["level"])
            player["level"] += 1
            gained += 1

        if player["level"] >= cap:
            player["xp"] = 0.0

        self.check_level_glory(player)

        self.bump("levels_gained", gained)

        return gained

    # ======================================================
    # PRÉSTAMOS
    # ======================================================

    def loan_income_mult(self):
        return max(0.0, 1.0 - LOAN_INCOME_CUT * len(self.loans))

    def income_mult(self):
        """Bono de refundación: desde la 2da era todo ingreso vale x3
        (fijo, no se acumula con las eras)."""

        return ERA_INCOME_MULT if self.era >= 2 else 1

    def inc(self, amount):
        """`amount` (ingreso crudo) ya con el bono de era, para mostrarlo
        igual que lo que de verdad se cobra."""

        mult = self.income_mult()

        if mult == 1:
            return amount

        if isinstance(amount, float):
            return amount * mult

        return round(amount * mult)

    def earn(self, gross):
        """Cobra un ingreso (plata ganada). Es LA capa del bono de era:
        multiplica `gross` crudo por income_mult() y despues cada
        préstamo activo se queda con el 20% del total. Devuelve lo que
        entra al club. Las vistas usan inc() sobre los valores crudos."""

        if gross > 0:
            gross = gross * self.income_mult()

        if gross <= 0 or not self.loans:
            self.coins += gross
            return gross

        club = gross * self.loan_income_mult()

        for loan in list(self.loans):

            share = gross * LOAN_INCOME_CUT
            pay = min(share, loan["debt"] - loan["paid"])

            loan["paid"] += pay
            self.loan_withheld += pay
            club += share - pay

            if loan["debt"] - loan["paid"] <= 1e-6:

                self.loans.remove(loan)
                self.add_message(
                    f"Terminaste de pagar el préstamo de ${loan['amount']}."
                )

        club += self.loan_buffer

        net = int(club)

        self.loan_buffer = club - net
        self.coins += net

        return net

    def loan_base(self):

        hourly = self.income_summary()["total"] * 3600

        return max(LOAN_MIN_BASE * division_scale(self.division), hourly)

    def loan_offers(self):

        base = self.loan_base()
        offers = []

        for size, label, mult in LOAN_SIZES:

            amount = max(
                LOAN_ROUND, round(base * mult / LOAN_ROUND) * LOAN_ROUND
            )

            offers.append({
                "size": size,
                "label": label,
                "amount": amount,
                "debt": round(amount * (1 + LOAN_INTEREST))
            })

        return offers

    def take_loan(self, size):

        if len(self.loans) >= LOAN_MAX_ACTIVE:
            self.add_message("Ya tenés el máximo de préstamos.")
            return False

        offer = next(
            (o for o in self.loan_offers() if o["size"] == size), None
        )

        if offer is None:
            self.add_message("Ese préstamo no existe.")
            return False

        self.loans.append({
            "id": self.next_loan_id,
            "size": size,
            "amount": offer["amount"],
            "debt": offer["debt"],
            "paid": 0.0,
            "taken_season": self.season
        })
        self.next_loan_id += 1
        self.coins += offer["amount"]

        self.add_message(
            f"Pediste un préstamo de ${offer['amount']}. "
            f"Vas a devolver ${offer['debt']}."
        )

        return True

    def payoff_loan(self, loan_id):

        loan = next((x for x in self.loans if x["id"] == loan_id), None)

        if loan is None:
            self.add_message("Ese préstamo no existe.")
            return False

        remaining = math.ceil(loan["debt"] - loan["paid"] - 1e-6)

        if self.coins < remaining:
            self.add_message("No te alcanzan las monedas.")
            return False

        self.coins -= remaining
        self.loans.remove(loan)

        self.add_message(
            f"Terminaste de pagar el préstamo de ${loan['amount']}."
        )

        return True

    def loan_view(self, loan):

        remaining = max(0, math.ceil(loan["debt"] - loan["paid"] - 1e-6))

        return {
            "id": loan["id"],
            "size": loan["size"],
            "amount": loan["amount"],
            "debt": loan["debt"],
            "paid": int(loan["paid"]),
            "remaining": remaining,
            "percent": round(100 * loan["paid"] / loan["debt"], 1),
            "taken_season": loan["taken_season"]
        }

    def loans_view(self):

        return {
            "active": [self.loan_view(x) for x in self.loans],
            "income_mult": self.loan_income_mult(),
            "cut": round(100 * LOAN_INCOME_CUT * len(self.loans)),
            "offers": self.loan_offers(),
            "can_take": len(self.loans) < LOAN_MAX_ACTIVE,
            "max": LOAN_MAX_ACTIVE
        }

    @staticmethod
    def sanitize_loans(raw):

        loans = []

        if not isinstance(raw, list):
            return loans

        for item in raw:

            try:

                loan = {
                    "id": int(item["id"]),
                    "size": str(item["size"]),
                    "amount": int(item["amount"]),
                    "debt": int(item["debt"]),
                    "paid": float(item["paid"]),
                    "taken_season": int(item.get("taken_season", 1))
                }

            except (KeyError, TypeError, ValueError, AttributeError):
                continue

            if (
                loan["amount"] <= 0 or loan["debt"] <= 0
                or loan["paid"] < 0 or loan["paid"] >= loan["debt"]
            ):
                continue

            loans.append(loan)

        return loans[:LOAN_MAX_ACTIVE]

    def accrue(self, seconds, totals):
        """Lo que pasa con el solo paso del tiempo: experiencia, cobro de
        jugadores, cantera y estadio. Suma lo ganado en `totals`."""

        xp = seconds * self.xp_rate()

        player_coins = self.collect_player_income(seconds)

        levels = 0

        for player in self.all_players():
            levels += self.add_xp(player, xp)

        self.academy_grow(seconds)

        self.coin_buffer += seconds * self.coins_per_sec()

        earned = int(self.coin_buffer)

        self.coin_buffer -= earned

        totals["xp"] += xp
        totals["levels"] += levels
        totals["stadium"] += self.earn(earned)
        totals["players"] += self.earn(player_coins)

    def tick(self, now):

        # V44: un partido en pausa se sigue solo pasado el tiempo
        if (
            self.pending_match is not None
            and now - self.pending_match["kickoff_at"] >= HALFTIME_TIMEOUT
        ):
            self.resolve_pending(now)

        elapsed = max(0.0, now - self.last_tick)
        cap = self.offline_cap()
        counted = min(elapsed, cap)

        # Cada partido del cuerpo técnico corta el tiempo en dos tramos:
        # sin auto-juego hay un solo tramo, igual que siempre
        cursor = now - counted

        totals = {"xp": 0.0, "levels": 0, "stadium": 0, "players": 0}
        auto = new_auto_summary()
        withheld_before = self.loan_withheld

        if self.auto_active() and self.pending_match is None:

            # Nada se acumula más allá del tope offline
            self.auto["next_at"] = max(self.auto["next_at"], cursor)

            while (
                self.auto_active()
                and self.auto["next_at"] <= now
                and auto["played"] < AUTO_MAX_PER_TICK
            ):

                at = self.auto["next_at"]

                self.accrue(at - cursor, totals)
                cursor = at

                if not self.auto_step(at, auto):
                    break

        self.accrue(now - cursor, totals)

        self.tick_income = {
            "stadium": totals["stadium"],
            "players": totals["players"],
            "auto": auto["coins"],
            "auto_matches": auto["played"]
        }

        loan_paid = round(self.loan_withheld - withheld_before)

        if elapsed >= OFFLINE_THRESHOLD:

            xp = totals["xp"]

            if self.offline_report is None:

                self.offline_report = {
                    "seconds": int(elapsed),
                    "counted": int(counted),
                    "capped": elapsed > cap,
                    "xp_each": round(xp),
                    "levels_gained": totals["levels"],
                    "coins": totals["stadium"],
                    "player_coins": totals["players"],
                    "loan_paid": loan_paid
                }

            else:

                report = self.offline_report

                report["seconds"] += int(elapsed)
                report["counted"] += int(counted)
                report["capped"] = report["capped"] or elapsed > cap
                report["xp_each"] += round(xp)
                report["levels_gained"] += totals["levels"]
                report["coins"] = report.get("coins", 0) + totals["stadium"]
                report["player_coins"] = (
                    report.get("player_coins", 0) + totals["players"]
                )
                report["loan_paid"] = report.get("loan_paid", 0) + loan_paid

            if auto["played"] > 0 or auto["waiting"]:
                self.merge_auto_report(auto)

        self.last_tick = now

        # Las esperas cuentan partidos, no tiempo: acá solo se resuelve lo
        # que ya venció (vidriera vacía, cambio de división, saves viejos)
        self.resolve_waits()

        self.update_objectives(now)
        self.check_strength_glory()
        self.unlock_idol_caps()

        return counted

    def merge_auto_report(self, summary):
        """Suma lo que jugó el cuerpo técnico al reporte offline."""

        report = self.offline_report

        current = report.get("auto")

        if current is None:
            report["auto"] = summary
            return

        for key in (
            "played", "won", "drawn", "lost", "cup_played", "coins",
            "seasons", "promotions", "relegations"
        ):
            current[key] = current.get(key, 0) + summary[key]

        current["trophies"] = (
            current.get("trophies", []) + summary["trophies"]
        )
        current["retired"] = (
            current.get("retired", []) + summary.get("retired", [])
        )
        current["log"] = (
            current.get("log", []) + summary["log"]
        )[-AUTO_LOG_SIZE:]
        current["waiting"] = summary["waiting"]

    # ======================================================
    # AUTO-JUEGO (CUERPO TÉCNICO)
    # ======================================================

    def auto_interval(self):
        return AUTO_INTERVALS[self.facilities["staff"]]

    def auto_active(self):
        return bool(self.auto_interval() and self.auto["enabled"])

    def schedule_auto(self, at):

        if not self.auto_active():
            return

        self.auto["next_at"] = at + self.auto_interval()

    def set_auto(self, enabled, season):

        if self.auto_interval() is None:
            self.add_message("Primero construí el Cuerpo técnico.")
            return False

        was_enabled = self.auto["enabled"]

        self.auto["enabled"] = enabled
        self.auto["season"] = season

        if enabled and not was_enabled:
            self.schedule_auto(self.last_tick)

        if enabled:
            self.add_message("El cuerpo técnico va a jugar las fechas solo.")
        else:
            self.add_message("El cuerpo técnico queda en pausa.")

        return True

    def auto_step(self, at, summary):
        """Un partido del cuerpo técnico (liga o copa, o arrancar la
        temporada). Devuelve False si no hay nada más que hacer."""

        if self.pending_match is not None:
            self.resolve_pending(at)

        self.auto_playing = True

        try:

            at = max(at, self.next_match_at)

            coins_before = self.coins
            trophies_before = len(self.trophies)
            last_before = self.last_match

            if (
                self.league["finished"]
                and not self.cup_unlocked()
                and not self.confines_unlocked()
                and self.next_tournament() is None
            ):

                if not self.auto["season"]:

                    self.auto["next_at"] = at + self.auto_interval()
                    summary["waiting"] = True

                    return False

                outcome = self.season_result["outcome"]

                self.next_season()

                summary["seasons"] += 1
                summary["retired"] += self.last_retired

                if outcome == "ascenso":
                    summary["promotions"] += 1
                elif outcome == "descenso":
                    summary["relegations"] += 1

            tournament = self.next_tournament()

            if tournament is not None:
                played = self.play_tournament(tournament, at)
            elif self.confines_unlocked():
                played = self.play_confines(at)
            elif self.cup_unlocked():
                played = self.play_cup(at)
            else:
                played = self.play_round(at)

            if not played or self.last_match is last_before:
                return False

            match = self.last_match

            summary["played"] += 1

            if match["competition"] != "league":
                summary["cup_played"] += 1

            if match["result"] == "win":
                summary["won"] += 1
            elif match["result"] == "draw":
                summary["drawn"] += 1
            else:
                summary["lost"] += 1

            summary["coins"] += self.coins - coins_before

            for trophy in self.trophies[trophies_before:]:
                summary["trophies"].append(trophy["name"])

            summary["log"] = (
                summary["log"] + [self.auto_log_line(match)]
            )[-AUTO_LOG_SIZE:]

            return True

        finally:

            self.auto_playing = False

    def auto_log_line(self, match):

        if match["player_is_home"]:
            mine, theirs = match["home_goals"], match["away_goals"]
            rival = match["away"]
        else:
            mine, theirs = match["away_goals"], match["home_goals"]
            rival = match["home"]

        if match["competition"] != "league":
            label = match["stage_name"]
        else:
            label = f"Fecha {match['round']}"

        return f"{label}: {mine}-{theirs} a {rival} (+${match['reward']})"

    def after_match(self):
        """Se llama después de cada partido de tu club (liga o copa):
        cuenta uno para el mercado, las búsquedas y los ojeadores."""

        self.market_matches_left = max(0, self.market_matches_left - 1)

        self.match_count += 1
        self.update_form()
        self.update_special_training()
        self.update_unavailability()
        self.update_bids()
        self.check_strength_glory()
        self.unlock_idol_caps()

        for search in self.searches:
            if not search["done"]:
                search["matches_left"] = max(0, search["matches_left"] - 1)

        for mission in self.missions:
            if mission["youth"] is None:
                mission["matches_left"] = max(0, mission["matches_left"] - 1)

        self.update_youth_loans()
        self.resolve_waits()

        # V43: las ofertas especiales se gastan, los torneos vencen y se
        # abren las ventanas de pases (sin tocar self.rng)
        self.update_specials()
        self.expire_tournaments()
        self.check_window()

        self.update_effects()
        self.advance_event()

    def update_form(self):
        """Cambios de forma después de cada partido de tu club. Usa
        generadores propios: self.rng no se toca."""

        # V41: el humor del capitán contagia al resto (misma tirada, otro
        # umbral); sin capitán los umbrales son los de siempre
        captain = self.captain_player()
        mood = player_form(captain) if captain is not None else "medium"

        for player in self.all_players():

            # En entrenamiento especial la forma queda congelada
            if in_special_training(player):
                continue

            # V42: sin contrato juega con mala cara hasta que renueve
            if player.get("wants_out"):
                player["form"] = "bad"
                player.pop("motivated", None)
                continue

            form = player_form(player)
            roll = private_rng(
                "form", self.season, self.match_count, player["id"],
                player["name"]
            ).random()

            lose_chance = FORM_LOSE_CHANCE
            recover_chance = FORM_RECOVER_CHANCE

            if player is not captain:
                if mood == "good":
                    recover_chance += CAPTAIN_FORM_SHIFT
                elif mood == "bad":
                    lose_chance += CAPTAIN_FORM_SHIFT

            if form == "good":
                if roll < lose_chance:
                    form = "bad"
            elif form == "medium":
                if roll < recover_chance:
                    form = "good"
            elif roll < FORM_BAD_TO_MEDIUM:
                form = "medium"

            if form == "medium":
                player.pop("form", None)
            else:
                player["form"] = form

            player.pop("motivated", None)

        self.motivations_used = 0

    def update_special_training(self):
        """Un partido menos de entrenamiento especial; al terminar el techo
        sube lo que se sorteó al empezar."""

        for player in self.all_players():

            if not in_special_training(player):
                continue

            player["special_training"] -= 1

            if player["special_training"] > 0:
                continue

            self.finish_special_training(player)

    def finish_special_training(self, player):
        """Termina el entrenamiento especial de un jugador: el techo sube
        lo que se sorteó al empezar."""

        player.pop("special_training", None)
        gain = player.pop("special_training_gain", None)

        if not isinstance(gain, int) or gain < 1:
            gain = SPECIAL_TRAINING_CAP_MIN

        cap = min(
            MAX_LEVEL,
            max(
                player["level"],
                player.get("level_cap", NATURAL_MAX_LEVEL)
            )
            + gain
        )
        player["level_cap"] = cap

        self.bump("special_trainings")

        self.add_message(
            f"{player['name']} terminó el entrenamiento especial: "
            f"su techo sube a Nv {cap}."
        )

    def season_performance(self, player, matches_key, goals_key):
        """Rendimiento 0..1 de una temporada, o None si no hay datos.
        Participación (partidos sobre los del equipo, que se estiman con el
        que más jugó) y, en MED y DEL, goles por partido contra una
        referencia de la posición."""

        if matches_key not in player and matches_key != "season_matches":
            return None

        reference = max(
            [p.get(matches_key, 0) for p in self.all_players()] + [0]
        )

        if reference <= 0:
            return None

        matches = player.get(matches_key, 0)
        participation = min(1.0, matches / reference)
        goals_ref = PERFORMANCE_GOALS_REF.get(player["position"])

        if goals_ref is None:
            return participation

        production = 0.0

        if matches > 0:
            production = min(
                1.0, player.get(goals_key, 0) / matches / goals_ref
            )

        return 0.6 * participation + 0.4 * production

    def performance_score(self, player):
        """Rendimiento 0..1: 60% la temporada actual y 40% la anterior (si
        falta una, solo la otra; sin datos, 0.5), con un retoque por la
        forma. Puro: no usa rng."""

        current = self.season_performance(
            player, "season_matches", "season_goals"
        )
        last = self.season_performance(
            player, "last_season_matches", "last_season_goals"
        )

        if current is not None and last is not None:
            score = (
                PERFORMANCE_CURRENT_WEIGHT * current
                + PERFORMANCE_LAST_WEIGHT * last
            )
        elif current is not None:
            score = current
        elif last is not None:
            score = last
        else:
            score = 0.5

        form = player_form(player)

        if form == "good":
            score += PERFORMANCE_FORM_BONUS
        elif form == "bad":
            score -= PERFORMANCE_FORM_BONUS

        return max(0.0, min(1.0, score))

    def special_training_base_gain(self, player):
        span = SPECIAL_TRAINING_CAP_MAX - SPECIAL_TRAINING_CAP_MIN

        return round(
            SPECIAL_TRAINING_CAP_MIN + self.performance_score(player) * span
        )

    def special_training_headroom(self, player):
        cap = max(
            player["level"], player.get("level_cap", NATURAL_MAX_LEVEL)
        )
        return max(0, MAX_LEVEL - cap)

    def special_training_estimate(self, player):
        """Rango [mínimo, máximo] de niveles que puede ganar el techo."""

        base = self.special_training_base_gain(player)
        headroom = self.special_training_headroom(player)

        return [
            min(headroom, max(SPECIAL_TRAINING_CAP_MIN, base - 1)),
            min(headroom, min(SPECIAL_TRAINING_CAP_MAX, base + 1))
        ]

    def roll_special_gain(self, player):
        """Ganancia del techo: según rendimiento, ±1 sorteado con un
        generador propio (no toca self.rng) y determinista."""

        jitter = private_rng(
            "special", self.season, player["id"], player["name"],
            player.get("level_cap", NATURAL_MAX_LEVEL)
        ).randint(-1, 1)

        gain = max(
            SPECIAL_TRAINING_CAP_MIN,
            min(
                SPECIAL_TRAINING_CAP_MAX,
                self.special_training_base_gain(player) + jitter
            )
        )

        return min(gain, self.special_training_headroom(player))

    def special_training_cost(self, player):
        return (
            SPECIAL_TRAINING_COST_MULT * self.player_train_cost(player)
        )

    def special_training_reason(self, player):
        """Por qué no se puede (texto) o None si se puede."""

        age = player.get("age")

        if in_special_training(player):
            return "Ya está en entrenamiento especial"

        if not isinstance(age, int) or age > SPECIAL_TRAINING_MAX_AGE:
            return "Solo jugadores de hasta 24 años"

        if player["level"] >= MAX_LEVEL:
            return "Ya está en el nivel máximo"

        if player["level"] < player.get("level_cap", NATURAL_MAX_LEVEL):
            return "Todavía no llegó a su techo"

        if self.coins < self.special_training_cost(player):
            return "No te alcanza la plata"

        return None

    def start_special_training(self, player_id):

        player = self.find_player(player_id)

        if player is None:
            self.add_message("Ese jugador no existe.")
            return False

        reason = self.special_training_reason(player)

        if reason is not None:
            self.add_message(reason + ".")
            return False

        self.coins -= self.special_training_cost(player)
        player["special_training"] = SPECIAL_TRAINING_MATCHES
        player["special_training_gain"] = self.roll_special_gain(player)
        player.pop("motivated", None)

        self.add_message(
            f"{player['name']} arrancó un entrenamiento especial: "
            f"vuelve en {SPECIAL_TRAINING_MATCHES} partidos."
        )

        return True

    def motivate_player(self, player_id):

        player = self.find_player(player_id)

        if player is None:
            self.add_message("Ese jugador no existe.")
            return False

        if in_special_training(player):
            self.add_message("Está en entrenamiento especial.")
            return False

        if player.get("wants_out"):
            self.add_message(
                f"{player['name']} quiere irse: solo lo arregla un contrato."
            )
            return False

        if player_form(player) != "bad":
            self.add_message("Solo podés motivar a jugadores en mal momento.")
            return False

        if self.motivations_used >= MOTIVATE_PER_MATCH:
            self.add_message(
                f"Ya usaste las {MOTIVATE_PER_MATCH} motivaciones "
                "de este partido."
            )
            return False

        self.motivations_used += 1
        self.bump("motivations")
        player["form"] = "good"
        player["motivated"] = True

        self.add_message(
            f"Motivaste a {player['name']}: va a jugar con todo "
            "el próximo partido."
        )

        return True

    def resolve_waits(self):
        """Resuelve lo vencido, siempre en el mismo orden: mercado,
        búsquedas por id y misiones por id."""

        if self.market_matches_left <= 0:
            self.refresh_market()

        self.resolve_searches()
        arrived = self.resolve_missions()

        self.settle_academy()

        self.announce_arrived(arrived)

    def announce_arrived(self, arrived):
        for mission in arrived:
            if mission in self.missions:
                count = 1 + len(mission.get("waiting") or [])
                self.add_message(
                    "La cantera está llena: "
                    + (
                        f"{mission['youth']['name']} espera lugar."
                        if count == 1
                        else f"{count} juveniles esperan lugar."
                    )
                )

    def complete_season_processes(self):
        """Al cerrar la temporada se completan, solos, los tres procesos
        pendientes: entrenamiento especial, búsqueda de canteranos y
        búsqueda en el mercado. Nada más."""

        trainings = 0

        for player in self.all_players():
            if in_special_training(player):
                self.finish_special_training(player)
                trainings += 1

        for mission in self.missions:
            if mission["youth"] is None:
                mission["matches_left"] = 0

        for search in self.searches:
            if not search["done"]:
                search["matches_left"] = 0

        searches = self.resolve_searches()
        arrived = self.resolve_missions()

        self.settle_academy()
        self.announce_arrived(arrived)

        parts = []

        if trainings:
            parts.append(
                f"{trainings} entrenamiento"
                f"{'s' if trainings != 1 else ''} "
                f"especial{'es' if trainings != 1 else ''}"
            )

        if arrived:
            parts.append(
                f"{len(arrived)} búsqueda"
                f"{'s' if len(arrived) != 1 else ''} de canteranos"
            )

        if searches:
            parts.append(
                f"{searches} búsqueda{'s' if searches != 1 else ''} "
                "en el mercado"
            )

        if parts:
            text = (
                parts[0] if len(parts) == 1
                else ", ".join(parts[:-1]) + " y " + parts[-1]
            )
            verb = (
                "se completó" if len(parts) == 1
                and (trainings + len(arrived) + searches) == 1
                else "se completaron"
            )
            self.add_message(f"Fin de temporada: {verb} {text}.")

        return trainings, len(arrived), searches

    def dismiss_offline_report(self):
        self.offline_report = None

    # ======================================================
    # INGRESOS DE JUGADORES
    # ======================================================

    def player_income_interval(self, player, is_starter):
        return income_interval(
            player["level"], self.facilities["shop"], is_starter
        )

    def player_income_payout(self, player):
        """Lo que paga un ciclo, ya escalado (puede tener decimales)."""

        base = income_payout(player["level"], player["talent"])

        if player.get("trait") == "taquillero":
            base = max(base + 1, round(base * TRAIT_INCOME_MULT))

        return base * PLAYER_PAY_SCALE

    def collect_player_income(self, counted):

        total = 0

        groups = ((self.players, True), (self.bench, False))

        for group, is_starter in groups:

            for player in group:

                interval = self.player_income_interval(player, is_starter)

                cycles = (
                    player.get("income_progress", 0.0) + counted / interval
                )
                done = int(cycles)

                player["income_progress"] = cycles - done

                payout = self.player_income_payout(player)

                # Efectos de eventos: el enojado no cobra, la kermés duplica
                if self.effects:
                    payout = (
                        payout
                        * self.effect_mult("angry", player["id"])
                        * self.effect_mult("fair")
                    )

                if done:

                    # Los decimales de cada ciclo se acumulan por jugador
                    buffer = (
                        player.get("income_frac", 0.0)
                        + done * payout
                    )
                    coins = int(buffer + 1e-9)
                    player["income_frac"] = max(0.0, buffer - coins)
                    total += coins

        return total

    def income_summary(self):

        def per_second(group, is_starter):
            return sum(
                self.player_income_payout(p)
                / self.player_income_interval(p, is_starter)
                for p in group
            )

        stadium = self.inc(self.coins_per_sec())
        starters = self.inc(per_second(self.players, True))
        bench = self.inc(per_second(self.bench, False))

        return {
            "stadium": stadium,
            "players": starters,
            "bench": bench,
            "total": stadium + starters + bench,
            "match_win": self.inc(match_reward("win", self.division)),
            "offline_cap": self.offline_cap()
        }

    # ======================================================
    # ENTRENAMIENTO
    # ======================================================

    def train(self, player_id, times=1):

        player = self.find_player(player_id)

        if player is None:
            self.add_message("Ese jugador no existe.")
            return 0

        if in_special_training(player):
            self.add_message("Está en entrenamiento especial.")
            return 0

        maxed = times == "max"
        steps = TRAIN_MAX_STEPS if maxed else times
        done = 0
        spent = 0

        for _ in range(steps):

            if player["level"] >= player.get("level_cap", NATURAL_MAX_LEVEL):
                break

            cost = self.player_train_cost(player)

            if self.coins < cost:
                break

            self.coins -= cost
            spent += cost
            self.add_xp(player, train_xp(player["level"]))
            done += 1

        self.bump("trainings", done)

        if done == 0:

            if player["level"] >= player.get("level_cap", NATURAL_MAX_LEVEL):
                self.add_message("Llegó a su techo.")
            else:
                self.add_message("No te alcanzan las monedas.")

        elif maxed:

            self.add_message(
                f"Entrenaste a {player['name']} al máximo "
                f"({done} entrenamientos): "
                f"ahora es nivel {player['level']}."
            )

        else:

            self.add_message(
                f"Entrenaste a {player['name']} ({done}x). "
                f"Ahora es nivel {player['level']}."
            )

        return done

    # ======================================================
    # INSTALACIONES
    # ======================================================

    def xp_rate(self):

        rate = (
            idle_xp_per_sec(self.division)
            * gym_multiplier(self.facilities["gym"])
        )

        level = self.glory_level("mistica")

        if level:
            rate *= 1 + GLORY_XP_STEP * level

        return rate

    def coins_per_sec(self):
        return (
            stadium_income(self.facilities["stadium"], self.division)
            * self.fans_income_mult()
        )

    def train_max_plan(self, player):
        """(entrenamientos, costo) de entrenar al máximo con las monedas
        actuales. Simula sin tocar el estado ni self.rng."""

        if in_special_training(player):
            return 0, 0

        cap = player.get("level_cap", NATURAL_MAX_LEVEL)
        level = player["level"]
        xp = player["xp"]
        coins = self.coins
        discount = training_discount(self.facilities["training"])
        mult = 1.0

        if player.get("trait") == "pibe":
            mult *= TRAIT_XP_MULT

        if self.effects:
            mult *= self.effect_mult("motivated", player["id"])

        steps = 0
        spent = 0

        while level < cap and steps < TRAIN_MAX_STEPS:

            cost = max(1, round(train_cost(level) * (1 - discount)))

            if coins < cost:
                break

            coins -= cost
            spent += cost
            steps += 1
            xp += train_xp(level) * mult

            while level < cap and xp >= xp_needed(level):
                xp -= xp_needed(level)
                level += 1

        return steps, spent

    def player_train_cost(self, player):
        discount = training_discount(self.facilities["training"])
        return max(1, round(train_cost(player["level"]) * (1 - discount)))

    def _apply_facility_upgrade(self, key, cost):
        """Un nivel más de una instalación, sin mensaje. Compartido por
        la mejora simple y por Max para que los efectos sean idénticos."""

        self.coins -= cost
        self.facilities[key] += 1

        self.bump("facility_upgrades")

        if key == "staff" and self.auto_active():

            # Un nivel más rápido adelanta la próxima fecha automática
            self.auto["next_at"] = min(
                self.auto["next_at"],
                self.last_tick + self.auto_interval()
            )

    def facility_max_plan(self, key):
        """(mejoras, costo) de mejorar al máximo con las monedas
        actuales. Simula sin tocar el estado ni self.rng."""

        level = self.facilities[key]
        top = FACILITIES[key]["max_level"]
        coins = self.coins
        steps = 0
        spent = 0

        while level < top and steps < TRAIN_MAX_STEPS:

            cost = self.facility_price(key, level)

            if coins < cost:
                break

            coins -= cost
            spent += cost
            steps += 1
            level += 1

        return steps, spent

    def upgrade_facility(self, key, times=1):

        if key not in FACILITIES:
            self.add_message("Esa instalación no existe.")
            return False

        spec = FACILITIES[key]
        level = self.facilities[key]

        if level >= spec["max_level"]:
            self.add_message("Ya está al máximo.")
            return False

        if times == "max":

            steps, _ = self.facility_max_plan(key)

            if steps == 0:
                self.add_message("No te alcanzan las monedas.")
                return False

            for _ in range(steps):
                self._apply_facility_upgrade(
                    key, self.facility_price(key, self.facilities[key])
                )

            self.add_message(
                f"Mejoraste {spec['name']} al máximo "
                f"(+{steps} niveles): "
                f"ahora es nivel {self.facilities[key]}."
            )

            return True

        cost = self.facility_price(key, level)

        if self.coins < cost:
            self.add_message("No te alcanzan las monedas.")
            return False

        self._apply_facility_upgrade(key, cost)

        self.add_message(f"Mejoraste {spec['name']} a nivel {level + 1}.")

        return True

    def facility_effect(self, key, level):

        if level == 0:
            return "Sin construir"

        if key == "stadium":
            gain = (
                stadium_income(level, self.division) * self.fans_income_mult()
            )

            return f"+{self.inc(gain):.2f} monedas/s"

        if key == "gym":
            return f"XP idle x{gym_multiplier(level):.2f}"

        if key == "training":
            percent = round(training_discount(level) * 100)
            return f"-{percent}% costo de entrenar"

        if key == "shop":
            return f"-{round(SHOP_COEF * level * 100)}% tiempo de cobro"

        if key == "staff":
            return f"1 partido cada {AUTO_INTERVALS[level] / 60:g} min"

        return (
            f"+{scouting_bonus(level) * 100:.1f}% de chances "
            "de mejores jugadores"
        )

    def facility_view(self, key):

        spec = FACILITIES[key]
        level = self.facilities[key]
        maxed = level >= spec["max_level"]
        max_steps, max_cost = self.facility_max_plan(key)

        return {
            "key": key,
            "name": spec["name"],
            "description": FACILITY_DESCRIPTIONS[key],
            "level": level,
            "max_level": spec["max_level"],
            "maxed": maxed,
            "cost": None if maxed else self.facility_price(key, level),
            "max_steps": max_steps,
            "max_cost": max_cost,
            "effect": self.facility_effect(key, level),
            "next_effect": (
                None if maxed else self.facility_effect(key, level + 1)
            )
        }

    # ======================================================
    # MERCADO
    # ======================================================

    def market_reference_level(self):

        total = sum(p["level"] for p in self.players)

        return max(1, round(total / len(self.players)))

    def taken_real_players(self):
        """Ids de los jugadores reales que ya tenés o que están en el
        mercado o en una búsqueda: cada uno existe una sola vez."""

        taken = set()
        groups = [self.all_players(), self.market]

        for search in self.searches:
            groups.append(search.get("offers") or [])

        for group in groups:
            for person in group:
                if person.get("real_player_id"):
                    taken.add(person["real_player_id"])

        return taken

    def generate_real_player(self, position, offer_id):
        """Sorteo del jugador real para una oferta (sin tocar self.rng)."""

        # Solo donde el mercado ya trae Fenómenos
        if MARKET_ODDS[self.division][-1] <= 0:
            return None

        taken = self.taken_real_players()

        candidates = [
            player for player in REAL_PLAYERS
            if player["position"] == position and player["id"] not in taken
        ]

        if not candidates:
            return None

        roll = private_rng("real", self.era, self.season, offer_id).random()
        accumulated = 0.0

        for player in candidates:

            accumulated += (
                REAL_PLAYER_POOL * player["weight"] / REAL_PLAYER_WEIGHT_TOTAL
            )

            if roll < accumulated:
                return player

        return None

    def make_real_player(self, offer, real):
        """Convierte la oferta recién armada en el jugador real: mismo
        nivel, su talento, país y edad, y precio x3."""

        name = real["name"]
        talent = real["talent"]
        age = roll_age(name, talent, *AGE_MARKET)

        offer.update({
            "name": name,
            "talent": talent,
            "age": age,
            "trait": roll_trait(name, talent, offer["position"]),
            "country": real["country"],
            "price": round(
                player_value(talent, offer["level"])
                * REAL_PLAYER_PRICE_MULT
                * MARKET_AGE_PRICE.get(age, 1.0)
            ),
            "real_player_id": real["id"]
        })

    def generate_offer(self, position=None, rng=None, allow_real=True):
        """Una oferta. Con `rng` propio (las ventanas de pases) no toca
        el del juego."""

        if rng is None:
            rng = self.rng

        if position is None:
            position = FORMATION[rng.randint(0, len(FORMATION) - 1)]

        first = FIRST_NAMES[rng.randint(0, len(FIRST_NAMES) - 1)]
        last = LAST_NAMES[rng.randint(0, len(LAST_NAMES) - 1)]

        roll = min(
            0.999999,
            rng.random() + self.scout_bonus()
        )

        odds = MARKET_ODDS[self.division]

        chosen = max(i for i, chance in enumerate(odds) if chance > 0)
        accumulated = 0

        for index, chance in enumerate(odds):

            accumulated += chance

            if roll < accumulated:
                chosen = index
                break

        low, high = RARITIES[chosen][2], RARITIES[chosen][3]

        talent = low + (high - low) * rng.random()

        level = round(
            self.market_reference_level()
            * (
                MARKET_LEVEL_MIN
                + MARKET_LEVEL_SPREAD * rng.random()
            )
        )

        level = max(1, min(NATURAL_MAX_LEVEL, level))

        name = f"{first} {last}"
        age = roll_age(name, talent, *AGE_MARKET)

        offer = {
            "id": self.next_offer_id,
            "name": name,
            "position": position,
            "talent": talent,
            "level": level,
            "price": round(
                player_value(talent, level)
                * MARKET_AGE_PRICE.get(age, 1.0)
            ),
            "frozen": False,
            "trait": roll_trait(name, talent, position),
            "age": age,
            "country": guess_country(name, None, self.home_country())
        }

        # A veces la oferta es un jugador real (rng propio: el del juego
        # sigue igual que antes)
        real = (
            self.generate_real_player(position, offer["id"])
            if allow_real else None
        )

        if real is not None:
            self.make_real_player(offer, real)

        self.next_offer_id += 1

        return offer

    def refresh_market(self):

        # Los congelados se quedan, en orden, y el resto se renueva. Las
        # ofertas especiales de la ventana de pases siguen hasta que vencen
        kept = [
            o for o in self.market
            if o.get("frozen") and not o.get("special")
        ]
        specials = [o for o in self.market if o.get("special")]

        fresh = [
            self.generate_offer()
            for _ in range(MARKET_SIZE - len(kept))
        ]

        self.market = kept + fresh + specials
        self.market_matches_left = MARKET_REFRESH_MATCHES

    def market_reroll_cost(self):
        return round(market_search_cost(self.division) * MARKET_REROLL_MULT)

    def reroll_market(self):
        """Pagás y la vidriera se renueva ahora (los congelados se
        quedan) y el contador vuelve a empezar."""

        cost = self.market_reroll_cost()

        if self.coins < cost:
            self.add_message(
                f"Te faltan monedas: volver a ojear cuesta ${cost}."
            )
            return False

        normal = [o for o in self.market if not o.get("special")]

        if all(o.get("frozen") for o in normal) and len(
            normal
        ) >= MARKET_SIZE:
            self.add_message("Todos los de la vidriera están congelados.")
            return False

        self.coins -= cost
        self.refresh_market()
        self.add_message(
            "Volviste a ojear el mercado: llegaron jugadores nuevos. "
            f"-${cost}."
        )

        return True

    def frozen_count(self):

        total = sum(1 for o in self.market if o.get("frozen"))

        for search in self.searches:
            total += sum(1 for o in search["offers"] if o.get("frozen"))

        return total

    def set_offer_frozen(self, offer_id, frozen):

        offer = self.find_offer(offer_id)

        if offer is None:
            self.add_message("Esa oferta ya no está.")
            return False

        if bool(offer.get("frozen")) == frozen:
            return True

        if frozen and self.frozen_count() >= MARKET_FREEZE_SLOTS:
            self.add_message("Ya tenés 3 jugadores congelados.")
            return False

        offer["frozen"] = frozen

        if frozen:
            self.add_message(f"Congelaste a {offer['name']}.")
        else:
            self.add_message(f"Descongelaste a {offer['name']}.")

        return True

    def search_cost(self):
        return market_search_cost(self.division)

    def find_search(self, search_id):
        for search in self.searches:
            if search["id"] == search_id:
                return search
        return None

    def find_offer(self, offer_id):

        for offer in self.market:
            if offer["id"] == offer_id:
                return offer

        for search in self.searches:
            for offer in search["offers"]:
                if offer["id"] == offer_id:
                    return offer

        return None

    def remove_offer(self, offer):

        if offer in self.market:
            self.market.remove(offer)
            return

        for search in list(self.searches):

            if offer in search["offers"]:

                search["offers"].remove(offer)

                if not search["offers"]:
                    self.searches.remove(search)

                return

    def start_search(self, position=None, free=False):

        if len(self.searches) >= MARKET_SEARCH_SLOTS:
            self.add_message("Ya tenés 3 búsquedas en marcha.")
            return False

        cost = 0 if free else self.search_cost()

        if self.coins < cost:
            self.add_message("No te alcanzan las monedas.")
            return False

        self.coins -= cost
        self.bump("searches")

        self.searches.append({
            "id": self.next_search_id,
            "position": position,
            "matches_left": MARKET_SEARCH_MATCHES,
            "matches_total": MARKET_SEARCH_MATCHES,
            "done": False,
            "offers": []
        })

        self.next_search_id += 1

        target = "cualquier posición" if position is None else position

        self.add_message(f"Salieron a buscar jugadores ({target}). -${cost}.")

        return True

    def clear_search(self, search_id):

        search = self.find_search(search_id)

        if search is None:
            self.add_message("Esa búsqueda no existe.")
            return False

        if not search["done"]:
            self.add_message("Esa búsqueda todavía no terminó.")
            return False

        if any(o.get("frozen") for o in search["offers"]):
            self.add_message("Descongelá a los jugadores primero.")
            return False

        self.searches.remove(search)

        self.add_message("Descartaste la búsqueda.")

        return True

    def resolve_searches(self):

        resolved = 0

        for search in sorted(self.searches, key=lambda s: s["id"]):

            if search["done"] or search["matches_left"] > 0:
                continue

            if search["position"] is None:
                search["offers"] = [
                    self.generate_offer()
                    for _ in range(MARKET_SEARCH_OFFERS_ANY)
                ]
            else:
                search["offers"] = [
                    self.generate_offer(search["position"])
                    for _ in range(MARKET_SEARCH_OFFERS)
                ]

            search["done"] = True
            resolved += 1

            target = (
                "cualquier posición" if search["position"] is None
                else search["position"]
            )

            self.add_message(
                f"Tu búsqueda ({target}) encontró "
                f"{len(search['offers'])} jugadores."
            )

        return resolved

    def buy_player(self, offer_id, replace_id=None):

        offer = self.find_offer(offer_id)

        if offer is None:
            self.add_message("Esa oferta ya no está.")
            return False

        if len(self.bench) >= BENCH_SIZE:
            self.add_message("El banco está lleno. Vendé un suplente primero.")
            return False

        replace_index = None

        if replace_id is not None:

            for index, starter in enumerate(self.players):
                if starter["id"] == replace_id:
                    replace_index = index

            if replace_index is None:
                self.add_message("Ese jugador no es titular.")
                return False

            if slot_position(self.players[replace_index]) != offer["position"]:
                self.add_message("Tiene que ser de la misma posición.")
                return False

        if self.coins < offer["price"]:
            self.add_message("No te alcanzan las monedas.")
            return False

        self.coins -= offer["price"]

        player = {
            "id": self.next_player_id,
            "name": offer["name"],
            "position": offer["position"],
            "talent": offer["talent"],
            "level": offer["level"],
            "xp": 0.0,
            "income_progress": 0.0,
            "level_cap": start_level_cap(offer, offer["level"]),
            **new_career(
                offer["name"], offer["talent"], offer.get("age", 24),
                self.season, offer.get("trait")
            ),
            **new_player_stats()
        }

        if offer.get("real_player_id"):
            player["country"] = offer["country"]
            player["real_player_id"] = offer["real_player_id"]
            player["retire_age"] = None

        self.next_player_id += 1
        self.remove_offer(offer)

        self.bump("signings")

        if rarity_of(offer["talent"]) == "legend":
            self.bump("legend_signings")

        if player.get("real_player_id") in REAL_PLAYER_BY_ID:
            self.bump("stars_signed")

            if REAL_PLAYER_BY_ID[player["real_player_id"]]["weight"] == 1:
                self.bump("icons_signed")

        if replace_index is None:

            self.bench.append(player)

            self.add_message(
                f"Fichaste a {player['name']} para el banco. "
                f"-${offer['price']}."
            )

        else:

            old = self.players[replace_index]
            old.pop("played_as", None)

            self.players[replace_index] = player
            self.bench.append(old)

            self.add_message(
                f"Fichaste a {player['name']} y {old['name']} "
                f"pasa al banco. -${offer['price']}."
            )

        return True

    def swap_players(self, starter_id, bench_id):

        starter_index = None
        bench_index = None

        for index, player in enumerate(self.players):
            if player["id"] == starter_id:
                starter_index = index

        for index, player in enumerate(self.bench):
            if player["id"] == bench_id:
                bench_index = index

        if starter_index is None or bench_index is None:
            self.add_message("Ese cambio no se puede hacer.")
            return False

        starter = self.players[starter_index]
        substitute = self.bench[bench_index]

        slot = slot_position(starter)

        # V41: sirve alguien de su puesto o con ese puesto secundario
        if substitute["position"] != slot and (
            secondary_position(substitute) != slot
        ):
            self.add_message("Tiene que ser de la misma posición.")
            return False

        if unavailable(substitute):
            self.add_message(
                f"{substitute['name']} no está disponible: "
                f"{unavailable_reason(substitute).lower()}."
            )
            return False

        starter.pop("played_as", None)

        if substitute["position"] != slot:
            substitute["played_as"] = slot
        else:
            substitute.pop("played_as", None)

        self.players[starter_index] = substitute
        self.bench[bench_index] = starter

        self.add_message(
            f"{substitute['name']} entra por {starter['name']}."
        )

        return True

    def sell_player(self, player_id):

        player = self.find_player(player_id)

        if player is None:
            self.add_message("Ese jugador no existe.")
            return False

        if self.is_starter(player_id):
            self.add_message("Solo podés vender suplentes.")
            return False

        if in_special_training(player):
            self.add_message("Está en entrenamiento especial.")
            return False

        value = sell_value(player["talent"], player["level"])

        self.coins += value
        self.bench.remove(player)
        self.drop_bids_for(player["id"])
        self.forget_captain(player["id"])
        self.bump("sales")

        self.add_message(f"Vendiste a {player['name']}. +${value}.")

        return True

    # ======================================================
    # V41: CAPITÁN, QUÍMICA Y DT LEYENDA
    # ======================================================

    def captain_player(self):
        """El capitán si es titular y está disponible (sino None)."""

        if self.captain_id is None:
            return None

        for player in self.players:
            if player["id"] == self.captain_id:
                return None if unavailable(player) else player

        return None

    def forget_captain(self, player_id):
        """Si se va el capitán, el brazalete queda vacante."""

        if self.captain_id == player_id:
            self.captain_id = None

    def set_captain(self, player_id):
        """Elige al capitán (cualquier jugador del plantel). Con None se
        deja el brazalete vacante."""

        if player_id is None:

            if self.captain_id is None:
                return True

            self.captain_id = None
            self.add_message("Te quedaste sin capitán.")

            return True

        player = self.find_player(player_id)

        if player is None:
            self.add_message("Ese jugador no existe.")
            return False

        if self.captain_id == player_id:
            self.add_message(f"{player['name']} ya es el capitán.")
            return True

        self.captain_id = player_id

        self.add_message(
            f"{player['name']} es el nuevo capitán del club."
        )

        return True

    def chemistry_view(self):
        """Química del once actual con lo que la explica."""

        value = chemistry(self.players, self.season)

        tenure = []
        countries = {}

        for player in self.players:

            joined = player.get("joined_season")

            if not isinstance(joined, int) or isinstance(joined, bool):
                joined = self.season

            tenure.append(
                min(CHEMISTRY_SEASON_MAX, max(0, self.season - joined))
            )

            code = player.get("country")

            if isinstance(code, str):
                countries[code] = countries.get(code, 0) + 1

        group_code = None
        group_size = 0

        for code in sorted(countries):
            if countries[code] > group_size:
                group_code = code
                group_size = countries[code]

        return {
            "value": round(value, 4),
            "pct": round(100 * value / CHEMISTRY_CAP, 1)
            if CHEMISTRY_CAP > 0 else 0.0,
            "cap": CHEMISTRY_CAP,
            "bonus_pct": round(100 * value, 2),
            "tenure_mean": round(sum(tenure) / max(1, len(tenure)), 2),
            "tenure_max": CHEMISTRY_SEASON_MAX,
            "group_size": group_size,
            "group_country": group_code,
            "group_country_name": COUNTRY_NAME.get(group_code),
            "group_free": CHEMISTRY_GROUP_FREE
        }

    def coach_factors(self):
        """(ataque, defensa): lo que suma el DT leyenda al equipo. La
        línea que dirige gana COACH_BONUS en sus estadísticas, repartido
        según cuánto pesa esa línea en el ataque y en la defensa."""

        coach = self.legend_coach

        if not coach:
            return 1.0, 1.0

        line = coach.get("position")
        offense = 1.0
        defense = 1.0

        if line in OFFENSE_LINES:
            offense += COACH_BONUS * COACH_OFFENSE_SHARE

        if line in DEFENSE_LINES:
            total = sum(LINE_WEIGHTS[k] for k in DEFENSE_LINES)
            defense += COACH_BONUS * LINE_WEIGHTS[line] / total

        return offense, defense

    def coach_view(self):

        coach = self.legend_coach
        offense, defense = self.coach_factors()

        can_change = (
            coach is None or coach.get("season") != self.season
        )

        return {
            "coach": dict(coach) if coach else None,
            "cost": COACH_GLORY_COST,
            "bonus_pct": round(100 * COACH_BONUS, 1),
            "offense_pct": round(100 * (offense - 1.0), 2),
            "defense_pct": round(100 * (defense - 1.0), 2),
            "can_change": can_change,
            "can_afford": self.gloria >= COACH_GLORY_COST,
            "gloria": self.gloria
        }

    def hire_legend(self, index):
        """Contrata como DT a una leyenda del Salón de la Fama: +2% a las
        estadísticas de su línea. Cuesta Gloria y se cambia una vez por
        temporada."""

        if (
            isinstance(index, bool) or not isinstance(index, int)
            or not 0 <= index < len(self.hall_of_fame)
        ):
            self.add_message("Esa leyenda no está en el Salón.")
            return False

        entry = self.hall_of_fame[index]
        position = entry.get("position")

        if position not in POSITIONS:
            self.add_message("Esa leyenda no está en el Salón.")
            return False

        coach = self.legend_coach

        if coach and coach.get("season") == self.season:
            self.add_message("Ya cambiaste de DT esta temporada.")
            return False

        if (
            coach and coach.get("name") == entry["name"]
            and coach.get("position") == position
        ):
            self.add_message(f"{entry['name']} ya es tu DT.")
            return False

        if self.gloria < COACH_GLORY_COST:
            self.add_message(
                f"Para contratar un DT leyenda necesitás "
                f"{COACH_GLORY_COST} de Gloria."
            )
            return False

        self.gloria -= COACH_GLORY_COST
        self.bump("coaches_hired")

        self.legend_coach = {
            "name": entry["name"],
            "position": position,
            "season": self.season,
            "country": self.ensure_country(entry)
        }

        self.add_message(
            f"{entry['name']} es el nuevo DT leyenda: "
            f"+{round(100 * COACH_BONUS)}% a la línea {position}. "
            f"-{COACH_GLORY_COST} de Gloria."
        )

        return True

    # ======================================================
    # TÁCTICAS
    # ======================================================

    def set_style(self, key):

        if key not in STYLES:
            self.add_message("Ese estilo no existe.")
            return False

        if key == self.style:
            return True

        self.style = key

        self.add_message(f"Ahora jugás {STYLE_NAMES[key].lower()}.")

        return True

    def overall_of(self, player):
        return self.player_stats(player)["overall"]

    def formation_plan(self, key):
        """Qué hay que mover para jugar `key`: (posición que falta, cuántos
        faltan, entran, salen). Entran los mejores del banco y salen los
        peores titulares de cada línea."""

        ins = []
        outs = []

        for position, wanted in zip(POSITIONS[1:], FORMATIONS[key]["slots"]):

            line = [p for p in self.players if slot_position(p) == position]
            diff = wanted - len(line)

            if diff > 0:

                pool = sorted(
                    (p for p in self.bench if p["position"] == position),
                    key=lambda p: (
                        unavailable(p), -self.overall_of(p)
                    )
                )

                if len(pool) < diff:
                    return position, diff - len(pool), None, None

                ins += pool[:diff]

            elif diff < 0:

                outs += sorted(
                    line, key=self.overall_of
                )[:-diff]

        return None, 0, ins, outs

    def rebuild_lineup(self, starters):
        """Titulares en orden de línea (ARQ, DEF, MED, DEL); dentro de cada
        línea quedan como venían y los nuevos van al final."""

        return sorted(
            starters, key=lambda p: POSITIONS.index(slot_position(p))
        )

    def replace_starter(self, index, incoming):
        """Pone a `incoming` (que puede venir del banco) en el puesto
        `index` y devuelve al que salió."""

        outgoing = self.players[index]
        outgoing.pop("played_as", None)

        self.bench = [p for p in self.bench if p is not incoming]
        self.players[index] = incoming

        return outgoing

    def best_bench_for(self, position):

        pool = [p for p in self.bench if p["position"] == position]

        if not pool:
            return None

        ready = [p for p in pool if not unavailable(p)]

        return max(ready or pool, key=self.overall_of)

    def set_formation(self, key):

        if key not in FORMATIONS:
            self.add_message("Esa formación no existe.")
            return False

        if key == self.formation:
            return True

        missing, short, ins, outs = self.formation_plan(key)

        if missing is not None:

            if short == 1:
                self.add_message(
                    f"Te falta un {missing} en el banco para jugar {key}."
                )
            else:
                self.add_message(
                    f"Te faltan {short} {missing} en el banco "
                    f"para jugar {key}."
                )

            return False

        kept = [p for p in self.players if not any(p is o for o in outs)]

        for out in outs:
            out.pop("played_as", None)

        self.players = self.rebuild_lineup(kept + ins)
        self.bench = [
            p for p in self.bench if not any(p is i for i in ins)
        ] + outs
        self.formation = key

        def names(group):
            return " y ".join(p["name"] for p in group)

        self.add_message(
            f"Ahora jugás {key}: "
            f"{'entra' if len(ins) == 1 else 'entran'} {names(ins)}, "
            f"{'sale' if len(outs) == 1 else 'salen'} {names(outs)}."
        )

        return True

    # ======================================================
    # MEJOR EQUIPO (v29)
    # ======================================================

    def lineup_score(self, starters):
        """Fuerza de un once hipotético con la cuenta real del partido
        (forma, entrenamiento especial, rasgo líder, inclinación). Sin
        rng: sirve para comparar alineaciones."""

        saved = self.players
        self.players = starters

        try:
            power = self.team_power()
        finally:
            self.players = saved

        return (
            round(power["strength"], 9),
            round(power["offense"] + power["defense"], 9),
            round(sum(self.overall_of(p) for p in starters), 6)
        )

    def best_xi_plan(self):
        """Mejor once con la formación actual entre los disponibles.
        Devuelve (titulares, suplentes, cambios) sin tocar el juego;
        cambios es una lista de (sale, entra). Cada puesto lo ocupa
        alguien de su posición (los jugadores no se reconvierten);
        mejora por cambios titular-suplente hasta que ninguno suma."""

        starters = list(self.players)
        bench = list(self.bench)

        # V41: cada puesto del once tiene su línea; el suplente entra de
        # su puesto o del secundario (juega con -5% en ese caso)
        slots = [slot_position(p) for p in self.players]
        roles = {id(p): p.get("played_as") for p in self.all_players()}

        def set_role(player, slot):
            if player["position"] == slot:
                player.pop("played_as", None)
            else:
                player["played_as"] = slot

        try:
            score = self.lineup_score(starters)

            improved = True

            while improved:

                improved = False

                for i in range(len(starters)):

                    best = None

                    for j, sub in enumerate(bench):

                        if (
                            sub["position"] != slots[i]
                            and secondary_position(sub) != slots[i]
                        ):
                            continue

                        if unavailable(sub):
                            continue

                        before = sub.get("played_as")
                        set_role(sub, slots[i])

                        trial = list(starters)
                        trial[i] = sub

                        try:
                            trial_score = self.lineup_score(trial)
                        finally:
                            if before is None:
                                sub.pop("played_as", None)
                            else:
                                sub["played_as"] = before

                        key = (trial_score, -sub["id"])

                        if trial_score > score and (
                            best is None or key > best[0]
                        ):
                            best = (key, j, trial_score)

                    if best is not None:
                        _, j, score = best
                        set_role(bench[j], slots[i])
                        starters[i].pop("played_as", None)
                        starters[i], bench[j] = bench[j], starters[i]
                        improved = True

            assigned = {id(p): slots[i] for i, p in enumerate(starters)}
        finally:
            for p in self.all_players():
                if roles[id(p)] is None:
                    p.pop("played_as", None)
                else:
                    p["played_as"] = roles[id(p)]

        # Cambios netos: los que salen y los que entran, por posición
        outs = [p for p in self.players if not any(p is q for q in starters)]
        ins = [p for p in starters if not any(p is q for q in self.players)]
        changes = []

        for out in outs:
            slot = slot_position(out)
            match = next(
                (p for p in ins if assigned[id(p)] == slot), ins[0]
            )
            ins = [p for p in ins if p is not match]
            changes.append((out, match))

        # Mismo once pero en otro orden: no es un cambio
        if not changes:
            starters = list(self.players)
            bench = list(self.bench)

        return starters, bench, changes

    def best_xi_gain(self):
        """Cuánto sube la fuerza si se arma el mejor equipo (0 si ya
        está)."""

        starters, _, changes = self.best_xi_plan()

        if not changes:
            return 0.0

        gain = (
            self.lineup_score(starters)[0]
            - self.lineup_score(self.players)[0]
        )

        return round(max(0.0, gain), 2)

    def pick_best_xi(self):

        starters, bench, changes = self.best_xi_plan()

        if not changes:
            self.add_message("Ya tenés el mejor equipo disponible.")
            return False

        # V41: los que entran juegan de su puesto o del secundario
        slots = [slot_position(p) for p in self.players]

        for index, new in enumerate(starters):

            if new is self.players[index]:
                continue

            if new["position"] == slots[index]:
                new.pop("played_as", None)
            else:
                new["played_as"] = slots[index]

        for old in self.players:
            if not any(old is p for p in starters):
                old.pop("played_as", None)

        self.players = starters
        self.bench = bench

        shown = changes[:3]
        names = ", ".join(
            f"{new['name']} por {old['name']}" for old, new in shown
        )

        if len(changes) > 3:
            names += "..."

        self.add_message(
            f"Armaste el mejor equipo: {len(changes)} "
            f"{'cambio' if len(changes) == 1 else 'cambios'}. {names}."
        )

        return True

    def tactics_view(self):

        formations = []

        for key in FORMATION_ORDER:

            tilt = FORMATIONS[key]["tilt"]
            missing, short, ins, outs = self.formation_plan(key)

            if tilt > 1:
                hint = "Más ataque, menos defensa"
            elif tilt < 1:
                hint = "Más defensa, menos ataque"
            else:
                hint = "Equilibrada"

            formations.append({
                "key": key,
                "slots": list(FORMATIONS[key]["slots"]),
                "tilt": tilt,
                "available": missing is None,
                "missing": missing,
                "missing_count": short,
                "hint": hint
            })

        return {
            "formation": self.formation,
            "style": self.style,
            "formations": formations,
            "styles": [
                {
                    "key": key,
                    "name": STYLE_NAMES[key],
                    "hint": STYLE_HINTS[key]
                }
                for key in STYLE_ORDER
            ]
        }

    def player_view(self, player, is_starter):

        stats = self.player_stats(player)
        level = player["level"]
        talent = player["talent"]
        rarity = rarity_of(talent)
        interval = self.player_income_interval(player, is_starter)
        payout = self.player_income_payout(player)
        cap = player.get("level_cap", NATURAL_MAX_LEVEL)
        trait = player.get("trait")

        age = player.get("age")
        retire_age = player.get("retire_age")

        reason = self.special_training_reason(player)
        max_plan = self.train_max_plan(player)
        estimate = self.special_training_estimate(player)
        performance = self.performance_score(player)

        retires_in = None
        decline = 1.0

        if isinstance(age, int) and not never_retires(player):
            decline = age_factor(age, trait)

            if isinstance(retire_age, int):
                retires_in = retire_age - age

        # V41: "position" es la línea en la que juega hoy; el puesto de
        # siempre y el secundario van aparte
        slot = slot_position(player)
        second = secondary_position(player)

        return {
            "id": player["id"],
            "name": player["name"],
            "position": slot,
            "natural_position": player["position"],
            "position2": second,
            "out_of_position": slot != player["position"],
            "alt_overall": (
                self.player_stats(player, second)["overall"]
                if second is not None and second != slot else None
            ),
            "is_captain": player["id"] == self.captain_id,
            **real_player_fields(player),
            "level": level,
            "xp": round(player["xp"], 3),
            "xp_needed": xp_needed(level),
            "ataque": stats["ataque"],
            "defensa": stats["defensa"],
            "fisico": stats["fisico"],
            "overall": stats["overall"],
            "talent": round(talent, 3),
            "rarity": rarity,
            "rarity_name": (
                "Ídolo eterno" if player.get("eternal")
                else rarity_name(rarity)
            ),
            "value": player_value(talent, level),
            "sell_value": sell_value(talent, level),
            "is_starter": is_starter,
            "form": player_form(player),
            "form_name": FORM_NAMES[player_form(player)],
            "form_factor": FORM_FACTOR[player_form(player)],
            "motivated": bool(player.get("motivated")),
            "can_motivate": (
                player_form(player) == "bad"
                and self.motivations_used < MOTIVATE_PER_MATCH
                and not unavailable(player)
                and not player.get("wants_out")
            ),
            "contract": contract_left(player),
            "wants_out": bool(player.get("wants_out")),
            "renew_cost": (
                self.renew_cost(player) if has_contract(player) else None
            ),
            "can_renew": (
                has_contract(player) and (
                    contract_left(player) <= CONTRACT_LAST_YEAR
                    or bool(player.get("wants_out"))
                )
            ),
            "dream": self.dream_view(player),
            "special_training": max(0, player.get("special_training", 0)),
            "in_special_training": in_special_training(player),
            "injured": max(0, player.get("injured", 0)),
            "suspended": max(0, player.get("suspended", 0)),
            "unavailable": unavailable(player),
            "unavailable_reason": unavailable_reason(player),
            "heal_cost": self.heal_cost(player),
            "can_special_train": reason is None,
            "special_train_cost": self.special_training_cost(player),
            "special_train_reason": reason,
            "special_train_gain_range": estimate,
            "special_train_gain_estimate": estimate,
            "performance_score": round(performance, 3),
            "performance_label": performance_label(performance),
            "age": player.get("age"),
            "trait": trait,
            "trait_name": trait_name(trait),
            "trait_desc": trait_desc(trait),
            "retire_age": player.get("retire_age"),
            "retires_in": retires_in,
            "eternal": bool(player.get("eternal")),
            "never_retires": never_retires(player),
            "age_factor": round(decline, 3),
            "declining": decline < 1.0,
            "joined_season": player.get("joined_season"),
            "titles": player.get("titles", 0),
            "region": player.get("region"),
            "region_name": (
                REGIONS[player["region"]]["name"]
                if player.get("region") in REGIONS else None
            ),
            **country_fields(self.ensure_country(player)),
            "train_cost": self.player_train_cost(player),
            "train_max_steps": max_plan[0],
            "train_max_cost": max_plan[1],
            "train_xp": train_xp(level),
            "max_level": level >= MAX_LEVEL,
            "legend_200": level >= MAX_LEVEL,
            "level_cap": max(level, cap),
            "capped": level >= cap,
            "income_interval": round(interval, 2),
            "income_payout": round(self.inc(payout), 3),
            "income_frac": round(player.get("income_frac", 0.0), 4),
            "income_progress": round(player.get("income_progress", 0.0), 4),
            "income_rate": round(self.inc(payout) / interval, 4),
            "matches": player.get("matches", 0),
            "goals": player.get("goals", 0),
            "season_matches": player.get("season_matches", 0),
            "season_goals": player.get("season_goals", 0),
            "awards": [
                {
                    "key": a["key"],
                    "season": a["season"],
                    "title": AWARD_TITLES.get(a["key"], a["key"])
                }
                for a in player.get("awards", [])
            ]
        }

    def offer_view(self, offer):

        stats = self.player_stats(offer)
        rarity = rarity_of(offer["talent"])

        return {
            "id": offer["id"],
            "name": offer["name"],
            "position": offer["position"],
            "talent": round(offer["talent"], 3),
            "rarity": rarity,
            "rarity_name": rarity_name(rarity),
            "level": offer["level"],
            "level_cap": start_level_cap(offer, offer["level"]),
            "ataque": stats["ataque"],
            "defensa": stats["defensa"],
            "fisico": stats["fisico"],
            "overall": stats["overall"],
            "price": offer["price"],
            "age": offer.get("age"),
            "trait": offer.get("trait"),
            "trait_name": trait_name(offer.get("trait")),
            "trait_desc": trait_desc(offer.get("trait")),
            "income_payout": round(
                self.inc(self.player_income_payout(offer)), 3
            ),
            "income_interval": round(
                income_interval(offer["level"], self.facilities["shop"], True),
                2
            ),
            "frozen": bool(offer.get("frozen")),
            "special": bool(offer.get("special")),
            "list_price": offer.get("list_price", offer["price"]),
            "special_left": offer.get("special_left", 0),
            **real_player_fields(offer),
            **country_fields(self.ensure_country(offer))
        }

    # ======================================================
    # V42: CONTRATOS
    # ======================================================

    def renew_cost(self, player):
        """Lo que cuesta renovar (una sola vez, sin sueldos): según la
        rareza, en unidades de victoria de la división. Los ídolos y las
        estrellas valen como un fenómeno."""

        index = RARITY_INDEX[rarity_of(player["talent"])]

        if never_retires(player):
            index = len(CONTRACT_RENEW_MULT) - 1

        return max(1, round(CONTRACT_RENEW_MULT[index] * self.win_unit()))

    def expiring_players(self):
        """Los que están en su último año (o ya quieren irse), de más a
        menos valiosos."""

        found = [
            p for p in self.all_players()
            if has_contract(p) and (
                contract_left(p) <= CONTRACT_LAST_YEAR or p.get("wants_out")
            )
        ]

        return sorted(
            found, key=lambda p: -player_value(p["talent"], p["level"])
        )

    def extend_contract(self, player):
        """Suma las temporadas de la renovación y lo deja contento."""

        left = contract_left(player)

        player["contract"] = min(CONTRACT_MAX, left + CONTRACT_RENEW_SEASONS)

        if player.pop("wants_out", None):

            if player.get("form") == "bad":
                player.pop("form", None)

            self.bids = [
                b for b in self.bids
                if not (b["player_id"] == player["id"] and b.get("forced"))
            ]

    def renew_contract(self, player_id):

        player = self.find_player(player_id)

        if player is None:
            self.add_message("Ese jugador no existe.")
            return False

        if not has_contract(player):
            self.add_message(f"{player['name']} no necesita contrato.")
            return False

        if (
            contract_left(player) > CONTRACT_LAST_YEAR
            and not player.get("wants_out")
        ):
            self.add_message(f"A {player['name']} todavía le queda contrato.")
            return False

        cost = self.renew_cost(player)

        if self.coins < cost:
            self.add_message("No te alcanzan las monedas.")
            return False

        self.coins -= cost
        self.extend_contract(player)

        self.add_message(
            f"Renovaste a {player['name']} por {CONTRACT_RENEW_SEASONS} "
            f"temporadas. -${cost}."
        )

        return True

    def renew_expiring(self):
        """Renueva a todos los que se pueda, de más a menos valiosos.
        Devuelve cuántos."""

        done = 0

        for player in self.expiring_players():

            if self.renew_cost(player) > self.coins:
                continue

            if self.renew_contract(player["id"]):
                done += 1

        return done

    def process_contracts(self):
        """Fin de temporada: cada contrato pierde un año. A los que se
        vencen los renueva el club solo si el cuerpo técnico está activo (o
        juega solo) y alcanza la plata; si no, quieren irse."""

        if not CONTRACTS_ENABLED:
            return

        automatic = self.auto_playing or self.auto_active()
        expired = []

        for player in self.all_players():

            player["contract"] = max(0, contract_left(player) - 1)

            if player["contract"] == 0:
                expired.append(player)

        renewed = 0
        spent = 0
        leaving = []

        for player in sorted(
            expired, key=lambda p: -player_value(p["talent"], p["level"])
        ):

            cost = self.renew_cost(player)

            if automatic and self.coins >= cost:

                self.coins -= cost
                spent += cost
                renewed += 1
                self.extend_contract(player)

            elif not player.get("wants_out"):
                leaving.append(player)

        if renewed:
            self.add_message(
                f"El club renovó {renewed} "
                f"contrato{'s' if renewed != 1 else ''}. -${spent}."
            )

        for player in leaving:
            self.make_wants_out(player)

    def make_wants_out(self, player):
        """No renovó: quiere irse, juega con mala cara y llega una oferta
        segura por él (nunca se vende solo: la aceptás vos)."""

        player["wants_out"] = True
        player["form"] = "bad"
        player.pop("motivated", None)

        if never_retires(player):
            self.add_message(
                f"¡{player['name']} se quedó sin contrato y quiere irse! "
                "Es parte de la historia del club: renovalo."
            )
        else:
            self.add_message(
                f"{player['name']} no tiene contrato y quiere irse. "
                "Renovalo o escuchá la oferta."
            )

        self.create_wants_out_bid(player)

    def create_wants_out_bid(self, player):
        """Oferta garantizada por su valor completo (no ocupa un lugar de
        las ofertas comunes). Generador propio."""

        self.bids = [b for b in self.bids if b["player_id"] != player["id"]]

        rng = private_rng("outbid", self.season, player["id"], player["name"],
                          self.match_count)

        amount = max(
            round(
                player_value(player["talent"], player["level"])
                * WANTS_OUT_BID_MULT
                * bid_age_factor(player.get("age"))
            ),
            round(
                BID_MIN_OVER_SELL
                * sell_value(player["talent"], player["level"])
            )
        )

        clubs = DIVISION_CLUBS.get(
            max(1, self.division - 1),
            {"prefixes": TEAM_PREFIXES, "places": TEAM_PLACES}
        )

        taken = {t["name"] for t in self.league["teams"]}
        taken.add(self.club_name)
        club = None

        for _ in range(30):

            prefix = clubs["prefixes"][
                rng.randint(0, len(clubs["prefixes"]) - 1)
            ]
            place = clubs["places"][rng.randint(0, len(clubs["places"]) - 1)]
            club = f"{prefix} {place}"

            if club not in taken:
                break

        bid = {
            "id": self.next_bid_id,
            "player_id": player["id"],
            "club": club,
            "amount": amount,
            "matches_left": BID_DEADLINE_MATCHES,
            "forced": True
        }

        self.next_bid_id += 1
        self.bids.append(bid)

        return bid

    def refresh_wants_out_bids(self):
        """A los que no renovaron no les falta oferta."""

        open_ids = {b["player_id"] for b in self.bids}

        for player in self.all_players():
            if player.get("wants_out") and player["id"] not in open_ids:
                self.create_wants_out_bid(player)

    def contracts_view(self):
        return {
            "enabled": bool(CONTRACTS_ENABLED),
            "seasons": CONTRACT_RENEW_SEASONS,
            "last_year": CONTRACT_LAST_YEAR,
            "expiring": [
                {
                    "id": p["id"],
                    "name": p["name"],
                    "position": slot_position(p),
                    "rarity": rarity_of(p["talent"]),
                    "left": contract_left(p),
                    "wants_out": bool(p.get("wants_out")),
                    "cost": self.renew_cost(p),
                    "can_afford": self.coins >= self.renew_cost(p)
                }
                for p in self.expiring_players()
            ]
        }

    # ======================================================
    # V42: CESIONES DE JUVENILES
    # ======================================================

    def youth_loans_active(self):
        return [y for y in self.academy if y.get("loan")]

    def loan_club_name(self, youth):
        """Un club de la división de abajo que se lo lleva a préstamo."""

        rng = private_rng("loanclub", self.season, youth["id"], youth["name"])
        clubs = DIVISION_CLUBS.get(
            min(LOWEST_DIVISION, self.division + 1),
            {"prefixes": TEAM_PREFIXES, "places": TEAM_PLACES}
        )

        prefix = clubs["prefixes"][rng.randint(0, len(clubs["prefixes"]) - 1)]
        place = clubs["places"][rng.randint(0, len(clubs["places"]) - 1)]

        return f"{prefix} {place}"

    def loan_youth(self, youth_id):
        """Cede un juvenil a otro club: 20 partidos afuera, con el doble de
        XP, sin entrenar ni subir al plantel."""

        youth = self.find_youth(youth_id)

        if youth is None:
            self.add_message("Ese juvenil no existe.")
            return False

        if not LOANS_ENABLED:
            self.add_message("Las cesiones están apagadas.")
            return False

        if youth.get("loan"):
            self.add_message(f"{youth['name']} ya está a préstamo.")
            return False

        if youth["age"] < LOAN_MIN_AGE:
            self.add_message(
                f"{youth['name']} es muy chico: se puede ceder desde los "
                f"{LOAN_MIN_AGE}."
            )
            return False

        if len(self.youth_loans_active()) >= LOAN_SLOTS:
            self.add_message(
                f"Solo podés tener {LOAN_SLOTS} juveniles a préstamo."
            )
            return False

        club = self.loan_club_name(youth)

        youth["loan"] = {
            "club": club,
            "matches_left": LOAN_MATCHES,
            "xp_mult": LOAN_XP_MULT
        }

        self.add_message(
            f"{youth['name']} se fue a préstamo a {club} por "
            f"{LOAN_MATCHES} partidos."
        )

        return True

    def return_youth(self, youth, recalled=False):
        """Vuelve de la cesión. Si cumplió los partidos trae un poquito de
        potencial (dentro de lo que le queda por crecer)."""

        youth.pop("loan", None)

        if recalled:
            self.add_message(
                f"Llamaste de vuelta a {youth['name']}. Sin premio."
            )
            return

        step = min(LOAN_TALENT_BONUS, self.youth_talent_room(youth))

        if step > 1e-9:

            youth["talent"] = round(youth["talent"] + step, 6)
            youth["trained_talent"] = round(
                youth.get("trained_talent", 0.0) + step, 6
            )

            self.add_message(
                f"{youth['name']} volvió del préstamo con rodaje: "
                f"+{step * 100:.1f}% potencial."
            )

        else:
            self.add_message(f"{youth['name']} volvió del préstamo.")

    def recall_youth(self, youth_id):

        youth = self.find_youth(youth_id)

        if youth is None:
            self.add_message("Ese juvenil no existe.")
            return False

        if not youth.get("loan"):
            self.add_message(f"{youth['name']} no está a préstamo.")
            return False

        self.return_youth(youth, recalled=True)

        return True

    def update_youth_loans(self):
        """Después de cada partido tuyo: un partido menos afuera."""

        for youth in list(self.academy):

            loan = youth.get("loan")

            if not loan:
                continue

            loan["matches_left"] -= 1

            if loan["matches_left"] <= 0:
                self.return_youth(youth)

    # ======================================================
    # V42: SUEÑOS
    # ======================================================

    def feed_dream(self, kind, players, amount=1):
        """Suma progreso a los sueños de esa clase y cumple los que
        llegan a la meta."""

        if not DREAMS_ENABLED:
            return

        for player in players:

            dream = player.get("dream")

            if (
                not isinstance(dream, dict) or dream.get("done")
                or dream.get("key") != kind
            ):
                continue

            dream["progress"] = min(
                dream["target"], dream["progress"] + amount
            )

            if dream["progress"] >= dream["target"]:
                self.fulfill_dream(player)

    def fulfill_dream(self, player):
        """Sueño cumplido: +5 de techo y a jugar con alegría."""

        dream = player["dream"]
        dream["done"] = True
        dream["progress"] = dream["target"]

        cap = player.get("level_cap", NATURAL_MAX_LEVEL)
        player["level_cap"] = min(MAX_LEVEL, cap + DREAM_CAP_BONUS)

        if not player.get("wants_out"):
            player["form"] = "good"

        wish = DREAM_KINDS[dream["key"]][0].lower()

        self.add_message(
            f"¡{player['name']} cumplió su sueño ({wish})! "
            f"Su techo sube a Nv {player['level_cap']}."
        )

    def dream_view(self, player):

        dream = player.get("dream")

        if not isinstance(dream, dict) or dream.get("key") not in DREAM_KINDS:
            return None

        return {
            "key": dream["key"],
            "text": DREAM_KINDS[dream["key"]][0],
            "target": dream["target"],
            "progress": dream["progress"],
            "done": bool(dream.get("done")),
            "bonus": DREAM_CAP_BONUS
        }

    # ======================================================
    # V42: HINCHADA Y DIRECTIVA
    # ======================================================

    def fans_income_mult(self):
        if not FANS_ENABLED:
            return 1.0

        return 1.0 + FANS_INCOME_SPAN * (self.fans - FANS_START) / 100

    def fans_attack_mult(self):
        if not FANS_ENABLED:
            return 1.0

        return 1.0 + FANS_ATTACK * (self.fans - FANS_START) / FANS_START

    def change_fans(self, delta):
        if FANS_ENABLED:
            self.fans = max(0, min(100, self.fans + delta))

    def update_fans(self, outcome, classic):
        """Después de cada partido tuyo: la hinchada sube con las victorias
        y baja con las derrotas (el clásico pesa más)."""

        if outcome == "win":
            self.change_fans(FANS_CLASSIC_WIN if classic else FANS_WIN)
        elif outcome == "loss":
            self.change_fans(FANS_CLASSIC_LOSS if classic else FANS_LOSS)

    def drift_fans(self):
        """Al empezar la temporada la hinchada vuelve a medias a 50."""

        gap = self.fans - FANS_START

        self.fans = FANS_START + int(round(gap * FANS_DRIFT))

    def fans_view(self):
        return {
            "enabled": bool(FANS_ENABLED),
            "value": self.fans,
            "label": fans_label(self.fans),
            "income_pct": round(100 * (self.fans_income_mult() - 1), 1),
            "attack_pct": round(100 * (self.fans_attack_mult() - 1), 1)
        }

    def board_target(self):
        """La posición que pide la directiva: la de la temporada pasada
        mejorada en uno (o la que corresponde si cambiaste de categoría)."""

        last = self.history[-1] if self.history else None

        if (
            last is None or last.get("era") != self.era
            or last.get("season") != self.season - 1
        ):
            return BOARD_FIRST_TARGET

        if last["division"] > self.division:
            return LEAGUE_SIZE - RELEGATION_SLOTS

        if last["division"] < self.division:
            return BOARD_RELEGATED_TARGET

        target = max(PROMOTION_SLOTS, last["position"] - 1)

        return min(BOARD_MAX_TARGET, target)

    def set_board_goal(self):

        if not BOARD_ENABLED:
            self.board = None
            return

        self.board = {
            "season": self.season,
            "target_position": self.board_target(),
            "reward": round(BOARD_REWARD_W * self.win_unit()),
            "met": None
        }

    def board_view(self):

        board = self.board

        if board is None or board["season"] != self.season:
            return None

        position = None

        if self.league is not None:
            position = self.player_position()

        return {
            "target": board["target_position"],
            "reward": self.inc(board["reward"]),
            "penalty_pct": round(100 * BOARD_PENALTY),
            "met": board["met"],
            "position": position,
            "on_track": (
                position is not None and position <= board["target_position"]
            )
        }

    def settle_board(self, position):
        """Fin de temporada: cumplió o no la directiva (None sin objetivo)."""

        board = self.board

        if (
            not BOARD_ENABLED or board is None
            or board["season"] != self.season or board["met"] is not None
        ):
            return None

        board["met"] = position <= board["target_position"]

        return board

    # ======================================================
    # CANTERA
    # ======================================================

    def academy_level_cap(self):

        return max(
            ACADEMY_MIN_CAP,
            round(ACADEMY_CAP_RATIO * self.market_reference_level())
        )

    def youth_xp_rate(self, youth):

        rate = (
            self.xp_rate()
            * ACADEMY_XP_MULT
            * REGIONS[youth["region"]]["xp"]
        )

        # V42: a préstamo juega y rinde el doble
        loan = youth.get("loan")

        if loan:
            rate *= loan["xp_mult"]

        return rate

    def academy_grow(self, counted):

        cap = self.academy_level_cap()

        for youth in self.academy:

            if youth["level"] >= cap:
                youth["xp"] = 0.0
                continue

            rate = self.youth_xp_rate(youth)

            if youth.get("trait") == "pibe":
                rate *= TRAIT_XP_MULT

            youth["xp"] += counted * rate

            while (
                youth["level"] < cap
                and youth["xp"] >= xp_needed(youth["level"])
            ):
                youth["xp"] -= xp_needed(youth["level"])
                youth["level"] += 1

            if youth["level"] >= cap:
                youth["xp"] = 0.0

    # ======================================================
    # ENTRENAR JUVENILES
    # ======================================================

    def youth_train_cost(self, youth):
        discount = training_discount(self.facilities["training"])
        return max(1, round(
            YOUTH_TRAIN_COST_MULT * train_cost(youth["level"])
            * (1 - discount)
        ))

    def youth_train_step(self, youth):
        """Aplica un entrenamiento (sin cobrar) a un juvenil. Devuelve
        (xp, talento) ganados. No usa rng."""

        xp_gain = 0
        cap = self.academy_level_cap()

        if youth["level"] < cap:
            amount = train_xp(youth["level"])
            if youth.get("trait") == "pibe":
                amount *= TRAIT_XP_MULT
            xp_gain = amount
            youth["xp"] += amount
            while (
                youth["level"] < cap
                and youth["xp"] >= xp_needed(youth["level"])
            ):
                youth["xp"] -= xp_needed(youth["level"])
                youth["level"] += 1
            if youth["level"] >= cap:
                youth["xp"] = 0.0

        step = min(YOUTH_TRAIN_TALENT_STEP, self.youth_talent_room(youth))
        talent_gain = 0.0

        if step > 1e-9:
            youth["talent"] = round(youth["talent"] + step, 6)
            youth["trained_talent"] = round(
                youth.get("trained_talent", 0.0) + step, 6
            )
            talent_gain = step

        return xp_gain, talent_gain

    def youth_max_plan(self, youth):
        """(entrenamientos, costo) de entrenar al máximo con las monedas
        actuales, simulado sobre una copia."""

        sim = copy.deepcopy(youth)
        coins = self.coins
        steps = 0
        spent = 0

        while steps < TRAIN_MAX_STEPS and self.youth_can_improve(sim):
            cost = self.youth_train_cost(sim)

            if coins < cost:
                break

            coins -= cost
            spent += cost
            steps += 1
            self.youth_train_step(sim)

        return steps, spent

    def youth_talent_room(self, youth):
        """Cuánto talento más se le puede entrenar en la cantera."""

        lifetime = YOUTH_TRAIN_TALENT_MAX - youth.get("trained_talent", 0.0)
        ceiling = RARITIES[-1][3] - youth["talent"]

        return max(0.0, min(lifetime, ceiling))

    def youth_can_improve(self, youth):
        return not youth.get("loan") and (
            youth["level"] < self.academy_level_cap()
            or self.youth_talent_room(youth) > 1e-9
        )

    def train_youth(self, youth_id, times=1):
        """Entrena un juvenil con monedas: XP hasta el tope de la cantera
        y un poco de talento. No usa rng. Devuelve (ok, mensaje)."""

        youth = self.find_youth(youth_id)

        if youth is None:
            message = "Ese juvenil no existe."
            self.add_message(message)
            return False, message

        if youth.get("loan"):
            message = (
                f"{youth['name']} está a préstamo: no puede entrenar acá."
            )
            self.add_message(message)
            return False, message

        done = 0
        xp_total = 0
        talent_total = 0.0
        broke = False
        rarity_before = rarity_of(youth["talent"])

        steps = TRAIN_MAX_STEPS if times == "max" else times

        for _ in range(steps):

            if not self.youth_can_improve(youth):
                break

            cost = self.youth_train_cost(youth)

            if self.coins < cost:
                broke = True
                break

            self.coins -= cost
            done += 1

            xp, talent = self.youth_train_step(youth)
            xp_total += xp
            talent_total += talent

        self.bump("trainings", done)

        if done == 0:

            if broke:
                message = "No te alcanzan las monedas."
            else:
                message = (
                    "Ya no puede mejorar en la cantera: "
                    "subilo al plantel."
                )

            self.add_message(message)
            return False, message

        message = f"Entrenaste a {youth['name']} ({done}x)."

        if xp_total:
            message += f" +{round(xp_total)} XP."

        if talent_total > 1e-9:
            message += f" +{talent_total * 100:.1f}% potencial."

        rarity_after = rarity_of(youth["talent"])

        if rarity_after != rarity_before:
            message += f" ¡Subió a {rarity_name(rarity_after)}!"

        self.add_message(message)

        return True, message

    def find_youth(self, youth_id):
        for youth in self.academy:
            if youth["id"] == youth_id:
                return youth
        return None

    def send_scout(self, region, position=None):

        if len(self.missions) >= SCOUT_SLOTS:
            self.add_message("No tenés ojeadores libres.")
            return False

        cost = scout_cost(self.division, region)

        if self.coins < cost:
            self.add_message("No te alcanzan las monedas.")
            return False

        self.coins -= cost
        self.bump("scouts_sent")

        matches = scout_matches(region, self.facilities["scouting"])

        self.missions.append({
            "id": self.next_mission_id,
            "region": region,
            "position": position,
            "matches_left": matches,
            "matches_total": matches,
            "cost": cost,
            "youth": None
        })

        self.next_mission_id += 1

        self.add_message(
            f"Mandaste un ojeador a {REGIONS[region]['name']}. -${cost}."
        )

        return True

    def generate_youth(self, mission, rng=None, penalty=0.0):

        if rng is None:
            rng = self.rng

        region = REGIONS[mission["region"]]
        names = REGION_NAMES[mission["region"]]

        position = mission["position"]

        if position is None:

            weights = region["weights"]
            roll = rng.random() * sum(weights)
            accumulated = 0
            position = POSITIONS[-1]

            for index, weight in enumerate(weights):

                accumulated += weight

                if roll < accumulated:
                    position = POSITIONS[index]
                    break

        first = names["first"][rng.randint(0, len(names["first"]) - 1)]
        last = names["last"][rng.randint(0, len(names["last"]) - 1)]

        age = rng.randint(region["age_min"], 18)

        bonus = (
            self.scout_bonus()
            + region["talent"]
            + region["position_talent"][position]
            + YOUTH_AGE_BONUS[age]
        )

        if mission["position"] is None:
            bonus += SCOUT_ANY_BONUS

        bonus -= penalty

        roll = max(0.0, min(0.999999, rng.random() + bonus))

        odds = YOUTH_ODDS[self.division]

        chosen = max(i for i, chance in enumerate(odds) if chance > 0)
        accumulated = 0

        for index, chance in enumerate(odds):

            accumulated += chance

            if roll < accumulated:
                chosen = index
                break

        low, high = RARITIES[chosen][2], RARITIES[chosen][3]

        talent = low + (high - low) * rng.random()

        level = round(
            self.market_reference_level()
            * (YOUTH_AGE_LEVEL[age] + region["level"])
        )
        level = max(1, min(self.academy_level_cap(), level))

        youth = {
            "id": self.next_player_id,
            "name": f"{first} {last}",
            "position": position,
            "talent": talent,
            "level": level,
            "xp": 0.0,
            "age": age,
            "region": mission["region"],
            "cost": mission["cost"],
            "trait": roll_trait(f"{first} {last}", talent, position),
            "country": guess_country(
                f"{first} {last}", mission["region"], self.home_country()
            )
        }

        self.next_player_id += 1

        return youth

    def resolve_missions(self):

        arrived = []

        for mission in sorted(self.missions, key=lambda m: m["id"]):

            if mission["youth"] is not None or mission["matches_left"] > 0:
                continue

            # El primero sale exactamente igual que siempre (self.rng)
            youth = self.generate_youth(mission)

            mission["youth"] = youth
            mission["waiting"] = []

            # La cantidad y los extras usan un rng propio
            count = roll_scout_count(
                scout_count_odds(self.facilities["scouting"]),
                private_rng(
                    "scoutcount", mission["id"], self.season,
                    self.match_count, mission["region"]
                )
            )

            for extra in range(1, count):

                mission["waiting"].append(self.generate_youth(
                    mission,
                    private_rng(
                        "scoutextra", mission["id"], self.season,
                        self.match_count, extra
                    ),
                    EXTRA_YOUTH_PENALTY
                ))

            arrived.append(mission)
            self.bump("youths_scouted", count)

            region_name = REGIONS[mission["region"]]["name"]

            if count == 1:

                self.add_message(
                    f"Volvió tu ojeador de {region_name} "
                    f"con {youth['name']} ({youth['position']}, "
                    f"{youth['age']} años, "
                    f"{rarity_name(rarity_of(youth['talent']))})."
                )

            else:

                self.add_message(
                    f"Volvió tu ojeador de {region_name} "
                    f"con {count} juveniles."
                )

        return arrived

    def pending_youths(self):
        """Juveniles que trajeron los ojeadores y todavía no entraron."""

        youths = []

        for mission in self.missions:

            if mission.get("youth"):
                youths.append(mission["youth"])

            youths += mission.get("waiting") or []

        return youths

    def settle_academy(self):

        for mission in list(self.missions):

            while (
                mission["youth"] is not None
                and len(self.academy) < ACADEMY_SIZE
            ):

                self.academy.append(mission["youth"])

                waiting = mission.get("waiting") or []

                mission["youth"] = waiting.pop(0) if waiting else None

            if mission["youth"] is None and mission["matches_left"] <= 0:
                self.missions.remove(mission)

    def promote_youth(self, youth_id, replace_id=None):

        youth = self.find_youth(youth_id)

        if youth is None:
            self.add_message("Ese juvenil no existe.")
            return False

        if youth.get("loan"):
            self.add_message(
                f"{youth['name']} está a préstamo: llamalo de vuelta primero."
            )
            return False

        if len(self.bench) >= BENCH_SIZE:
            self.add_message("El banco está lleno. Vendé un suplente primero.")
            return False

        replace_index = None

        if replace_id is not None:

            for index, starter in enumerate(self.players):
                if starter["id"] == replace_id:
                    replace_index = index

            if replace_index is None:
                self.add_message("Ese jugador no es titular.")
                return False

            if slot_position(self.players[replace_index]) != youth["position"]:
                self.add_message("Tiene que ser de la misma posición.")
                return False

        fee = promote_cost(youth["talent"], youth["level"])

        if self.coins < fee:
            self.add_message("No te alcanzan las monedas.")
            return False

        self.coins -= fee

        player = {
            "id": youth["id"],
            "name": youth["name"],
            "position": youth["position"],
            "talent": youth["talent"],
            "level": youth["level"],
            "xp": youth["xp"],
            "income_progress": 0.0,
            "age": youth["age"],
            "region": youth["region"],
            "level_cap": level_cap_for(youth["talent"], youth["level"]),
            **new_career(
                youth["name"], youth["talent"], youth["age"],
                self.season, youth.get("trait")
            ),
            **new_player_stats()
        }

        # V42: el canterano sube con un sueño
        if DREAMS_ENABLED:
            player["dream"] = pick_dream(player)

        self.academy.remove(youth)

        self.bump("youth_promotions")

        if rarity_of(youth["talent"]) == "legend":
            self.bump("legend_signings")

        if replace_index is None:

            self.bench.append(player)

            self.add_message(
                f"{player['name']} firmó su primer contrato y va al banco. "
                f"-${fee}."
            )

        else:

            old = self.players[replace_index]
            old.pop("played_as", None)

            self.players[replace_index] = player
            self.bench.append(old)

            self.add_message(
                f"{player['name']} firmó su primer contrato y {old['name']} "
                f"pasa al banco. -${fee}."
            )

        self.settle_academy()

        return True

    def sell_youth(self, youth_id):

        youth = self.find_youth(youth_id)

        if youth is None:
            self.add_message("Ese juvenil no existe.")
            return False

        if youth.get("loan"):
            self.add_message(
                f"{youth['name']} está a préstamo: llamalo de vuelta primero."
            )
            return False

        value = youth_sell_value(youth["cost"], youth["talent"])

        self.coins += value
        self.academy.remove(youth)

        self.add_message(f"Vendiste a {youth['name']}. +${value}.")

        self.settle_academy()

        return True

    def youth_view(self, youth):

        stats = self.player_stats(youth)
        level = youth["level"]
        talent = youth["talent"]
        rarity = rarity_of(talent)
        capped = level >= self.academy_level_cap()
        full_level = max(level, self.academy_level_cap())
        youth_plan = self.youth_max_plan(youth)

        return {
            "id": youth["id"],
            "name": youth["name"],
            "position": youth["position"],
            "age": youth["age"],
            "trait": youth.get("trait"),
            "trait_name": trait_name(youth.get("trait")),
            "trait_desc": trait_desc(youth.get("trait")),
            "region": youth["region"],
            "region_name": REGIONS[youth["region"]]["name"],
            **country_fields(self.ensure_country(youth)),
            "level": level,
            "xp": round(youth["xp"], 3),
            "xp_needed": xp_needed(level),
            "xp_per_sec": 0 if capped else round(self.youth_xp_rate(youth), 4),
            "capped": capped,
            "promote_level_cap": level_cap_for(talent, level),
            "promote_level_cap_full": level_cap_for(talent, full_level),
            "train_cost": self.youth_train_cost(youth),
            "train_cost_10": 10 * self.youth_train_cost(youth),
            "train_max_steps": youth_plan[0],
            "train_max_cost": youth_plan[1],
            "trained_talent": round(youth.get("trained_talent", 0.0), 4),
            "talent_room": round(self.youth_talent_room(youth), 4),
            "talent_max_train": YOUTH_TRAIN_TALENT_MAX,
            "can_train": self.youth_can_improve(youth),
            "loan": copy.deepcopy(youth.get("loan")),
            "can_loan": (
                bool(LOANS_ENABLED) and not youth.get("loan")
                and youth["age"] >= LOAN_MIN_AGE
                and len(self.youth_loans_active()) < LOAN_SLOTS
            ),
            "talent": round(talent, 3),
            "rarity": rarity,
            "rarity_name": rarity_name(rarity),
            "ataque": stats["ataque"],
            "defensa": stats["defensa"],
            "fisico": stats["fisico"],
            "overall": stats["overall"],
            "value": player_value(talent, level),
            "promote_cost": promote_cost(talent, level),
            "sell_value": youth_sell_value(youth["cost"], talent)
        }

    def mission_view(self, mission):

        waiting = mission["youth"] is not None

        return {
            "id": mission["id"],
            "region": mission["region"],
            "region_name": REGIONS[mission["region"]]["name"],
            "position": mission["position"],
            "status": "waiting" if waiting else "traveling",
            "matches_left": mission["matches_left"],
            "matches_total": mission["matches_total"],
            "cost": mission["cost"],
            "youth": self.youth_view(mission["youth"]) if waiting else None,
            "waiting_count": (
                1 + len(mission.get("waiting") or []) if waiting else 0
            )
        }

    def search_view(self, search):

        return {
            "id": search["id"],
            "position": search["position"],
            "status": "done" if search["done"] else "searching",
            "matches_left": search["matches_left"],
            "matches_total": search["matches_total"],
            "offers": [self.offer_view(o) for o in search["offers"]]
        }

    def region_view(self, key):

        region = REGIONS[key]

        return {
            "key": key,
            "name": region["name"],
            "tagline": region["tagline"],
            "cost": scout_cost(self.division, key),
            "matches": scout_matches(key, self.facilities["scouting"]),
            "talent": region["talent"],
            "level": region["level"],
            "xp": region["xp"],
            "style": list(region["style"]),
            "weights": list(region["weights"]),
            "position_talent": dict(region["position_talent"]),
            "specialties": [
                p for p in POSITIONS
                if region["position_talent"][p] >= SPECIALTY_MIN
            ],
            "weak": [
                p for p in POSITIONS if region["position_talent"][p] < 0
            ],
            "age_min": region["age_min"]
        }

    # ======================================================
    # IDENTIDAD DEL CLUB
    # ======================================================

    def customize_club(self, data):

        if not isinstance(data, dict):
            return False, "No se recibieron datos."

        changes = {}
        name = None

        if "name" in data:

            name = clean_club_text(data["name"], CLUB_NAME_MAX)

            if not name:
                return False, (
                    f"El nombre del club debe tener entre 1 y "
                    f"{CLUB_NAME_MAX} letras."
                )

            if name.lower() == self.classic["name"].lower():
                return False, "Ese es el nombre de tu clásico rival."

            rivals = [
                t["name"].lower() for t in self.league["teams"]
                if not t["is_player"]
            ]

            if name.lower() in rivals:
                return False, "Ya hay un club con ese nombre en tu liga."

        if "short" in data:

            short = clean_club_text(data["short"], CLUB_SHORT_MAX)

            if short is None or not (short == "" or short.isalnum()):
                return False, (
                    f"Las iniciales son hasta {CLUB_SHORT_MAX} letras "
                    "o números."
                )

            changes["short"] = short.upper()

        if "nickname" in data:

            nickname = clean_club_text(data["nickname"], CLUB_NICKNAME_MAX)

            if nickname is None:
                return False, (
                    f"El apodo puede tener hasta {CLUB_NICKNAME_MAX} letras."
                )

            changes["nickname"] = nickname

        if "stadium" in data:

            stadium = clean_club_text(data["stadium"], CLUB_STADIUM_MAX)

            if stadium is None:
                return False, (
                    f"El estadio puede tener hasta {CLUB_STADIUM_MAX} letras."
                )

            changes["stadium"] = stadium

        if "country" in data:

            country = data["country"]

            if not isinstance(country, str) or country not in COUNTRY_CODES:
                return False, "Elegí un país de la lista."

            changes["country"] = country

        if "crest" in data:

            if data["crest"] is None:

                changes["crest"] = None

            else:

                crest = clean_crest(data["crest"])

                if crest is None:
                    return False, "El escudo tiene datos inválidos."

                changes["crest"] = crest

        if "kit" in data:

            if data["kit"] is None:

                changes["kit"] = None

            else:

                kit = clean_kit(data["kit"])

                if kit is None:
                    return False, "Las camisetas tienen datos inválidos."

                changes["kit"] = kit

        if changes.get("kit") is None and "kit" in changes:
            self.club.pop("kit", None)
            del changes["kit"]

        self.club.update(changes)

        if name is not None and name != self.club_name:
            self.rename_club(name)

        self.add_message("Guardaste la identidad del club.")

        return True, "Guardaste la identidad del club."

    def rename_club(self, name):

        old = self.club_name

        state = replace_name(copy.deepcopy(self.to_dict()), old, name)

        state["club_name"] = name

        rebuilt = Game.from_dict(state, rng=self.rng)

        self.__dict__.update(rebuilt.__dict__)

    # ======================================================
    # LIGA
    # ======================================================

    def start_season(self):

        # V42: la hinchada se enfría y la directiva fija el objetivo
        self.drift_fans()
        self.set_board_goal()

        clubs = DIVISION_CLUBS.get(
            self.division,
            {"prefixes": TEAM_PREFIXES, "places": TEAM_PLACES}
        )
        prefixes = clubs["prefixes"]
        places = list(clubs["places"])

        country = self.club["country"]

        # Un clásico nuevo sale de la primera división de tu país
        new_classic_name = None

        if self.classic is None or self.classic_is_unplayed_real():
            new_classic_name = self.pick_real_classic(country)

            if new_classic_name is not None:
                self.classic = None

        real = self.real_rival_pool(country, new_classic_name)

        teams = [
            new_team_record(0, self.club_name, True)
        ]

        base = base_strength(self.division, self.top_seasons)

        for i in range(RIVAL_COUNT):

            strength = (
                base
                * (
                    RIVAL_SPREAD_MIN
                    + (RIVAL_SPREAD_MAX - RIVAL_SPREAD_MIN)
                    * i / (RIVAL_COUNT - 1)
                )
                * (0.95 + 0.10 * self.rng.random())
            )

            offense = strength * (0.92 + 0.16 * self.rng.random())
            defense = strength * (0.92 + 0.16 * self.rng.random())

            prefix = prefixes[
                self.rng.randint(0, len(prefixes) - 1)
            ]

            if real:
                rival_name = real.pop(self.rng.randint(0, len(real) - 1))
            else:
                place = places.pop(self.rng.randint(0, len(places) - 1))
                rival_name = f"{prefix} {place}"

            if rival_name.lower() == self.club_name.lower():
                rival_name += " II"

            teams.append(new_team_record(
                i + 1,
                rival_name,
                False,
                strength,
                offense,
                defense
            ))

        # Sin rng: el clásico y las figuras no alteran los sorteos
        if new_classic_name is not None:
            teams[CLASSIC_SLOT]["name"] = new_classic_name

        self.assign_classic(teams)

        for team in teams[1:]:
            team["scorers"] = rival_figures(
                self.season, self.division, team["id"], team["name"]
            )

        for team in teams:
            team["country"] = self.country_of(team, country, self.division)

        # V43: los rivales de primera vienen reforzados (después de todos
        # los sorteos)
        self.apply_rival_boosts(teams)

        fixture = generate_fixture([t["id"] for t in teams])

        self.league = {
            "teams": teams,
            "fixture": [[list(pair) for pair in r] for r in fixture],
            "round": 0,
            "finished": False,
            "scorers": {},
            "country": country
        }

        # Nombre de la categoría según el país de esta temporada
        if real is not None:
            labels = self.tier_labels(country, self.division)

            if labels is not None:
                self.league["tier_name"] = labels[0]
                self.league["label"] = labels[1]
                self.league["label_division"] = self.division

        self.start_cup()
        self.start_tournaments()
        self.start_confines()

    def country_of(self, team, league_country, division):
        """País de un equipo: el guardado o, en partidas viejas, el
        calculado (sin escribir nada ni tocar el rng)."""

        if team["is_player"]:
            return self.club["country"]

        if team.get("country"):
            return team["country"]

        return team_country(team["name"], league_country, division)

    def classic_is_unplayed_real(self):
        """True si el clásico es un club real que todavía no jugaste: al
        cambiar de país se puede volver a elegir."""

        classic = self.classic

        return bool(
            classic
            and classic["played"] == 0
            and not classic["history"]
            and any(
                classic["name"] in tiers[5]["clubs"]
                for tiers in NATIONAL_LEAGUES.values() if 5 in tiers
            )
        )

    def pick_real_classic(self, country):
        """El clásico de un juego nuevo: un club de la primera división de
        tu país (sin tocar self.rng). None si el país no tiene datos."""

        tier = national_tier(country, 5)

        if tier is None:
            return None

        options = [
            name for name in tier["clubs"]
            if name.lower() != self.club_name.lower()
        ]

        return private_rng("clasico", self.club_name).choice(options)

    def real_rival_pool(self, country, classic_name):
        """Los clubes reales de esta división (o None si el país no tiene
        datos para ella), sin tu club ni el clásico y completados con
        nombres generados si faltan."""

        pool = club_pool(country, self.division)

        if pool is None:
            return None

        banned = {self.club_name.lower()}

        if classic_name is not None:
            banned.add(classic_name.lower())

        if self.classic is not None:
            banned.add(self.classic["name"].lower())

        pool = [name for name in pool if name.lower() not in banned]

        clubs = DIVISION_CLUBS.get(
            self.division,
            {"prefixes": TEAM_PREFIXES, "places": TEAM_PLACES}
        )

        for prefix in clubs["prefixes"]:
            for place in clubs["places"]:

                if len(pool) >= RIVAL_COUNT:
                    return pool

                name = f"{prefix} {place}"

                if name.lower() not in banned and name not in pool:
                    pool.append(name)

        return pool

    def tier_labels(self, country, division):
        """(nombre de la categoría, nombre con el lugar) o None."""

        name = next(
            (c[1] for c in COUNTRIES if c[0] == country), country
        )

        return tier_label(country, name, division, DIVISION_NAMES[division])

    def tier_name(self, division=None):
        """El nombre de la categoría sin lugar (¡Campeones de la ...!)."""

        division = self.division if division is None else division

        league = self.league or {}

        if (
            league.get("label_division") == division
            and league.get("tier_name")
        ):
            return league["tier_name"]

        return DIVISION_NAMES[division]

    def division_label(self):
        """El nombre de tu categoría tal como se juega esta temporada."""

        league = self.league or {}

        if (
            league.get("label_division") == self.division
            and league.get("label")
        ):
            return league["label"]

        return DIVISION_NAMES[self.division]

    def assign_classic(self, teams):
        """Marca al clásico rival entre los equipos de la temporada: el
        primero lo elige por fuerza (puesto 4 de los 7) y después te sigue
        de categoría con el mismo nombre."""

        if self.classic is None:

            chosen = teams[CLASSIC_SLOT]
            self.classic = new_classic(chosen["name"])

        else:

            name = self.classic["name"]

            chosen = next(
                (t for t in teams if not t["is_player"] and t["name"] == name),
                None
            )

            if chosen is None:
                chosen = teams[CLASSIC_SLOT]
                chosen["name"] = name

        chosen["classic"] = True

    def team_by_id(self, team_id, cup=None):
        """Un equipo de la liga o, si se pasa una copa con equipos propios
        (los Confines), de esa copa."""

        teams = self.league["teams"]

        if cup is not None and cup.get("teams"):
            teams = cup["teams"]

        for team in teams:
            if team["id"] == team_id:
                return team
        return None

    def team_rating(self, team):

        if team["is_player"]:
            return self.team_power()

        return {
            "offense": team["offense"],
            "defense": team["defense"],
            "strength": team["strength"]
        }

    def standings(self):

        ordered = sorted(
            self.league["teams"],
            key=lambda t: (
                -t["pts"],
                -(t["gf"] - t["gc"]),
                -t["gf"],
                t["name"]
            )
        )

        rows = []

        for index, team in enumerate(ordered):

            if team["is_player"]:
                strength = self.team_power()["strength"]
            else:
                strength = team["strength"]

            rows.append({
                "pos": index + 1,
                "id": team["id"],
                "name": team["name"],
                "is_player": team["is_player"],
                "strength": round(strength, 1),
                "pj": team["pj"],
                "g": team["g"],
                "e": team["e"],
                "p": team["p"],
                "gf": team["gf"],
                "gc": team["gc"],
                "dg": team["gf"] - team["gc"],
                "pts": team["pts"],
                "form": list(team.get("form", [])),
                "classic": bool(team.get("classic"))
            })

        return rows

    # ======================================================
    # DETALLE DE UN EQUIPO Y FICHAJES A RIVALES
    # ======================================================

    def rival_state(self):
        """Fichajes de rivales de esta temporada (se reinicia solo)."""

        state = self.rival_transfers

        if (
            not isinstance(state, dict)
            or state.get("season") != self.season
            or state.get("division") != self.division
        ):
            state = {
                "season": self.season, "division": self.division,
                "bought": [], "tried": []
            }
            self.rival_transfers = state

        return state

    def rival_bought_from(self, team_id):
        prefix = f"r{team_id}-"
        return sum(
            1 for pid in self.rival_state()["bought"]
            if pid.startswith(prefix)
        )

    def rival_squad(self, team):
        """Los 16 de un rival: determinista y cosmético (sin self.rng).
        Incluye las 3 figuras y gira en torno a la fuerza del equipo."""

        bought = self.rival_bought_from(team["id"])
        strength = team["strength"] / (1 - RIVAL_BUY_DROP) ** bought

        lean = {
            "ARQ": team["defense"] / team["strength"],
            "DEF": team["defense"] / team["strength"],
            "MED": team["offense"] / team["strength"],
            "DEL": team["offense"] / team["strength"]
        }

        rng = private_rng(
            "squad", self.season, self.division, team["id"], team["name"]
        )

        figures = list(self.figure_names(team))

        home = self.country_of(
            team, self.league.get("country") or self.club["country"],
            self.division
        )

        slots = [(pos, None) for pos in FORMATION]
        slots[8] = ("DEL", figures[0])
        slots[9] = ("DEL", figures[1])
        slots[5] = ("MED", figures[2])
        slots += [(pos, None) for pos in RIVAL_SUBS]

        odds = MARKET_ODDS[self.division]
        taken = set(figures)
        squad = []

        for index, (position, figure) in enumerate(slots):

            starter = index < len(FORMATION)

            if figure is None:
                while True:
                    name = (
                        FIRST_NAMES[rng.randint(0, len(FIRST_NAMES) - 1)]
                        + " "
                        + LAST_NAMES[rng.randint(0, len(LAST_NAMES) - 1)]
                    )
                    if name not in taken:
                        taken.add(name)
                        break
            else:
                name = figure

            roll = rng.random()
            chosen = max(i for i, chance in enumerate(odds) if chance > 0)
            accumulated = 0

            for i, chance in enumerate(odds):
                accumulated += chance
                if roll < accumulated:
                    chosen = i
                    break

            low, high = RARITIES[chosen][2], RARITIES[chosen][3]
            talent = round(low + (high - low) * rng.random(), 3)

            low_s, high_s = (
                RIVAL_STARTER_SPREAD if starter else RIVAL_SUB_SPREAD
            )
            spread = low_s + (high_s - low_s) * rng.random()
            target = strength * lean[position] * (1 + spread)

            age = roll_age(name, talent, *AGE_MARKET)
            trait = roll_trait(name, talent, position)

            player = {
                "name": name, "position": position, "talent": talent,
                "trait": trait, "age": age, "level": 1
            }

            best = None

            for level in range(1, NATURAL_MAX_LEVEL + 1):
                player["level"] = level
                gap = abs(self.player_stats(player)["overall"] - target)
                if best is None or gap < best[0]:
                    best = (gap, level)

            level = best[1]
            player["level"] = level
            stats = self.player_stats(player)

            price = round(
                player_value(talent, level) * MARKET_AGE_PRICE.get(age, 1.0)
            )

            if figure is not None:
                price = round(price * RIVAL_FIGURE_PRICE)

            rarity = rarity_of(talent)

            squad.append({
                "id": f"r{team['id']}-{index}",
                "name": name,
                "position": position,
                "age": age,
                "level": level,
                "level_cap": level_cap_for(talent, level),
                "talent": talent,
                "rarity": rarity,
                "rarity_name": rarity_name(rarity),
                "ataque": stats["ataque"],
                "defensa": stats["defensa"],
                "fisico": stats["fisico"],
                "overall": stats["overall"],
                "trait": trait,
                "trait_name": trait_name(trait),
                "trait_desc": trait_desc(trait),
                "starter": starter,
                "figure": figure is not None,
                "price": price,
                **country_fields(guess_country(name, None, home))
            })

        return squad

    def rival_player_status(self, team, player):

        state = self.rival_state()

        if player["id"] in state["bought"]:
            return "bought"

        if team.get("classic"):
            return "locked_classic"

        if player["id"] in state["tried"]:
            return "rejected"

        return "available"

    def team_detail(self, team_id):
        """Todo lo que se muestra al tocar un equipo. None si no existe."""

        team = next(
            (t for t in self.league["teams"] if t["id"] == team_id), None
        )

        if team is None:
            return None

        row = next(r for r in self.standings() if r["id"] == team_id)
        mine = team["is_player"]
        power = self.team_power()

        if mine:
            offense, defense, strength = (
                power["offense"], power["defense"], power["strength"]
            )
        else:
            offense, defense, strength = (
                team["offense"], team["defense"], team["strength"]
            )

        # Contra vos
        h2h = {"played": [], "next": None}

        if not mine:

            for item in self.league.get("h2h", []):

                if team_id not in (item["home"], item["away"]):
                    continue

                home = item["home"] == 0
                gf = item["home_goals"] if home else item["away_goals"]
                gc = item["away_goals"] if home else item["home_goals"]

                h2h["played"].append({
                    "round": item["round"], "home": home,
                    "gf": gf, "gc": gc,
                    "result": "G" if gf > gc else "E" if gf == gc else "P"
                })

            fixture = self.league["fixture"]

            for number in range(self.league["round"], len(fixture)):
                for home_id, away_id in fixture[number]:
                    if {home_id, away_id} == {0, team_id}:
                        h2h["next"] = {
                            "round": number + 1, "home": home_id == 0
                        }

        table = self.league.get("scorers", {})
        scorers = sorted(
            (e for e in table.values() if e["team_id"] == team_id),
            key=lambda e: (-e["goals"], e["name"])
        )[:5]

        state = self.rival_state()

        if mine:
            squad = []

            for index, player in enumerate(self.players + self.bench):
                stats = self.player_stats(player)
                rarity = rarity_of(player["talent"])
                squad.append({
                    "id": player["id"],
                    "name": player["name"],
                    "position": player["position"],
                    "age": player.get("age"),
                    "level": player["level"],
                    "level_cap": player.get("level_cap", NATURAL_MAX_LEVEL),
                    "talent": round(player["talent"], 3),
                    "rarity": rarity,
                    "rarity_name": rarity_name(rarity),
                    "ataque": stats["ataque"],
                    "defensa": stats["defensa"],
                    "fisico": stats["fisico"],
                    "overall": stats["overall"],
                    "trait": player.get("trait"),
                    "trait_name": trait_name(player.get("trait")),
                    "trait_desc": trait_desc(player.get("trait")),
                    "starter": index < len(self.players),
                    "figure": False,
                    "status": "own"
                })
        else:
            squad = []

            for player in self.rival_squad(team):

                status = self.rival_player_status(team, player)

                if status == "bought":
                    continue

                player["status"] = status
                player["offers"] = [
                    {
                        "tier": key, "name": label, "mult": mult,
                        "chance": round(chance * 100),
                        "price": round(player["price"] * mult)
                    }
                    for key, label, mult, chance in RIVAL_BID_TIERS
                ]
                squad.append(player)

        country_code = self.club_countries().get(team["name"])
        country_name = next(
            (c[1] for c in COUNTRIES if c[0] == country_code), None
        )

        return {
            "id": team_id,
            "name": team["name"],
            "country": country_code,
            "country_name": country_name,
            "pos": row["pos"],
            "pts": row["pts"],
            "pj": row["pj"], "g": row["g"], "e": row["e"], "p": row["p"],
            "gf": row["gf"], "gc": row["gc"],
            "form": list(team.get("form", [])),
            "strength": round(strength, 1),
            "offense": round(offense, 1),
            "defense": round(defense, 1),
            "mine": {
                "strength": round(power["strength"], 1),
                "offense": round(power["offense"], 1),
                "defense": round(power["defense"], 1)
            },
            "league": self.division_label(),
            "is_player": mine,
            "is_classic": bool(team.get("classic")),
            "crest": (
                None if mine else club_crest(
                    self.league.get("country") or self.club["country"],
                    team["name"]
                )
            ),
            "h2h": h2h,
            "scorers": [
                {"name": e["name"], "goals": e["goals"]} for e in scorers
            ],
            "figures": [] if mine else list(self.figure_names(team)),
            "squad": squad,
            "buys_left": max(
                0, RIVAL_BUYS_PER_SEASON - len(state["bought"])
            ),
            "buys_max": RIVAL_BUYS_PER_SEASON,
            "bench_full": len(self.bench) >= BENCH_SIZE
        }

    def bid_rival_player(self, team_id, player_id, tier):
        """Oferta por un jugador de un rival. Se paga solo si aceptan.
        La tirada usa un generador propio (nunca self.rng)."""

        team = next(
            (t for t in self.league["teams"] if t["id"] == team_id), None
        )

        if team is None or team["is_player"]:
            self.add_message("Ese equipo no vende jugadores.")
            return False

        spec = next((t for t in RIVAL_BID_TIERS if t[0] == tier), None)

        if spec is None:
            self.add_message("Oferta inválida.")
            return False

        player = next(
            (p for p in self.rival_squad(team) if p["id"] == player_id), None
        )

        if player is None:
            self.add_message("Ese jugador no existe.")
            return False

        state = self.rival_state()

        if player_id in state["bought"]:
            self.add_message("Ese jugador ya no está en el club.")
            return False

        if team.get("classic"):
            self.add_message("El clásico no le vende a vos.")
            return False

        if player_id in state["tried"]:
            self.add_message("Rechazó tu oferta.")
            return False

        if len(state["bought"]) >= RIVAL_BUYS_PER_SEASON:
            self.add_message(
                f"Ya fichaste {RIVAL_BUYS_PER_SEASON} jugadores de rivales "
                f"esta temporada."
            )
            return False

        if len(self.bench) >= BENCH_SIZE:
            self.add_message("Liberá un lugar en el banco.")
            return False

        price = round(player["price"] * spec[2])

        if self.coins < price:
            self.add_message("No te alcanzan las monedas.")
            return False

        roll = private_rng(
            "bid", self.season, team_id, player_id, tier
        ).random()

        if roll >= spec[3]:
            state["tried"].append(player_id)
            self.add_message(f"{player['name']} rechazó tu oferta.")
            return False

        self.coins -= price
        state["bought"].append(player_id)

        for key in ("strength", "offense", "defense"):
            team[key] *= 1 - RIVAL_BUY_DROP

        self.bench.append({
            "id": self.next_player_id,
            "name": player["name"],
            "position": player["position"],
            "talent": player["talent"],
            "level": player["level"],
            "xp": 0.0,
            "income_progress": 0.0,
            "level_cap": level_cap_for(player["talent"], player["level"]),
            **new_career(
                player["name"], player["talent"], player["age"],
                self.season, player["trait"]
            ),
            **new_player_stats()
        })

        self.next_player_id += 1

        self.bump("signings")

        if player["rarity"] == "legend":
            self.bump("legend_signings")

        self.add_message(
            f"Fichaste a {player['name']} de {team['name']} por ${price}."
        )

        return True

    def player_position(self):
        for row in self.standings():
            if row["is_player"]:
                return row["pos"]
        return LEAGUE_SIZE

    # ======================================================
    # PARTIDOS
    # ======================================================

    def pick_scorer(self):
        """Un solo rng.random(): el arquero no hace goles."""

        weights = [
            SCORER_ARQ_WEIGHT if p["position"] == "ARQ"
            else self.player_stats(p)["ataque"]
            for p in self.players
        ]

        weights = [
            0 if unavailable(p) else weight
            for p, weight in zip(self.players, weights)
        ]

        weights = [
            weight * TRAIT_SCORER_WEIGHT if p.get("trait") == "goleador"
            else weight
            for p, weight in zip(self.players, weights)
        ]

        roll = self.rng.random() * sum(weights)

        accumulated = 0

        for player, weight in zip(self.players, weights):

            accumulated += weight

            if roll < accumulated:
                return player

        return self.players[-1]

    def figure_names(self, team):
        """Las 3 figuras de un rival (se generan si el equipo no las trae)."""

        figures = team.get("scorers")

        if isinstance(figures, list) and len(figures) == 3:
            return figures

        return rival_figures(
            self.season, self.division, team["id"], team["name"]
        )

    def pick_figure(self, rng):

        roll = rng.random() * sum(RIVAL_SCORER_WEIGHTS)

        accumulated = 0

        for index, weight in enumerate(RIVAL_SCORER_WEIGHTS):

            accumulated += weight

            if roll < accumulated:
                return index

        return len(RIVAL_SCORER_WEIGHTS) - 1

    def match_lambdas(self, home, away):
        """Los goles esperados de cada lado al arrancar el partido."""

        rating_home = self.team_rating(home)
        rating_away = self.team_rating(away)

        # V42: la hinchada empuja en tu cancha (neutra: no cambia nada)
        if home["is_player"] and self.fans != FANS_START:
            rating_home = dict(rating_home)
            rating_home["offense"] *= self.fans_attack_mult()

        lam_home = expected_goals(
            rating_home["offense"], rating_away["defense"], True
        )
        lam_away = expected_goals(
            rating_away["offense"], rating_home["defense"], False
        )

        return lam_home, lam_away

    def incident_shifts(self, incident_events):
        """minuto -> (mult. local, mult. visitante) por las rojas."""

        shifts = {}

        for event in incident_events:

            if event.get("kind") != "red":
                continue

            if event["side"] == "home":
                mult = (RED_LAMBDA_CARDED, RED_LAMBDA_OTHER)
            else:
                mult = (RED_LAMBDA_OTHER, RED_LAMBDA_CARDED)

            before = shifts.get(event["minute"], (1.0, 1.0))
            shifts[event["minute"]] = (
                before[0] * mult[0], before[1] * mult[1]
            )

        return shifts

    def simulate_span(self, home, away, lam_home, lam_away, first, last,
                      events, score, with_events, shifts=None):
        """Los minutos first..last: dos self.rng.random() por minuto y uno
        más por cada gol propio. Devuelve los goles esperados al final
        (las rojas los cambian). score = [local, visitante]."""

        for minute in range(first, last + 1):

            if shifts:

                shift = shifts.get(minute)

                if shift is not None:
                    lam_home *= shift[0]
                    lam_away *= shift[1]

            if self.rng.random() < lam_home / 90:

                score[0] += 1

                if with_events:
                    events.append(
                        self.build_event(minute, "home", home)
                    )

            if self.rng.random() < lam_away / 90:

                score[1] += 1

                if with_events:
                    events.append(
                        self.build_event(minute, "away", away)
                    )

        return lam_home, lam_away

    def match_incidents(self, home, away, competition, round_number):
        """Rojas y lesión de tu partido (lista de eventos). Generador
        propio: self.rng no se toca."""

        if not INCIDENTS_ENABLED:
            return []

        rng = private_rng(
            "inc", self.season, competition, round_number, self.match_count
        )

        events = []
        taken = set()

        for side, team in (("home", home), ("away", away)):

            roll = rng.random()
            minute = rng.randint(RED_MINUTE_MIN, RED_MINUTE_MAX)
            who = rng.random()

            if roll >= RED_CARD_CHANCE:
                continue

            if team["is_player"]:

                pool = [
                    p for p in self.players
                    if slot_position(p) != "ARQ" and not unavailable(p)
                ]

                if not pool:
                    continue

                player = pool[int(who * len(pool))]
                taken.add(player["id"])
                name = player["name"]
                scorer_id = player["id"]

            else:

                names = self.figure_names(team)
                name = names[int(who * len(names))]
                scorer_id = None

            events.append({
                "minute": minute,
                "side": side,
                "is_player": team["is_player"],
                "scorer": name,
                "scorer_id": scorer_id,
                "kind": "red",
                "text": f"{minute}' ¡Roja para {name} ({team['name']})! "
                        "Se quedan con diez."
            })

        roll = rng.random()
        minute = rng.randint(INJURY_MINUTE_MIN, INJURY_MINUTE_MAX)
        who = rng.random()
        matches = rng.randint(INJURY_MATCHES_MIN, INJURY_MATCHES_MAX)

        if roll < INJURY_CHANCE:

            pool = [
                p for p in self.players
                if not unavailable(p) and p["id"] not in taken
            ]

            if pool:

                player = pool[int(who * len(pool))]
                side = "home" if home["is_player"] else "away"

                events.append({
                    "minute": minute,
                    "side": side,
                    "is_player": True,
                    "scorer": player["name"],
                    "scorer_id": player["id"],
                    "kind": "injury",
                    "matches": matches,
                    "text": f"{minute}' {player['name']} se lesiona y "
                            "tiene que salir. Entra un suplente."
                })

        events.sort(key=lambda e: e["minute"])

        return events

    def finish_match(self, home, away, events, score, incident_events,
                     competition, round_number, with_events=True):
        """Cierra un partido: suma las incidencias y arma los autores."""

        if with_events and incident_events:
            events.extend(dict(e) for e in incident_events)
            events.sort(key=lambda e: e["minute"])

        authors = self.assign_authors(
            home, away, score[0], score[1], events,
            competition, round_number
        )

        return {
            "home_goals": score[0],
            "away_goals": score[1],
            "events": events,
            "authors": authors
        }

    def simulate_match(self, home, away, with_events,
                       competition="league", round_number=0, ht=None):
        """Con `ht` (un dict) el segundo tiempo corre sobre una cinta y
        queda anotado para poder repetirlo o cambiarlo en el entretiempo."""

        lam_home, lam_away = self.match_lambdas(home, away)

        incident_events = []

        if with_events:
            incident_events = self.match_incidents(
                home, away, competition, round_number
            )

        shifts = self.incident_shifts(incident_events)

        events = []
        score = [0, 0]

        lam_home, lam_away = self.simulate_span(
            home, away, lam_home, lam_away, 1, 45, events, score,
            with_events, shifts
        )

        if ht is None:

            self.simulate_span(
                home, away, lam_home, lam_away, 46, 90, events, score,
                with_events, shifts
            )

        else:

            ht["lam"] = [lam_home, lam_away]
            ht["score"] = list(score)
            ht["events"] = [dict(e) for e in events]
            ht["incidents"] = [dict(e) for e in incident_events]

            recorder = RecordingRng(self.rng)
            saved = self.rng
            self.rng = recorder

            try:

                self.simulate_span(
                    home, away, lam_home, lam_away, 46, 90, events,
                    score, with_events, shifts
                )

            finally:

                self.rng = saved

            ht["tape"] = recorder.tape

        return self.finish_match(
            home, away, events, score, incident_events,
            competition, round_number, with_events
        )

    def assign_authors(self, home, away, home_goals, away_goals, events,
                       competition, round_number):
        """Quién hizo cada gol. Tus jugadores ya vienen en los eventos;
        las figuras rivales salen de un generador propio por partido
        (primero los goles del local), sin tocar self.rng."""

        authors = {"home": [], "away": []}
        rng = None

        for side, team, goals in (
            ("home", home, home_goals), ("away", away, away_goals)
        ):

            if team["is_player"]:

                authors[side] = [
                    e["scorer_id"] for e in events
                    if e["side"] == side and e["kind"] == "goal"
                ]

                continue

            if goals == 0:
                continue

            if rng is None:
                rng = private_rng(
                    "goal", self.season, competition, round_number,
                    home["id"], away["id"]
                )

            authors[side] = [self.pick_figure(rng) for _ in range(goals)]

            names = self.figure_names(team)
            mine = [
                e for e in events
                if e["side"] == side and e["kind"] == "goal"
            ]

            for event, index in zip(mine, authors[side]):
                event["scorer"] = names[index]
                event["text"] = (
                    f"{event['minute']}' Gol de {names[index]} "
                    f"({team['name']})."
                )

        return authors

    def build_event(self, minute, side, team):

        scorer_id = None

        if team["is_player"]:

            player = self.pick_scorer()
            scorer = player["name"]
            scorer_id = player["id"]
            text = f"{minute}' ¡Gol de {scorer}!"

        else:

            # El autor se completa al final del partido (assign_authors)
            scorer = None
            text = f"{minute}' Gol de {team['name']}."

        return {
            "minute": minute,
            "side": side,
            "is_player": team["is_player"],
            "scorer": scorer,
            "scorer_id": scorer_id,
            "kind": "goal",
            "text": text
        }

    def narration_actor(self, rng, kind, team, other):
        """(nombre, texto) del protagonista de una jugada. Tu club tiene
        titulares por línea; los rivales, sus figuras."""

        def pick(names):
            return names[rng.randint(0, len(names) - 1)]

        def starters(*positions):
            return [
                p["name"] for p in self.players
                if slot_position(p) in positions
            ]

        if kind in ("chance", "post"):
            names = (
                starters("DEL", "MED") if team["is_player"]
                else self.figure_names(team)
            )
            return pick(names), kind

        if kind == "yellow":
            names = (
                starters("DEF", "MED") if team["is_player"]
                else self.figure_names(team)
            )
            return pick(names), kind

        if kind == "save":

            if other["is_player"]:
                return starters("ARQ")[0], "save"

            return None, "save_anon"

        return None, "corner"

    def build_narration(self, home, away, result, competition, round_number):
        """Suma jugadas sin gol al relato de tu partido. Usa un generador
        propio: el resultado y self.rng no cambian."""

        goals = result["events"]
        home_goals = result["home_goals"]
        away_goals = result["away_goals"]

        rng = private_rng(
            "nar", self.season, competition, round_number,
            home["id"], away["id"], home_goals, away_goals
        )

        used = {e["minute"] for e in goals}
        pool = [m for m in range(2, 90) if m not in used and m != 45]

        count = min(rng.randint(NARRATION_MIN, NARRATION_MAX), len(pool))
        minutes = sorted(rng.sample(pool, count))

        total_weight = sum(weight for _, weight in NARRATION_KINDS)

        home_share = (
            (home_goals + NARRATION_HOME_EDGE)
            / (home_goals + away_goals + NARRATION_HOME_EDGE + 1.0)
        )

        extra = []

        for minute in minutes:

            attacker = "home" if rng.random() < home_share else "away"
            team = home if attacker == "home" else away
            other = away if attacker == "home" else home

            roll = rng.random() * total_weight
            accumulated = 0

            for kind, weight in NARRATION_KINDS:

                accumulated += weight

                if roll < accumulated:
                    break

            name, template = self.narration_actor(rng, kind, team, other)

            text = NARRATION_TEXTS[template][rng.randint(0, 2)].format(
                m=minute, name=name, team=(
                    other["name"] if template == "save_anon" else team["name"]
                )
            )

            # El "lado" de la jugada es el del protagonista
            side = attacker

            if kind == "save":
                side = "away" if attacker == "home" else "home"

            actor_team = home if side == "home" else away

            extra.append({
                "minute": minute,
                "side": side,
                "is_player": actor_team["is_player"],
                "scorer": None,
                "scorer_id": None,
                "kind": kind,
                "text": text
            })

        first_half = [
            h for h in goals
            if h["minute"] <= 45 and h.get("kind", "goal") == "goal"
        ]
        score_home = sum(1 for e in first_half if e["side"] == "home")
        score_away = len(first_half) - score_home

        if home["is_player"]:
            ground = self.club["stadium"] or "el potrero"
            kickoff = f"Arranca el partido en {ground}."
        else:
            kickoff = f"Arranca el partido en la cancha de {home['name']}."

        def fixed(minute, kind, text):
            return {
                "minute": minute,
                "side": None,
                "is_player": False,
                "scorer": None,
                "scorer_id": None,
                "kind": kind,
                "text": text
            }

        # (minuto, orden): los goles van antes que lo que se cuenta después
        ordered = (
            [(0, 0, fixed(0, "kickoff", kickoff))]
            + [(e["minute"], 1, e) for e in goals]
            + [(e["minute"], 2, e) for e in extra]
            + [(45, 3, fixed(
                45, "halftime",
                f"45' Final del primer tiempo: {score_home}-{score_away}."
            ))]
            + [(90, 3, fixed(90, "fulltime", "90' Final del partido."))]
        )

        ordered.sort(key=lambda item: (item[0], item[1]))

        return [item[2] for item in ordered]

    # ==== V33: PARTIDO EN VIVO ====

    def watch_lineup(self):
        """Los titulares de tu club al momento de jugar (antes del
        partido: después puede cambiar el plantel)."""

        return [
            {"id": p["id"], "name": p["name"], "position": slot_position(p)}
            for p in self.players
        ]

    def match_timeline(self, lineup, match=None):
        """Línea de tiempo para mirar tu último partido. Se deriva del
        resultado ya jugado con un generador propio: no toca self.rng,
        no modifica last_match y no se guarda."""

        if match is None:
            match = self.last_match

        if not match or match.get("auto"):
            return None

        events = match.get("events") or []

        if (
            not any(e.get("kind") == "kickoff" for e in events)
            or len(events) > TIMELINE_MAX_EVENTS
        ):
            return None

        home_goals = match["home_goals"]
        away_goals = match["away_goals"]

        rng = private_rng(
            "tl", self.season, match["competition"], match["round"],
            match["home"], match["away"], home_goals, away_goals
        )

        home_share = (
            (home_goals + NARRATION_HOME_EDGE)
            / (home_goals + away_goals + NARRATION_HOME_EDGE + 1.0)
        )

        step = 89.0 / TIMELINE_PHASES

        phases = []

        for index in range(TIMELINE_PHASES):

            minute = round(index * step + rng.uniform(0, step * 0.8))

            phases.append({
                "m": max(0, min(89, minute)),
                "side": "home" if rng.random() < home_share else "away",
                "zone": rng.randint(0, 2)
            })

        forced = set()

        for event in events:

            kind = event.get("kind")
            side = event.get("side")

            if kind not in TIMELINE_PLAYS or side is None:
                continue

            # La que ataca: el arquero que ataja es del otro lado
            attacker = side

            if kind == "save":
                attacker = "away" if side == "home" else "home"

            minute = event["minute"]

            free = [i for i in range(len(phases)) if i not in forced]

            index = min(
                free or range(len(phases)),
                key=lambda i: abs(phases[i]["m"] - (minute - 1))
            )

            forced.add(index)

            phases[index] = {
                "m": max(0, min(phases[index]["m"], minute - 1),
                         minute - 3),
                "side": attacker,
                "zone": 2
            }

        phases.sort(key=lambda phase: phase["m"])

        def count(kind, side):
            return sum(
                1 for e in events
                if e.get("kind") == kind and e.get("side") == side
            )

        stats = []

        for side in ("home", "away"):

            other = "away" if side == "home" else "home"

            goals = count("goal", side)
            suffered = count("save", other)

            shots = (
                goals + count("chance", side) + count("post", side)
                + suffered + rng.randint(1, 4)
            )

            owned = sum(1 for p in phases if p["side"] == side)

            stats.append({
                "shots": shots,
                "on_target": goals + suffered,
                "corners": count("corner", side) + rng.randint(0, 3),
                "yellows": count("yellow", side),
                "reds": count("red", side),
                "possession": max(32, min(
                    68, round(100 * owned / len(phases))
                ))
            })

        stats[1]["possession"] = 100 - stats[0]["possession"]

        mine_home = bool(match["player_is_home"])

        plays = timeline_plays(
            events, phases, lineup or [], "home" if mine_home else "away",
            {"home": match["home"], "away": match["away"]},
            private_rng(
                "tl-plays", self.season, match["competition"],
                match["round"], match["home"], match["away"],
                home_goals, away_goals
            )
        )

        return {
            "v": TIMELINE_VERSION,
            "home": {"name": match["home"], "mine": mine_home},
            "away": {"name": match["away"], "mine": not mine_home},
            "formation": self.formation,
            "lineup": lineup or [],
            "events": events,
            "phases": phases,
            "plays": plays,
            "stats": stats,
            "penalties": match.get("penalty_events") or []
        }

    def record_scorers(self, home, away, result):
        """Tabla de goleadores de la liga (todos los partidos)."""

        table = self.league.setdefault("scorers", {})

        for side, team in (("home", home), ("away", away)):

            for author in result["authors"][side]:

                if team["is_player"]:
                    name = self.find_player(author)["name"]
                else:
                    name = self.figure_names(team)[author]

                entry = table.setdefault(
                    f"{team['id']}:{author}",
                    {"name": name, "team_id": team["id"], "goals": 0}
                )

                entry["goals"] += 1

    def record_result(self, team, goals_for, goals_against):

        team["pj"] += 1
        team["gf"] += goals_for
        team["gc"] += goals_against

        form = team.setdefault("form", [])

        if goals_for > goals_against:
            team["g"] += 1
            team["pts"] += 3
            form.append("G")
        elif goals_for == goals_against:
            team["e"] += 1
            team["pts"] += 1
            form.append("E")
        else:
            team["p"] += 1
            form.append("P")

        team["form"] = form[-FORM_SIZE:]

    def play_round(self, now, halftime=False, watch=False):

        league = self.league

        if league["finished"]:
            self.add_message("La temporada ya terminó.")
            return False

        if self.pending_match is not None:
            self.add_message("Hay un partido en el entretiempo.")
            return False

        if now < self.next_match_at:
            self.add_message("El plantel todavía está descansando.")
            return False

        pairs = league["fixture"][league["round"]]

        # Se juega todo en orden (mismo consumo de self.rng que siempre);
        # recién después se anota. Con entretiempo, tu partido queda
        # en pausa y la fecha se anota al seguir.
        items = []
        mine_ht = None
        mine_result = None

        for home_id, away_id in pairs:

            home = self.team_by_id(home_id)
            away = self.team_by_id(away_id)

            involves_player = home["is_player"] or away["is_player"]

            ht = None

            if (
                halftime and involves_player and HALFTIME_ENABLED
                and not self.auto_playing
            ):
                ht = {}

            if ht is None:
                result = self.simulate_match(
                    home, away, involves_player, "league",
                    league["round"] + 1
                )
            else:
                result = self.simulate_match(
                    home, away, involves_player, "league",
                    league["round"] + 1, ht
                )

            if ht is not None:
                mine_ht = ht
                mine_result = result

            items.append({
                "home": home_id,
                "away": away_id,
                "mine": involves_player,
                "result": result,
                "shootout": None
            })

        if mine_ht is not None:

            self.open_pending(
                "league", "league", league["round"] + 1, now, items,
                mine_ht, mine_result, None
            )

            return True

        return self.commit_round(items, now)

    def commit_round(self, items, now):
        """Anota la fecha: tablas, goleadores y lo que deja tu partido."""

        league = self.league
        round_results = []

        for item in items:

            home = self.team_by_id(item["home"])
            away = self.team_by_id(item["away"])
            result = item["result"]

            involves_player = item["mine"]

            if involves_player and not self.auto_playing:
                result["events"] = self.build_narration(
                    home, away, result, "league", league["round"] + 1
                )

            self.record_scorers(home, away, result)

            self.record_result(
                home, result["home_goals"], result["away_goals"]
            )
            self.record_result(
                away, result["away_goals"], result["home_goals"]
            )

            round_results.append({
                "home": home["name"],
                "away": away["name"],
                "home_goals": result["home_goals"],
                "away_goals": result["away_goals"]
            })

            if involves_player:
                self.register_player_match(
                    home, away, result, league["round"] + 1
                )

                league.setdefault("h2h", []).append({
                    "round": league["round"] + 1,
                    "home": home["id"],
                    "away": away["id"],
                    "home_goals": result["home_goals"],
                    "away_goals": result["away_goals"]
                })

        self.last_round = round_results

        league["round"] += 1
        self.next_match_at = now + MATCH_COOLDOWN
        self.schedule_auto(now)

        if league["round"] >= len(league["fixture"]):
            self.finish_season()

        self.after_match()

        return True

    def match_rewards(self, base, bonus, classic):
        """(base, bonus) finales: el clásico paga de más y las fechas del
        cuerpo técnico, el 60%."""

        if classic:
            base = round(base * CLASSIC_REWARD_MULT)
            bonus = round(bonus * CLASSIC_REWARD_MULT)

        # Partido televisado (evento) y socios vitalicios (Gloria)
        extra = self.prize_mult()

        if self.effects:
            extra *= self.effect_mult("tv")

        if extra != 1.0:
            base = round(base * extra)
            bonus = round(bonus * extra)

        if self.auto_playing:

            total = round((base + bonus) * AUTO_REWARD_RATIO)
            base = min(total, round(base * AUTO_REWARD_RATIO))

            return base, total - base

        return base, bonus

    def register_stats(self, author_ids):
        """Partidos y goles de carrera y de la temporada."""

        for player in self.players:

            if unavailable(player):
                continue

            player["matches"] = player.get("matches", 0) + 1
            player["season_matches"] = player.get("season_matches", 0) + 1

            if player.get("dream"):
                self.feed_dream("matches", [player])

        for player_id in author_ids:

            player = self.find_player(player_id)

            if player is None:
                continue

            player["goals"] = player.get("goals", 0) + 1
            player["season_goals"] = player.get("season_goals", 0) + 1

            if player.get("dream"):
                self.feed_dream("goals", [player])

    def record_classic(self, competition, label, player_is_home,
                       mine, theirs, won, drawn, penalties):
        """Cuenta el partido en el historial contra tu clásico."""

        classic = self.classic

        self.feed_dream(
            "classic",
            [p for p in self.players if not unavailable(p)]
        )

        classic["played"] += 1
        classic["gf"] += mine
        classic["gc"] += theirs

        if drawn:
            classic["drawn"] += 1
        elif won:
            classic["won"] += 1
        else:
            classic["lost"] += 1

        classic["history"].append({
            "season": self.season,
            "division": self.division,
            "competition": competition,
            "label": label,
            "home": player_is_home,
            "mine": mine,
            "theirs": theirs,
            "penalties": penalties
        })

        classic["history"] = classic["history"][-CLASSIC_HISTORY:]

    def register_player_match(self, home, away, result, round_number):

        player_is_home = home["is_player"]

        if player_is_home:
            mine, theirs = result["home_goals"], result["away_goals"]
            rival = away
        else:
            mine, theirs = result["away_goals"], result["home_goals"]
            rival = home

        if mine > theirs:
            outcome = "win"
        elif mine == theirs:
            outcome = "draw"
        else:
            outcome = "loss"

        classic = bool(rival.get("classic"))

        base_reward, bonus = self.match_rewards(
            match_reward(outcome, self.division),
            goal_bonus(mine, theirs, self.division),
            classic
        )
        reward = self.earn(base_reward + bonus)

        self.register_stats(
            result.get("authors", {}).get(
                "home" if player_is_home else "away", []
            )
        )

        self.count_match(
            mine, theirs, outcome, reward, classic,
            rival["name"], "Liga", player_is_home
        )

        self.feed_match_facts(
            self.match_facts(result, player_is_home, mine, theirs, classic)
            | {"won": outcome == "win"}
        )

        self.last_match = {
            "home": home["name"],
            "away": away["name"],
            "home_goals": result["home_goals"],
            "away_goals": result["away_goals"],
            "player_is_home": player_is_home,
            "result": outcome,
            "reward": reward,
            "base_reward": base_reward,
            "goal_bonus": bonus,
            "events": result["events"],
            "round": round_number,
            "competition": "league",
            "auto": self.auto_playing,
            "classic": classic
        }

        self.apply_incidents(result["events"])

        if classic:
            self.record_classic(
                "league", f"Fecha {round_number}", player_is_home,
                mine, theirs, outcome == "win", outcome == "draw", None
            )

        words = {"win": "Ganaste", "draw": "Empataste", "loss": "Perdiste"}

        self.add_message(
            f"{'¡Clásico! ' if classic else ''}Fecha {round_number}: "
            f"{words[outcome]} {mine}-{theirs}. +${reward}."
        )

    def compute_awards(self, position):
        """Los 3 premios de la temporada de liga (todavía sin pagar)."""

        league = self.league
        scale = division_scale(self.division)

        teams = league["teams"]
        team_gf = {t["id"]: t["gf"] for t in teams}
        by_id = {t["id"]: t for t in teams}

        def goals_text(goals):
            return f"{goals} gol" if goals == 1 else f"{goals} goles"

        awards = []

        # Botín de oro
        table = league.get("scorers", {})

        if table:

            key = min(
                table,
                key=lambda k: scorer_sort_key(table[k], team_gf)
            )
            top = table[key]

            mine = top["team_id"] == 0

            awards.append({
                "key": "boot",
                "title": AWARD_TITLES["boot"],
                "player": top["name"],
                "player_id": int(key.split(":")[1]) if mine else None,
                "club": by_id[top["team_id"]]["name"],
                "mine": mine,
                "reward": round(AWARD_BOOT * scale) if mine else 0,
                "detail": goals_text(top["goals"])
            })

        # Guante de oro
        fewest = min(t["gc"] for t in teams)
        me = next(t for t in teams if t["is_player"])

        if me["gc"] == fewest:

            keeper = next(p for p in self.players if p["position"] == "ARQ")

            awards.append({
                "key": "glove",
                "title": AWARD_TITLES["glove"],
                "player": keeper["name"],
                "player_id": keeper["id"],
                "club": me["name"],
                "mine": True,
                "reward": round(AWARD_GLOVE * scale),
                "detail": f"{goals_text(fewest)} en contra"
            })

        else:

            best = min(
                (t for t in teams if not t["is_player"]),
                key=lambda t: (t["gc"], -t["pts"], t["name"])
            )

            awards.append({
                "key": "glove",
                "title": AWARD_TITLES["glove"],
                "player": None,
                "player_id": None,
                "club": best["name"],
                "mine": False,
                "reward": 0,
                "detail": f"{goals_text(best['gc'])} en contra"
            })

        # Revelación juvenil
        candidates = [
            p for p in self.all_players()
            if p.get("age") is not None
            and p["age"] <= BREAKTHROUGH_MAX_AGE
            and p.get("season_matches", 0) >= BREAKTHROUGH_MIN_MATCHES
        ] if position <= BREAKTHROUGH_MAX_POSITION else []

        if candidates:

            young = max(
                candidates,
                key=lambda p: (p.get("season_goals", 0), p["level"], -p["id"])
            )

            awards.append({
                "key": "breakthrough",
                "title": AWARD_TITLES["breakthrough"],
                "player": young["name"],
                "player_id": young["id"],
                "club": me["name"],
                "mine": True,
                "reward": round(AWARD_BREAKTHROUGH * scale),
                "detail": (
                    f"{goals_text(young.get('season_goals', 0))} en "
                    f"{young['season_matches']} partidos"
                )
            })

        else:

            awards.append({
                "key": "breakthrough",
                "title": AWARD_TITLES["breakthrough"],
                "player": None,
                "player_id": None,
                "club": None,
                "mine": False,
                "reward": 0,
                "detail": "Nadie cumplió las condiciones"
            })

        return awards

    def pay_awards(self, awards):
        """Cobra los premios ganados, los anota en el jugador y en el
        historial."""

        won = []

        for award in awards:

            if not award["mine"]:
                continue

            player = self.find_player(award["player_id"])

            if player is not None:
                player.setdefault("awards", []).append({
                    "key": award["key"], "season": self.season
                })

            self.earn(award["reward"])
            award["reward"] = self.inc(award["reward"])

            if award["key"] == "boot":
                self.bump("boots")

            won.append(
                f"{award['title']} para {award['player']} "
                f"(+${award['reward']})"
            )

        if won:
            self.add_message("Premios: " + ", ".join(won) + ".")

        for award in awards:
            if award["mine"] and award["player"] is not None:
                self.award_log.append(self.award_log_entry(award))

        self.award_log = self.award_log[-AWARD_LOG:]

        for award in awards:
            if award["player"] is not None:
                self.award_history.append({
                    **award,
                    "season": self.season,
                    "division": self.division
                })

        self.award_history = self.award_history[-AWARD_HISTORY:]

    def award_log_entry(self, award):

        return {
            "key": award["key"],
            "player": award["player"],
            "detail": award["detail"],
            "club": award["club"],
            "season": self.season,
            "division": self.division
        }

    @staticmethod
    def award_log_entry_from(old):

        return {
            "key": old.get("key"),
            "player": old.get("player"),
            "detail": old.get("detail", ""),
            "club": old.get("club"),
            "season": old.get("season"),
            "division": old.get("division")
        }

    def individual_awards_view(self):
        """Premios individuales de jugadores de tu club, para la vitrina."""

        log = self.award_log

        items = {}

        for key in AWARD_SHOWCASE:

            mine = [a for a in log if a["key"] == key]

            items[key] = {
                "title": AWARD_TITLES[key],
                "count": len(mine),
                "last_season": max((a["season"] for a in mine), default=None)
            }

        entries = [
            {
                **a,
                "title": AWARD_TITLES.get(a["key"], a["key"]),
                "league": DIVISION_NAMES.get(a["division"], "")
            }
            for a in reversed(log)
        ][:AWARD_VIEW_MAX]

        return {"items": items, "entries": entries}

    def finish_season(self):

        league = self.league
        league["finished"] = True

        position = self.player_position()
        division = self.division

        if position == 1 and division == 1:
            outcome = "campeon"
            new_division = 1
        elif position <= PROMOTION_SLOTS and division > 1:
            outcome = "ascenso"
            new_division = division - 1
        elif (
            position > LEAGUE_SIZE - RELEGATION_SLOTS
            and division < LOWEST_DIVISION
        ):
            outcome = "descenso"
            new_division = division + 1
        else:
            outcome = "permanece"
            new_division = division

        base_prize = self.scaled_prize(season_prize(position, division))

        # V42: la directiva premia o descuenta
        board = self.settle_board(position)
        cut = 0
        bonus = 0

        if board is not None and not board["met"]:
            cut = round(base_prize * BOARD_PENALTY)
            base_prize = max(0, base_prize - cut)

        prize = self.earn(base_prize)

        if board is not None and board["met"]:
            bonus = self.earn(board["reward"])

        awards = self.compute_awards(position)

        self.season_result = {
            "position": position,
            "outcome": outcome,
            "prize": prize,
            "new_division": new_division,
            "champion": position == 1,
            "awards": awards
        }

        if board is not None:
            self.season_result["board"] = {
                "target": board["target_position"],
                "met": board["met"],
                "bonus": bonus,
                "cut": self.inc(cut)
            }

        labels = {
            "campeon": f"¡Campeones de la {self.tier_name(division)}!",
            "ascenso": "¡Ascendieron de categoría!",
            "descenso": "Descendieron de categoría.",
            "permanece": "Siguen en la misma categoría."
        }

        self.add_message(
            f"Temporada terminada: puesto {position}. {labels[outcome]} "
            f"Premio: ${prize}."
        )

        if board is not None and board["met"]:
            self.add_message(
                f"La directiva está contenta: objetivo cumplido "
                f"(puesto {board['target_position']} o mejor). +${bonus}."
            )
        elif board is not None:
            self.add_message(
                f"La directiva esperaba el puesto {board['target_position']} "
                f"o mejor: descuento del {round(100 * BOARD_PENALTY)}% "
                "en el premio."
            )

        self.pay_awards(awards)

        if position == 1:
            self.award_trophy("league")

        if outcome == "ascenso":
            self.bump("promotions")

        if self.team_by_id(0)["p"] == 0:
            self.bump("unbeaten_leagues")

        self.push_history(position)
        self.update_rivals()

    def push_history(self, position):
        """Una fila por temporada cerrada (tope HISTORY_CAP). La copa y los
        Confines se completan después si se juegan más tarde."""

        if self.history and self.history[-1]["season"] == self.season:
            return

        me = self.team_by_id(0)
        mine = [
            e for e in self.league.get("scorers", {}).values()
            if e["team_id"] == 0
        ]
        top = max(mine, key=lambda e: e["goals"]) if mine else None

        won = {
            t["kind"] for t in self.trophies
            if t.get("season") == self.season
        }

        self.history.append({
            "season": self.season,
            "era": self.era,
            "division": self.division,
            "position": position,
            "points": me["pts"],
            "gf": me["gf"],
            "ga": me["gc"],
            "scorer": top["name"] if top else None,
            "scorer_goals": top["goals"] if top else 0,
            "league": "league" in won,
            "cup": "cup" in won,
            "confines": "confines" in won
        })

        self.history = self.history[-HISTORY_CAP:]

    def next_season(self):

        if self.pending_match is not None:
            self.resolve_pending(self.last_tick)

        if not self.league["finished"] or self.season_result is None:
            return False

        self.complete_season_processes()

        outcome = self.season_result["outcome"]

        if self.division == 1:

            self.era_top_seasons += 1

            if outcome == "descenso":
                self.top_seasons = 0
            else:
                self.top_seasons += 1
        elif outcome == "descenso":
            self.top_seasons = 0

        self.bump("seasons")

        old_division = self.division

        self.division = self.season_result["new_division"]
        self.best_division = min(self.best_division, self.division)

        if self.division != old_division:
            self.market_matches_left = 0

        if self.cup is not None and self.cup["status"] == "alive":
            self.cup["status"] = "abandoned"
            self.add_message("Te quedó la copa sin jugar: se perdió.")

        if self.confines is not None and self.confines["status"] == "alive":
            self.confines["status"] = "abandoned"
            self.add_message(
                "Te quedó la Copa de los Confines sin jugar: se perdió."
            )

        # V43: los torneos sin jugar se pierden y las ofertas especiales
        # no pasan de temporada
        for kind in TOURNAMENT_ORDER:

            cup = self.tournaments.get(kind)

            if cup is not None and cup["status"] == "alive":
                cup["status"] = "abandoned"
                self.add_message(
                    f"Te quedó {tournament_the(kind)} sin jugar: se perdió."
                )

        self.market = [o for o in self.market if not o.get("special")]

        self.season += 1
        self.season_result = None
        self.last_round = []
        self.next_match_at = 0.0

        for player in self.all_players():
            # La temporada que termina queda de referencia (entrenamiento
            # especial); las partidas viejas no traen estas claves
            player["last_season_matches"] = player.get("season_matches", 0)
            player["last_season_goals"] = player.get("season_goals", 0)
            player["season_matches"] = 0
            player["season_goals"] = 0

        self.advance_ages()
        self.last_retired = self.retire_players()
        self.process_contracts()

        if not self.auto_playing:
            self.schedule_auto(self.last_tick)

        self.start_season()

        self.add_message(
            f"Empieza la temporada {self.season} en la "
            f"{self.tier_name()}."
        )

        return True

    # ======================================================
    # COPA
    # ======================================================

    def start_cup(self):
        """Arma la copa de la temporada: sorteo con rng propio (no toca
        el del juego) y cuartos de final."""

        order = cup_draw(self.season, self.division)

        ties = [
            new_cup_tie(order[i], order[i + 1])
            for i in range(0, LEAGUE_SIZE, 2)
        ]

        self.cup = {
            "division": self.division,
            "season": self.season,
            "name": CUP_NAMES[self.division],
            "rounds": [ties],
            "stage": 0,
            "status": "alive",
            "champion": None
        }

    def cup_open(self, cup):
        """Si a esa copa (la de la temporada, los Confines o un torneo) le
        toca jugar su próxima ronda."""

        if cup is None or cup["status"] != "alive":
            return False

        spec = TOURNAMENTS.get(cup.get("kind"))

        if (
            spec is not None and spec["deadline"] is not None
            and self.league["round"] > spec["deadline"]
        ):
            return False

        return self.league["round"] >= cup_unlock_rounds(cup)[cup["stage"]]

    def cup_unlocked(self):
        return self.cup_open(self.cup)

    def confines_unlocked(self):
        return self.cup_open(self.confines)

    def player_cup_tie(self, cup=None):
        """La llave de tu club en la ronda actual."""

        cup = self.cup if cup is None else cup

        for tie in cup["rounds"][cup["stage"]]:
            if 0 in (tie["home"], tie["away"]):
                return tie

        return None

    def pick_taker(self, team, index):
        """Pateador número `index` de la tanda: de atrás para adelante,
        sin rng. Los rivales no tienen nombres."""

        if not team["is_player"]:
            return None

        return self.players[-1 - index % len(self.players)]["name"]

    # ======================================================
    # V44: PARTIDO EN PAUSA (ENTRETIEMPO Y PENALES A MANO)
    # ======================================================
    # El partido y toda la fecha ya se simularon al patear (mismo consumo
    # de self.rng que Simular). Tu segundo tiempo quedó en una cinta; al
    # seguir sin cambios se repite igual, bit a bit. Mientras tanto no se
    # anotó nada: la fecha o la ronda se anotan al resolver.

    def cup_by_kind(self, kind):

        if kind == "cup":
            return self.cup

        if kind == "confines":
            return self.confines

        return self.tournaments.get(kind)

    def open_pending(self, kind, competition, round_number, now, items,
                     ht, result, shootout):
        """Deja tu partido en pausa. Con `ht` es el entretiempo; sin él,
        la tanda de penales a mano (`result` es el tiempo reglamentario)."""

        baseline = {
            "home_goals": result["home_goals"],
            "away_goals": result["away_goals"],
            "shootout": copy.deepcopy(shootout)
        }

        stored = []

        for item in items:

            item = dict(item)

            if item["mine"]:
                item["result"] = None
                item["shootout"] = None

            stored.append(item)

        pending = {
            "kind": kind,
            "competition": competition,
            "phase": "halftime" if ht is not None else "shootout",
            "kickoff_at": now,
            "round_number": round_number,
            "items": copy.deepcopy(stored),
            "lineup": self.watch_lineup(),
            "baseline": baseline,
            "ht": copy.deepcopy(ht),
            "result": None if ht is not None else copy.deepcopy(result),
            "shootout": None
        }

        if ht is None:
            pending["shootout"] = {
                "pairs": 0, "home": 0, "away": 0, "events": []
            }

        self.pending_match = pending

    def pending_teams(self, pend):
        """(tu partido en items, local, visitante, copa)."""

        cup = None if pend["kind"] == "league" else self.cup_by_kind(
            pend["kind"]
        )
        mine = next(i for i in pend["items"] if i["mine"])

        return (
            mine, self.team_by_id(mine["home"], cup),
            self.team_by_id(mine["away"], cup), cup
        )

    def pending_match_dict(self):
        """Tu partido hasta donde se jugó, con la forma de last_match
        (para el visor y el panel)."""

        pend = self.pending_match
        mine, home, away, cup = self.pending_teams(pend)

        competition = pend["competition"]
        round_number = pend["round_number"]

        if pend["phase"] == "halftime":

            ht = pend["ht"]
            raw = [dict(e) for e in ht["events"]] + [
                dict(e) for e in ht["incidents"] if e["minute"] <= 45
            ]
            raw.sort(key=lambda e: e["minute"])
            score = list(ht["score"])

        else:

            result = pend["result"]
            raw = [dict(e) for e in result["events"]]
            score = [result["home_goals"], result["away_goals"]]

        self.assign_authors(
            home, away, score[0], score[1], raw, competition, round_number
        )

        events = self.build_narration(
            home, away,
            {"events": raw, "home_goals": score[0], "away_goals": score[1]},
            competition, round_number
        )

        if pend["phase"] == "halftime":
            events = [e for e in events if e["minute"] <= 45]

        player_is_home = bool(home["is_player"])
        rival = away if player_is_home else home

        match = {
            "home": home["name"],
            "away": away["name"],
            "home_goals": score[0],
            "away_goals": score[1],
            "player_is_home": player_is_home,
            "result": "draw",
            "events": events,
            "round": round_number,
            "competition": competition,
            "penalties": None,
            "penalty_events": [],
            "auto": False,
            "classic": bool(rival.get("classic"))
        }

        if cup is not None:

            names = cup_stage_names(cup)
            stage = round_number - 1

            match["cup_name"] = cup["name"]
            match["stage"] = stage
            match["stage_name"] = names[min(stage, len(names) - 1)]

        return match

    def pending_timeline(self):
        """La línea de tiempo hasta donde se jugó (primer tiempo o los
        90 minutos)."""

        if self.pending_match is None:
            return None

        return self.match_timeline(
            self.pending_match["lineup"], self.pending_match_dict()
        )

    def pending_view(self, now):

        pend = self.pending_match

        if pend is None:
            return None

        try:
            match = self.pending_match_dict()
        except Exception:
            return None

        so = pend.get("shootout")

        if match["competition"] == "league":
            label = f"Liga · Fecha {match['round']}"
        else:
            label = f"{match['cup_name']} · {match['stage_name']}"

        return {
            "phase": pend["phase"],
            "kind": pend["kind"],
            "label": label,
            "remaining": max(
                0, round(pend["kickoff_at"] + HALFTIME_TIMEOUT - now)
            ),
            "timeout": HALFTIME_TIMEOUT,
            "max_subs": HALFTIME_MAX_SUBS,
            "match": match,
            "shootout": None if so is None else {
                "pairs": so["pairs"],
                "home": so["home"],
                "away": so["away"],
                "events": list(so["events"]),
                "kicks": PENALTY_KICKS,
                "done": self.shootout_done(so)
            }
        }

    def set_halftime_decide(self, enabled):

        self.halftime_decide = bool(enabled)

        self.add_message(
            "Vas a decidir en el entretiempo."
            if self.halftime_decide
            else "Los partidos siguen de corrido, sin entretiempo."
        )

        return True

    def apply_halftime_changes(self, style, formation, subs):
        """Estilo, formación y cambios del entretiempo. Todo o nada."""

        snapshot = (
            copy.deepcopy(self.players), copy.deepcopy(self.bench),
            self.formation, self.style, len(self.messages)
        )

        ok = True

        if style is not None and style != self.style:
            ok = self.set_style(style)

        if ok and formation is not None and formation != self.formation:
            ok = self.set_formation(formation)

        seen = set()

        for out_id, in_id in subs:

            if not ok:
                break

            if out_id in seen or in_id in seen:
                self.add_message("Ese cambio no se puede hacer.")
                ok = False
                break

            seen.add(out_id)
            seen.add(in_id)

            ok = self.swap_players(out_id, in_id)

        if not ok:

            (self.players, self.bench, self.formation, self.style,
             count) = snapshot

            reason = (
                self.messages[-1] if len(self.messages) > count
                else "Esos cambios no se pueden hacer."
            )

            del self.messages[count:]
            self.add_message(reason)

            return False

        return True

    def resume_match(self, now, style=None, formation=None, subs=None,
                     manual=True):
        """Sigue el partido desde el entretiempo, con o sin cambios."""

        pend = self.pending_match

        if pend is None or pend["phase"] != "halftime":
            self.add_message("No hay un partido en el entretiempo.")
            return False

        subs = list(subs or [])

        if len(subs) > HALFTIME_MAX_SUBS:
            self.add_message(
                f"Hasta {HALFTIME_MAX_SUBS} cambios en el entretiempo."
            )
            return False

        changed = (
            (style is not None and style != self.style)
            or (formation is not None and formation != self.formation)
            or bool(subs)
        )

        if changed and not self.apply_halftime_changes(
            style, formation, subs
        ):
            return False

        mine, home, away, cup = self.pending_teams(pend)

        ht = pend["ht"]
        competition = pend["competition"]
        round_number = pend["round_number"]

        incident_events = [dict(e) for e in ht["incidents"]]
        shifts = self.incident_shifts(incident_events)

        if changed:

            lam_home, lam_away = self.match_lambdas(home, away)

            for minute in sorted(shifts):
                if minute <= 45:
                    lam_home *= shifts[minute][0]
                    lam_away *= shifts[minute][1]

            pend["lineup"] = self.watch_lineup()

        else:

            lam_home, lam_away = ht["lam"]

        events = [dict(e) for e in ht["events"]]
        score = list(ht["score"])

        tape = TapeRng(
            ht["tape"],
            private_rng(
                "ht", self.season, competition, round_number,
                self.match_count
            )
        )

        saved = self.rng
        self.rng = tape

        try:

            self.simulate_span(
                home, away, lam_home, lam_away, 46, 90, events, score,
                True, shifts
            )

        finally:

            self.rng = saved

        result = self.finish_match(
            home, away, events, score, incident_events, competition,
            round_number
        )

        return self.settle_pending(now, result, manual)

    def settle_pending(self, now, result, manual):
        """Con el tiempo reglamentario cerrado: tanda de penales (a mano
        o automática) o a anotar el partido."""

        pend = self.pending_match
        mine, home, away, cup = self.pending_teams(pend)

        shootout = None

        if pend["kind"] != "league" and (
            result["home_goals"] == result["away_goals"]
        ):

            base = pend["baseline"]
            same = (
                base["shootout"] is not None
                and base["home_goals"] == result["home_goals"]
                and base["away_goals"] == result["away_goals"]
            )

            if manual and MANUAL_PENALTIES:

                pend["phase"] = "shootout"
                pend["result"] = result
                pend["ht"] = None
                pend["shootout"] = {
                    "pairs": 0, "home": 0, "away": 0, "events": []
                }
                pend["baseline"] = {
                    "home_goals": result["home_goals"],
                    "away_goals": result["away_goals"],
                    "shootout": copy.deepcopy(base["shootout"]) if same
                    else None
                }

                return True

            if same:
                shootout = copy.deepcopy(base["shootout"])
            else:
                shootout = self.simulate_shootout(
                    home, away, True,
                    rng=private_rng(
                        "pen-fb", self.season, pend["competition"],
                        pend["round_number"], self.match_count
                    )
                )

        return self.finish_pending(now, result, shootout)

    def finish_pending(self, now, result, shootout):
        """Anota la fecha o la ronda que estaba en pausa."""

        pend = self.pending_match

        for item in pend["items"]:
            if item["mine"]:
                item["result"] = result
                item["shootout"] = shootout

        items = pend["items"]
        kind = pend["kind"]

        self.played_lineup = pend["lineup"]
        self.pending_match = None

        if kind == "league":
            return self.commit_round(items, now)

        cup = self.cup_by_kind(kind)

        return self.finish_cup_match(cup, kind, items, now)

    def shootout_done(self, so):

        if so["pairs"] < PENALTY_KICKS:
            return False

        return (
            so["home"] != so["away"]
            or so["pairs"] >= PENALTY_KICKS + PENALTY_SUDDEN_MAX
        )

    def penalty_pair(self, shot, dive):
        """Un par de penales: el tuyo y el del rival (el local patea
        primero). Las elecciones del rival salen de un generador propio."""

        pend = self.pending_match
        so = pend["shootout"]
        mine, home, away, cup = self.pending_teams(pend)

        index = so["pairs"]

        rng = private_rng(
            "pen", self.season, pend["competition"], pend["round_number"],
            self.match_count, index
        )

        their_dive = PEN_SIDES[rng.randint(0, 2)]
        their_shot = PEN_SIDES[rng.randint(0, 2)]
        roll_mine = rng.random()
        roll_their = rng.random()

        mine_ok = roll_mine < (
            PEN_SHOT_COVERED if shot == their_dive else PEN_SHOT_OPEN
        )
        their_ok = roll_their < (
            PEN_THEIR_COVERED if their_shot == dive else PEN_THEIR_OPEN
        )

        for side, team in (("home", home), ("away", away)):

            is_mine = bool(team["is_player"])
            scored = mine_ok if is_mine else their_ok

            if scored:
                so[side] += 1

            taker = self.pick_taker(team, index) if is_mine else None
            who = taker or team["name"]

            so["events"].append({
                "side": side,
                "is_player": is_mine,
                "taker": taker,
                "scored": scored,
                "home": so["home"],
                "away": so["away"],
                "shot": shot if is_mine else their_shot,
                "dive": their_dive if is_mine else dive,
                "text": (
                    f"Penal de {who}: "
                    f"{'¡gol!' if scored else 'lo erró.'}"
                )
            })

        so["pairs"] += 1

    def shootout_result(self, so):

        return {
            "home": so["home"],
            "away": so["away"],
            "winner": "away" if so["away"] > so["home"] else "home",
            "events": copy.deepcopy(so["events"])
        }

    def take_penalty(self, now, shot, dive):
        """POST api/match/penalty: tu tiro y tu arquero en un par."""

        pend = self.pending_match

        if pend is None or pend["phase"] != "shootout":
            self.add_message("No hay una tanda de penales en juego.")
            return False

        if shot not in PEN_SIDES or dive not in PEN_SIDES:
            self.add_message("Elegí hacia dónde patear y hacia dónde tirarte.")
            return False

        so = pend["shootout"]

        if self.shootout_done(so):
            self.add_message("La tanda ya terminó.")
            return False

        self.penalty_pair(shot, dive)

        if not self.shootout_done(so):
            return True

        return self.finish_pending(
            now, pend["result"], self.shootout_result(so)
        )

    def auto_shootout(self, now):
        """Termina la tanda sola: la de siempre si no tocaste nada; si no,
        con tiros al azar (generador propio) para lo que falta."""

        pend = self.pending_match
        so = pend["shootout"]
        base = pend["baseline"]["shootout"]

        if so["pairs"] == 0 and base is not None:

            return self.finish_pending(
                now, pend["result"], copy.deepcopy(base)
            )

        rng = private_rng(
            "pen-auto", self.season, pend["competition"],
            pend["round_number"], self.match_count
        )

        while not self.shootout_done(so):
            self.penalty_pair(
                PEN_SIDES[rng.randint(0, 2)], PEN_SIDES[rng.randint(0, 2)]
            )

        return self.finish_pending(
            now, pend["result"], self.shootout_result(so)
        )

    def resolve_pending(self, now):
        """Sigue solo, sin cambios (se acabó el tiempo, juega el cuerpo
        técnico o empieza otra temporada). Nunca deja el partido trabado."""

        pend = self.pending_match

        if pend is None:
            return False

        try:

            if pend["phase"] == "halftime":
                return self.resume_match(now, manual=False)

            return self.auto_shootout(now)

        except Exception:

            # Guardado raro: se descarta la pausa y la fecha queda sin jugar
            self.pending_match = None
            self.add_message("El partido en pausa se canceló.")

            return False

    # ======================================================
    # V44: LESIONES Y ROJAS
    # ======================================================

    def apply_incidents(self, events):
        """Deja en tus jugadores lo que pasó en el partido. Se anota con
        uno de más: after_match les descuenta este mismo partido."""

        for event in events:

            if event.get("kind") not in ("red", "injury"):
                continue

            if not event.get("is_player"):
                continue

            player = self.find_player(event.get("scorer_id"))

            if player is None:
                continue

            if event["kind"] == "red":

                player["suspended"] = SUSPENSION_MATCHES + 1

                self.add_message(
                    f"Roja para {player['name']}: se pierde el "
                    "próximo partido."
                )

            else:

                matches = int(event.get("matches", 1))
                player["injured"] = matches + 1

                self.add_message(
                    f"{player['name']} se lesionó: afuera "
                    f"{matches} {'partido' if matches == 1 else 'partidos'}."
                )

    def update_unavailability(self):
        """Un partido menos de lesión y suspensión; los titulares que no
        pueden jugar los cubre el mejor del banco de su puesto."""

        for player in self.all_players():

            for key in ("injured", "suspended"):

                if player.get(key, 0) <= 0:
                    player.pop(key, None)
                    continue

                player[key] -= 1

                if player[key] <= 0:

                    player.pop(key, None)

                    if key == "injured":
                        self.add_message(
                            f"{player['name']} se recuperó. Si querés "
                            "que vuelva al once, usá Mejor equipo."
                        )

        for index, player in enumerate(list(self.players)):

            if in_special_training(player) or not unavailable(player):
                continue

            incoming = self.best_bench_for(slot_position(player))

            if incoming is None or unavailable(incoming):
                continue

            outgoing = self.replace_starter(index, incoming)
            self.bench.append(outgoing)

            self.add_message(
                f"{incoming['name']} entra por {outgoing['name']} "
                f"({unavailable_reason(outgoing).lower()})."
            )

    def heal_cost(self, player):

        left = player.get("injured", 0)

        if left <= 0:
            return None

        return max(1, round(HEAL_COST * self.win_unit() * left))

    def heal_player(self, player_id):

        player = self.find_player(player_id)

        if player is None:
            self.add_message("Ese jugador no existe.")
            return False

        cost = self.heal_cost(player)

        if cost is None:
            self.add_message(f"{player['name']} no está lesionado.")
            return False

        if self.coins < cost:
            self.add_message("No te alcanza la plata para el kinesiólogo.")
            return False

        self.coins -= cost
        player.pop("injured", None)

        self.add_message(
            f"El kinesiólogo dejó a {player['name']} como nuevo "
            f"(-${cost})."
        )

        return True

    def simulate_shootout(self, home, away, with_events, rng=None):
        """Tanda de penales: 5 pares completos y después muerte súbita
        (hasta 10 pares). Si sigue igualado pasa el local, sin rng."""

        if rng is None:
            rng = self.rng

        score = {"home": 0, "away": 0}
        events = []
        kicks = {"home": 0, "away": 0}

        def kick(side, team):

            scored = rng.random() < PENALTY_CHANCE

            if scored:
                score[side] += 1

            if with_events:

                taker = self.pick_taker(team, kicks[side])
                who = taker or team["name"]

                events.append({
                    "side": side,
                    "is_player": team["is_player"],
                    "taker": taker,
                    "scored": scored,
                    "home": score["home"],
                    "away": score["away"],
                    "text": (
                        f"Penal de {who}: "
                        f"{'¡gol!' if scored else 'lo erró.'}"
                    )
                })

            kicks[side] += 1

        for _ in range(PENALTY_KICKS):
            kick("home", home)
            kick("away", away)

        for _ in range(PENALTY_SUDDEN_MAX):

            if score["home"] != score["away"]:
                break

            kick("home", home)
            kick("away", away)

        if score["away"] > score["home"]:
            winner = "away"
        else:
            winner = "home"

        return {
            "home": score["home"],
            "away": score["away"],
            "winner": winner,
            "events": events
        }

    def sim_cup_stage(self, cup, competition, halftime=False):
        """Simula todas las llaves de la ronda actual, en orden, sin
        anotar nada. Devuelve (items, ht, mine): ht es el dict del
        entretiempo si tu llave quedó en pausa."""

        stage = cup["stage"]

        items = []
        mine_ht = None
        mine = None

        for tie in cup["rounds"][stage]:

            home = self.team_by_id(tie["home"], cup)
            away = self.team_by_id(tie["away"], cup)

            involves_player = home["is_player"] or away["is_player"]

            ht = None

            if (
                halftime and involves_player and HALFTIME_ENABLED
                and not self.auto_playing
            ):
                ht = {}

            if ht is None:
                result = self.simulate_match(
                    home, away, involves_player, competition, stage + 1
                )
            else:
                result = self.simulate_match(
                    home, away, involves_player, competition, stage + 1, ht
                )

            shootout = None

            if result["home_goals"] == result["away_goals"]:
                shootout = self.simulate_shootout(home, away, involves_player)

            item = {
                "home": tie["home"],
                "away": tie["away"],
                "mine": involves_player,
                "result": result,
                "shootout": shootout
            }

            if ht is not None:
                mine_ht = ht

            if involves_player:
                mine = item

            items.append(item)

        return items, mine_ht, mine

    def commit_cup_stage(self, cup, competition, items):
        """Anota la ronda: llaves, ganadores y la ronda que sigue.
        Devuelve el detalle de tu llave (o None si ya no estabas)."""

        stage = cup["stage"]

        detail = None
        winners = []

        for tie, item in zip(cup["rounds"][stage], items):

            home = self.team_by_id(tie["home"], cup)
            away = self.team_by_id(tie["away"], cup)

            involves_player = item["mine"]
            result = item["result"]
            shootout = item["shootout"]

            if involves_player and not self.auto_playing:
                result["events"] = self.build_narration(
                    home, away, result, competition, stage + 1
                )

            tie["home_goals"] = result["home_goals"]
            tie["away_goals"] = result["away_goals"]

            if result["home_goals"] > result["away_goals"]:
                side = "home"
            elif result["away_goals"] > result["home_goals"]:
                side = "away"
            else:
                tie["penalties"] = [shootout["home"], shootout["away"]]
                side = shootout["winner"]

            tie["winner"] = tie[side]
            winners.append(tie["winner"])

            if involves_player:
                detail = {
                    "tie": tie,
                    "home": home,
                    "away": away,
                    "result": result,
                    "shootout": (
                        shootout
                        if result["home_goals"] == result["away_goals"]
                        else None
                    )
                }

        if stage < len(cup_stage_names(cup)) - 1:

            cup["rounds"].append([
                new_cup_tie(winners[i], winners[i + 1])
                for i in range(0, len(winners), 2)
            ])

        else:

            cup["champion"] = winners[0]

        cup["stage"] = stage + 1

        return detail

    def play_cup_stage(self, cup=None, competition="cup"):
        """Juega todas las llaves de la ronda actual, en orden, y arma la
        siguiente. Solo la de tu club lleva relato. Devuelve el detalle
        de tu llave (o None si ya no estabas)."""

        cup = self.cup if cup is None else cup

        items, _, _ = self.sim_cup_stage(cup, competition)

        return self.commit_cup_stage(cup, competition, items)

    def play_cup(self, now, halftime=False, watch=False):
        return self.play_cup_object(self.cup, now, "cup", halftime, watch)

    def play_confines(self, now, halftime=False, watch=False):
        return self.play_cup_object(
            self.confines, now, "confines", halftime, watch
        )

    def play_cup_object(self, cup, now, kind, halftime=False, watch=False):
        """Juega la próxima ronda de la copa de la temporada o de los
        Confines (la misma mecánica, con sus propios equipos)."""

        names = cup_stage_names(cup) if cup is not None else CUP_STAGE_NAMES

        if kind in TOURNAMENTS:
            name = tournament_the(kind)
        else:
            name = "la copa" if kind == "cup" else "la Copa de los Confines"

        if cup is None or cup["status"] != "alive":

            if kind in TOURNAMENTS:
                self.add_message(f"No hay {name} en juego.")
            else:
                self.add_message(
                    "No hay una copa en juego." if kind == "cup"
                    else "No hay una Copa de los Confines en juego."
                )

            return False

        if not self.cup_open(cup):

            spec = TOURNAMENTS.get(kind)

            if spec is not None and spec["deadline"] is not None and (
                self.league["round"] > spec["deadline"]
            ):
                self.add_message(f"Ya pasó el plazo para jugar {name}.")
                return False

            self.add_message(
                f"La {names[cup['stage']]}"
                f"{'' if kind == 'cup' else ' de ' + name} se habilita "
                f"tras la fecha {cup_unlock_rounds(cup)[cup['stage']]}."
            )
            return False

        if self.pending_match is not None:
            self.add_message("Hay un partido en el entretiempo.")
            return False

        if now < self.next_match_at:
            self.add_message("El plantel todavía está descansando.")
            return False

        stage = cup["stage"]

        items, mine_ht, mine = self.sim_cup_stage(cup, kind, halftime)

        if mine_ht is not None:

            self.open_pending(
                kind, kind, stage + 1, now, items, mine_ht,
                mine["result"], mine["shootout"]
            )

            return True

        # Penales a mano: solo si mirás el partido y quedó igualado
        if (
            watch and MANUAL_PENALTIES and not self.auto_playing
            and mine["shootout"] is not None
        ):

            self.open_pending(
                kind, kind, stage + 1, now, items, None,
                mine["result"], mine["shootout"]
            )

            return True

        return self.finish_cup_match(cup, kind, items, now)

    def finish_cup_match(self, cup, kind, items, now):
        """Anota la ronda de copa ya jugada y lo que deja tu partido."""

        names = cup_stage_names(cup)
        stage = cup["stage"]

        detail = self.commit_cup_stage(cup, kind, items)

        advanced = detail["tie"]["winner"] == 0

        self.register_cup_match(detail, stage, advanced, cup, kind)

        if not advanced:

            cup["status"] = "eliminated"

            # El resto del cuadro se juega solo
            while cup["stage"] < len(names):
                self.play_cup_stage(cup, kind)

        elif cup["stage"] >= len(names):

            cup["status"] = "champion"
            self.award_trophy(kind)

        self.next_match_at = now + MATCH_COOLDOWN
        self.schedule_auto(now)

        self.after_match()

        return True

    def register_cup_match(self, detail, stage, advanced, cup=None,
                           kind="cup"):

        cup = self.cup if cup is None else cup
        names = cup_stage_names(cup)

        home = detail["home"]
        away = detail["away"]
        result = detail["result"]
        shootout = detail["shootout"]

        player_is_home = home["is_player"]

        if player_is_home:
            mine, theirs = result["home_goals"], result["away_goals"]
            rival = away
        else:
            mine, theirs = result["away_goals"], result["home_goals"]
            rival = home

        classic = bool(rival.get("classic"))

        base_reward, bonus = self.match_rewards(
            cup_stage_prize(cup, stage, advanced, self.division),
            goal_bonus(mine, theirs, self.division),
            classic
        )
        reward = self.earn(base_reward + bonus)

        self.register_stats(
            result.get("authors", {}).get(
                "home" if player_is_home else "away", []
            )
        )

        self.count_match(
            mine, theirs, "win" if advanced else "loss", reward, classic,
            rival["name"], cup["name"], player_is_home
        )

        if advanced:
            self.bump("cup_ties_won")

        self.feed_match_facts(
            self.match_facts(result, player_is_home, mine, theirs, classic)
            | {"won": advanced, "cup_tie": advanced}
        )

        penalties = None

        if shootout is not None:

            penalties = [shootout["home"], shootout["away"]]

        self.last_match = {
            "home": home["name"],
            "away": away["name"],
            "home_goals": result["home_goals"],
            "away_goals": result["away_goals"],
            "player_is_home": player_is_home,
            "result": "win" if advanced else "loss",
            "reward": reward,
            "base_reward": base_reward,
            "goal_bonus": bonus,
            "events": result["events"],
            "round": stage + 1,
            "competition": kind,
            "cup_name": cup["name"],
            "stage": stage,
            "stage_name": names[stage],
            "penalties": penalties,
            "penalty_events": shootout["events"] if shootout else [],
            "advanced": advanced,
            "auto": self.auto_playing,
            "classic": classic
        }

        # V43: los torneos tienen menos rondas y artículo propio
        if kind in TOURNAMENTS:
            self.last_match["stages"] = len(names)
            self.last_match["cup_article"] = TOURNAMENTS[kind]["article"]

            if stage + 1 < len(names):
                self.last_match["next_stage_name"] = names[stage + 1]

        self.apply_incidents(result["events"])

        if classic:
            self.record_classic(
                "cup", names[stage], player_is_home, mine, theirs,
                advanced, False,
                None if penalties is None
                else [
                    penalties[0] if player_is_home else penalties[1],
                    penalties[1] if player_is_home else penalties[0]
                ]
            )

        score = f"{mine}-{theirs}"

        if penalties is not None:
            mine_pen = penalties[0] if player_is_home else penalties[1]
            theirs_pen = penalties[1] if player_is_home else penalties[0]
            score += f" ({mine_pen}-{theirs_pen} en los penales)"

        if advanced and stage == len(names) - 1:
            ending = (
                f"¡Campeones {tournament_of(kind)}!" if kind in TOURNAMENTS
                else f"¡Campeones de la {cup['name']}!"
            )
        elif advanced:
            ending = f"Pasaron a la {names[stage + 1]}."
        else:
            ending = "Quedaron eliminados."

        self.add_message(
            f"{'¡Clásico! ' if classic else ''}"
            f"{cup['name']}, {names[stage]}: {score}. "
            f"{ending} +${reward}."
        )

    def cup_tie_view(self, tie, cup=None):

        def name(team_id):
            return self.team_by_id(team_id, cup)["name"]

        return {
            "home": name(tie["home"]),
            "away": name(tie["away"]),
            "home_goals": tie["home_goals"],
            "away_goals": tie["away_goals"],
            "penalties": tie["penalties"],
            "winner": None if tie["winner"] is None else name(tie["winner"]),
            "has_player": 0 in (tie["home"], tie["away"]),
            "classic": (
                0 in (tie["home"], tie["away"])
                and any(
                    self.team_by_id(t, cup).get("classic")
                    for t in (tie["home"], tie["away"])
                )
            )
        }

    def cup_view(self, now, cup=None):

        cup = self.cup if cup is None else cup

        if cup is None:
            return None

        names = cup_stage_names(cup)
        alive = cup["status"] == "alive"
        stage = cup["stage"]

        rounds = []

        for index in range(len(names)):

            size = 2 ** (len(names) - 1 - index)

            if index < len(cup["rounds"]):
                rounds.append([
                    self.cup_tie_view(t, cup) for t in cup["rounds"][index]
                ])
            else:
                rounds.append([
                    {
                        "home": None,
                        "away": None,
                        "home_goals": None,
                        "away_goals": None,
                        "penalties": None,
                        "winner": None,
                        "has_player": False,
                        "classic": False
                    }
                    for _ in range(size)
                ])

        next_match = None

        if alive:

            tie = self.player_cup_tie(cup)
            player_is_home = tie["home"] == 0
            rival = self.team_by_id(
                tie["away"] if player_is_home else tie["home"], cup
            )

            next_match = {
                "home": self.team_by_id(tie["home"], cup)["name"],
                "away": self.team_by_id(tie["away"], cup)["name"],
                "player_is_home": player_is_home,
                "rival_strength": round(rival["strength"], 1),
                "classic": bool(rival.get("classic")),
                "stage_name": names[stage],
                "prize": self.inc(
                    cup_stage_prize(cup, stage, True, cup["division"])
                )
            }

        # La ronda en la que quedaste afuera
        exit_stage_name = None

        if cup["status"] == "eliminated":
            for index, ties in enumerate(cup["rounds"]):
                if any(0 in (t["home"], t["away"]) for t in ties):
                    exit_stage_name = names[index]

        champion = cup["champion"]

        return {
            "name": cup["name"],
            "status": cup["status"],
            "stage": stage,
            "stage_names": list(names),
            "stage_name": names[min(stage, len(names) - 1)],
            "exit_stage_name": exit_stage_name,
            "champion_name": (
                None if champion is None
                else self.team_by_id(champion, cup)["name"]
            ),
            "available": self.cup_open(cup),
            "unlock_round": cup_unlock_rounds(cup)[stage] if alive else None,
            "prizes": {
                "win": [
                    self.inc(
                        cup_stage_prize(cup, i, True, cup["division"])
                    )
                    for i in range(len(names))
                ],
                "loss": self.inc(
                    cup_stage_prize(cup, 0, False, cup["division"])
                )
            },
            "next_match": next_match,
            "rounds": rounds
        }

    # ======================================================
    # TROFEOS
    # ======================================================

    def award_trophy(self, kind):

        if kind in TOURNAMENTS:
            return self.award_tournament(kind)

        if kind == "cup":
            name = CUP_NAMES[self.division]
        elif kind == "confines":
            name = CONFINES_NAME
        else:
            name = DIVISION_NAMES[self.division]

        self.trophies.append({
            "kind": kind,
            "division": self.division,
            "name": name,
            "season": self.season
        })

        self.titles += 1

        # La copa o los Confines pueden ganarse con la temporada ya cerrada
        if kind in ("cup", "confines"):
            for row in self.history:
                if row["season"] == self.season:
                    row[kind] = True

        for player in self.all_players():
            player["titles"] = player.get("titles", 0) + 1

        self.change_fans(FANS_TITLE)
        self.feed_dream("title", self.all_players())

        self.add_message(f"¡Campeones de la {name}! (temporada {self.season})")

        if kind == "league":

            # Un título de liga es el pasaje a la próxima Copa de los Confines
            self.confines_ticket = True

        elif kind == "confines":

            self.gloria += CONFINES_GLORY
            self.add_message(f"+{CONFINES_GLORY} de Gloria por la {name}.")

        # Liga y copa de la misma temporada: doblete
        if kind in ("league", "cup"):

            other = "cup" if kind == "league" else "league"

            if any(
                t["kind"] == other and t.get("season") == self.season
                for t in self.trophies
            ):
                self.bump("doubles")

    def trophy_view(self):

        shelf = []

        for division in range(LOWEST_DIVISION, 0, -1):

            for kind in ("league", "cup"):

                won = [
                    t for t in self.trophies
                    if t["kind"] == kind and t["division"] == division
                ]

                seasons = [
                    t["season"] for t in won if t["season"] is not None
                ]

                shelf.append({
                    "kind": kind,
                    "division": division,
                    "name": (
                        CUP_NAMES[division] if kind == "cup"
                        else DIVISION_NAMES[division]
                    ),
                    "count": len(won),
                    "last_season": max(seasons) if seasons else None
                })

        confines = [t for t in self.trophies if t["kind"] == "confines"]
        seasons = [t["season"] for t in confines if t["season"] is not None]

        return {
            "shelf": shelf,
            "confines": {
                "kind": "confines",
                "division": 1,
                "name": CONFINES_NAME,
                "count": len(confines),
                "last_season": max(seasons) if seasons else None
            },
            "recent": [
                dict(t) for t in reversed(self.trophies[-TROPHY_RECENT:])
            ]
        }

    # ======================================================
    # EDAD, RETIRO Y SALÓN DE LA FAMA
    # ======================================================

    def advance_ages(self):
        """Un año más para todos, también los juveniles."""

        for player in self.all_players():
            if isinstance(player.get("age"), int):
                player["age"] += 1

        youths = list(self.academy)
        youths += self.pending_youths()

        for youth in youths:
            youth["age"] = min(youth["age"] + 1, YOUTH_AGE_CAP)

    def due_to_retire(self, player):

        if never_retires(player):
            return False

        age = player.get("age")
        retire_age = player.get("retire_age")

        return (
            isinstance(age, int)
            and isinstance(retire_age, int)
            and age >= retire_age
        )

    def emergency_youth(self, retiree):
        """El pibe que sube de apuro cuando se retira un titular y no hay
        nadie en el banco para ese puesto (sin tocar self.rng)."""

        rng = private_rng("emer", self.season, retiree["id"])

        first = FIRST_NAMES[rng.randint(0, len(FIRST_NAMES) - 1)]
        last = LAST_NAMES[rng.randint(0, len(LAST_NAMES) - 1)]

        name = f"{first} {last}"
        level = max(1, round(EMERGENCY_LEVEL_RATIO * retiree["level"]))

        player = {
            "id": self.next_player_id,
            "name": name,
            "position": slot_position(retiree),
            "talent": EMERGENCY_TALENT,
            "level": level,
            "xp": 0.0,
            "income_progress": 0.0,
            "level_cap": level_cap_for(EMERGENCY_TALENT, level),
            **new_career(name, EMERGENCY_TALENT, EMERGENCY_AGE, self.season),
            **new_player_stats(),
            "country": guess_country(name, None, self.home_country())
        }

        self.next_player_id += 1

        return player

    def induct(self, player, to_season):
        """Lo mete en el Salón de la Fama si se lo ganó. Devuelve True si
        quedó adentro."""

        matches = player.get("matches", 0)
        goals = player.get("goals", 0)
        titles = player.get("titles", 0)
        awards = len(player.get("awards", []))

        if not (
            matches >= HALL_MIN_MATCHES
            or goals >= HALL_MIN_GOALS
            or titles >= HALL_MIN_TITLES
            or awards >= HALL_MIN_AWARDS
        ):
            return False

        stats = self.player_stats(player)

        entry = {
            "name": player["name"],
            "position": player["position"],
            "rarity": rarity_of(player["talent"]),
            "trait": player.get("trait"),
            "from_season": player.get("joined_season"),
            "to_season": to_season,
            "age": player.get("age"),
            "matches": matches,
            "goals": goals,
            "titles": titles,
            "awards": awards,
            "level": player["level"],
            "overall": stats["overall"],
            "score": matches + 2 * goals + 10 * titles + 15 * awards,
            "country": self.ensure_country(player)
        }

        self.hall_of_fame.append(entry)
        self.hall_of_fame.sort(key=lambda e: -e["score"])
        self.hall_of_fame = self.hall_of_fame[:HALL_MAX]

        return any(e is entry for e in self.hall_of_fame)

    def retire_player(self, player, to_season):
        """Despedida: cobra como si lo vendieras, queda en la historia y su
        puesto se cubre si era titular."""

        value = sell_value(player["talent"], player["level"])

        self.coins += value
        self.drop_bids_for(player["id"])
        self.forget_captain(player["id"])

        matches = player.get("matches", 0)
        goals = player.get("goals", 0)

        self.add_message(
            f"Se retiró {player['name']} después de "
            f"{matches} {'partido' if matches == 1 else 'partidos'} y "
            f"{goals} {'gol' if goals == 1 else 'goles'}. +${value}."
        )

        if self.induct(player, to_season):
            self.add_message(f"{player['name']} entra al Salón de la Fama.")

    def retire_players(self):
        """Se retiran los que llegaron a su edad de retiro. Primero el
        banco, así un suplente que también se va no cubre a nadie."""

        to_season = self.season - 1
        names = []

        for player in [p for p in self.bench if self.due_to_retire(p)]:

            self.bench = [p for p in self.bench if p is not player]
            self.retire_player(player, to_season)

            names.append(player["name"])

        for index, player in enumerate(list(self.players)):

            if not self.due_to_retire(player):
                continue

            self.retire_player(player, to_season)

            names.append(player["name"])

            replacement = self.best_bench_for(slot_position(player))

            if replacement is None:

                replacement = self.emergency_youth(player)
                self.players[index] = replacement

                self.add_message(
                    f"Subió de apuro el pibe {replacement['name']} "
                    f"para cubrir el puesto."
                )

            else:

                self.replace_starter(index, replacement)

                self.add_message(
                    f"{replacement['name']} pasa a ser titular "
                    f"en lugar de {player['name']}."
                )

        self.bump("retirements", len(names))

        return names

    def retiring_view(self):
        """Los que se retiran al pasar de temporada (su última temporada)."""

        rows = []

        for is_starter, group in ((True, self.players), (False, self.bench)):

            for player in group:

                age = player.get("age")
                retire_age = player.get("retire_age")

                if (
                    isinstance(age, int)
                    and isinstance(retire_age, int)
                    and retire_age - age <= 1
                ):
                    rows.append({
                        "id": player["id"],
                        "name": player["name"],
                        "position": player["position"],
                        "is_starter": is_starter
                    })

        return rows

    def hall_view(self):

        return [
            {
                **entry,
                "rarity_name": rarity_name(entry["rarity"]),
                "trait_name": trait_name(entry.get("trait")),
                **country_fields(self.ensure_country(entry))
            }
            for entry in self.hall_of_fame
        ]

    # ======================================================
    # OFERTAS POR TUS JUGADORES
    # ======================================================

    def find_bid(self, bid_id):
        for bid in self.bids:
            if bid["id"] == bid_id:
                return bid
        return None

    def drop_bids_for(self, player_id):
        self.bids = [b for b in self.bids if b["player_id"] != player_id]

    def update_bids(self):
        """Después de cada partido: vencen las ofertas viejas y, cada
        BID_CHECK_MATCHES partidos, puede llegar una nueva."""

        for bid in list(self.bids):

            player = self.find_player(bid["player_id"])

            bid["matches_left"] -= 1

            if player is None:
                self.bids.remove(bid)
                continue

            if bid["matches_left"] <= 0:

                self.bids.remove(bid)

                self.add_message(
                    f"{bid['club']} retiró la oferta por {player['name']}."
                )

        if self.match_count % BID_CHECK_MATCHES == 0:
            self.refresh_wants_out_bids()

        if (
            self.match_count % BID_CHECK_MATCHES == 0
            and len([b for b in self.bids if not b.get("forced")]) < BID_SLOTS
        ):
            self.create_bid()

    def create_bid(self):

        rng = private_rng("bid", self.season, self.match_count)

        if rng.random() >= BID_CHANCE:
            return None

        open_ids = {b["player_id"] for b in self.bids}

        candidates = []

        for group, weight in (
            (self.bench, BID_BENCH_WEIGHT), (self.players, BID_STARTER_WEIGHT)
        ):

            for player in group:

                if player["id"] in open_ids:
                    continue

                if rarity_of(player["talent"]) in ("crack", "legend"):
                    candidates.append((player, weight * BID_RARE_MULT))
                else:
                    candidates.append((player, weight))

        if not candidates:
            return None

        roll = rng.random() * sum(w for _, w in candidates)
        accumulated = 0
        chosen = candidates[-1][0]

        for player, weight in candidates:

            accumulated += weight

            if roll < accumulated:
                chosen = player
                break

        value = player_value(chosen["talent"], chosen["level"])

        amount = max(
            round(
                value
                * rng.uniform(*BID_MULT)
                * bid_age_factor(chosen.get("age"))
            ),
            round(
                BID_MIN_OVER_SELL
                * sell_value(chosen["talent"], chosen["level"])
            )
        )

        # Un club de la división de abajo (distinto de tus rivales)
        clubs = DIVISION_CLUBS.get(
            max(1, self.division - 1),
            {"prefixes": TEAM_PREFIXES, "places": TEAM_PLACES}
        )

        taken = {t["name"] for t in self.league["teams"]}
        taken.add(self.club_name)

        club = None

        for _ in range(30):

            prefix = clubs["prefixes"][
                rng.randint(0, len(clubs["prefixes"]) - 1)
            ]
            place = clubs["places"][rng.randint(0, len(clubs["places"]) - 1)]

            club = f"{prefix} {place}"

            if club not in taken:
                break

        bid = {
            "id": self.next_bid_id,
            "player_id": chosen["id"],
            "club": club,
            "amount": amount,
            "matches_left": BID_DEADLINE_MATCHES
        }

        self.next_bid_id += 1
        self.bids.append(bid)

        self.add_message(
            f"{club} ofrece ${amount} por {chosen['name']}. "
            f"Tenés {BID_DEADLINE_MATCHES} partidos para decidir."
        )

        return bid

    def bid_needs_replacement(self, player):
        return (
            self.is_starter(player["id"])
            and self.best_bench_for(slot_position(player)) is None
        )

    def accept_bid(self, bid_id):

        bid = self.find_bid(bid_id)

        if bid is None:
            self.add_message("Esa oferta ya no está.")
            return False

        player = self.find_player(bid["player_id"])

        if player is None:
            self.bids.remove(bid)
            self.add_message("Ese jugador ya no está en el club.")
            return False

        replacement = None

        if self.is_starter(player["id"]):

            replacement = self.best_bench_for(slot_position(player))

            if replacement is None:
                self.add_message(
                    "No tenés reemplazo en el banco para ese puesto."
                )
                return False

            index = next(
                i for i, p in enumerate(self.players) if p is player
            )

            self.replace_starter(index, replacement)

        else:

            self.bench = [p for p in self.bench if p is not player]

        self.coins += bid["amount"]
        self.drop_bids_for(player["id"])
        self.forget_captain(player["id"])
        self.bump("bids_accepted")
        self.bump("sales")

        if replacement is None:
            self.add_message(
                f"Vendiste a {player['name']} a {bid['club']}. "
                f"+${bid['amount']}."
            )
        else:
            self.add_message(
                f"Vendiste a {player['name']} a {bid['club']}. "
                f"+${bid['amount']}. Entra {replacement['name']}."
            )

        return True

    def reject_bid(self, bid_id):

        bid = self.find_bid(bid_id)

        if bid is None:
            self.add_message("Esa oferta ya no está.")
            return False

        self.bids.remove(bid)

        player = self.find_player(bid["player_id"])

        if player is not None:
            self.add_message(
                f"Rechazaste la oferta de {bid['club']} por "
                f"{player['name']}."
            )

        return True

    def bid_view(self, bid):

        player = self.find_player(bid["player_id"])
        rarity = rarity_of(player["talent"])

        return {
            "id": bid["id"],
            "club": bid["club"],
            "amount": bid["amount"],
            "matches_left": bid["matches_left"],
            "player": {
                "id": player["id"],
                "name": player["name"],
                "position": player["position"],
                "level": player["level"],
                "rarity": rarity,
                "rarity_name": rarity_name(rarity),
                "is_starter": self.is_starter(player["id"]),
                "age": player.get("age"),
                "trait": player.get("trait"),
                "trait_name": trait_name(player.get("trait")),
                **country_fields(self.ensure_country(player))
            },
            "sell_value": sell_value(player["talent"], player["level"]),
            "wants_out": bool(bid.get("forced")),
            "needs_replacement": self.bid_needs_replacement(player)
        }

    # ======================================================
    # CONTADORES Y EFECTOS
    # ======================================================

    def win_unit(self):
        """La unidad de premio de las metas: lo que paga ganar un partido
        en la división de ahora (así todo escala con la categoría)."""

        return match_reward("win", self.division)

    def bump(self, key, amount=1):
        """Suma a un contador de por vida y alimenta los objetivos."""

        if amount <= 0:
            return

        if key in self.stats:
            self.stats[key] += amount

        self.feed_objectives(key, amount)

    def update_records(self, mine, theirs, outcome, rival, competition,
                       player_is_home):
        """Récords del club: goleada a favor y en contra, partido con más
        goles propios y racha de victorias. No toca self.rng."""

        records = self.records

        match = {
            "season": self.season, "competition": competition,
            "rival": rival, "mine": mine, "theirs": theirs,
            "home": player_is_home
        }

        best = records["biggest_win"]

        if mine > theirs and (
            best is None
            or (mine - theirs, mine)
            > (best["mine"] - best["theirs"], best["mine"])
        ):
            records["biggest_win"] = dict(match)

        worst = records["worst_loss"]

        if theirs > mine and (
            worst is None
            or (theirs - mine, theirs)
            > (worst["theirs"] - worst["mine"], worst["theirs"])
        ):
            records["worst_loss"] = dict(match)

        top = records["top_score_match"]

        if mine > 0 and (top is None or mine > top["mine"]):
            records["top_score_match"] = dict(match)

        if outcome == "win":
            records["streak"] += 1
            records["best_streak"] = max(
                records["best_streak"], records["streak"]
            )
        else:
            records["streak"] = 0

    def count_match(self, mine, theirs, outcome, reward, classic,
                    rival="", competition="league", player_is_home=True):
        """Un partido de tu club (liga, copa o Confines) en los contadores."""

        self.bump("matches")
        self.bump({"win": "wins", "draw": "draws", "loss": "losses"}[outcome])
        self.bump("goals_for", mine)
        self.bump("goals_against", theirs)

        if theirs == 0:
            self.bump("clean_sheets")

        if outcome == "win" and mine - theirs >= BIG_WIN_MARGIN:
            self.bump("big_wins")

        if mine - theirs >= OBJ_BIG_MARGIN:
            self.bump("big3")

        if outcome == "win" and not player_is_home:
            self.bump("away_wins")

            if theirs == 0:
                self.bump("away_clean_wins")

        if outcome == "win" and mine - theirs == 1:
            self.bump("narrow_wins")

        if outcome == "win" and classic:
            self.bump("classic_wins")

        self.bump("match_coins", reward)

        self.update_fans(outcome, classic)

        self.update_records(
            mine, theirs, outcome, rival, competition, player_is_home
        )

        self.track_sponsor(outcome == "win")

    def effect_mult(self, key, player_id=None):
        """Producto de los efectos activos de esa clase (1.0 si no hay).
        Los que son de un jugador solo cuentan para él."""

        mult = 1.0

        for effect in self.effects:

            if effect["key"] != key:
                continue

            if (
                effect["player_id"] is not None
                and effect["player_id"] != player_id
            ):
                continue

            mult *= effect["value"]

        return mult

    def add_effect(self, key, matches, value, player_id=None):

        self.effects.append({
            "key": key,
            "player_id": player_id,
            "value": value,
            "matches_left": matches
        })

    def update_effects(self):
        """Después de cada partido: los efectos gastan uno y se van los que
        se acabaron o los de jugadores que ya no están."""

        kept = []

        for effect in self.effects:

            effect["matches_left"] -= 1

            if (
                effect["player_id"] is not None
                and self.find_player(effect["player_id"]) is None
            ):
                continue

            if effect["matches_left"] <= 0:

                if (
                    effect["key"] == "sponsor"
                    and effect["value"] < EVENT_SPONSOR_WINS
                ):
                    self.add_message(
                        "Se terminó el desafío del sponsor: no llegaste a "
                        f"{EVENT_SPONSOR_WINS} victorias y no hay premio."
                    )

                continue

            kept.append(effect)

        self.effects = kept

    def track_sponsor(self, won):
        """El desafío del sponsor cuenta victorias y paga a la tercera."""

        for effect in list(self.effects):

            if effect["key"] != "sponsor":
                continue

            if won:
                effect["value"] += 1

            if effect["value"] >= EVENT_SPONSOR_WINS:

                prize = self.inc(EVENT_SPONSOR_PRIZE * self.win_unit())

                self.coins += prize
                self.effects.remove(effect)

                self.add_message(
                    f"¡Desafío cumplido! El sponsor paga ${prize}."
                )

    def effects_view(self):

        rows = []

        for effect in self.effects:

            player = (
                None if effect["player_id"] is None
                else self.find_player(effect["player_id"])
            )

            detail = None

            if effect["key"] == "sponsor":
                detail = (
                    f"{int(effect['value'])}/{EVENT_SPONSOR_WINS} victorias"
                )

            rows.append({
                "key": effect["key"],
                "label": EFFECT_LABELS[effect["key"]],
                "detail": detail,
                "player_id": effect["player_id"],
                "player": None if player is None else player["name"],
                "matches_left": effect["matches_left"]
            })

        return rows

    # ======================================================
    # OBJETIVOS DIARIOS
    # ======================================================

    def objective_day(self, now):
        return int((now + OBJ_DAY_OFFSET) // 86400)

    def objective_eligible(self, key):

        if key == "train":
            return any(
                p["level"] < p.get("level_cap", NATURAL_MAX_LEVEL)
                for p in self.players
            )

        if key == "cup":
            return self.cup is not None and self.cup["status"] == "alive"

        if key == "build":
            return any(
                self.facilities[k] < FACILITIES[k]["max_level"]
                for k in FACILITY_ORDER
            )

        if key == "levels":
            return self.objective_eligible("train")

        if key == "sell":
            return len(self.bench) > 0 or len(self.bids) > 0

        if key in ("search", "scout"):
            return self.coins > 0

        if key == "motivate":
            return any(
                not in_special_training(p) for p in self.all_players()
            )

        return True

    def build_objectives(self, day):
        """Los 3 objetivos del día: sorteo propio (día y era), así que no
        toca self.rng. Los premios se fijan con la división de ahora."""

        rng = private_rng("obj", day, self.era)

        pool = [o for o in OBJECTIVES if self.objective_eligible(o[0])]

        rng.shuffle(pool)

        unit = self.win_unit()
        items = []

        for key, _, targets, _ in pool[:OBJ_COUNT]:

            level = "easy" if rng.random() < 0.5 else "hard"
            target = targets[0 if level == "easy" else 1]

            if key == "cash":
                target *= unit

            items.append({
                "key": key,
                "level": level,
                "target": target,
                "progress": 0,
                "reward": round(OBJ_REWARD[level] * unit),
                "claimed": False
            })

        return {
            "day": day,
            "items": items,
            "bonus_reward": round(OBJ_BONUS * unit),
            "bonus_claimed": False,
            "challenge": self.build_challenge(day)
        }

    def challenge_eligible(self, key):

        if key == "captain":
            return self.captain_player() is not None

        if key == "star":
            return any(
                p.get("real_player_id") in REAL_PLAYER_BY_ID
                for p in self.players
            )

        if key == "cup":
            return self.cup is not None and self.cup["status"] == "alive"

        if key == "classic":

            league = self.league

            if league is None or league["finished"]:
                return False

            classic_ids = {
                t["id"] for t in league["teams"] if t.get("classic")
            }

            return any(
                (a == 0 and b in classic_ids) or (b == 0 and a in classic_ids)
                for pairs in league["fixture"][league["round"]:]
                for a, b in pairs
            )

        return True

    def build_challenge(self, day):
        """El desafío del día: uno solo, sorteo propio (día y era), así que
        no toca self.rng. Paga lo de ganar CHALLENGE_REWARD partidos."""

        rng = private_rng("chal", day, self.era)

        pool = [c for c in CHALLENGES if self.challenge_eligible(c[0])]

        key = pool[rng.randint(0, len(pool) - 1)][0]

        return {
            "key": key,
            "target": 1,
            "progress": 0,
            "reward": round(OBJ_CHALLENGE_REWARD * self.win_unit()),
            "claimed": False
        }

    def match_facts(self, result, player_is_home, mine, theirs, classic):
        """Lo que pasó en un partido de tu club, para el desafío del día."""

        mine_side = "home" if player_is_home else "away"
        mine_n = theirs_n = 0
        trailed = False
        deficit = 0

        for event in result.get("events", []):

            if event.get("kind", "goal") != "goal":
                continue

            if event.get("side") == mine_side:
                mine_n += 1
            else:
                theirs_n += 1

            if theirs_n > mine_n:
                trailed = True

            deficit = max(deficit, theirs_n - mine_n)

        authors = result.get("authors", {}).get(mine_side, [])
        captain = self.captain_player()

        stars = 0

        for author in set(authors):

            scorer = self.find_player(author)

            if scorer is not None and (
                scorer.get("real_player_id") in REAL_PLAYER_BY_ID
            ):
                stars += 1

        return {
            "win": mine > theirs,
            "away": not player_is_home,
            "mine": mine,
            "clean": theirs == 0,
            "comeback": trailed and mine > theirs,
            "brace": any(authors.count(a) >= 2 for a in set(authors)),
            "classic": classic,
            "won": mine > theirs,
            "cup_tie": False,
            "diff": mine - theirs,
            "hattricks": sum(1 for a in set(authors) if authors.count(a) >= 3),
            "captain_in": captain is not None,
            "captain_scored": (
                captain is not None and captain["id"] in authors
            ),
            "star_scored": stars > 0,
            "down2": deficit >= 2 and mine > theirs
        }

    def feed_match_facts(self, facts):
        """Lo que dejó un partido de tu club: contadores de logros y
        desafío del día."""

        if facts.get("hattricks"):
            self.bump("hat_tricks", facts["hattricks"])

        if facts.get("captain_in") and facts.get("won"):
            self.bump("captain_wins")

        self.note_chemistry()
        self.feed_challenge(facts)

    def note_chemistry(self):
        """Guarda la mejor química del once (en % del tope)."""

        if CHEMISTRY_CAP <= 0:
            return

        pct = int(
            100 * chemistry(self.players, self.season) / CHEMISTRY_CAP + 1e-6
        )

        if pct > self.stats["chem_best"]:
            self.stats["chem_best"] = min(100, pct)

    def feed_challenge(self, facts):
        """Cumple el desafío del día si el partido lo cumplió."""

        challenge = (self.objectives or {}).get("challenge")

        if challenge is None or challenge["progress"] >= challenge["target"]:
            return

        key = challenge["key"]

        done = {
            "away_clean": facts["win"] and facts["away"] and facts["clean"],
            "comeback": facts["comeback"],
            "brace": facts["brace"],
            "four": facts["mine"] >= 4,
            "classic": facts["classic"] and facts["won"],
            "cup": facts["cup_tie"],
            "big5": facts["win"] and facts.get("diff", 0) >= 5,
            "hattrick": facts.get("hattricks", 0) > 0,
            "narrow": (
                facts["win"] and facts["mine"] == 1 and facts["clean"]
            ),
            "captain": bool(facts.get("captain_scored")),
            "star": bool(facts.get("star_scored")),
            "down2": bool(facts.get("down2"))
        }[key]

        if done:
            challenge["progress"] = challenge["target"]

    def claim_challenge(self):

        challenge = (self.objectives or {}).get("challenge")

        if challenge is None:
            self.add_message("No hay desafío para cobrar.")
            return False

        if challenge["claimed"]:
            self.add_message("Ya cobraste el desafío del día.")
            return False

        if challenge["progress"] < challenge["target"]:
            self.add_message("Todavía no cumpliste el desafío del día.")
            return False

        challenge["claimed"] = True
        reward = self.inc(challenge["reward"])
        self.coins += reward

        self.bump("objectives_done")

        self.add_message(f"Desafío cumplido: +${reward}.")

        return True

    def update_objectives(self, now):
        """Al final de cada tick: si cambió el día, objetivos nuevos (lo que
        no cobraste se pierde). Las partidas viejas reciben su desafío."""

        day = self.objective_day(now)

        if self.objectives is None or self.objectives["day"] != day:
            self.objectives = self.build_objectives(day)
        elif "challenge" not in self.objectives:
            self.objectives["challenge"] = self.build_challenge(day)

    def feed_objectives(self, key, amount):

        if self.objectives is None:
            return

        for item in self.objectives["items"]:

            counters = next(o[3] for o in OBJECTIVES if o[0] == item["key"])

            if key in counters:
                item["progress"] += amount

    def claim_objective(self, index):

        items = [] if self.objectives is None else self.objectives["items"]

        if (
            isinstance(index, bool)
            or not isinstance(index, int)
            or not 0 <= index < len(items)
        ):
            self.add_message("Ese objetivo no existe.")
            return False

        item = items[index]

        if item["claimed"]:
            self.add_message("Ya cobraste ese objetivo.")
            return False

        if item["progress"] < item["target"]:
            self.add_message("Todavía no cumpliste ese objetivo.")
            return False

        item["claimed"] = True
        reward = self.inc(item["reward"])
        self.coins += reward

        self.bump("objectives_done")

        self.add_message(f"Objetivo cumplido: +${reward}.")

        return True

    def objective_bonus_ready(self):

        objectives = self.objectives

        return (
            objectives is not None
            and not objectives["bonus_claimed"]
            and len(objectives["items"]) > 0
            and all(i["claimed"] for i in objectives["items"])
        )

    def claim_objective_bonus(self):

        if not self.objective_bonus_ready():
            self.add_message("Primero cobrá los tres objetivos.")
            return False

        self.objectives["bonus_claimed"] = True
        bonus = self.inc(self.objectives["bonus_reward"])
        self.coins += bonus

        self.add_message(f"¡Los tres objetivos del día! +${bonus}.")

        return True

    def objectives_view(self, now):

        objectives = self.objectives

        if objectives is None:
            return {
                "items": [],
                "challenge": None,
                "bonus": {"reward": 0, "available": False, "claimed": False},
                "resets_in": 0
            }

        items = []

        for item in objectives["items"]:

            template = next(o for o in OBJECTIVES if o[0] == item["key"])

            items.append({
                "key": item["key"],
                "level": item["level"],
                "text": count_text(template[1], item["target"]),
                "progress": min(item["progress"], item["target"]),
                "target": item["target"],
                "reward": self.inc(item["reward"]),
                "done": item["progress"] >= item["target"],
                "claimed": item["claimed"]
            })

        next_day_at = (objectives["day"] + 1) * 86400 - OBJ_DAY_OFFSET

        challenge = objectives.get("challenge")

        if challenge is not None:
            challenge = {
                "key": challenge["key"],
                "text": next(
                    c[1] for c in CHALLENGES if c[0] == challenge["key"]
                ),
                "progress": min(challenge["progress"], challenge["target"]),
                "target": challenge["target"],
                "reward": self.inc(challenge["reward"]),
                "done": challenge["progress"] >= challenge["target"],
                "claimed": challenge["claimed"]
            }

        return {
            "challenge": challenge,
            "items": items,
            "bonus": {
                "reward": self.inc(objectives["bonus_reward"]),
                "available": self.objective_bonus_ready(),
                "claimed": objectives["bonus_claimed"]
            },
            "resets_in": max(0, next_day_at - now)
        }

    # ======================================================
    # RÉCORDS E HISTORIA (V40)
    # ======================================================

    def records_view(self):
        """Récords, goleadores y apariciones de siempre (de los jugadores
        del club y del Salón de la Fama) y las temporadas cerradas."""

        def person(entry, active):
            return {
                "name": entry["name"],
                "position": entry.get("position"),
                "goals": entry.get("goals", 0),
                "matches": entry.get("matches", 0),
                "active": active,
                **country_fields(self.ensure_country(entry))
            }

        people = [person(p, True) for p in self.all_players()]
        people += [person(e, False) for e in self.hall_of_fame]

        scorers = sorted(
            (p for p in people if p["goals"] > 0),
            key=lambda p: (-p["goals"], p["matches"], p["name"])
        )
        appearances = sorted(
            (p for p in people if p["matches"] > 0),
            key=lambda p: (-p["matches"], -p["goals"], p["name"])
        )

        def match(saved):
            return None if saved is None else dict(saved)

        records = self.records
        stats = self.stats

        return {
            "totals": {
                key: stats[key] for key in (
                    "matches", "wins", "draws", "losses", "goals_for",
                    "goals_against", "clean_sheets", "classic_wins"
                )
            },
            "biggest_win": match(records["biggest_win"]),
            "worst_loss": match(records["worst_loss"]),
            "top_score_match": match(records["top_score_match"]),
            "best_streak": records["best_streak"],
            "streak": records["streak"],
            "scorers": scorers[:RECORDS_TOP],
            "appearances": appearances[:5],
            "seasons": [
                {
                    **row,
                    "division_name": DIVISION_NAMES[row["division"]]
                }
                for row in reversed(self.history)
            ],
            "cap": HISTORY_CAP
        }

    # ======================================================
    # LOGROS
    # ======================================================

    def achievement_value(self, source):

        if source == "coaches_hired":
            return max(
                self.stats["coaches_hired"], int(bool(self.legend_coach))
            )

        if source == "chem_best":
            self.note_chemistry()

        if source in self.stats:
            return self.stats[source]

        if source == "reached_top":
            return 1 if self.best_division == 1 else 0

        if source == "eternal_titles":
            return sum(
                1 for t in self.trophies
                if t["kind"] == "league" and t["division"] == 1
            )

        if source in ("cup_titles", "confines_titles"):
            kind = "cup" if source == "cup_titles" else "confines"
            return sum(1 for t in self.trophies if t["kind"] == kind)

        if source == "hall":
            return len(self.hall_of_fame)

        if source == "all_built":
            return int(all(
                self.facilities[k] >= FACILITIES[k]["max_level"]
                for k in FACILITY_ORDER
            ))

        if source == "coins":
            return self.coins

        if source == "stars":
            return max(
                self.stats["stars_signed"],
                sum(
                    1 for p in self.all_players()
                    if p.get("real_player_id") in REAL_PLAYER_BY_ID
                )
            )

        if source == "icons":
            return max(
                self.stats["icons_signed"],
                sum(
                    1 for p in self.all_players()
                    if REAL_PLAYER_BY_ID.get(
                        p.get("real_player_id"), {}
                    ).get("weight") == 1
                )
            )

        if source == "idols":
            return sum(1 for p in self.all_players() if p.get("eternal"))

        if source == "kit":
            return int(bool((self.club or {}).get("kit")))

        if source == "best_streak":
            return self.records["best_streak"]

        return 0

    def achievement_reward(self, tier):
        return self.inc(
            ACH_REWARD[min(tier, len(ACH_REWARD) - 1)] * self.win_unit()
        )

    def claim_achievement(self, key):
        """Cobra el próximo escalón alcanzado del logro (de a uno)."""

        spec = next((a for a in ACHIEVEMENTS if a[0] == key), None)

        if spec is None:
            self.add_message("Ese logro no existe.")
            return False

        _, name, _, source, tiers, glory = spec

        done = self.achievements.get(key, 0)

        if done >= len(tiers):
            self.add_message("Ya cobraste todo ese logro.")
            return False

        if self.achievement_value(source) < tiers[done]:
            self.add_message("Todavía no conseguiste ese logro.")
            return False

        reward = self.achievement_reward(done)

        self.coins += reward
        self.achievements[key] = done + 1

        text = f"Logro «{name}»: +${reward}."

        if done + 1 == len(tiers) and glory:
            self.gloria += glory
            text += f" +{glory} de Gloria."

        self.add_message(text)

        return True

    def achievements_view(self):

        rows = []

        for key, name, text, source, tiers, glory in ACHIEVEMENTS:

            value = self.achievement_value(source)
            done = self.achievements.get(key, 0)
            complete = done >= len(tiers)
            index = min(done, len(tiers) - 1)
            target = tiers[index]

            rows.append({
                "key": key,
                "name": name,
                "text": count_text(text, target),
                "value": value,
                "target": target,
                "tier": done,
                "tiers": len(tiers),
                "claimable": not complete and value >= target,
                "reward": self.achievement_reward(index),
                "glory": glory if index == len(tiers) - 1 else 0,
                "complete": complete
            })

        return rows

    def claimable_goals(self):
        """Cuántas metas hay para cobrar (el punto rojo de la pestaña)."""

        total = sum(1 for a in self.achievements_view() if a["claimable"])

        if self.objectives is not None:
            total += sum(
                1 for i in self.objectives["items"]
                if not i["claimed"] and i["progress"] >= i["target"]
            )

        if self.objective_bonus_ready():
            total += 1

        challenge = (self.objectives or {}).get("challenge")

        if (
            challenge is not None and not challenge["claimed"]
            and challenge["progress"] >= challenge["target"]
        ):
            total += 1

        return total

    # ======================================================
    # EVENTOS ALEATORIOS
    # ======================================================

    def event_targets(self, *effect_keys):
        """Titulares sin un efecto de esas clases (a quién le puede pasar)."""

        busy = {
            e["player_id"] for e in self.effects if e["key"] in effect_keys
        }

        return [p for p in self.players if p["id"] not in busy]

    def event_candidates(self):

        active = {e["key"] for e in self.effects}
        keys = []

        for key in EVENT_KEYS:

            if key in ("tv", "sponsor", "fair") and key in active:
                continue

            if key == "raise" and not self.event_targets("angry", "motivated"):
                continue

            if key == "knock" and not self.event_targets("knock"):
                continue

            keys.append(key)

        return keys

    def event_template(self, key, data):
        """(título, texto, opciones, opción por defecto) de un evento. La
        primera opción siempre es la suave y gratis."""

        w = data["w"]
        name = data.get("player", "")

        if key == "tv":
            return (
                "Partido televisado",
                "La tele quiere transmitir tu próximo partido.",
                [
                    {"key": "dale", "label": "Dale", "cost": 0,
                     "detail": "El próximo partido paga el doble."},
                    {"key": "no", "label": "Ahora no", "cost": 0,
                     "detail": "Todo sigue igual."}
                ],
                "dale"
            )

        if key == "donation":
            return (
                "Colecta de los socios",
                "Los socios juntaron plata para el club. ¿En qué la usás?",
                [
                    {"key": "plata", "label": "Plata", "cost": 0,
                     "detail": f"+${self.inc(EVENT_DONATION_COINS * w)}"},
                    {"key": "pibes", "label": "Para los pibes", "cost": 0,
                     "detail": "Todo el plantel gana "
                               f"{round(EVENT_DONATION_XP * 100)}% de la XP "
                               "que necesita para subir."}
                ],
                "plata"
            )

        if key == "sponsor":
            return (
                "Desafío del sponsor",
                f"Ganá {EVENT_SPONSOR_WINS} de los próximos "
                f"{EVENT_SPONSOR_MATCHES} partidos y te pagan "
                f"${self.inc(EVENT_SPONSOR_PRIZE * w)}.",
                [
                    {"key": "acepto", "label": "Acepto", "cost": 0,
                     "detail": "Si no llegás, no pasa nada."},
                    {"key": "paso", "label": "Paso", "cost": 0,
                     "detail": "Todo sigue igual."}
                ],
                "acepto"
            )

        if key == "raise":
            return (
                "Pedido de aumento",
                f"{name} quiere un aumento.",
                [
                    {"key": "nohay", "label": "No hay plata", "cost": 0,
                     "detail": f"Se enoja: no cobra por {EVENT_ANGRY_MATCHES} "
                               "partidos."},
                    {"key": "pagar", "label": "Pagar",
                     "cost": EVENT_RAISE_COST * w,
                     "detail": "Se motiva: +50% de XP por "
                               f"{EVENT_MOTIVATED_MATCHES} partidos."}
                ],
                "nohay"
            )

        if key == "knock":
            return (
                "Molestia muscular",
                f"{name} llegó con una molestia.",
                [
                    {"key": "juega", "label": "Que juegue igual", "cost": 0,
                     "detail": "Rinde 10% menos por "
                               f"{EVENT_KNOCK_MATCHES} partidos."},
                    {"key": "kine", "label": "Kinesiólogo",
                     "cost": round(EVENT_KNOCK_COST * w),
                     "detail": "No pasa nada."}
                ],
                "juega"
            )

        if key == "fair":
            return (
                "Kermés del club",
                "Los vecinos proponen una kermés en el club.",
                [
                    {"key": "otro", "label": "Otro día", "cost": 0,
                     "detail": "Todo sigue igual."},
                    {"key": "organizar", "label": "Organizarla",
                     "cost": EVENT_FAIR_COST * w,
                     "detail": "Tus jugadores cobran el doble por "
                               f"{EVENT_FAIR_MATCHES} partidos."}
                ],
                "otro"
            )

        return (
            "Dato de un ojeador",
            "Un ojeador conoce a un pibe y te pasa el dato.",
            [
                {"key": "plata", "label": "Plata", "cost": 0,
                 "detail": f"+${self.inc(EVENT_TIP_COINS * w)}"},
                {"key": "dato", "label": "Seguir el dato", "cost": 0,
                 "detail": "Una búsqueda gratis, de cualquier posición."}
            ],
            "plata"
        )

    def create_event(self, rng):
        """Sortea un evento con el generador que le pasan (no toca
        self.rng)."""

        keys = self.event_candidates()

        total = sum(EVENT_WEIGHTS[k] for k in keys)
        roll = rng.random() * total
        accumulated = 0
        key = keys[-1]

        for candidate in keys:

            accumulated += EVENT_WEIGHTS[candidate]

            if roll < accumulated:
                key = candidate
                break

        data = {"w": self.win_unit()}

        if key in ("raise", "knock"):

            pool = (
                self.event_targets("angry", "motivated") if key == "raise"
                else self.event_targets("knock")
            )

            # V42: los de rendimiento excelente son los que piden aumento
            if key == "raise":
                stars = [
                    p for p in pool
                    if performance_label(self.performance_score(p))
                    == "Excelente"
                ]
                pool = stars or pool

            player = pool[rng.randint(0, len(pool) - 1)]

            data["player_id"] = player["id"]
            data["player"] = player["name"]

        title, text, choices, default = self.event_template(key, data)

        self.event = {
            "id": self.next_event_id,
            "key": key,
            "title": title,
            "text": text,
            "choices": choices,
            "default": default,
            "matches_left": EVENT_DEADLINE,
            "data": data
        }

        self.next_event_id += 1

        self.add_message(f"Evento: {title}. Tenés {EVENT_DEADLINE} partidos.")

    def advance_event(self):
        """Después de cada partido: cuenta el plazo del evento pendiente y,
        si no hay, puede aparecer uno nuevo."""

        self.event_gap += 1

        if self.event is not None:

            self.event["matches_left"] -= 1

            if self.event["matches_left"] <= 0:
                self.apply_event(self.event["default"], True)

            return

        if self.event_gap < EVENT_MIN_GAP:
            return

        rng = private_rng("evt", self.era, self.season, self.stats["matches"])

        if rng.random() < EVENT_CHANCE:
            self.create_event(rng)

    def event_choice_problem(self, choice):
        """Por qué no se puede elegir esa opción ahora (None si se puede)."""

        if choice["cost"] > self.coins:
            return "No te alcanzan las monedas."

        if (
            self.event["key"] == "tip"
            and choice["key"] == "dato"
            and len(self.searches) >= MARKET_SEARCH_SLOTS
        ):
            return "No tenés lugar para otra búsqueda."

        return None

    def resolve_event(self, choice):
        return self.apply_event(choice, False)

    def apply_event(self, choice_key, forced):

        event = self.event

        if event is None:
            self.add_message("No hay ningún evento pendiente.")
            return False

        choice = next(
            (c for c in event["choices"] if c["key"] == choice_key), None
        )

        if choice is None:
            self.add_message("Esa opción no existe.")
            return False

        problem = self.event_choice_problem(choice)

        if problem is not None:
            self.add_message(problem)
            return False

        data = event["data"]
        w = data["w"]
        key = event["key"]
        player = self.find_player(data.get("player_id", -1))

        self.coins -= choice["cost"]
        self.event = None

        if forced:
            self.add_message("Se venció el plazo y se resolvió solo.")

        if key == "tv" and choice_key == "dale":

            self.add_effect("tv", 1, 2.0)
            self.add_message(
                "El próximo partido sale por la tele: paga doble."
            )

        elif key == "donation" and choice_key == "plata":

            gift = self.inc(EVENT_DONATION_COINS * w)
            self.coins += gift
            self.add_message(f"Los socios donaron ${gift}.")

        elif key == "donation":

            for member in self.all_players():
                self.add_xp(
                    member,
                    round(EVENT_DONATION_XP * xp_needed(member["level"]))
                )

            self.add_message(
                "La colecta fue para los pibes: todos ganaron XP."
            )

        elif key == "sponsor" and choice_key == "acepto":

            self.add_effect("sponsor", EVENT_SPONSOR_MATCHES, 0)
            self.add_message(
                f"Aceptaste el desafío: {EVENT_SPONSOR_WINS} victorias en "
                f"{EVENT_SPONSOR_MATCHES} partidos."
            )

        elif key == "raise" and player is not None:

            if choice_key == "nohay":

                self.add_effect(
                    "angry", EVENT_ANGRY_MATCHES, 0.0, player["id"]
                )
                self.add_message(
                    f"{player['name']} se enojó: no cobra por un rato."
                )

            else:

                self.add_effect(
                    "motivated", EVENT_MOTIVATED_MATCHES,
                    EVENT_MOTIVATED_XP, player["id"]
                )
                self.add_message(
                    f"Le pagaste a {player['name']} y está motivado."
                )

        elif key == "knock" and player is not None:

            if choice_key == "juega":

                self.add_effect(
                    "knock", EVENT_KNOCK_MATCHES, EVENT_KNOCK_MULT,
                    player["id"]
                )
                self.add_message(
                    f"{player['name']} juega con la molestia."
                )

            else:

                self.add_message(
                    f"El kinesiólogo arregló a {player['name']}."
                )

        elif key == "fair" and choice_key == "organizar":

            self.add_effect("fair", EVENT_FAIR_MATCHES, 2.0)
            self.add_message(
                "Salió una kermés bárbara: los jugadores cobran el doble."
            )

        elif key == "tip" and choice_key == "plata":

            tip = self.inc(EVENT_TIP_COINS * w)
            self.coins += tip
            self.add_message(f"El dato valía ${tip}.")

        elif key == "tip":

            self.start_search(None, True)

        else:

            self.add_message("Dejaste pasar la oportunidad.")

        self.event_gap = 0
        self.bump("events_done")

        return True

    def event_view(self):

        event = self.event

        if event is None:
            return None

        choices = []

        for choice in event["choices"]:

            problem = self.event_choice_problem(choice)

            choices.append({
                **choice,
                "enabled": problem is None,
                "reason": problem,
                "default": choice["key"] == event["default"]
            })

        return {
            "id": event["id"],
            "key": event["key"],
            "title": event["title"],
            "text": event["text"],
            "choices": choices,
            "default": event["default"],
            "matches_left": event["matches_left"],
            "deadline": EVENT_DEADLINE
        }

    # ======================================================
    # COPA DE LOS CONFINES
    # ======================================================

    def start_confines(self):
        """En las temporadas de edición (cada 4) arma la copa si tenés el
        pasaje (un título de liga); si no, avisa."""

        if self.season % CONFINES_EVERY != 0:
            self.confines = None
            return

        if not self.confines_ticket:

            self.confines = None

            self.add_message(
                f"Este año se juega la {CONFINES_NAME}, pero solo entran "
                "campeones de liga."
            )

            return

        self.confines_ticket = False
        self.confines = self.build_confines()

        self.add_message(f"¡Clasificaron a la {CONFINES_NAME}!")

    def build_confines(self):
        """Tu club y 7 campeones lejanos, cada vez más fuertes (de 1,00 a
        1,30 de la fuerza base de tu categoría). Todo con generadores
        propios: no toca self.rng."""

        rng = private_rng("conf", self.season, self.era)

        names = rng.sample(list(CONFINES_CLUBS), RIVAL_COUNT)
        base = base_strength(self.division, self.top_seasons)

        teams = [new_team_record(0, self.club_name, True)]

        for i, name in enumerate(names):

            strength = (
                base
                * (CONFINES_BASE + CONFINES_STEP * i)
                * rng.uniform(*CONFINES_JITTER)
            )

            offense = strength * (0.92 + 0.16 * rng.random())
            defense = strength * (0.92 + 0.16 * rng.random())

            team = new_team_record(
                i + 1, name, False, strength, offense, defense
            )
            team["scorers"] = rival_figures(
                self.season, self.division, i + 1, name
            )

            team["country"] = team_country(name, "AR", 1)

            teams.append(team)

        order = list(range(LEAGUE_SIZE))
        private_rng("confdraw", self.season).shuffle(order)

        ties = [
            new_cup_tie(order[i], order[i + 1])
            for i in range(0, LEAGUE_SIZE, 2)
        ]

        return {
            "kind": "confines",
            "division": self.division,
            "season": self.season,
            "name": CONFINES_NAME,
            "rounds": [ties],
            "stage": 0,
            "status": "alive",
            "champion": None,
            "teams": teams
        }

    def confines_view(self, now):

        seasons_to_next = (
            CONFINES_EVERY - self.season % CONFINES_EVERY
        ) % CONFINES_EVERY

        edition = self.season % CONFINES_EVERY == 0

        return {
            "name": CONFINES_NAME,
            "every": CONFINES_EVERY,
            "edition": edition,
            "seasons_to_next": seasons_to_next,
            "qualified": (
                bool(self.confines_ticket) or self.confines is not None
            ),
            "unlock_rounds": list(CONFINES_UNLOCK),
            "glory": CONFINES_GLORY,
            "cup": (
                None if self.confines is None
                else self.cup_view(now, self.confines)
            )
        }

    # ======================================================
    # V43: TORNEOS, RIVALES REFORZADOS Y VENTANAS DE PASES
    # ======================================================

    def tournament_eligible(self, kind):
        """Si tu club juega ese torneo esta temporada."""

        if not TOURNAMENTS_ENABLED or kind not in TOURNAMENTS:
            return False

        if self.season < TOURNAMENT_MIN_SEASON:
            return False

        if kind == "supercup":
            return any(
                t.get("season") == self.season - 1
                and t.get("kind") in ("league", "cup")
                for t in self.trophies
            )

        if kind == "summer":
            return True

        spec = TOURNAMENTS[kind]

        if self.season % spec["every"] != spec["offset"]:
            return False

        return self.division <= 2 or any(
            t.get("kind") == "confines" for t in self.trophies
        )

    def start_tournaments(self):
        """Arma los torneos de la temporada que te tocan (generadores
        propios: no toca self.rng)."""

        self.tournaments = {}

        for kind in TOURNAMENT_ORDER:

            if not self.tournament_eligible(kind):
                continue

            self.tournaments[kind] = self.build_tournament(kind)

            self.add_message(
                f"¡Te toca {tournament_the(kind)}! Mirá la pestaña Partido."
            )

    def build_tournament(self, kind):
        """Tu club y los rivales del torneo: de la liga (Supercopa y
        Verano) o campeones de todo el mundo (Mundial)."""

        spec = TOURNAMENTS[kind]
        rng = private_rng("tour", kind, self.season, self.era)
        count = spec["size"] - 1

        if spec["pool"] == "league":
            pool = [
                t["name"] for t in self.league["teams"]
                if not t["is_player"]
            ]
        else:
            pool = list(CONFINES_CLUBS)

        names = rng.sample(pool, count)
        base = base_strength(self.division, self.top_seasons)
        low, high = spec["rivals"]
        league_country = self.league.get("country") or self.club["country"]

        teams = [new_team_record(0, self.club_name, True)]

        for i, name in enumerate(names):

            strength = base * rng.uniform(low, high)

            offense = strength * (0.92 + 0.16 * rng.random())
            defense = strength * (0.92 + 0.16 * rng.random())

            team = new_team_record(
                i + 1, name, False, strength, offense, defense
            )
            team["scorers"] = rival_figures(
                self.season, self.division, i + 1, name
            )

            if spec["pool"] == "league":
                team["country"] = team_country(
                    name, league_country, self.division
                )
            else:
                team["country"] = team_country(name, "AR", 1)

            teams.append(team)

        order = list(range(spec["size"]))
        private_rng("tourdraw", kind, self.season, self.era).shuffle(order)

        ties = [
            new_cup_tie(order[i], order[i + 1])
            for i in range(0, spec["size"], 2)
        ]

        return {
            "kind": kind,
            "division": self.division,
            "season": self.season,
            "name": spec["name"],
            "rounds": [ties],
            "stage": 0,
            "status": "alive",
            "champion": None,
            "stage_names": list(spec["stage_names"]),
            "teams": teams
        }

    def clean_tournaments(self, saved):
        """Torneos guardados: solo los de esta temporada y bien formados;
        el resto se descarta."""

        result = {}

        if not isinstance(saved, dict) or not TOURNAMENTS_ENABLED:
            return result

        for kind in TOURNAMENT_ORDER:

            cup = saved.get(kind)
            spec = TOURNAMENTS[kind]

            if cup is None:
                continue

            teams = cup.get("teams") if isinstance(cup, dict) else None

            valid = (
                self.cup_shape_ok(cup)
                and cup.get("kind") == kind
                and cup.get("season") == self.season
                and cup.get("stage_names") == list(spec["stage_names"])
                and isinstance(teams, list)
                and len(teams) == spec["size"]
                and all(
                    isinstance(t, dict)
                    and t.get("id") == index
                    and isinstance(t.get("name"), str)
                    and t.get("is_player") == (index == 0)
                    and (
                        index == 0
                        or all(
                            isinstance(t.get(k), (int, float))
                            and not isinstance(t.get(k), bool)
                            for k in ("strength", "offense", "defense")
                        )
                    )
                    for index, t in enumerate(teams)
                )
            )

            if valid:
                cup["name"] = spec["name"]
                result[kind] = cup

        return result

    def tournament_open(self, kind):
        return self.cup_open(self.tournaments.get(kind))

    def next_tournament(self):
        """El primer torneo que se puede jugar ahora (o None)."""

        for kind in TOURNAMENT_ORDER:
            if self.tournament_open(kind):
                return kind

        return None

    def play_tournament(self, kind, now, halftime=False, watch=False):

        if kind not in TOURNAMENTS:
            self.add_message("Ese torneo no existe.")
            return False

        return self.play_cup_object(
            self.tournaments.get(kind), now, kind, halftime, watch
        )

    def expire_tournaments(self):
        """Pasado el plazo, el torneo que no jugaste se pierde."""

        for kind in TOURNAMENT_ORDER:

            cup = self.tournaments.get(kind)
            deadline = TOURNAMENTS[kind]["deadline"]

            if (
                cup is not None and cup["status"] == "alive"
                and deadline is not None
                and self.league["round"] > deadline
            ):
                cup["status"] = "abandoned"
                self.add_message(
                    f"Se te pasó {tournament_the(kind)}: no se jugó a "
                    "tiempo."
                )

    def award_tournament(self, kind):
        """Título de un torneo: hinchada, sueños e historia (no suma a los
        títulos de liga, copa o Confines)."""

        spec = TOURNAMENTS[kind]

        self.tournament_titles.append({
            "kind": kind,
            "season": self.season,
            "division": self.division,
            "name": spec["name"]
        })
        self.tournament_titles = (
            self.tournament_titles[-TOURNAMENT_TITLES_CAP:]
        )

        for row in self.history:
            if row["season"] == self.season:
                done = row.setdefault("tournaments", [])

                if kind not in done:
                    done.append(kind)

        self.change_fans(FANS_TITLE if kind == "worlds" else TOURNAMENT_FANS)

        if kind in DREAM_TOURNAMENTS:
            self.feed_dream("title", self.all_players())

        self.add_message(
            f"¡Campeones {tournament_of(kind)}! (temporada {self.season})"
        )

    def next_tournament_season(self, kind):
        """Temporada de la próxima edición (los torneos que no son
        anuales)."""

        spec = TOURNAMENTS[kind]

        if "every" not in spec:
            return None

        wait = (spec["offset"] - self.season) % spec["every"]

        return self.season + (wait or spec["every"])

    def tournaments_view(self, now):

        rows = []

        for kind in TOURNAMENT_ORDER:

            spec = TOURNAMENTS[kind]
            cup = self.tournaments.get(kind)

            rows.append({
                "kind": kind,
                "name": spec["name"],
                "article": spec["article"],
                "size": spec["size"],
                "stages": len(spec["stage_names"]),
                "info": spec["info"],
                "deadline": spec["deadline"],
                "next_season": (
                    self.next_tournament_season(kind)
                    if cup is None else None
                ),
                "eligible": cup is not None or self.tournament_eligible(kind),
                "titles": sum(
                    1 for t in self.tournament_titles if t["kind"] == kind
                ),
                "cup": None if cup is None else self.cup_view(now, cup)
            })

        return {"enabled": bool(TOURNAMENTS_ENABLED), "list": rows}

    # --- Rivales que se refuerzan ---

    def rival_boost(self, name):
        return self.rival_clubs.get(name, {}).get("boost", 0.0)

    def rivals_active(self):
        return bool(
            RIVALS_ENABLED and self.division == 1 and self.top_seasons >= 1
        )

    def apply_rival_boosts(self, teams):
        """Multiplica la fuerza de los rivales reforzados (solo en primera,
        después de la primera temporada). Va después de todos los
        sorteos: no consume rng."""

        if not self.rivals_active():
            return

        for team in teams:

            boost = self.rival_boost(team["name"])

            if team["is_player"] or boost <= 0:
                continue

            factor = 1.0 + boost

            team["strength"] *= factor
            team["offense"] *= factor
            team["defense"] *= factor

    def update_rivals(self):
        """Al cerrar la temporada en primera: los tres rivales de arriba
        se refuerzan y los dos de abajo se aflojan."""

        if not RIVALS_ENABLED or self.division != 1:
            return

        table = [r for r in self.standings() if not r["is_player"]]

        top = table[:RIVAL_TOP]
        bottom = table[-RIVAL_BOTTOM:]

        for row in top:

            entry = self.rival_clubs.setdefault(
                row["name"], {"boost": 0.0, "streak": 0}
            )
            entry["boost"] = min(
                RIVAL_BOOST_CAP, round(entry["boost"] + RIVAL_BOOST_UP, 4)
            )
            entry["streak"] += 1

        for row in bottom:

            entry = self.rival_clubs.get(row["name"])

            if entry is None:
                continue

            entry["boost"] = max(
                0.0, round(entry["boost"] - RIVAL_BOOST_DOWN, 4)
            )
            entry["streak"] = 0

        for name in [
            n for n, e in self.rival_clubs.items()
            if e["boost"] <= 0 and e["streak"] <= 0
        ]:
            del self.rival_clubs[name]

        if len(self.rival_clubs) > RIVAL_CLUBS_CAP:

            keep = sorted(
                self.rival_clubs.items(), key=lambda kv: -kv[1]["boost"]
            )[:RIVAL_CLUBS_CAP]
            self.rival_clubs = dict(keep)

        leader = top[0]["name"] if top else None

        if leader is not None and leader in self.rival_clubs:

            rng = private_rng("fichaje", self.season, self.era, leader)
            player = (
                f"{FIRST_NAMES[rng.randint(0, len(FIRST_NAMES) - 1)]} "
                f"{LAST_NAMES[rng.randint(0, len(LAST_NAMES) - 1)]}"
            )

            self.add_message(
                f"{leader} fichó a {player} y viene más fuerte la "
                "temporada que viene."
            )

    def rivals_view(self):

        boosted = sorted(
            (
                {"name": n, "boost_pct": round(100 * e["boost"], 1)}
                for n, e in self.rival_clubs.items() if e["boost"] > 0
            ),
            key=lambda r: (-r["boost_pct"], r["name"])
        )

        current = {
            t["name"]: self.rival_boost(t["name"])
            for t in self.league["teams"] if not t["is_player"]
        }

        return {
            "enabled": bool(RIVALS_ENABLED),
            "active": self.rivals_active(),
            "cap_pct": round(100 * RIVAL_BOOST_CAP, 1),
            "boosted": [
                r for r in boosted if current.get(r["name"], 0) > 0
            ] if self.rivals_active() else []
        }

    # --- Ventanas de pases ---

    def check_window(self):
        """Tras las fechas 1 y 8 se abre la ventana de pases: dos ofertas
        especiales, con 25% de descuento, por 3 partidos."""

        if (
            not WINDOWS_ENABLED or self.league is None
            or self.league.get("finished")
        ):
            return

        window = self.window

        if not isinstance(window, dict) or window.get("season") != self.season:
            window = self.window = {
                "season": self.season, "summer": False, "winter": False
            }

        rounds = self.league["round"]

        for key, label, first, last in WINDOWS:

            if window[key] or not first <= rounds <= last:
                continue

            window[key] = True
            self.open_window(key, label)

            return

    def open_window(self, key, label):

        for index in range(WINDOW_OFFERS):

            rng = private_rng("win", self.era, self.season, key, index)
            offer = self.generate_offer(rng=rng, allow_real=False)

            offer["list_price"] = offer["price"]
            offer["price"] = max(
                1, round(offer["price"] * (1 - WINDOW_DISCOUNT))
            )
            offer["special"] = True
            offer["special_left"] = WINDOW_MATCHES
            offer["window"] = key

            self.market.append(offer)

        # La noticia va antes del resultado del partido que la abrió
        news = (
            f"Se abrió la ventana de pases {label}: {WINDOW_OFFERS} "
            f"ofertas especiales con {round(100 * WINDOW_DISCOUNT)}% de "
            f"descuento por {WINDOW_MATCHES} partidos."
        )

        if self.messages:
            self.messages.insert(len(self.messages) - 1, news)
            self.messages = self.messages[-20:]
        else:
            self.add_message(news)

    def update_specials(self):
        """Cada partido gasta uno de las ofertas especiales; las vencidas
        se van (también las congeladas)."""

        gone = False

        for offer in list(self.market):

            if not offer.get("special"):
                continue

            offer["special_left"] -= 1

            if offer["special_left"] <= 0:
                self.market.remove(offer)
                gone = True

        if gone:
            self.add_message("Se cerró la ventana de pases.")

    def window_view(self):

        specials = [o for o in self.market if o.get("special")]
        label = None

        if specials:
            key = specials[0].get("window")
            label = next(
                (w[1] for w in WINDOWS if w[0] == key), None
            )

        upcoming = None

        if not specials and self.league is not None:

            window = self.window

            if not isinstance(window, dict) or window.get("season") != (
                self.season
            ):
                window = {"summer": False, "winter": False}

            for key, name, first, last in WINDOWS:

                if not window[key] and self.league["round"] <= last:
                    upcoming = {
                        "name": name,
                        "round": first,
                        "now": self.league["round"] >= first
                    }
                    break

        return {
            "enabled": bool(WINDOWS_ENABLED),
            "open": bool(specials),
            "label": label,
            "matches_left": min(
                (o["special_left"] for o in specials), default=0
            ),
            "discount_pct": round(100 * WINDOW_DISCOUNT),
            "next": upcoming
        }

    # ======================================================
    # REFUNDACIÓN Y GLORIA
    # ======================================================

    def glory_level(self, key):
        return self.glory_upgrades.get(key, 0)

    def prize_mult(self):

        level = self.glory_level("socios")

        return 1 + GLORY_PRIZE_STEP * level if level else 1.0

    def scaled_prize(self, amount):

        mult = self.prize_mult()

        return round(amount * mult) if mult != 1.0 else amount

    def offline_cap(self):
        return OFFLINE_CAP + GLORY_OFFLINE_STEP * self.glory_level("aguante")

    def facility_price(self, key, level):

        cost = facility_cost(key, level)
        discount = self.glory_level("obra")

        if discount:
            cost = max(1, round(cost * (1 - GLORY_FACILITY_STEP * discount)))

        return cost

    def scout_bonus(self):

        bonus = scouting_bonus(self.facilities["scouting"])
        level = self.glory_level("semillero")

        if level:
            bonus += GLORY_SCOUT_STEP * level

        return bonus

    def start_division(self):
        return LOWEST_DIVISION - self.glory_level("atajo")

    def refound_unlocked(self):
        return self.era_top_seasons >= 1

    def refound_gain(self):
        """Gloria que da refundar ahora, con el detalle de cada parte."""

        mine = self.trophies[self.era_start["trophies"]:]

        eternal = sum(
            1 for t in mine if t["kind"] == "league" and t["division"] == 1
        )
        confines = sum(1 for t in mine if t["kind"] == "confines")
        others = len(mine) - eternal - confines
        hall = max(0, len(self.hall_of_fame) - self.era_start["hall"])

        parts = [
            ("Por refundar", REFOUND_BASE),
            (f"Liga Eterna: {eternal}", REFOUND_ETERNAL * eternal),
            (f"Copa de los Confines: {confines}", REFOUND_CONFINES * confines),
            (
                f"Otros títulos: {others}",
                min(REFOUND_OTHER_CAP, others)
            ),
            (f"Salón de la Fama: {hall}", min(REFOUND_HALL_CAP, hall))
        ]

        return {
            "total": sum(value for _, value in parts),
            "detail": [
                {"label": label, "value": value} for label, value in parts
            ]
        }

    def buy_glory_upgrade(self, key):

        spec = GLORY_SPEC.get(key)

        if spec is None:
            self.add_message("Esa mejora no existe.")
            return False

        _, name, _, maximum, base = spec

        level = self.glory_level(key)

        if level >= maximum:
            self.add_message("Esa mejora ya está al máximo.")
            return False

        cost = base * (level + 1)

        if self.gloria < cost:
            self.add_message("No te alcanza la Gloria.")
            return False

        self.gloria -= cost
        self.glory_upgrades[key] = level + 1

        self.add_message(f"Mejoraste {name} a nivel {level + 1}.")

        return True

    def refound(self, confirm, keep_id=None):
        """Prestigio: empezás de nuevo con plantel nuevo y te quedás con la
        vitrina, el Salón de la Fama, los logros, el clásico y la Gloria."""

        if confirm != REFOUND_WORD:
            self.add_message(f"Para refundar escribí {REFOUND_WORD}.")
            return False

        if not self.refound_unlocked():
            self.add_message(
                "Jugá una temporada completa en la Liga Eterna para refundar."
            )
            return False

        kept = None

        if keep_id is not None:

            if not self.glory_level("idolo"):
                self.add_message("Todavía no tenés la mejora Ídolo eterno.")
                return False

            kept = self.find_player(keep_id)

            if kept is None:
                self.add_message("Ese jugador no existe.")
                return False

            kept = copy.deepcopy(kept)

        gain = self.refound_gain()["total"]

        # Lo que se pierde
        self.season += 1
        self.era += 1
        self.gloria += gain
        self.bump("refounds")

        self.coins = (
            START_COINS
            + GLORY_COINS_STEP * self.glory_level("herencia")
        )
        self.coin_buffer = 0.0

        # Refundar perdona los préstamos
        self.loans = []
        self.loan_buffer = 0.0

        staff = self.facilities["staff"] if self.glory_level("cuerpo") else 0

        self.facilities = {key: 0 for key in FACILITY_ORDER}
        self.facilities["staff"] = staff

        self.create_squad()

        self.next_player_id = len(self.players) + 1
        self.bench = []
        self.formation = DEFAULT_FORMATION
        self.captain_id = None
        self.fans = FANS_START
        self.board = None

        if kept is not None:
            self.keep_idol(kept)

        self.academy = []
        self.missions = []
        self.market = []
        self.market_matches_left = 0
        self.searches = []
        self.bids = []
        self.effects = []
        self.event = None
        self.event_gap = 0
        self.confines = None
        self.confines_ticket = False
        self.tournaments = {}
        self.rival_clubs = {}
        self.window = None
        self.rival_transfers = None
        self.division = self.start_division()
        self.top_seasons = 0
        self.era_top_seasons = 0
        self.last_match = None
        self.last_round = []
        self.season_result = None
        self.last_retired = []
        self.next_match_at = 0.0
        self.auto["next_at"] = 0.0

        self.era_start = {
            "season": self.season,
            "trophies": len(self.trophies),
            "hall": len(self.hall_of_fame)
        }

        self.rival_transfers = None
        self.start_season()
        self.schedule_auto(self.last_tick)
        self.resolve_waits()

        self.add_message(
            f"Refundaste el club. +{gain} de Gloria. "
            f"Era {self.era}: de vuelta al potrero."
        )

        return True

    def keep_idol(self, idol):
        """El jugador que sobrevive a la refundación: mismo talento, rasgo,
        edad y carrera, pero nivel 1. Ocupa el lugar del titular nuevo de su
        puesto con menos talento."""

        same = [
            i for i, p in enumerate(self.players)
            if p["position"] == idol["position"]
        ]

        index = min(same, key=lambda i: self.players[i]["talent"])

        idol["id"] = self.players[index]["id"]
        idol["age"] = IDOL_AGE
        idol["eternal"] = True
        idol["retire_age"] = None
        idol.pop("played_as", None)
        idol["level"] = 1
        idol["xp"] = 0.0
        idol["income_progress"] = 0.0
        idol["level_cap"] = start_level_cap(idol, 1)
        idol["season_matches"] = 0
        idol["season_goals"] = 0

        for key in ("contract", "wants_out", "dream"):
            idol.pop(key, None)

        self.players[index] = idol

    def prestige_view(self):

        gain = self.refound_gain()

        upgrades = []

        for key, name, effect, maximum, base in GLORY_UPGRADES:

            level = self.glory_level(key)

            upgrades.append({
                "key": key,
                "name": name,
                "effect": effect,
                "level": level,
                "max": maximum,
                "cost": None if level >= maximum else base * (level + 1)
            })

        return {
            "era": self.era,
            "gloria": self.gloria,
            "visible": self.gloria > 0 or self.era > 1,
            "unlocked": self.refound_unlocked(),
            "gain": gain["total"],
            "gain_detail": gain["detail"],
            "upgrades": upgrades,
            "can_keep": self.glory_level("idolo") >= 1,
            "word": REFOUND_WORD,
            "era_top_seasons": self.era_top_seasons,
            "income_mult": self.income_mult(),
            "era_income_mult": ERA_INCOME_MULT
        }

    # ======================================================
    # ESTADO
    # ======================================================

    def get_state(self, now):

        power = self.team_power()
        league = self.league

        players = [self.player_view(p, True) for p in self.players]
        bench = [self.player_view(p, False) for p in self.bench]

        next_match = None

        if not league["finished"]:

            pairs = league["fixture"][league["round"]]

            for home_id, away_id in pairs:

                if home_id == 0 or away_id == 0:

                    rival_id = away_id if home_id == 0 else home_id
                    rival = self.team_by_id(rival_id)

                    next_match = {
                        "home": self.team_by_id(home_id)["name"],
                        "away": self.team_by_id(away_id)["name"],
                        "player_is_home": home_id == 0,
                        "rival_strength": round(rival["strength"], 1),
                        "classic": bool(rival.get("classic"))
                    }

                    break

        return {
            "club_name": self.club_name,
            "coins": self.coins,
            "division": self.division,
            "division_name": self.division_label(),
            "division_tier": DIVISION_NAMES[self.division],
            "season": self.season,
            "titles": self.titles,
            "league_titles": sum(
                1 for t in self.trophies if t["kind"] == "league"
            ),
            "cup_titles": sum(
                1 for t in self.trophies if t["kind"] == "cup"
            ),
            "lowest_division": LOWEST_DIVISION,
            "trophies": self.trophy_view(),
            "individual_awards": self.individual_awards_view(),
            "cup": self.cup_view(now),
            "team": {
                "offense": round(power["offense"], 1),
                "defense": round(power["defense"], 1),
                "strength": round(power["strength"], 1)
            },
            "motivations_left": max(
                0, MOTIVATE_PER_MATCH - self.motivations_used
            ),
            "motivate_limit": MOTIVATE_PER_MATCH,
            "idle_xp_per_sec": self.xp_rate(),
            "xp_multiplier": gym_multiplier(self.facilities["gym"]),
            "coins_per_sec": self.inc(self.coins_per_sec()),
            "coin_buffer": round(self.coin_buffer, 3),
            "income": self.income_summary(),
            "loans": self.loans_view(),
            "players": players,
            "bench": bench,
            "capped_starters": sum(1 for p in players if p["capped"]),
            "training_starters": sum(
                1 for p in players if p["in_special_training"]
            ),
            "bench_size": BENCH_SIZE,
            "tactics": self.tactics_view(),
            "best_xi_gain": self.best_xi_gain(),
            "retiring": self.retiring_view(),
            "hall_of_fame": self.hall_view(),
            "hall_max": HALL_MAX,
            "captain_id": self.captain_id,
            "contracts": self.contracts_view(),
            "fans": self.fans_view(),
            "board": self.board_view(),
            "chemistry": self.chemistry_view(),
            "legend_coach": self.coach_view(),
            "bids": [self.bid_view(b) for b in self.bids],
            "facilities": [self.facility_view(k) for k in FACILITY_ORDER],
            "market": {
                "offers": [self.offer_view(o) for o in self.market],
                "refresh_matches": self.market_matches_left,
                "refresh_total": MARKET_REFRESH_MATCHES,
                "size": MARKET_SIZE,
                "search_cost": self.search_cost(),
                "reroll_cost": self.market_reroll_cost(),
                "search_matches": MARKET_SEARCH_MATCHES,
                "frozen_count": self.frozen_count(),
                "freeze_slots": MARKET_FREEZE_SLOTS,
                "search_slots": MARKET_SEARCH_SLOTS,
                "search_offers": MARKET_SEARCH_OFFERS,
                "search_offers_any": MARKET_SEARCH_OFFERS_ANY,
                "searches": [self.search_view(x) for x in self.searches],
                "window": self.window_view()
            },
            "academy": {
                "size": ACADEMY_SIZE,
                "level_cap": self.academy_level_cap(),
                "scout_slots": SCOUT_SLOTS,
                "youths": [self.youth_view(y) for y in self.academy],
                "missions": [self.mission_view(m) for m in self.missions],
                "regions": [self.region_view(k) for k in REGION_ORDER]
            },
            "positions": list(POSITIONS),
            "league": {
                "round": league["round"],
                "total_rounds": len(league["fixture"]),
                "finished": league["finished"],
                "standings": self.standings(),
                "next_match": next_match,
                "scorers": self.scorers_view()
            },
            "auto": self.auto_view(now),
            "classic": self.classic_view(),
            "objectives": self.objectives_view(now),
            "achievements": self.achievements_view(),
            "claimable_goals": self.claimable_goals(),
            "event": self.event_view(),
            "effects": self.effects_view(),
            "confines": self.confines_view(now),
            "tournaments": self.tournaments_view(now),
            "rivals": self.rivals_view(),
            "prestige": self.prestige_view(),
            "stats": dict(self.stats),
            "records": self.records_view(),
            "cooldown_remaining": max(0, self.next_match_at - now),
            "last_match": self.last_match,
            "pending_match": self.pending_view(now),
            "halftime_decide": self.halftime_decide,
            "last_round": self.last_round,
            "season_result": self.season_result,
            "offline_report": self.offline_report,
            "messages": list(self.messages),
            "club": self.club_view(),
            "countries": [
                {"code": code, "name": name, "flag": copy.deepcopy(flag)}
                for code, name, flag in COUNTRIES
            ],
            "crest_options": {
                "shapes": list(CREST_SHAPES),
                "patterns": len(CREST_PATTERNS),
                "emblems": list(CREST_EMBLEMS),
                "colors": CREST_COLOR_COUNT,
                "max_stars": CREST_MAX_STARS,
                "ribbons": list(CREST_RIBBONS),
                "wreaths": list(CREST_WREATHS),
                "name_texts": list(CREST_NAME_TEXTS),
                "toppers": list(CREST_TOPPERS),
                "borders": list(CREST_BORDERS),
                "text_max": CREST_TEXT_MAX,
                "year_min": CREST_YEAR_MIN,
                "year_max": CREST_YEAR_MAX
            },
            "club_crests": self.club_crests(),
            "club_countries": self.club_countries()
        }

    def club_crests(self):
        """Escudos de identidad de los rivales de esta temporada:
        {nombre: escudo}. Solo los clubes con escudo propio; el resto
        usa el automático del cliente."""

        country = self.league.get("country") or self.club["country"]
        names = [t["name"] for t in self.league["teams"]]

        if self.cup is not None:
            names += [t["name"] for t in self.cup.get("teams") or []]

        if self.confines is not None:
            names += [t["name"] for t in self.confines.get("teams") or []]

        for cup in self.tournaments.values():
            names += [t["name"] for t in cup.get("teams") or []]

        if self.classic:
            names.append(self.classic["name"])

        result = {}

        for name in names:

            if name == self.club_name or name in result:
                continue

            spec = club_crest(country, name)

            if spec is not None:
                result[name] = spec

        return result

    def club_countries(self):
        """País de cada club que aparece (liga, copa, Confines, últimos
        resultados): {nombre: código}. Solo lectura."""

        league_country = self.league.get("country") or self.club["country"]
        result = {}

        for team in self.league["teams"]:
            result[team["name"]] = self.country_of(
                team, league_country, self.division
            )

        if self.confines is not None:
            for team in self.confines.get("teams") or []:
                result.setdefault(
                    team["name"], team.get("country")
                    or team_country(team["name"], "AR", 1)
                )

        for cup in self.tournaments.values():
            for team in cup.get("teams") or []:
                result.setdefault(
                    team["name"], team.get("country")
                    or team_country(team["name"], "AR", 1)
                )

        extra = [r["home"] for r in self.last_round]
        extra += [r["away"] for r in self.last_round]

        if self.last_match:
            extra += [self.last_match["home"], self.last_match["away"]]

        if self.classic:
            extra.append(self.classic["name"])

        for name in extra:
            if name not in result:
                result[name] = (
                    self.club["country"] if name == self.club_name
                    else team_country(name, league_country, self.division)
                )

        result[self.club_name] = self.club["country"]

        return result

    def scorer_country(self, entry, by_id):
        """Nacionalidad de un goleador: la de su plantel si es tuyo, si
        no la misma deducción que usa el plantel rival."""

        if entry["team_id"] == 0:
            for player in self.all_players():
                if player["name"] == entry["name"]:
                    return self.ensure_country(player)

        team = by_id[entry["team_id"]]
        home = self.country_of(
            team, self.league.get("country") or self.club["country"],
            self.division
        )

        return guess_country(entry["name"], None, home)

    def scorers_view(self):
        """Top 10 de goleadores de la liga y tu mejor goleador."""

        table = self.league.get("scorers", {})
        by_id = {t["id"]: t for t in self.league["teams"]}
        team_gf = {t["id"]: t["gf"] for t in self.league["teams"]}

        ordered = sorted(
            table.values(), key=lambda e: scorer_sort_key(e, team_gf)
        )

        rows = [
            {
                "pos": index + 1,
                "name": entry["name"],
                "team_id": entry["team_id"],
                "club": by_id[entry["team_id"]]["name"],
                "goals": entry["goals"],
                "mine": entry["team_id"] == 0,
                **country_fields(self.scorer_country(entry, by_id))
            }
            for index, entry in enumerate(ordered)
        ]

        # Si ninguno de los tuyos entra al top, va tu mejor goleador aparte
        mine_best = None

        if not any(r["mine"] for r in rows[:SCORERS_TOP]):
            mine_best = next((r for r in rows if r["mine"]), None)

        return {"top": rows[:SCORERS_TOP], "mine_best": mine_best}

    def auto_view(self, now):

        interval = self.auto_interval()
        active = self.auto_active()

        waiting = (
            active
            and self.league["finished"]
            and not self.cup_unlocked()
            and self.next_tournament() is None
            and not self.auto["season"]
        )

        return {
            "available": interval is not None,
            "enabled": self.auto["enabled"],
            "season": self.auto["season"],
            "interval": interval,
            "next_in": (
                max(0.0, self.auto["next_at"] - now) if active else None
            ),
            "waiting": waiting,
            "reward_ratio": AUTO_REWARD_RATIO
        }

    def classic_view(self):

        classic = self.classic

        return {
            "name": classic["name"],
            "played": classic["played"],
            "won": classic["won"],
            "drawn": classic["drawn"],
            "lost": classic["lost"],
            "gf": classic["gf"],
            "gc": classic["gc"],
            "history": [dict(h) for h in classic["history"]],
            "reward_mult": CLASSIC_REWARD_MULT
        }

    def club_view(self):

        country = next(
            c for c in COUNTRIES if c[0] == self.club["country"]
        )

        return {
            "short": self.club["short"],
            "nickname": self.club["nickname"],
            "stadium": self.club["stadium"],
            "country": country[0],
            "country_name": country[1],
            "flag": copy.deepcopy(country[2]),
            "crest": copy.deepcopy(self.club["crest"]),
            "kit": copy.deepcopy(self.club.get("kit"))
        }

    # ======================================================
    # GUARDADO
    # ======================================================

    def to_dict(self):

        def rounded(group):
            result = []
            for player in group:
                item = dict(player)
                item["xp"] = round(item["xp"], 3)
                item["income_progress"] = round(
                    item.get("income_progress", 0.0), 4
                )
                result.append(item)
            return result

        players = rounded(self.players)
        bench = rounded(self.bench)

        def rounded_youth(youth):
            item = dict(youth)
            item["xp"] = round(item["xp"], 3)
            return item

        missions = []

        for mission in self.missions:
            item = dict(mission)
            if item["youth"] is not None:
                item["youth"] = rounded_youth(item["youth"])
            if item.get("waiting"):
                item["waiting"] = [
                    rounded_youth(y) for y in item["waiting"]
                ]
            missions.append(item)

        searches = []

        for search in self.searches:
            item = dict(search)
            item["offers"] = [dict(o) for o in search["offers"]]
            searches.append(item)

        return {
            "version": SAVE_VERSION,
            "club_name": self.club_name,
            "club": copy.deepcopy(self.club),
            "coins": self.coins,
            "players": players,
            "division": self.division,
            "season": self.season,
            "titles": self.titles,
            "trophies": [dict(t) for t in self.trophies],
            "top_seasons": self.top_seasons,
            "last_tick": self.last_tick,
            "next_match_at": self.next_match_at,
            "offline_report": self.offline_report,
            "league": self.league,
            "last_match": self.last_match,
            "last_round": self.last_round,
            "season_result": self.season_result,
            "cup": copy.deepcopy(self.cup),
            "auto": dict(self.auto),
            "classic": copy.deepcopy(self.classic),
            "award_history": [dict(a) for a in self.award_history],
            "award_log": [dict(a) for a in self.award_log],
            "formation": self.formation,
            "style": self.style,
            "motivations_used": self.motivations_used,
            "strength_glory_era": self.strength_glory_era,
            "hall_of_fame": [dict(e) for e in self.hall_of_fame],
            "bids": [dict(b) for b in self.bids],
            "next_bid_id": self.next_bid_id,
            "match_count": self.match_count,
            "messages": list(self.messages),
            "facilities": dict(self.facilities),
            "coin_buffer": round(self.coin_buffer, 3),
            "loans": [
                dict(x, paid=round(x["paid"], 4)) for x in self.loans
            ],
            "next_loan_id": self.next_loan_id,
            "loan_buffer": round(self.loan_buffer, 4),
            "bench": bench,
            "next_player_id": self.next_player_id,
            "market": [dict(o) for o in self.market],
            "market_matches_left": self.market_matches_left,
            "next_offer_id": self.next_offer_id,
            "market_searches": searches,
            "next_search_id": self.next_search_id,
            "scout_missions": missions,
            "next_mission_id": self.next_mission_id,
            "academy": [rounded_youth(y) for y in self.academy],
            "stats": dict(self.stats),
            "effects": [dict(e) for e in self.effects],
            "objectives": copy.deepcopy(self.objectives),
            "achievements": dict(self.achievements),
            "best_division": self.best_division,
            "event": copy.deepcopy(self.event),
            "event_gap": self.event_gap,
            "next_event_id": self.next_event_id,
            "confines": copy.deepcopy(self.confines),
            "confines_ticket": self.confines_ticket,
            "rival_transfers": copy.deepcopy(self.rival_transfers),
            "gloria": self.gloria,
            "glory_upgrades": dict(self.glory_upgrades),
            "era": self.era,
            "era_start": dict(self.era_start),
            "era_top_seasons": self.era_top_seasons,
            "records": copy.deepcopy(self.records),
            "history": copy.deepcopy(self.history),
            "captain_id": self.captain_id,
            "legend_coach": copy.deepcopy(self.legend_coach),
            "fans": self.fans,
            "board": copy.deepcopy(self.board),
            "tournaments": copy.deepcopy(self.tournaments),
            "tournament_titles": copy.deepcopy(self.tournament_titles),
            "rival_clubs": copy.deepcopy(self.rival_clubs),
            "window": copy.deepcopy(self.window),
            "pending_match": copy.deepcopy(self.pending_match),
            "halftime_decide": self.halftime_decide
        }

    @classmethod
    def from_dict(cls, data, rng=None):

        data = migrate_save(data)

        required = (
            "club_name", "coins", "players", "division", "season", "titles",
            "top_seasons", "last_tick", "next_match_at", "offline_report",
            "league", "last_match", "last_round", "season_result", "messages",
            "facilities", "coin_buffer", "bench", "next_player_id", "market",
            "market_matches_left", "next_offer_id", "market_searches",
            "next_search_id", "scout_missions", "next_mission_id", "academy",
            "trophies", "cup", "auto", "classic", "award_history",
            "formation", "style", "hall_of_fame", "bids", "next_bid_id",
            "match_count", "stats", "effects", "objectives", "achievements",
            "best_division", "event", "event_gap", "next_event_id",
            "confines", "confines_ticket", "gloria", "glory_upgrades", "era",
            "era_start", "era_top_seasons"
        )

        for key in required:
            if key not in data:
                raise ValueError(f"Falta la clave '{key}' en el guardado.")

        game = cls.__new__(cls)

        game.rng = rng or random.Random()
        game.club_name = data["club_name"]
        game.club = cls.sanitize_club(data.get("club"))
        game.coins = data["coins"]
        game.players = [dict(p) for p in data["players"]]
        game.bench = [dict(p) for p in data["bench"]]
        game.division = data["division"]
        game.season = data["season"]
        game.titles = data["titles"]
        game.top_seasons = data["top_seasons"]
        game.last_tick = data["last_tick"]
        game.next_match_at = data["next_match_at"]
        game.offline_report = data["offline_report"]
        game.league = data["league"]
        game.last_match = data["last_match"]
        game.last_round = data["last_round"]
        game.season_result = data["season_result"]
        game.messages = list(data["messages"])

        saved_facilities = dict(data["facilities"])

        game.facilities = {
            key: int(saved_facilities.get(key, 0))
            for key in FACILITY_ORDER
        }
        game.coin_buffer = data["coin_buffer"]
        game.loans = cls.sanitize_loans(data.get("loans"))
        game.next_loan_id = max(
            [int(data.get("next_loan_id", 1) or 1)]
            + [x["id"] + 1 for x in game.loans]
        )
        game.loan_buffer = float(data.get("loan_buffer", 0.0) or 0.0)
        game.loan_withheld = 0.0
        game.next_player_id = data["next_player_id"]
        game.market = [dict(o) for o in data["market"]]
        game.market_matches_left = data["market_matches_left"]
        game.trophies = copy.deepcopy(data["trophies"])
        game.cup = copy.deepcopy(data["cup"])
        game.auto = copy.deepcopy(data["auto"])
        game.auto_playing = False
        game.classic = copy.deepcopy(data["classic"])
        game.award_history = copy.deepcopy(data["award_history"])

        # Opcional: los guardados anteriores lo arman con el historial
        if isinstance(data.get("award_log"), list):
            game.award_log = copy.deepcopy(data["award_log"])
        else:
            game.award_log = [
                game.award_log_entry_from(a)
                for a in game.award_history
                if isinstance(a, dict) and a.get("mine")
                and a.get("player") is not None
            ]
        game.formation = data["formation"]
        game.style = data["style"]
        game.hall_of_fame = copy.deepcopy(data["hall_of_fame"])
        game.bids = copy.deepcopy(data["bids"])
        game.next_bid_id = data["next_bid_id"]
        game.match_count = data["match_count"]
        used = data.get("motivations_used", 0)
        game.motivations_used = (
            used if isinstance(used, int) and not isinstance(used, bool)
            and 0 <= used <= MOTIVATE_PER_MATCH else 0
        )
        era_paid = data.get("strength_glory_era", 0)
        game.strength_glory_era = (
            era_paid if isinstance(era_paid, int)
            and not isinstance(era_paid, bool) and era_paid >= 0 else 0
        )
        game.last_retired = []
        game.stats = copy.deepcopy(data["stats"])
        game.effects = copy.deepcopy(data["effects"])
        game.objectives = copy.deepcopy(data["objectives"])
        game.achievements = copy.deepcopy(data["achievements"])
        game.best_division = data["best_division"]
        game.event = copy.deepcopy(data["event"])
        game.event_gap = data["event_gap"]
        game.next_event_id = data["next_event_id"]
        game.confines = copy.deepcopy(data["confines"])
        game.confines_ticket = data["confines_ticket"]
        game.rival_transfers = copy.deepcopy(data.get("rival_transfers"))
        game.gloria = data["gloria"]
        game.glory_upgrades = copy.deepcopy(data["glory_upgrades"])
        game.era = data["era"]
        game.era_start = copy.deepcopy(data["era_start"])
        game.era_top_seasons = data["era_top_seasons"]
        game.records = clean_records(data.get("records"))
        game.history = clean_history(data.get("history"))
        game.legend_coach = clean_legend_coach(data.get("legend_coach"))
        game.captain_id = data.get("captain_id")
        game.fans = clean_fans(data.get("fans"))
        game.board = clean_board(data.get("board"))
        game.tournaments = copy.deepcopy(data.get("tournaments"))
        game.tournament_titles = clean_tournament_titles(
            data.get("tournament_titles")
        )
        game.rival_clubs = clean_rival_clubs(data.get("rival_clubs"))
        game.window = clean_window(data.get("window"))
        game.pending_match = clean_pending(data.get("pending_match"))
        game.halftime_decide = data.get("halftime_decide") is True
        game.next_offer_id = data["next_offer_id"]
        game.searches = []
        game.next_search_id = data["next_search_id"]
        game.missions = []
        game.next_mission_id = data["next_mission_id"]
        game.academy = [dict(y) for y in data["academy"]]

        for search in data["market_searches"]:
            item = dict(search)
            item["offers"] = [dict(o) for o in search["offers"]]
            game.searches.append(item)

        for mission in data["scout_missions"]:
            item = dict(mission)
            if item.get("youth") is not None:
                item["youth"] = dict(item["youth"])
            item["waiting"] = [dict(y) for y in item.get("waiting") or []]
            game.missions.append(item)
        game.tick_income = {
            "stadium": 0, "players": 0, "auto": 0, "auto_matches": 0
        }

        for player in game.all_players():
            player["income_progress"] = min(
                1.0, max(0.0, float(player.get("income_progress", 0.0)))
            )
            try:
                frac = float(player.get("income_frac", 0.0))
            except (TypeError, ValueError):
                frac = 0.0

            if "income_frac" in player or frac:
                player["income_frac"] = min(1.0, max(0.0, frac))

            player.setdefault(
                "level_cap",
                level_cap_for(player["talent"], player["level"])
            )

            for key, value in new_player_stats().items():
                player.setdefault(key, value)

        if len(game.players) != len(FORMATION):
            raise ValueError("Plantel inválido en el guardado.")

        # V41: capitán y puestos secundarios (opcionales, se sanean)
        if (
            isinstance(game.captain_id, bool)
            or not isinstance(game.captain_id, int)
            or game.find_player(game.captain_id) is None
        ):
            game.captain_id = None

        # V42: contratos, sueños y cesiones (opcionales, se sanean)
        for player in game.all_players():

            if (
                not is_plain_int(player.get("contract"))
                or not 0 <= player["contract"] <= CONTRACT_MAX
            ):
                player.pop("contract", None)

            if player.get("wants_out") is not True:
                player.pop("wants_out", None)

            dream = clean_dream(player.get("dream"))

            if dream is None:
                player.pop("dream", None)
            else:
                player["dream"] = dream

        for youth in game.academy:

            loan = clean_youth_loan(youth.get("loan"))

            if loan is None:
                youth.pop("loan", None)
            else:
                youth["loan"] = loan

        for player in game.bench:
            player.pop("played_as", None)

        for player in game.players:
            if player.get("played_as") != secondary_position(player):
                player.pop("played_as", None)

        game.validate_v6()
        game.validate_v7()
        game.validate_v8()
        game.validate_v9()

        # V43: lo que no se puede reparar se descarta, sin romper la carga
        game.tournaments = game.clean_tournaments(game.tournaments)
        game.market = [
            o for o in game.market
            if not o.get("special") or valid_special_offer(o)
        ]

        # V42: un guardado sin objetivo (o de otra temporada) recibe el suyo
        if (
            BOARD_ENABLED and isinstance(game.league, dict)
            and not game.league.get("finished")
            and (game.board is None or game.board["season"] != game.season)
        ):
            game.set_board_goal()

        if len(game.bench) > BENCH_SIZE:
            raise ValueError("Banco inválido en el guardado.")

        if len(game.academy) > ACADEMY_SIZE:
            raise ValueError("Cantera inválida en el guardado.")

        if (
            len(game.searches) > MARKET_SEARCH_SLOTS
            or len(game.missions) > SCOUT_SLOTS
        ):
            raise ValueError("Búsquedas u ojeadores inválidos en el guardado.")

        youths = list(game.academy)
        youths += game.pending_youths()

        regions = [y.get("region") for y in youths]
        regions += [m.get("region") for m in game.missions]

        if any(
            not isinstance(region, str) or region not in REGIONS
            for region in regions
        ):
            raise ValueError("Región inválida en el guardado.")

        if game.cup is None:
            game.start_cup()

        for offer in game.market:
            offer.setdefault("frozen", False)

        for search in game.searches:
            for offer in search["offers"]:
                offer.setdefault("frozen", False)

        game.ensure_all_countries()

        return game

    @staticmethod
    def sanitize_club(saved):
        """Identidad guardada: lo inválido vuelve al valor por defecto
        (los guardados viejos no la tienen)."""

        club = default_club_identity()

        if not isinstance(saved, dict):
            return club

        short = clean_club_text(saved.get("short"), CLUB_SHORT_MAX)

        if short is not None and (short == "" or short.isalnum()):
            club["short"] = short.upper()

        nickname = clean_club_text(saved.get("nickname"), CLUB_NICKNAME_MAX)

        if nickname is not None:
            club["nickname"] = nickname

        stadium = clean_club_text(saved.get("stadium"), CLUB_STADIUM_MAX)

        if stadium is not None:
            club["stadium"] = stadium

        country = saved.get("country")

        if isinstance(country, str) and country in COUNTRY_CODES:
            club["country"] = country

        club["crest"] = clean_crest(saved.get("crest"))

        kit = clean_kit(saved.get("kit"))

        if kit is not None:
            club["kit"] = kit

        return club

    def validate_v9(self):
        """Forma mínima de lo que agregó la v9 (contadores, objetivos,
        logros, eventos, Confines y refundación). Lo desconocido se descarta
        y lo roto se repara; solo falla lo que no se puede arreglar."""

        def is_int(value):
            return isinstance(value, int) and not isinstance(value, bool)

        def count(value):
            return is_int(value) and value >= 0

        def number(value):
            return (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
            )

        # Contadores
        saved = self.stats if isinstance(self.stats, dict) else {}

        self.stats = {
            key: saved[key] if count(saved.get(key)) else 0
            for key in STAT_KEYS
        }

        if (
            not is_int(self.best_division)
            or self.best_division not in DIVISION_NAMES
        ):
            self.best_division = self.division

        self.best_division = min(self.best_division, self.division)

        # Logros
        saved = (
            self.achievements
            if isinstance(self.achievements, dict) else {}
        )

        self.achievements = {
            key: min(saved[key], len(tiers))
            for key, _, _, _, tiers, _ in ACHIEVEMENTS
            if count(saved.get(key)) and saved[key] > 0
        }

        # Objetivos del día: si la forma no cierra se rehacen en el
        # próximo tick
        objectives = self.objectives

        valid = (
            isinstance(objectives, dict)
            and is_int(objectives.get("day"))
            and count(objectives.get("bonus_reward"))
            and isinstance(objectives.get("bonus_claimed"), bool)
            and isinstance(objectives.get("items"), list)
            and len(objectives["items"]) <= OBJ_COUNT
            and all(
                isinstance(i, dict)
                and i.get("key") in OBJECTIVE_KEYS
                and i.get("level") in OBJ_REWARD
                and count(i.get("target")) and i["target"] > 0
                and count(i.get("progress"))
                and count(i.get("reward"))
                and isinstance(i.get("claimed"), bool)
                for i in objectives["items"]
            )
        )

        if not valid:
            self.objectives = None
        else:

            # V40: el desafío es opcional; si viene roto se rehace en el tick
            challenge = objectives.get("challenge")

            if challenge is not None and not (
                isinstance(challenge, dict)
                and challenge.get("key") in CHALLENGE_KEYS
                and count(challenge.get("target")) and challenge["target"] > 0
                and count(challenge.get("progress"))
                and count(challenge.get("reward"))
                and isinstance(challenge.get("claimed"), bool)
            ):
                del objectives["challenge"]

        # Efectos
        self.effects = [
            {
                "key": e["key"],
                "player_id": e["player_id"],
                "value": e["value"],
                "matches_left": e["matches_left"]
            }
            for e in (self.effects if isinstance(self.effects, list) else [])
            if isinstance(e, dict)
            and e.get("key") in EFFECT_KEYS
            and number(e.get("value"))
            and count(e.get("matches_left")) and e["matches_left"] > 0
            and (e.get("player_id") is None or is_int(e.get("player_id")))
            and (
                e.get("player_id") is None
                or self.find_player(e["player_id"]) is not None
            )
        ]

        # Evento pendiente
        event = self.event

        valid = (
            isinstance(event, dict)
            and event.get("key") in EVENT_KEYS
            and is_int(event.get("id"))
            and isinstance(event.get("title"), str)
            and isinstance(event.get("text"), str)
            and count(event.get("matches_left")) and event["matches_left"] > 0
            and isinstance(event.get("data"), dict)
            and is_int(event["data"].get("w"))
            and isinstance(event.get("choices"), list)
            and event["choices"]
            and all(
                isinstance(c, dict)
                and isinstance(c.get("key"), str)
                and isinstance(c.get("label"), str)
                and isinstance(c.get("detail"), str)
                and count(c.get("cost"))
                for c in event["choices"]
            )
            and any(c["key"] == event.get("default") for c in event["choices"])
        )

        if valid and event["key"] in ("raise", "knock"):
            valid = (
                is_int(event["data"].get("player_id"))
                and isinstance(event["data"].get("player"), str)
            )

        if not valid:
            self.event = None

        if not count(self.event_gap):
            self.event_gap = 0

        if not count(self.next_event_id) or self.next_event_id < 1:
            self.next_event_id = 1

        if self.event is not None:
            self.next_event_id = max(self.next_event_id, self.event["id"] + 1)

        # Copa de los Confines
        if self.confines is not None:

            teams = (
                self.confines.get("teams")
                if isinstance(self.confines, dict) else None
            )

            valid = (
                self.cup_shape_ok(self.confines)
                and self.confines.get("kind") == "confines"
                and isinstance(teams, list)
                and len(teams) == LEAGUE_SIZE
                and all(
                    isinstance(t, dict)
                    and t.get("id") == index
                    and isinstance(t.get("name"), str)
                    and t.get("is_player") == (index == 0)
                    and (
                        index == 0
                        or all(
                            number(t.get(k))
                            for k in ("strength", "offense", "defense")
                        )
                    )
                    for index, t in enumerate(teams)
                )
            )

            if not valid:
                raise ValueError(
                    "Copa de los Confines inválida en el guardado."
                )

        if not isinstance(self.confines_ticket, bool):
            self.confines_ticket = False

        # Refundación
        if not count(self.gloria):
            self.gloria = 0

        saved = (
            self.glory_upgrades
            if isinstance(self.glory_upgrades, dict) else {}
        )

        self.glory_upgrades = {
            key: min(saved[key], spec[3])
            for key, spec in GLORY_SPEC.items()
            if count(saved.get(key)) and saved[key] > 0
        }

        if not is_int(self.era) or self.era < 1:
            self.era = 1

        era_start = self.era_start if isinstance(self.era_start, dict) else {}

        self.era_start = {
            key: era_start[key] if count(era_start.get(key)) else 0
            for key in ("season", "trophies", "hall")
        }

        self.era_start["trophies"] = min(
            self.era_start["trophies"], len(self.trophies)
        )

        if not count(self.era_top_seasons):
            self.era_top_seasons = 0

    def validate_v8(self):
        """Forma mínima de lo que agregó la v8 (tácticas, rasgos, edades,
        Salón de la Fama y ofertas). Lo que sobra o es raro se repara."""

        def is_int(value):
            return isinstance(value, int) and not isinstance(value, bool)

        if self.formation not in FORMATIONS or self.style not in STYLES:
            raise ValueError("Tácticas inválidas en el guardado.")

        slots = formation_slots(self.formation)

        for player, position in zip(self.players, slots):
            if player.get("position") != position:
                raise ValueError("Formación inválida en el guardado.")

        for player in self.all_players():

            if player.get("trait") not in TRAITS:
                player["trait"] = None

            if "age" not in player:
                player["age"] = roll_age(
                    player["name"], player["talent"], *AGE_LEGACY
                )

            eternal = player.get("eternal") is True
            ageless = never_retires(player)
            low = IDOL_AGE if eternal else 15
            high = 999 if ageless else 45

            if not is_int(player["age"]) or not low <= player["age"] <= high:
                raise ValueError("Edad inválida en el guardado.")

            if ageless:
                player["retire_age"] = None
            elif not is_int(player.get("retire_age")):
                player["retire_age"] = roll_retire_age(
                    player["name"], player["talent"], player["trait"]
                )

            player.setdefault("joined_season", None)
            player.setdefault("titles", 0)

        for group in (
            self.market,
            [o for s in self.searches for o in s["offers"]]
        ):

            for offer in group:

                if offer.get("trait") not in TRAITS:
                    offer["trait"] = None

                if not is_int(offer.get("age")):
                    offer["age"] = roll_age(
                        offer["name"], offer["talent"], *AGE_MARKET
                    )

        youths = list(self.academy)
        youths += self.pending_youths()

        for youth in youths:
            if youth.get("trait") not in TRAITS:
                youth["trait"] = None

        if not isinstance(self.hall_of_fame, list):
            raise ValueError("Salón de la Fama inválido en el guardado.")

        self.hall_of_fame = [
            e for e in self.hall_of_fame
            if isinstance(e, dict)
            and isinstance(e.get("name"), str)
            and isinstance(e.get("position"), str)
            and e.get("rarity") in dict((k, 0) for k, *_ in RARITIES)
            and is_int(e.get("score"))
        ]
        self.hall_of_fame.sort(key=lambda e: -e["score"])
        self.hall_of_fame = self.hall_of_fame[:HALL_MAX]

        if not is_int(self.next_bid_id) or not is_int(self.match_count):
            raise ValueError("Ofertas inválidas en el guardado.")

        # Las ofertas huérfanas o de más se descartan, no rompen la partida
        valid = []

        for bid in self.bids if isinstance(self.bids, list) else []:

            if (
                isinstance(bid, dict)
                and is_int(bid.get("id"))
                and is_int(bid.get("player_id"))
                and isinstance(bid.get("club"), str)
                and is_int(bid.get("amount"))
                and is_int(bid.get("matches_left"))
                and self.find_player(bid["player_id"]) is not None
                and not any(v["player_id"] == bid["player_id"] for v in valid)
            ):
                valid.append(bid)

        self.bids = valid[:BID_SLOTS]

        self.next_bid_id = max(
            self.next_bid_id, max((b["id"] for b in self.bids), default=0) + 1
        )

    def validate_v7(self):
        """Forma mínima de lo que agregó la v7 (cuerpo técnico, clásico y
        goleadores). Lo que falta de las figuras se repara."""

        def is_int(value):
            return isinstance(value, int) and not isinstance(value, bool)

        auto = self.auto

        if not (
            isinstance(auto, dict)
            and isinstance(auto.get("enabled"), bool)
            and isinstance(auto.get("season"), bool)
            and isinstance(auto.get("next_at"), (int, float))
            and not isinstance(auto.get("next_at"), bool)
        ):
            raise ValueError("Cuerpo técnico inválido en el guardado.")

        classic = self.classic

        if not (
            isinstance(classic, dict)
            and isinstance(classic.get("name"), str)
            and classic["name"]
            and all(
                is_int(classic.get(k))
                for k in ("played", "won", "drawn", "lost", "gf", "gc")
            )
            and isinstance(classic.get("history"), list)
        ):
            raise ValueError("Clásico inválido en el guardado.")

        if not isinstance(self.award_history, list):
            raise ValueError("Premios inválidos en el guardado.")

        # El registro de vitrina se repara: solo se descarta lo roto
        self.award_log = [
            a for a in self.award_log
            if isinstance(a, dict) and a.get("key") in AWARD_SHOWCASE
            and isinstance(a.get("season"), int)
            and isinstance(a.get("division"), int)
        ] if isinstance(self.award_log, list) else []

        league = self.league

        if not isinstance(league.get("scorers"), dict):
            league["scorers"] = {}

        teams = league["teams"]

        for team in teams:

            if team["is_player"]:
                continue

            figures = team.get("scorers")

            if not (
                isinstance(figures, list)
                and len(figures) == 3
                and all(isinstance(f, str) for f in figures)
            ):
                team["scorers"] = rival_figures(
                    self.season, self.division, team["id"], team["name"]
                )

        flagged = [t for t in teams if t.get("classic")]

        if not (
            len(flagged) == 1 and flagged[0]["name"] == classic["name"]
        ):

            for team in teams:
                team.pop("classic", None)

            self.assign_classic(teams)

    def validate_v6(self):
        """Forma mínima de lo que agregó la v6 (división, trofeos,
        copa y esperas en partidos)."""

        def is_int(value):
            return isinstance(value, int) and not isinstance(value, bool)

        if not is_int(self.division) or self.division not in DIVISION_NAMES:
            raise ValueError("División inválida en el guardado.")

        if not is_int(self.market_matches_left):
            raise ValueError("Vidriera inválida en el guardado.")

        if not isinstance(self.trophies, list) or not all(
            isinstance(t, dict)
            and t.get("kind") in ("league", "cup", "confines")
            and t.get("division") in DIVISION_NAMES
            and isinstance(t.get("name"), str)
            for t in self.trophies
        ):
            raise ValueError("Trofeos inválidos en el guardado.")

        for search in self.searches:
            if not is_int(search.get("matches_left")):
                raise ValueError("Búsqueda inválida en el guardado.")

        for mission in self.missions:
            if not is_int(mission.get("matches_left")):
                raise ValueError("Misión inválida en el guardado.")

        if self.cup is None:
            return

        if not self.cup_shape_ok(self.cup):
            raise ValueError("Copa inválida en el guardado.")

    def cup_shape_ok(self, cup):
        """Forma de una copa (la de la temporada o los Confines)."""

        def is_int(value):
            return isinstance(value, int) and not isinstance(value, bool)

        if not isinstance(cup, dict):
            return False

        saved_names = cup.get("stage_names")

        if saved_names is not None and not (
            isinstance(saved_names, list) and 1 <= len(saved_names) <= 3
            and all(isinstance(n, str) for n in saved_names)
        ):
            return False

        count = len(cup_stage_names(cup))
        teams = cup.get("teams")
        limit = (
            len(teams) if isinstance(teams, list) and teams else LEAGUE_SIZE
        )

        valid = (
            cup.get("status") in CUP_STATUSES
            and is_int(cup.get("stage"))
            and 0 <= cup["stage"] <= count
            and cup.get("division") in DIVISION_NAMES
            and isinstance(cup.get("name"), str)
            and isinstance(cup.get("rounds"), list)
            and len(cup["rounds"]) == min(cup["stage"] + 1, count)
        )

        if valid:

            sizes = [2 ** (count - 1 - i) for i in range(count)]

            for index, ties in enumerate(cup["rounds"]):

                if index >= len(sizes) or not isinstance(ties, list):
                    valid = False
                    break

                if len(ties) != sizes[index] or not all(
                    isinstance(t, dict)
                    and is_int(t.get("home"))
                    and is_int(t.get("away"))
                    and 0 <= t["home"] < limit
                    and 0 <= t["away"] < limit
                    and "winner" in t
                    for t in ties
                ):
                    valid = False
                    break

        return valid
