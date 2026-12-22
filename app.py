import json
import os
from collections import OrderedDict
import re
import secrets
import shutil
import threading
import time

from flask import (
    Flask, render_template, jsonify, request, session,
    has_request_context
)
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import generate_password_hash, check_password_hash

from game import (
    Game, FACILITIES, REGIONS, POSITIONS, FORMATIONS, STYLES,
    ACHIEVEMENT_KEYS, GLORY_SPEC, OBJ_COUNT, DIVISION_NAMES, COUNTRIES,
    TOURNAMENTS
)


# ==========================================================
# CREAR APLICACIÓN FLASK
# ==========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)

app.config["SAVE_PATH"] = os.path.join(BASE_DIR, "saves", "partida.json")

AUTOSAVE_SECONDS = 30

SAVE_SLOTS = 3

# Cuántas partidas se mantienen en memoria a la vez (el resto va a disco)
GAME_CACHE_MAX = 200

GUEST_RE = re.compile(r"^[A-Za-z0-9_-]{16,32}$")

SHARE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

SHARE_CODE_LEN = 6

JOIN_FAIL_MAX = 10

JOIN_FAIL_WINDOW = 600

SHARED_MSG = (
    "Estás jugando una partida compartida: "
    "salí primero para hacer eso."
)


# ==========================================================
# MODO WEB (sitio público: cada visitante tiene su invitado)
# ==========================================================

app.config["WEB_MODE"] = os.environ.get("POTRERO_WEB_MODE") == "1"

app.config["_proxy_fixed"] = False


def configure_web_mode():
    """Aplica la configuración del modo web según app.config["WEB_MODE"]."""

    if not app.config["WEB_MODE"]:

        return

    app.config["SESSION_COOKIE_NAME"] = "potrero_session"

    app.config["SESSION_COOKIE_HTTPONLY"] = True

    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    app.config["SESSION_COOKIE_SECURE"] = (
        os.environ.get("POTRERO_SECURE_COOKIE") == "1"
    )

    app.config["PERMANENT_SESSION_LIFETIME"] = 365 * 24 * 3600

    # Detrás de nginx: respeta Host, esquema y prefijo (/potrero)
    if not app.config["_proxy_fixed"]:

        app.wsgi_app = ProxyFix(
            app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1
        )

        app.config["_proxy_fixed"] = True


configure_web_mode()


# ==========================================================
# PARTIDAS (una por identidad: invitado o cuenta), guardadas en disco
# ==========================================================

lock = threading.Lock()

# Partida activa del último pedido (la usan las pruebas y action_response)
game = None

# Caché de partidas cargadas, por ruta de guardado
games = OrderedDict()

last_saves = {}

last_save = 0.0

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")

PASSWORD_MIN = 4

PASSWORD_MAX = 64


def now():

    return time.time()


def saves_dir():

    return os.path.dirname(app.config["SAVE_PATH"])


def users_file():

    return os.path.join(saves_dir(), "usuarios.json")


def user_save_path(username):

    return os.path.join(saves_dir(), "users", username + ".json")


def current_user():
    """Nombre en minúsculas de la cuenta con sesión, o None (invitado)."""

    # Fuera de un pedido (pruebas, tareas) se juega como invitado
    if not has_request_context():

        return None

    username = session.get("user")

    if not isinstance(username, str):

        return None

    if username not in load_users():

        return None

    return username


def current_slot():
    """Espacio de guardado activo (1..SAVE_SLOTS); por defecto el 1."""

    if not has_request_context():

        return 1

    slot = session.get("slot")

    if isinstance(slot, bool) or not isinstance(slot, int):

        return 1

    return slot if 1 <= slot <= SAVE_SLOTS else 1


def slot_path(base_path, slot):
    """El espacio 1 conserva el archivo de siempre; el resto lleva .slotN."""

    if slot == 1:

        return base_path

    root, ext = os.path.splitext(base_path)

    return root + ".slot" + str(slot) + ext


def guest_token():
    """Identificador del visitante (solo modo web); None si no hay
    uno válido."""

    if not app.config["WEB_MODE"] or not has_request_context():

        return None

    token = session.get("guest")

    if isinstance(token, str) and GUEST_RE.match(token):

        return token

    return None


def guest_save_path(token):

    if not isinstance(token, str) or not GUEST_RE.match(token):

        raise ValueError("Identificador de invitado inválido.")

    return os.path.join(saves_dir(), "guests", token + ".json")


def identity_base_path():
    """Archivo del espacio 1 de la identidad actual (invitado o cuenta)."""

    username = current_user()

    if username is None:

        token = guest_token()

        if token is not None:

            return guest_save_path(token)

        return app.config["SAVE_PATH"]

    return user_save_path(username)


def own_save_path():
    """Archivo propio de la identidad y el espacio activos (sin compartir)."""

    return slot_path(identity_base_path(), current_slot())


def current_save_path():

    shared = joined_path()

    if shared is not None:

        return shared

    return own_save_path()


# ==========================================================
# PARTIDAS COMPARTIDAS (co-op)
# ==========================================================

shares_cache = {"key": None, "data": {}}


def shares_file():

    return os.path.join(saves_dir(), "shares.json")


def load_shares():

    path = shares_file()

    try:

        stat = os.stat(path)

        key = (path, stat.st_mtime_ns, stat.st_size)

    except OSError:

        return {}

    if shares_cache["key"] == key:

        return shares_cache["data"]

    try:

        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):

            data = {}

    except (OSError, ValueError):

        data = {}

    shares_cache["key"] = key

    shares_cache["data"] = data

    return data


def write_shares(shares):

    path = shares_file()

    os.makedirs(os.path.dirname(path), exist_ok=True)

    temp_path = path + ".tmp"

    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(shares, file, ensure_ascii=False)

    os.replace(temp_path, path)

    shares_cache["key"] = None


def share_rel(path):
    """Ruta de guardado relativa a saves_dir, con barras normales."""

    return os.path.relpath(path, saves_dir()).replace(os.sep, "/")


def share_abs(rel):
    """Ruta absoluta de una ruta relativa guardada; None si se sale
    de saves."""

    if not isinstance(rel, str) or not rel or os.path.isabs(rel):

        return None

    if rel.startswith("/") or ".." in rel.split("/"):

        return None

    base = os.path.realpath(saves_dir())

    path = os.path.join(saves_dir(), *rel.split("/"))

    try:

        real = os.path.realpath(path)

        if os.path.commonpath([base, real]) != base or real == base:

            return None

    except ValueError:

        return None

    # Misma forma que las rutas propias: así comparten la misma
    # entrada de caché
    return path


def share_code_for(path):
    """Código vigente de esa partida, o None."""

    rel = share_rel(path)

    for code, entry in load_shares().items():

        if isinstance(entry, dict) and entry.get("path") == rel:

            return code

    return None


def joined_resolved():
    """(código, ruta absoluta) de la partida compartida a la que se
    unió, o None."""

    if not has_request_context():

        return None

    code = session.get("joined")

    if code is None:

        return None

    entry = load_shares().get(code) if isinstance(code, str) else None

    path = share_abs(entry.get("path")) if isinstance(entry, dict) else None

    if path is None or not os.path.exists(path):

        # Ya no existe: se vuelve a la partida propia con un aviso único
        session.pop("joined", None)

        session["share_notice"] = True

        return None

    return code, path


def joined_path():

    resolved = joined_resolved()

    return resolved[1] if resolved else None


def joined_code():

    resolved = joined_resolved()

    return resolved[0] if resolved else None


def refuse_if_joined():

    if joined_code() is not None:

        return error_response(SHARED_MSG)

    return None


def identity_label():

    return user_display() or "Invitado"


def share_info():

    code = joined_code()

    if code is not None:

        entry = load_shares().get(code, {})

        return {
            "code": None,
            "joined": code,
            "owner_label": str(entry.get("owner", "Invitado"))
        }

    return {
        "code": share_code_for(own_save_path()),
        "joined": None,
        "owner_label": None
    }


def decorate_state(state):

    state["user"] = user_display()

    state["slot"] = current_slot()

    state["share"] = share_info()

    # El aviso se entrega una sola vez
    if has_request_context() and session.get("share_notice"):

        session.pop("share_notice", None)

        state["notice"] = "La partida compartida ya no está disponible."

    return state


def load_users():

    try:

        with open(users_file(), "r", encoding="utf-8") as file:
            users = json.load(file)

        return users if isinstance(users, dict) else {}

    except (OSError, ValueError):

        return {}


def write_users(users):

    path = users_file()

    os.makedirs(os.path.dirname(path), exist_ok=True)

    temp_path = path + ".tmp"

    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(users, file, ensure_ascii=False)

    os.replace(temp_path, path)


def load_secret_key():
    """Clave de la sesión: se genera una vez y queda en saves/secret.key."""

    path = os.path.join(saves_dir(), "secret.key")

    try:

        with open(path, "r", encoding="utf-8") as file:
            key = file.read().strip()

        if key:
            return key

    except OSError:

        pass

    key = secrets.token_hex(32)

    os.makedirs(os.path.dirname(path), exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        file.write(key)

    return key


@app.before_request
def ensure_secret_key():
    """Las pruebas cambian SAVE_PATH: la clave sigue a esa carpeta."""

    if app.config.get("_secret_dir") != saves_dir():

        app.secret_key = load_secret_key()

        app.config["_secret_dir"] = saves_dir()


@app.before_request
def ensure_guest():
    """Modo web: cada visitante recibe su identificador de invitado."""

    if not app.config["WEB_MODE"] or request.endpoint == "static":

        return

    if guest_token() is None:

        session["guest"] = secrets.token_urlsafe(16)

    session.permanent = True


def load_game(path=None):

    if path is None:

        path = current_save_path()

    if os.path.exists(path):

        try:

            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)

            return Game.from_dict(data)

        except Exception:

            base = os.path.splitext(os.path.basename(path))[0]

            corrupt_path = os.path.join(
                os.path.dirname(path),
                base + ".corrupta.json"
            )

            try:

                os.replace(path, corrupt_path)

            except OSError:

                pass

    return Game(now=now())


def write_game(path, target):

    os.makedirs(os.path.dirname(path), exist_ok=True)

    temp_path = path + ".tmp"

    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(target.to_dict(), file, ensure_ascii=False)

    os.replace(temp_path, path)

    last_saves[path] = now()


def save_game():

    write_game(current_save_path(), game)


def put_game(path, new_game):
    """Guarda en la caché (LRU); si se pasa del tope, baja a disco
    la más vieja."""

    games[path] = new_game

    games.move_to_end(path)

    while len(games) > GAME_CACHE_MAX:

        old_path, old_game = games.popitem(last=False)

        try:

            write_game(old_path, old_game)

        except OSError:

            pass

        last_saves.pop(old_path, None)


def current_game():

    global game

    path = current_save_path()

    if path in games:

        games.move_to_end(path)

    else:

        put_game(path, load_game(path))

    game = games[path]

    game.tick(now())

    return game


def reset_cache():

    global game, last_save

    game = None

    games.clear()

    last_saves.clear()

    last_save = 0.0


def user_display():

    username = current_user()

    if username is None:

        return None

    return load_users()[username].get("name", username)


def game_state():

    return decorate_state(game.get_state(now()))


def action_response(success, status=200, extra=None):

    body = {

        "success": success,

        "message":
            game.messages[-1] if game.messages else "",

        "game":
            decorate_state(game.get_state(now()))

    }

    if extra:

        body.update(extra)

    return jsonify(body), status


def play_response(method, *args):
    """Juega un partido (play_round, play_cup, play_confines o
    play_tournament, que recibe el torneo). Con
    {"watch": true} suma la línea de tiempo para mirarlo (el resultado
    ya está jugado y guardado)."""

    current = current_game()

    data = request.get_json(silent=True)
    watch = isinstance(data, dict) and data.get("watch") is True
    halftime = watch and data.get("halftime") is True

    before = current.last_match
    lineup = current.watch_lineup() if watch else None

    flags = {}

    if watch:
        flags["watch"] = True

    if halftime:
        flags["halftime"] = True

    success = getattr(current, method)(*args, now(), **flags)

    save_game()

    return action_response(
        success, extra=match_extra(current, before, lineup, watch, success)
    )


def match_extra(current, before, lineup, watch, success):
    """Lo que acompaña a un partido que se mira: la línea de tiempo (del
    primer tiempo o de los 90 si quedó en pausa, o la del partido
    terminado)."""

    if not watch or not success:
        return None

    if current.pending_match is not None:

        timeline = current.pending_timeline()

        return {"timeline": timeline, "paused": True}

    if current.last_match is not before:

        timeline = current.match_timeline(
            lineup or getattr(current, "played_lineup", None)
        )

        return {"timeline": timeline} if timeline else None

    return None


PENDING_OPEN = (
    "/api/match/resume", "/api/match/penalty", "/api/auth/",
    "/api/slots", "/api/share/", "/api/restart", "/api/offline-ok"
)


@app.before_request
def guard_pending_match():
    """Con un partido en pausa (entretiempo o penales) solo se puede
    seguirlo: lo demás espera."""

    if (
        request.method != "POST"
        or not request.path.startswith("/api/")
        or request.path.startswith(PENDING_OPEN)
    ):
        return None

    with lock:

        paused = current_game().pending_match is not None

    if paused:
        return error_response(
            "Hay un partido en pausa: seguilo antes de hacer otra cosa."
        )

    return None


def read_int(data, key):

    value = data.get(key)

    if isinstance(value, bool) or not isinstance(value, int):

        return None

    return value


def read_position(data):
    """Devuelve (valida, posición). "ANY" equivale a None."""

    value = data.get("position")

    if value == "ANY":
        return True, None

    if isinstance(value, str) and value in POSITIONS:
        return True, value

    return False, None


def error_response(message):

    return jsonify({

        "success": False,

        "message": message

    }), 400


# ==========================================================
# PÁGINA PRINCIPAL
# ==========================================================

@app.route("/")
def index():

    return render_template(
        "index.html"
    )


# ==========================================================
# OBTENER ESTADO DEL JUEGO
# ==========================================================

@app.route("/api/state")
def get_state():

    with lock:

        current = current_game()

        auto_played = current.tick_income["auto_matches"] > 0

        # Lo que juega el cuerpo técnico se guarda enseguida
        if (
            auto_played
            or now() - last_saves.get(current_save_path(), 0.0)
            >= AUTOSAVE_SECONDS
        ):

            save_game()

        return jsonify(decorate_state(current.get_state(now())))


# ==========================================================
# ENTRENAR
# ==========================================================

@app.route("/api/train", methods=["POST"])
def train():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        player_id = data.get("player_id")

        if isinstance(player_id, bool) or not isinstance(player_id, int):

            return error_response("Jugador inválido.")

        if current.find_player(player_id) is None:

            return error_response("Ese jugador no existe.")

        times = data.get("times", 1)

        if times != "max" and (
            isinstance(times, bool)
            or not isinstance(times, int)
            or times < 1
            or times > 100
        ):

            return error_response("Cantidad inválida.")

        done = current.train(player_id, times)

        save_game()

        return action_response(done > 0)


# ==========================================================
# DETALLE DE UN EQUIPO Y FICHAJES A RIVALES
# ==========================================================

@app.route("/api/team/<int:team_id>")
def team_detail(team_id):

    with lock:

        current = current_game()

        detail = current.team_detail(team_id)

        if detail is None:

            return jsonify({
                "success": False,
                "message": "Ese equipo no existe."
            }), 404

        return jsonify({"success": True, "team": detail})


@app.route("/api/team/bid", methods=["POST"])
def team_bid():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        team_id = read_int(data, "team_id")
        player_id = data.get("player_id")
        tier = data.get("tier")

        if team_id is None:

            return error_response("Equipo inválido.")

        if not isinstance(player_id, str) or not isinstance(tier, str):

            return error_response("Oferta inválida.")

        success = current.bid_rival_player(team_id, player_id, tier)

        save_game()

        response, status = action_response(success)

        # El detalle actualizado, para repintar el modal
        detail = current.team_detail(team_id)

        if detail is not None:

            payload = response.get_json()
            payload["team"] = detail

            return jsonify(payload), status

        return response, status


# ==========================================================
# INSTALACIONES
# ==========================================================

@app.route("/api/facility/upgrade", methods=["POST"])
def facility_upgrade():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        key = data.get("key")

        if not isinstance(key, str) or key not in FACILITIES:

            return error_response("Instalación inválida.")

        times = data.get("times", 1)

        if times != 1 and times != "max":

            return error_response("Cantidad inválida.")

        if isinstance(times, bool):

            return error_response("Cantidad inválida.")

        success = current.upgrade_facility(key, times)

        save_game()

        return action_response(success)


# ==========================================================
# PRÉSTAMOS
# ==========================================================

@app.route("/api/loan/take", methods=["POST"])
def loan_take():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        size = data.get("size")

        if not isinstance(size, str):

            return error_response("Préstamo inválido.")

        success = current.take_loan(size)

        save_game()

        return action_response(success)


@app.route("/api/loan/payoff", methods=["POST"])
def loan_payoff():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        loan_id = read_int(data, "loan_id")

        if loan_id is None:

            return error_response("Préstamo inválido.")

        success = current.payoff_loan(loan_id)

        save_game()

        return action_response(success)


# ==========================================================
# MERCADO DE PASES
# ==========================================================

@app.route("/api/market/search", methods=["POST"])
def market_search():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        valid, position = read_position(data)

        if not valid:

            return error_response("Posición inválida.")

        success = current.start_search(position)

        save_game()

        return action_response(success)


@app.route("/api/market/reroll", methods=["POST"])
def market_reroll():

    with lock:

        current = current_game()

        success = current.reroll_market()

        save_game()

        return action_response(success)


@app.route("/api/market/search/clear", methods=["POST"])
def market_search_clear():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        search_id = read_int(data, "search_id")

        if search_id is None:

            return error_response("Búsqueda inválida.")

        if current.find_search(search_id) is None:

            return error_response("Esa búsqueda no existe.")

        success = current.clear_search(search_id)

        save_game()

        return action_response(success)


@app.route("/api/market/freeze", methods=["POST"])
def market_freeze():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        offer_id = read_int(data, "offer_id")

        if offer_id is None:

            return error_response("Oferta inválida.")

        frozen = data.get("frozen")

        if not isinstance(frozen, bool):

            return error_response("Valor inválido.")

        if current.find_offer(offer_id) is None:

            return error_response("Esa oferta ya no está.")

        success = current.set_offer_frozen(offer_id, frozen)

        save_game()

        return action_response(success)


# ==========================================================
# CUERPO TÉCNICO (JUEGO AUTOMÁTICO)
# ==========================================================

@app.route("/api/auto", methods=["POST"])
def auto():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        enabled = data.get("enabled")
        season = data.get("season")

        if not isinstance(enabled, bool) or not isinstance(season, bool):

            return error_response("Valor inválido.")

        success = current.set_auto(enabled, season)

        save_game()

        return action_response(success)


# ==========================================================
# IDENTIDAD DEL CLUB
# ==========================================================

@app.route("/api/club/customize", methods=["POST"])
def club_customize():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        success, message = current.customize_club(data)

        if success:

            save_game()

            return action_response(True)

        return error_response(message)


@app.route("/api/market/buy", methods=["POST"])
def market_buy():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        offer_id = read_int(data, "offer_id")

        if offer_id is None:

            return error_response("Oferta inválida.")

        if current.find_offer(offer_id) is None:

            return error_response("Esa oferta ya no está.")

        replace_id = None

        if data.get("replace_id") is not None:

            replace_id = read_int(data, "replace_id")

            if replace_id is None:

                return error_response("Jugador inválido.")

            if not current.is_starter(replace_id):

                return error_response("Ese jugador no es titular.")

        success = current.buy_player(offer_id, replace_id)

        save_game()

        return action_response(success)


# ==========================================================
# CANTERA
# ==========================================================

@app.route("/api/academy/scout", methods=["POST"])
def academy_scout():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        region = data.get("region")

        if not isinstance(region, str) or region not in REGIONS:

            return error_response("Región inválida.")

        valid, position = read_position(data)

        if not valid:

            return error_response("Posición inválida.")

        success = current.send_scout(region, position)

        save_game()

        return action_response(success)


@app.route("/api/academy/train", methods=["POST"])
def academy_train():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        youth_id = read_int(data, "youth_id")

        if youth_id is None:

            return error_response("Juvenil inválido.")

        if current.find_youth(youth_id) is None:

            return error_response("Ese juvenil no está en la cantera.")

        times = data.get("times", 1)

        if times != "max" and (
            isinstance(times, bool)
            or not isinstance(times, int)
            or times < 1
            or times > 100
        ):

            return error_response("Cantidad inválida.")

        success, _ = current.train_youth(youth_id, times)

        save_game()

        return action_response(success)


@app.route("/api/player/motivate", methods=["POST"])
def player_motivate():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        player_id = read_int(data, "player_id")

        if player_id is None:

            return error_response("Jugador inválido.")

        success = current.motivate_player(player_id)

        save_game()

        return action_response(success)


@app.route("/api/player/heal", methods=["POST"])
def player_heal():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        player_id = read_int(data, "player_id")

        if player_id is None:

            return error_response("Jugador inválido.")

        success = current.heal_player(player_id)

        save_game()

        return action_response(success)


@app.route("/api/player/special-training", methods=["POST"])
def player_special_training():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        player_id = read_int(data, "player_id")

        if player_id is None:

            return error_response("Jugador inválido.")

        success = current.start_special_training(player_id)

        save_game()

        return action_response(success)


@app.route("/api/academy/promote", methods=["POST"])
def academy_promote():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        youth_id = read_int(data, "youth_id")

        if youth_id is None:

            return error_response("Juvenil inválido.")

        if current.find_youth(youth_id) is None:

            return error_response("Ese juvenil no está en la cantera.")

        replace_id = None

        if data.get("replace_id") is not None:

            replace_id = read_int(data, "replace_id")

            if replace_id is None:

                return error_response("Jugador inválido.")

            if not current.is_starter(replace_id):

                return error_response("Ese jugador no es titular.")

        success = current.promote_youth(youth_id, replace_id)

        save_game()

        return action_response(success)


@app.route("/api/academy/sell", methods=["POST"])
def academy_sell():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        youth_id = read_int(data, "youth_id")

        if youth_id is None:

            return error_response("Juvenil inválido.")

        if current.find_youth(youth_id) is None:

            return error_response("Ese juvenil no está en la cantera.")

        success = current.sell_youth(youth_id)

        save_game()

        return action_response(success)


# ==========================================================
# CAMBIOS Y VENTAS
# ==========================================================

@app.route("/api/squad/swap", methods=["POST"])
def squad_swap():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        starter_id = read_int(data, "starter_id")
        bench_id = read_int(data, "bench_id")

        if starter_id is None or bench_id is None:

            return error_response("Jugador inválido.")

        if not current.is_starter(starter_id):

            return error_response("Ese jugador no es titular.")

        if not any(p["id"] == bench_id for p in current.bench):

            return error_response("Ese jugador no es suplente.")

        success = current.swap_players(starter_id, bench_id)

        save_game()

        return action_response(success)


@app.route("/api/lineup/best", methods=["POST"])
def lineup_best():

    with lock:

        current = current_game()

        success = current.pick_best_xi()

        save_game()

        return action_response(success)


@app.route("/api/squad/captain", methods=["POST"])
def squad_captain():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        # Sin player_id (o null) se deja vacante el brazalete
        player_id = read_int(data, "player_id")

        if player_id is None and data.get("player_id") is not None:

            return error_response("Jugador inválido.")

        if player_id is not None and current.find_player(player_id) is None:

            return error_response("Ese jugador no existe.")

        success = current.set_captain(player_id)

        save_game()

        return action_response(success)


@app.route("/api/squad/renew", methods=["POST"])
def squad_renew():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        # Con "all" se renuevan los que se puedan, de más a menos valiosos
        if data.get("all") is True:

            success = current.renew_expiring() > 0

            if not success:
                current.add_message("No había contratos para renovar.")

            save_game()

            return action_response(success)

        player_id = read_int(data, "player_id")

        if player_id is None:

            return error_response("Jugador inválido.")

        if current.find_player(player_id) is None:

            return error_response("Ese jugador no existe.")

        success = current.renew_contract(player_id)

        save_game()

        return action_response(success)


@app.route("/api/academy/loan", methods=["POST"])
def academy_loan():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        youth_id = read_int(data, "youth_id")

        if youth_id is None:

            return error_response("Juvenil inválido.")

        if current.find_youth(youth_id) is None:

            return error_response("Ese juvenil no está en la cantera.")

        action = data.get("action", "loan")

        if action not in ("loan", "recall"):

            return error_response("Acción inválida.")

        if action == "loan":
            success = current.loan_youth(youth_id)
        else:
            success = current.recall_youth(youth_id)

        save_game()

        return action_response(success)


@app.route("/api/hall/coach", methods=["POST"])
def hall_coach():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        index = read_int(data, "index")

        if index is None:

            return error_response("Leyenda inválida.")

        success = current.hire_legend(index)

        save_game()

        return action_response(success)


@app.route("/api/squad/sell", methods=["POST"])
def squad_sell():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        player_id = read_int(data, "player_id")

        if player_id is None:

            return error_response("Jugador inválido.")

        if current.find_player(player_id) is None:

            return error_response("Ese jugador no existe.")

        success = current.sell_player(player_id)

        save_game()

        return action_response(success)


# ==========================================================
# TÁCTICAS
# ==========================================================

@app.route("/api/tactics", methods=["POST"])
def tactics():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        formation = data.get("formation")
        style = data.get("style")

        if formation is None and style is None:

            return error_response("No se recibieron datos.")

        if formation is not None and (
            not isinstance(formation, str) or formation not in FORMATIONS
        ):

            return error_response("Formación inválida.")

        if style is not None and (
            not isinstance(style, str) or style not in STYLES
        ):

            return error_response("Estilo inválido.")

        success = True

        if style is not None:

            success = current.set_style(style)

        if formation is not None and success:

            success = current.set_formation(formation)

        save_game()

        return action_response(success)


# ==========================================================
# OFERTAS POR TUS JUGADORES
# ==========================================================

def bid_action(method_name):

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        bid_id = read_int(data, "bid_id")

        if bid_id is None:

            return error_response("Oferta inválida.")

        if current.find_bid(bid_id) is None:

            return error_response("Esa oferta ya no está.")

        success = getattr(current, method_name)(bid_id)

        save_game()

        return action_response(success)


@app.route("/api/bids/accept", methods=["POST"])
def bids_accept():

    return bid_action("accept_bid")


@app.route("/api/bids/reject", methods=["POST"])
def bids_reject():

    return bid_action("reject_bid")


# ==========================================================
# JUGAR FECHA
# ==========================================================

@app.route("/api/match", methods=["POST"])
def match():

    with lock:

        return play_response("play_round")


# ==========================================================
# SEGUIR UN PARTIDO EN PAUSA (ENTRETIEMPO Y PENALES)
# ==========================================================

@app.route("/api/match/resume", methods=["POST"])
def match_resume():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if data is None:
            data = {}

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        style = data.get("style")
        formation = data.get("formation")

        if style is not None and (
            not isinstance(style, str) or style not in STYLES
        ):

            return error_response("Estilo inválido.")

        if formation is not None and (
            not isinstance(formation, str) or formation not in FORMATIONS
        ):

            return error_response("Formación inválida.")

        raw = data.get("subs", [])

        if not isinstance(raw, list) or len(raw) > 3:

            return error_response("Hasta 3 cambios.")

        subs = []

        for item in raw:

            if not isinstance(item, dict):

                return error_response("Cambio inválido.")

            out_id = read_int(item, "out")
            in_id = read_int(item, "in")

            if out_id is None or in_id is None:

                return error_response("Cambio inválido.")

            subs.append((out_id, in_id))

        before = current.last_match

        success = current.resume_match(now(), style, formation, subs)

        save_game()

        return action_response(
            success,
            extra=match_extra(current, before, None, True, success)
        )


@app.route("/api/match/penalty", methods=["POST"])
def match_penalty():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        shot = data.get("shot")
        dive = data.get("dive")

        if shot not in ("L", "C", "R") or dive not in ("L", "C", "R"):

            return error_response("Elegí hacia dónde patear y tirarte.")

        before = current.last_match

        success = current.take_penalty(now(), shot, dive)

        save_game()

        return action_response(
            success,
            extra=match_extra(current, before, None, True, success)
        )


@app.route("/api/settings/halftime", methods=["POST"])
def settings_halftime():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict) or not isinstance(
            data.get("enabled"), bool
        ):

            return error_response("No se recibieron datos.")

        success = current.set_halftime_decide(data["enabled"])

        save_game()

        return action_response(success)


# ==========================================================
# JUGAR COPA
# ==========================================================

@app.route("/api/cup", methods=["POST"])
def cup():

    with lock:

        return play_response("play_cup")


# ==========================================================
# NUEVA TEMPORADA
# ==========================================================

@app.route("/api/next-season", methods=["POST"])
def next_season():

    with lock:

        current = current_game()

        success = current.next_season()

        if not success:

            current.add_message("La temporada todavía no terminó.")

        save_game()

        return action_response(success)


# ==========================================================
# JUGAR LA COPA DE LOS CONFINES
# ==========================================================

@app.route("/api/confines", methods=["POST"])
def confines():

    with lock:

        return play_response("play_confines")


# ==========================================================
# JUGAR UN TORNEO (SUPERCOPA, VERANO, MUNDIAL)
# ==========================================================

@app.route("/api/tournament", methods=["POST"])
def tournament():

    with lock:

        data = request.get_json(silent=True)
        kind = data.get("kind") if isinstance(data, dict) else None

        if not isinstance(kind, str) or kind not in TOURNAMENTS:
            return error_response("Torneo inválido.")

        return play_response("play_tournament", kind)


# ==========================================================
# OBJETIVOS DIARIOS Y LOGROS
# ==========================================================

@app.route("/api/objectives/claim", methods=["POST"])
def objectives_claim():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        if data.get("bonus") is True:

            success = current.claim_objective_bonus()

        elif data.get("challenge") is True:

            success = current.claim_challenge()

        else:

            index = read_int(data, "index")

            if index is None or not 0 <= index < OBJ_COUNT:

                return error_response("Objetivo inválido.")

            success = current.claim_objective(index)

        save_game()

        return action_response(success)


@app.route("/api/achievements/claim", methods=["POST"])
def achievements_claim():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        key = data.get("key")

        if not isinstance(key, str) or key not in ACHIEVEMENT_KEYS:

            return error_response("Logro inválido.")

        success = current.claim_achievement(key)

        save_game()

        return action_response(success)


# ==========================================================
# EVENTOS
# ==========================================================

@app.route("/api/event", methods=["POST"])
def event():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        choice = data.get("choice")

        if not isinstance(choice, str) or not choice:

            return error_response("Opción inválida.")

        success = current.resolve_event(choice)

        save_game()

        return action_response(success)


# ==========================================================
# REFUNDACIÓN Y GLORIA
# ==========================================================

@app.route("/api/refound", methods=["POST"])
def refound():

    with lock:

        refused = refuse_if_joined()

        if refused:

            return refused

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        confirm = data.get("confirm")

        if not isinstance(confirm, str):

            return error_response("Falta la confirmación.")

        keep_id = None

        if data.get("keep_id") is not None:

            keep_id = read_int(data, "keep_id")

            if keep_id is None:

                return error_response("Jugador inválido.")

        # Solo se guarda el respaldo si la refundación va a ocurrir
        snapshot = json.dumps(current.to_dict(), ensure_ascii=False)

        success = current.refound(confirm, keep_id)

        if success:

            backup_path = os.path.join(
                os.path.dirname(current_save_path()),
                os.path.splitext(os.path.basename(current_save_path()))[0]
                + ".pre-refundacion.json"
            )

            os.makedirs(os.path.dirname(backup_path), exist_ok=True)

            with open(backup_path, "w", encoding="utf-8") as file:
                file.write(snapshot)

        save_game()

        return action_response(success)


@app.route("/api/glory/upgrade", methods=["POST"])
def glory_upgrade():

    with lock:

        current = current_game()

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return error_response("No se recibieron datos.")

        key = data.get("key")

        if not isinstance(key, str) or key not in GLORY_SPEC:

            return error_response("Mejora inválida.")

        success = current.buy_glory_upgrade(key)

        save_game()

        return action_response(success)


# ==========================================================
# CERRAR REPORTE OFFLINE
# ==========================================================

@app.route("/api/offline-ok", methods=["POST"])
def offline_ok():

    with lock:

        current = current_game()

        current.dismiss_offline_report()

        save_game()

        return action_response(True)


# ==========================================================
# REINICIAR PARTIDA
# ==========================================================

@app.route("/api/restart", methods=["POST"])
def restart():

    global game

    with lock:

        refused = refuse_if_joined()

        if refused:

            return refused

        data = request.get_json(silent=True)

        club_name = "Club Atlético Potrero"

        if isinstance(data, dict) and "club_name" in data:

            club_name = data["club_name"]

            if not isinstance(club_name, str):

                return error_response("Nombre de club inválido.")

            club_name = club_name.strip()

            if not club_name or len(club_name) > 30:

                return error_response(
                    "El nombre del club debe tener entre 1 y 30 letras."
                )

        current_game()

        game = Game(now=now(), club_name=club_name)

        put_game(current_save_path(), game)

        save_game()

        return action_response(True)


# ==========================================================
# ESPACIOS DE GUARDADO
# ==========================================================

def read_slot(data, key="slot"):

    if not isinstance(data, dict):

        return None

    slot = read_int(data, key)

    if slot is None or not 1 <= slot <= SAVE_SLOTS:

        return None

    return slot


def club_summary(club):

    country = next(
        (c for c in COUNTRIES if c[0] == club.get("country")), None
    )

    return {
        "short": club.get("short"),
        "country": club.get("country"),
        "flag": json.loads(json.dumps(country[2])) if country else None,
        "crest": club.get("crest")
    }


def slot_summary(slot, active_game):

    path = slot_path(identity_base_path(), slot)

    if slot == current_slot() and active_game is not None:

        summary = {
            "slot": slot,
            "empty": False,
            "club_name": active_game.club_name,
            "club": club_summary(active_game.club),
            "division_name": DIVISION_NAMES[active_game.division],
            "season": active_game.season,
            "titles": active_game.titles
        }

        try:

            summary["saved_at"] = os.path.getmtime(path)

        except OSError:

            summary["saved_at"] = now()

        return summary

    if not os.path.exists(path):

        return {"slot": slot, "empty": True}

    try:

        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return {
            "slot": slot,
            "empty": False,
            "club_name": str(data["club_name"]),
            "club": club_summary(data["club"]),
            "division_name": DIVISION_NAMES[data["division"]],
            "season": data["season"],
            "titles": data.get("titles", 0),
            "saved_at": os.path.getmtime(path)
        }

    except Exception:

        return {"slot": slot, "empty": False, "corrupt": True}


def slots_overview():

    active = current_slot()

    # No se crea ningún archivo: solo se usa la partida activa si existe
    path = own_save_path()

    active_game = games.get(path)

    if (
        active_game is None and os.path.exists(path)
        and path == current_save_path()
    ):

        active_game = current_game()

    return {
        "active": active,
        "slots": [
            slot_summary(slot, active_game)
            for slot in range(1, SAVE_SLOTS + 1)
        ]
    }


def slot_is_empty(slot):

    path = slot_path(identity_base_path(), slot)

    return slot != current_slot() and not os.path.exists(path)


@app.route("/api/slots")
def slots_list():

    with lock:

        return jsonify(slots_overview())


@app.route("/api/slots/select", methods=["POST"])
def slots_select():

    with lock:

        refused = refuse_if_joined()

        if refused:

            return refused

        data = request.get_json(silent=True)

        slot = read_slot(data)

        if slot is None:

            return error_response("Espacio inválido.")

        if slot_is_empty(slot):

            return error_response("Ese espacio está vacío.")

        current_game()

        save_game()

        session["slot"] = slot

        current_game()

        return action_response(True)


@app.route("/api/slots/new", methods=["POST"])
def slots_new():

    global game

    with lock:

        refused = refuse_if_joined()

        if refused:

            return refused

        data = request.get_json(silent=True)

        slot = read_slot(data)

        if slot is None:

            return error_response("Espacio inválido.")

        club_name = data.get("club_name", "Club Atlético Potrero")

        if not isinstance(club_name, str):

            return error_response("Nombre de club inválido.")

        club_name = club_name.strip()

        if not club_name or len(club_name) > 30:

            return error_response(
                "El nombre del club debe tener entre 1 y 30 letras."
            )

        # Se guarda lo que se estaba jugando antes de cambiar de espacio
        if os.path.exists(current_save_path()) or current_save_path() in games:

            current_game()

            save_game()

        session["slot"] = slot

        game = Game(now=now(), club_name=club_name)

        put_game(current_save_path(), game)

        save_game()

        return action_response(True)


@app.route("/api/slots/copy", methods=["POST"])
def slots_copy():

    with lock:

        refused = refuse_if_joined()

        if refused:

            return refused

        data = request.get_json(silent=True)

        source = read_slot(data, "from")

        target = read_slot(data, "to")

        if source is None or target is None:

            return error_response("Espacio inválido.")

        if source == target:

            return error_response("Elegí otro espacio de destino.")

        if slot_is_empty(source):

            return error_response("Ese espacio está vacío.")

        current_game()

        save_game()

        base = identity_base_path()

        source_path = slot_path(base, source)

        target_path = slot_path(base, target)

        os.makedirs(os.path.dirname(target_path), exist_ok=True)

        shutil.copyfile(source_path, target_path)

        games.pop(target_path, None)

        current_game()

        return action_response(True)


@app.route("/api/slots/delete", methods=["POST"])
def slots_delete():

    with lock:

        refused = refuse_if_joined()

        if refused:

            return refused

        data = request.get_json(silent=True)

        slot = read_slot(data)

        if slot is None:

            return error_response("Espacio inválido.")

        if slot == current_slot():

            return error_response(
                "No podés borrar la partida que estás jugando."
            )

        path = slot_path(identity_base_path(), slot)

        try:

            os.remove(path)

        except OSError:

            pass

        games.pop(path, None)

        last_saves.pop(path, None)

        drop_share(path)

        current_game()

        return action_response(True)


# ==========================================================
# CUENTAS (locales)
# ==========================================================

def auth_response(success, message="", status=200):

    return jsonify({

        "success": success,

        "message": message,

        "user": user_display()

    }), status


def read_credentials():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return None, None, data

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):

        return None, None, data

    return username.strip(), password, data


@app.route("/api/auth/me")
def auth_me():

    return jsonify({"user": user_display()})


@app.route("/api/auth/register", methods=["POST"])
def auth_register():

    username, password, data = read_credentials()

    if username is None:

        return auth_response(False, "Faltan el usuario o la contraseña.", 400)

    if not USERNAME_RE.match(username):

        return auth_response(
            False,
            "El usuario debe tener entre 3 y 20 letras, números o _.",
            400
        )

    if not PASSWORD_MIN <= len(password) <= PASSWORD_MAX:

        return auth_response(
            False,
            f"La contraseña debe tener entre {PASSWORD_MIN} y "
            f"{PASSWORD_MAX} caracteres.",
            400
        )

    key = username.lower()

    with lock:

        users = load_users()

        if key in users:

            return auth_response(False, "Ese usuario ya existe.", 400)

        users[key] = {
            "name": username,
            "password_hash": generate_password_hash(password),
            "created": now()
        }

        write_users(users)

        # Si estaba en una partida compartida, se lleva la propia
        session.pop("joined", None)

        guest_path = (
            own_save_path() if current_user() is None
            else app.config["SAVE_PATH"]
        )

        keep_guest = bool(data.get("keep_guest"))

        if keep_guest and current_user() is None:

            # Lo último que jugó el invitado, aunque todavía no se guardó
            if guest_path in games:

                session.pop("user", None)
                current_game()
                save_game()

            if os.path.exists(guest_path):

                target = user_save_path(key)

                os.makedirs(os.path.dirname(target), exist_ok=True)

                shutil.copyfile(guest_path, target)

        games.pop(user_save_path(key), None)

        session["user"] = key

        session["slot"] = 1

        return auth_response(True, f"Cuenta creada. Hola, {username}.")


@app.route("/api/auth/login", methods=["POST"])
def auth_login():

    username, password, data = read_credentials()

    if username is None:

        return auth_response(False, "Usuario o contraseña incorrectos.", 400)

    with lock:

        user = load_users().get(username.lower())

        if user is None or not check_password_hash(
            user.get("password_hash", ""), password
        ):

            return auth_response(
                False, "Usuario o contraseña incorrectos.", 400
            )

        session.pop("joined", None)

        session["user"] = username.lower()

        session["slot"] = 1

        return auth_response(True, f"Hola, {user.get('name', username)}.")


@app.route("/api/auth/logout", methods=["POST"])
def auth_logout():

    with lock:

        if current_user() is not None:

            current_game()
            save_game()

        session.pop("user", None)

        session.pop("joined", None)

        session["slot"] = 1

        return auth_response(True, "Sesión cerrada.")


# ==========================================================
# COMPARTIR PARTIDA (co-op)
# ==========================================================

def drop_share(path):
    """Quita el código de esa partida (si lo tenía)."""

    shares = load_shares()

    rel = share_rel(path)

    kept = {
        code: entry for code, entry in shares.items()
        if not (isinstance(entry, dict) and entry.get("path") == rel)
    }

    if len(kept) != len(shares):

        write_shares(kept)


def new_share_code(shares):

    while True:

        code = "".join(
            secrets.choice(SHARE_ALPHABET) for _ in range(SHARE_CODE_LEN)
        )

        if code not in shares:

            return code


@app.route("/api/share/create", methods=["POST"])
def share_create():

    with lock:

        refused = refuse_if_joined()

        if refused:

            return refused

        current_game()

        save_game()

        path = current_save_path()

        code = share_code_for(path)

        if code is None:

            shares = dict(load_shares())

            code = new_share_code(shares)

            shares[code] = {
                "path": share_rel(path),
                "owner": identity_label(),
                "created": now()
            }

            write_shares(shares)

        return jsonify({"success": True, "code": code})


@app.route("/api/share/revoke", methods=["POST"])
def share_revoke():

    with lock:

        refused = refuse_if_joined()

        if refused:

            return refused

        drop_share(own_save_path())

        return jsonify({"success": True, "code": None})


@app.route("/api/share/join", methods=["POST"])
def share_join():

    with lock:

        data = request.get_json(silent=True)

        raw = data.get("code") if isinstance(data, dict) else None

        stamp = now()

        fails = [
            t for t in session.get("join_fails", [])
            if isinstance(t, (int, float)) and stamp - t < JOIN_FAIL_WINDOW
        ]

        if len(fails) >= JOIN_FAIL_MAX:

            session["join_fails"] = fails

            return error_response("Demasiados intentos, esperá unos minutos.")

        code = raw.strip().upper() if isinstance(raw, str) else ""

        entry = load_shares().get(code) if code else None

        path = (
            share_abs(entry.get("path"))
            if isinstance(entry, dict) else None
        )

        if path is None or not os.path.exists(path):

            fails.append(stamp)

            session["join_fails"] = fails

            return error_response("Ese código no existe.")

        if (
            joined_code() is None
            and os.path.normcase(path) == os.path.normcase(own_save_path())
        ):

            return error_response("Ese código es de tu propia partida.")

        # Se guarda lo propio antes de cambiar de partida
        if joined_code() is None:

            current_game()

            save_game()

        session["joined"] = code

        current_game()

        return action_response(True)


@app.route("/api/share/leave", methods=["POST"])
def share_leave():

    with lock:

        if joined_code() is not None:

            current_game()

            save_game()

        session.pop("joined", None)

        current_game()

        return action_response(True)


# ==========================================================
# EJECUTAR SERVIDOR
# ==========================================================

if __name__ == "__main__":

    # La sesión se abre antes que before_request: la clave tiene que estar ya
    app.secret_key = load_secret_key()

    app.config["_secret_dir"] = saves_dir()

    app.run(
        debug=True,
        port=5001
    )
