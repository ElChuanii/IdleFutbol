// =========================================================
// POTRERO ETERNO - FRONTEND
// =========================================================


// =========================================================
// ESTADO
// =========================================================

let G = null;

let receivedAt = Date.now();

let multiplier = 1;

let busy = false;

let loaded = false;

let activeTab = "squad";

let view = "pitch";

let selectedId = null;

let swapOpen = false;

let benchPick = null;

let marketPick = null;

let sellArmed = null;

let revealKey = null;

let revealTimers = [];

let revealClock = null;

let prevLevels = {};

let prevCoins = null;

let marketSig = null;

let marketIds = [];

let lastFrac = {};
let payBuf = {};

let econOpen = false;

let leagueView = "table";
let chemTipOpen = false;

let prevTitles = null;

let titleQueue = [];

let revealing = false;

let matchMode = "watch";

let watchPending = false;

let watching = false;

let pendingGame = null;

let viewer = null;

let instantNext = false;

let pendingPulse = null;

let pendingLevelUps = [];

let actionFlag = false;

let regionPick = "sudamerica";

let scoutPos = "ANY";

let searchPos = "ANY";

let youthPick = null;

let youthSellArmed = null;

let knownYouths = null;

let knownDone = null;

let youthSeenMax = null;

let knownBids = null;

let goalsView = "objectives";

let knownGoals = null;

let eventDismissed = null;

let refoundKeep = null;

const COOLDOWN_SECONDS = 1;

const PEN_MS = 450;

const CUP_STAGES = ["Cuartos de final", "Semifinal", "Final"];

const TOURNAMENT_KINDS = ["supercup", "summer", "worlds"];

const TROPHY_COLORS = {
    8: {name: "barro", main: "#9a7253", dark: "#5e4430", light: "#c9a27c"},
    7: {name: "cobre", main: "#d17a4a", dark: "#7d3d1c", light: "#f2a97f"},
    6: {name: "bronce", main: "#b08a3e", dark: "#6b4f1a", light: "#dcba6e"},
    5: {name: "plata", main: "#c4ced8", dark: "#6f7d8a", light: "#f0f5f9"},
    4: {name: "oro", main: "#ffd24a", dark: "#9a7410", light: "#fff2a6"},
    3: {name: "esmeralda", main: "#3fdc8f", dark: "#137a4b", light: "#aaf6d0"},
    2: {name: "amatista", main: "#b07cff", dark: "#5b32a3", light: "#dfc9ff"},
    1: {name: "celeste cósmico", main: "#7fe3ff", dark: "#2a6f9a", light: "#e6fbff"}
};

const CONFINES_COLORS = {main: "#3fb6e8", dark: "#14688f", light: "#bdeaff"};

const REVEAL_MS = 6000;

const VIEW_MS = 45000;

const VIEW_GOAL_MS = 1600;

const REGION_KEYS = ["sudamerica", "europa", "africa", "asia", "norteamerica"];

const REGION_POINTS = {
    norteamerica: [120, 90],
    sudamerica: [190, 220],
    europa: [320, 68],
    africa: [328, 190],
    asia: [480, 95]
};

const HOME_POINT = [300, 285];

const REGION_SHAPES = {
    norteamerica: "M40 50 L150 35 L200 70 L170 130 L110 150 L60 110 Z",
    sudamerica: "M150 165 L205 160 L230 200 L200 275 L170 285 L150 230 Z",
    europa: "M270 40 L345 30 L370 70 L335 105 L280 100 Z",
    africa: "M275 125 L350 120 L385 165 L350 255 L315 265 L285 200 Z",
    asia: "M390 35 L520 30 L570 80 L540 150 L470 165 L410 120 Z"
};

const POS_LABELS = {ANY: "Cualq.", ARQ: "ARQ", DEF: "DEF", MED: "MED", DEL: "DEL"};

const POS_KEYS = ["ANY", "ARQ", "DEF", "MED", "DEL"];

const FORM_LABELS = {G: "Ganó", E: "Empató", P: "Perdió"};

const HALL_EMPTY_TEXT = "Todavía no se retiró ninguna gloria del club.";

const CREST_COLORS = [
    "#e63946", "#f28c28", "#f2c230", "#2fa84f", "#1f9e9e", "#2f7fd8",
    "#22408c", "#7a4fd0", "#d04f9a", "#7b3f1d", "#f4f1e6", "#161d27",
    "#8c1c3a", "#8fd0f2", "#0e1b4a", "#d4a017", "#a7b0ba", "#14633a",
    "#8fd45a", "#5b1424", "#5b2a86", "#ffffff", "#ff6a1a", "#4a5361"
];

const CREST_CREAM = 10;

const CREST_BLACK = 11;

const CREST_SKIP = [
    "club", "atlético", "atletico", "deportivo", "sportivo", "unión", "union",
    "juventud", "social", "defensores", "estrella", "de", "del", "la", "el",
    "los", "las"
];

const POSITION_LINES = [
    ["DEL", "Delanteros"],
    ["MED", "Mediocampistas"],
    ["DEF", "Defensas"],
    ["ARQ", "Arquero"]
];

const SLOT_STEP = {1: 0, 2: 30, 3: 28, 4: 24, 5: 20};

const SLOT_Y = {
    DEL: 20,
    MED: 46,
    DEF: 70,
    ARQ: 90
};

const FACILITY_ICONS = {

    stadium:
        '<svg viewBox="0 0 48 48" aria-hidden="true">' +
        '<ellipse cx="24" cy="29" rx="20" ry="10" fill="none" stroke="currentColor" stroke-width="3"/>' +
        '<ellipse cx="24" cy="29" rx="11" ry="5" fill="currentColor" opacity="0.35"/>' +
        '<path d="M4 29V20M44 29V20M4 20C4 14 14 10 24 10S44 14 44 20" fill="none" stroke="currentColor" stroke-width="3"/>' +
        '<circle cx="24" cy="29" r="2.4" fill="#fff" opacity="0.9"/>' +
        "</svg>",

    gym:
        '<svg viewBox="0 0 48 48" aria-hidden="true">' +
        '<rect x="4" y="16" width="6" height="16" rx="2" fill="currentColor"/>' +
        '<rect x="11" y="12" width="6" height="24" rx="2" fill="currentColor" opacity="0.6"/>' +
        '<rect x="31" y="12" width="6" height="24" rx="2" fill="currentColor" opacity="0.6"/>' +
        '<rect x="38" y="16" width="6" height="16" rx="2" fill="currentColor"/>' +
        '<rect x="17" y="22" width="14" height="4" fill="#fff" opacity="0.9"/>' +
        "</svg>",

    training:
        '<svg viewBox="0 0 48 48" aria-hidden="true">' +
        '<path d="M6 40L18 24L26 32L42 10" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>' +
        '<path d="M32 10H42V20" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" opacity="0.9"/>' +
        "</svg>",

    scouting:
        '<svg viewBox="0 0 48 48" aria-hidden="true">' +
        '<circle cx="20" cy="20" r="12" fill="none" stroke="currentColor" stroke-width="4"/>' +
        '<path d="M29 29L42 42" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity="0.9"/>' +
        '<circle cx="20" cy="20" r="4" fill="currentColor" opacity="0.55"/>' +
        "</svg>",

    shop:
        '<svg viewBox="0 0 48 48" aria-hidden="true">' +
        '<path d="M16 6 L8 10 L3 18 L10 22 L12 19 V42 H36 V19 L38 22 L45 18 L40 10 L32 6 C30 10 18 10 16 6 Z" fill="currentColor" opacity="0.85"/>' +
        '<path d="M16 6 C18 10 30 10 32 6" fill="none" stroke="#fff" stroke-width="2.5" opacity="0.9"/>' +
        '<text x="24" y="33" text-anchor="middle" font-size="14" font-weight="bold" fill="#fff" font-family="Impact, sans-serif">$</text>' +
        "</svg>",

    staff:
        '<svg viewBox="0 0 48 48" aria-hidden="true">' +
        '<rect x="8" y="7" width="32" height="37" rx="4" fill="none" stroke="currentColor" stroke-width="3"/>' +
        '<rect x="16" y="3" width="16" height="8" rx="2" fill="currentColor"/>' +
        '<path d="M15 24L22 31L33 18" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" opacity="0.9"/>' +
        '<path d="M15 39H33" stroke="currentColor" stroke-width="3" stroke-linecap="round" opacity="0.55"/>' +
        "</svg>"
};

const CLASSIC_FLAME =
    '<svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true">' +
    '<path d="M8 1C9 4 12 5.5 12 9.5C12 12.5 10 15 8 15C6 15 4 12.5 4 9.5C4 8 4.7 7 5.5 6.2C5.6 7.5 6.2 8.2 7 8.5C6.6 6 7 3 8 1Z"/>' +
    "</svg>";


// =========================================================
// UTILIDADES
// =========================================================

function $(id) {
    return document.getElementById(id);
}

function esc(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML.replace(/"/g, "&quot;");
}

const htmlCache = new WeakMap();

function setHtml(element, html) {
    if (!element || htmlCache.get(element) === html) return false;
    element.innerHTML = html;
    htmlCache.set(element, html);
    return true;
}

function setBusy(value) {
    busy = value;
    renderButtons();
}

function formatDuration(seconds) {
    const h = Math.floor(seconds / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    if (h > 0) return h + "h " + m + "m";
    if (m > 0) return m + "m";
    return seconds + "s";
}

function elapsedSeconds() {
    return (Date.now() - receivedAt) / 1000;
}

function allPlayers() {
    return G ? G.players.concat(G.bench) : [];
}

function findPlayer(id) {
    return allPlayers().find(p => p.id === id) || null;
}

function startersOf(position) {
    return G.players.filter(p => p.position === position);
}

// V41: titulares a los que puede reemplazar: los de su puesto y los del
// secundario (con -5% de estadísticas)
function startersFor(player) {
    const same = startersOf(player.position);

    if (!player.position2) return same;

    return same.concat(startersOf(player.position2));
}

function lastName(name) {
    const parts = name.split(" ");
    return parts[parts.length - 1];
}

function pct(talent) {
    return Math.round(talent * 100) + "%";
}

function trimNumber(value) {
    return String(Math.round(value * 100) / 100);
}

function displayCoins() {
    const elapsed = elapsedSeconds();
    const extra = Math.floor(G.coin_buffer + G.coins_per_sec * elapsed);
    let paid = 0;

    for (const player of allPlayers()) {
        const cycles = player.income_progress + elapsed / player.income_interval;
        paid += Math.floor((player.income_frac || 0) + Math.floor(cycles) * player.income_payout + 1e-9);
    }

    return G.coins + Math.max(0, extra) + paid;
}

function seconds(value) {
    return trimNumber(value).replace(".", ",") + " s";
}

function money(value) {
    return "$" + Math.round(value).toLocaleString("es-AR");
}

function perSecond(value) {
    return "+" + trimNumber(value).replace(".", ",") + "/s";
}

// ====================================================
// BANQUILLO ORDENADO POR POSICION (v37)
// ====================================================

const BENCH_POSITION_ORDER = ["ARQ", "DEF", "MED", "DEL"];

// Copia del banco: ARQ, DEF, MED, DEL; mismo puesto por OVR descendente,
// y despues nombre e id para que el orden no salte. G.bench no se toca.
function benchSorted(bench) {
    const rank = p => {
        const i = BENCH_POSITION_ORDER.indexOf(p.position);
        return i === -1 ? BENCH_POSITION_ORDER.length : i;
    };

    return bench.slice().sort((a, b) =>
        rank(a) - rank(b) ||
        b.overall - a.overall ||
        String(a.name).localeCompare(String(b.name)) ||
        a.id - b.id
    );
}

function benchFull() {
    return G.bench.length >= G.bench_size;
}

function storeGet(key, fallback) {
    try {
        return localStorage.getItem(key) || fallback;
    } catch (error) {
        return fallback;
    }
}

function storeSet(key, value) {
    try {
        localStorage.setItem(key, value);
    } catch (error) {
        // sin almacenamiento: no pasa nada
    }
}


// =========================================================
// ESCUDOS
// =========================================================

function crestHash(text) {
    let h = 2166136261;

    for (let i = 0; i < text.length; i++) {
        h ^= text.charCodeAt(i);
        h = Math.imul(h, 16777619);
    }

    return h >>> 0;
}

function crestInitials(name) {
    const words = name.split(/\s+/).filter(w => w);
    const keep = words.filter(w => !CREST_SKIP.includes(w.toLowerCase()));
    const source = keep.length ? keep : words;

    if (!source.length) return "?";

    return source.slice(0, 2).map(w => w.charAt(0).toUpperCase()).join("");
}

const CREST_SHAPE_PATHS = {
    classic: "M20 2 L37 7 V24 C37 34 29 41 20 44 C11 41 3 34 3 24 V7 Z",
    round: "M20 4 A19 19 0 1 1 20 42 A19 19 0 1 1 20 4 Z",
    french: "M4 3 H36 V26 C36 35 28 41 20 44 C12 41 4 35 4 26 Z",
    modern: "M9 2 H31 Q37 2 37 8 V22 C37 33 28 40 20 44 C12 40 3 33 3 22 V8 Q3 2 9 2 Z",
    badge: "M4 3 H16 L20 7 L24 3 H36 V25 C36 35 28 41 20 44 C12 41 4 35 4 25 Z",
    oval: "M20 2 C31 2 37 12 37 23 C37 34 31 44 20 44 C9 44 3 34 3 23 C3 12 9 2 20 2 Z",
    hexagon: "M20 2 L36 11 V33 L20 44 L4 33 V11 Z",
    banner: "M5 3 H35 V41 L27.5 36.5 L20 42 L12.5 36.5 L5 41 Z",
    iberian: "M4 4 H36 V27 A16 16 0 0 1 4 27 Z",
    diamond: "M20 2 L37 23 L20 44 L3 23 Z"
};

// Tercer color: si el escudo no lo trae, crema o negro según lo que haya
function crestThird(spec) {
    if (spec.tertiary !== undefined && spec.tertiary !== null) return spec.tertiary;

    return [CREST_CREAM, CREST_BLACK].find(i => i !== spec.primary && i !== spec.secondary);
}

function crestPattern(kind, color, third, shape) {
    const fill = 'fill="' + color + '"';
    const fill3 = 'fill="' + third + '"';

    if (kind === 1) {
        return '<rect x="10" y="0" width="7" height="46" ' + fill + '/>' +
               '<rect x="24" y="0" width="7" height="46" ' + fill + '/>';
    }
    if (kind === 2) return '<rect x="0" y="17" width="40" height="10" ' + fill + '/>';
    if (kind === 3) return '<polygon points="0,6 0,20 40,44 40,30" ' + fill + '/>';
    if (kind === 4) return '<rect x="20" y="0" width="20" height="46" ' + fill + '/>';
    if (kind === 5) {
        return '<rect x="0" y="0" width="20" height="23" ' + fill + '/>' +
               '<rect x="20" y="23" width="20" height="23" ' + fill + '/>';
    }
    if (kind === 6) {
        return '<polygon points="0,15 20,31 40,15 40,26 20,42 0,26" ' + fill + '/>';
    }
    if (kind === 7) {
        return '<rect x="0" y="5" width="40" height="7" ' + fill + '/>' +
               '<rect x="0" y="17" width="40" height="7" ' + fill + '/>' +
               '<rect x="0" y="29" width="40" height="7" ' + fill + '/>' +
               '<rect x="0" y="41" width="40" height="7" ' + fill + '/>';
    }
    if (kind === 8) {
        let bars = "";

        for (let i = 0; i < 7; i++) {
            bars += '<rect x="' + (2.6 + i * 5.8).toFixed(1) + '" y="0" width="2" height="46" ' + fill + '/>';
        }

        return bars;
    }
    if (kind === 9) {
        return '<rect x="5" y="0" width="4" height="46" ' + fill + '/>' +
               '<rect x="11" y="0" width="4" height="46" ' + fill + '/>' +
               '<rect x="25" y="0" width="4" height="46" ' + fill + '/>' +
               '<rect x="31" y="0" width="4" height="46" ' + fill + '/>';
    }
    if (kind === 10) return '<polygon points="40,6 40,20 0,44 0,30" ' + fill + '/>';
    if (kind === 11) {
        let cells = "";

        for (let row = 0; row < 4; row++) {
            for (let col = 0; col < 4; col++) {
                if ((row + col) % 2 === 1) {
                    cells += '<rect x="' + col * 10 + '" y="' + (row * 11.5) + '" width="10" height="11.5" ' + fill + '/>';
                }
            }
        }

        return cells;
    }
    if (kind === 12) {
        return '<rect x="0" y="15.4" width="40" height="15.3" ' + fill + '/>' +
               '<rect x="0" y="30.7" width="40" height="15.3" ' + fill3 + '/>';
    }
    if (kind === 13) {
        return '<rect x="13.3" y="0" width="13.4" height="46" ' + fill + '/>' +
               '<rect x="26.7" y="0" width="13.3" height="46" ' + fill3 + '/>';
    }
    if (kind === 14) {
        return '<rect x="13" y="0" width="14" height="46" ' + fill + '/>' +
               '<rect x="19" y="0" width="2" height="46" ' + fill3 + '/>';
    }
    if (kind === 15) {
        return '<rect x="15.5" y="0" width="9" height="46" ' + fill + '/>' +
               '<rect x="0" y="14" width="40" height="9" ' + fill + '/>' +
               '<rect x="18.2" y="0" width="3.6" height="46" ' + fill3 + '/>' +
               '<rect x="0" y="16.7" width="40" height="3.6" ' + fill3 + '/>';
    }
    if (kind === 16) {
        return '<path d="M0 0 L40 46 M40 0 L0 46" stroke="' + color + '" stroke-width="7" fill="none"/>';
    }
    if (kind === 17) {
        return '<rect x="0" y="5" width="40" height="6" ' + fill3 + '/>' +
               '<polygon points="0,21 20,37 40,21 40,31 20,47 0,31" ' + fill + '/>';
    }
    if (kind === 18) {
        return '<rect x="0" y="0" width="20" height="46" ' + fill + '/>' +
               '<rect x="0" y="19" width="40" height="8" ' + fill3 + '/>';
    }
    if (kind === 19) {
        return '<path d="' + (CREST_SHAPE_PATHS[shape] || CREST_SHAPE_PATHS.classic) + '" fill="none" stroke="' +
               color + '" stroke-width="7"/>';
    }

    if (kind === 20) return crestStarfield(color, third);
    if (kind === 21) return crestTinyStars(color);
    if (kind === 22) return crestMediumStars(color);
    if (kind >= 23) return crestPatternExtra(kind, color, third);

    return "";
}

// =========================================================
// ESCUDOS V16: MÁS DISEÑOS (23 en adelante)
// =========================================================

function crestPatternExtra(kind, color, third) {
    const fill = 'fill="' + color + '"';
    let out = "";

    if (kind === 23) {
        for (let row = 0; row < 6; row++) {
            const xs = row % 2 === 1 ? [10, 20, 30] : [5, 15, 25, 35];

            for (const x of xs) {
                out += '<circle cx="' + x + '" cy="' + (4 + row * 8.8).toFixed(1) + '" r="2.7" ' + fill + "/>";
            }
        }

        return out;
    }
    if (kind === 24) {
        for (let i = 0; i < 4; i++) {
            out += '<path d="M-5 ' + (7 + i * 11) + ' q5 -4.5 10 0 t10 0 t10 0 t10 0 t10 0"' +
                ' stroke="' + color + '" stroke-width="3.2" fill="none"/>';
        }

        return out;
    }
    if (kind === 25) {
        for (const y of [9, 22, 35]) {
            let d = "M0 " + y;

            for (let i = 0; i < 8; i++) {
                d += " L" + (i * 5 + 2.5) + " " + (y + (i % 2 === 0 ? -5 : 5)) + " L" + (i * 5 + 5) + " " + y;
            }

            out += '<path d="' + d + '" stroke="' + color + '" stroke-width="3.4" fill="none"/>';
        }

        return out;
    }
    if (kind === 26) {
        for (let a = 0; a < 4; a++) {
            for (let b = 0; b < 4; b++) {
                const x = a * 13;
                const y = b * 15.2;

                out += '<polygon points="' + x + "," + (y - 7.6) + " " + (x + 6.5) + "," + y + " " + x + "," +
                    (y + 7.6) + " " + (x - 6.5) + "," + y + '" ' + fill + "/>";
                out += '<polygon points="' + (x + 6.5) + "," + y + " " + (x + 13) + "," + (y + 7.6) + " " +
                    (x + 6.5) + "," + (y + 15.2) + " " + x + "," + (y + 7.6) + '" fill="none" stroke="' +
                    third + '" stroke-width="0.9"/>';
            }
        }

        return out;
    }
    if (kind === 27) {
        for (let i = 0; i < 16; i += 2) {
            const a1 = i * Math.PI / 8;
            const a2 = (i + 1) * Math.PI / 8;

            out += '<polygon points="20,23 ' + (20 + 60 * Math.cos(a1)).toFixed(1) + "," +
                (23 + 60 * Math.sin(a1)).toFixed(1) + " " + (20 + 60 * Math.cos(a2)).toFixed(1) + "," +
                (23 + 60 * Math.sin(a2)).toFixed(1) + '" ' + fill + "/>";
        }

        return out;
    }
    if (kind === 28) return '<polygon points="0,0 40,0 0,46" ' + fill + "/>";
    if (kind === 29) return '<polygon points="0,0 40,0 40,46" ' + fill + "/>";
    if (kind === 30) return '<polygon points="0,0 27,23 0,46" ' + fill + "/>";
    if (kind === 31) {
        for (let i = 0; i < 4; i++) {
            out += '<polyline points="-2,' + (4 + i * 10) + " 20," + (17 + i * 10) + " 42," + (4 + i * 10) +
                '" stroke="' + color + '" stroke-width="4.2" fill="none"/>';
        }

        return out;
    }
    if (kind === 32) {
        for (let i = 0; i < 6; i++) {
            out += '<rect x="0" y="' + (4.5 + i * 7.4).toFixed(1) + '" width="40" height="2.6" ' + fill + "/>";
        }

        return out;
    }
    if (kind === 33) {
        return (
            '<g fill-opacity="0.7" ' + fill + ">" +
                '<rect x="7" y="0" width="6" height="46"/><rect x="27" y="0" width="6" height="46"/>' +
                '<rect x="0" y="10" width="40" height="6"/><rect x="0" y="30" width="40" height="6"/>' +
            "</g>" +
            '<path d="M10 0 V46 M30 0 V46 M0 13 H40 M0 33 H40" stroke="' + third + '" stroke-width="1" fill="none"/>'
        );
    }
    if (kind === 34) {
        return '<polygon points="0,0 40,0 20,23" ' + fill + '/><polygon points="0,46 40,46 20,23" ' + fill + "/>";
    }

    return "";
}

// Campo de estrellas: layout fijo [x, y, radio, tipo]; tipo 1 usa el tercer color
const CREST_STARFIELD = [
    [8, 6, 4.4, 0], [21, 5, 3.2, 0], [33, 8, 4.8, 0],
    [14, 15, 3.0, 1], [27, 17, 4.2, 0], [5, 22, 3.4, 0],
    [19, 25, 5.0, 0], [35, 27, 3.2, 0], [10, 31, 4.6, 0],
    [26, 33, 2.8, 1], [34, 38, 4.4, 0], [18, 40, 3.4, 0],
    [5, 41, 3.0, 0], [28, 44, 3.0, 0], [13, 22, 3.0, 1],
    [38, 18, 2.8, 0]
];

function crestStarfield(color, third) {
    let out = "";

    for (const [x, y, r, tiny] of CREST_STARFIELD) {
        out += '<polygon points="' + crestStarPoints(x, y, r, r * 0.42) +
            '" fill="' + (tiny ? third : color) + '"/>';
    }

    return out;
}

// Fondo cubierto de estrellitas parejas en una grilla alternada (52)
function crestTinyStars(color) {
    let out = "";

    for (let row = 0; row < 8; row++) {
        const odd = row % 2 === 1;
        const count = odd ? 6 : 7;

        for (let col = 0; col < count; col++) {
            out += '<polygon points="' +
                crestStarPoints((odd ? 6 : 3) + col * 6, 3 + row * 6, 1.6, 0.7) +
                '" fill="' + color + '"/>';
        }
    }

    return out;
}

// Estrellas medianas ordenadas en una grilla alternada (5 filas)
function crestMediumStars(color) {
    let out = "";

    for (let row = 0; row < 5; row++) {
        const odd = row % 2 === 1;
        const xs = odd ? [0, 10, 20, 30, 40] : [5, 15, 25, 35];

        for (const x of xs) {
            out += '<polygon points="' +
                crestStarPoints(x, 5 + row * 9, 3.3, 1.4) +
                '" fill="' + color + '"/>';
        }
    }

    return out;
}

function crestStarPoints(cx, cy, outer, inner) {
    const points = [];

    for (let i = 0; i < 10; i++) {
        const radius = i % 2 === 0 ? outer : inner;
        const angle = -Math.PI / 2 + i * Math.PI / 5;
        points.push(
            (cx + radius * Math.cos(angle)).toFixed(1) + "," +
            (cy + radius * Math.sin(angle)).toFixed(1)
        );
    }

    return points.join(" ");
}

function crestEmblem(kind, initials, size) {
    const ink = "#0b1118";
    const line = ' fill="#fff" stroke="' + ink + '" stroke-width="1.6" stroke-linejoin="round"';

    if (kind === "initials") {
        if (size < 22) return "";

        const fontSize = initials.length > 2 ? 12 : 16;

        return (
            '<text x="20" y="29" text-anchor="middle" font-size="' + fontSize + '" fill="#fff"' +
            ' stroke="' + ink + '" stroke-width="3" paint-order="stroke"' +
            ' style="font-family:var(--font-display);letter-spacing:0.5px">' +
            esc(initials) + "</text>"
        );
    }

    if (size < 18) return "";

    if (kind === "star") {
        return '<polygon points="' + crestStarPoints(20, 24, 10, 4.2) + '"' + line + "/>";
    }
    if (kind === "ball") {
        return (
            '<circle cx="20" cy="24" r="8"' + line + "/>" +
            '<polygon points="' + crestStarPoints(20, 24, 3.6, 3.6).split(" ")
                .filter((p, i) => i % 2 === 0).join(" ") + '" fill="' + ink + '"/>' +
            '<path d="M20 20.4 V16.4 M23.4 22.9 L27.2 21.6 M22.1 26.9 L24.5 30.2 M17.9 26.9 L15.5 30.2 M16.6 22.9 L12.8 21.6"' +
            ' stroke="' + ink + '" stroke-width="1.2" fill="none"/>'
        );
    }
    if (kind === "sun") {
        let rays = "";

        for (let i = 0; i < 8; i++) {
            const angle = i * Math.PI / 4;
            rays +=
                "M" + (20 + 7 * Math.cos(angle)).toFixed(1) + " " + (24 + 7 * Math.sin(angle)).toFixed(1) +
                "L" + (20 + 11 * Math.cos(angle)).toFixed(1) + " " + (24 + 11 * Math.sin(angle)).toFixed(1);
        }

        return (
            '<path d="' + rays + '" stroke="' + ink + '" stroke-width="4.4" stroke-linecap="round" fill="none"/>' +
            '<path d="' + rays + '" stroke="#fff" stroke-width="2" stroke-linecap="round" fill="none"/>' +
            '<circle cx="20" cy="24" r="5.2"' + line + "/>"
        );
    }
    if (kind === "crown") {
        return (
            '<polygon points="11,31 10,17 16,23 20,14 24,23 30,17 29,31"' + line + "/>" +
            '<rect x="11" y="31" width="18" height="3.4" rx="0.8"' + line + "/>"
        );
    }

    const inkLine = d => '<path d="' + d + '" stroke="' + ink + '" stroke-width="4.6" stroke-linecap="round" fill="none"/>' +
        '<path d="' + d + '" stroke="#fff" stroke-width="2.2" stroke-linecap="round" fill="none"/>';

    if (kind === "tower") {
        return (
            '<polygon points="12,35 12,17 15,17 15,20 18,20 18,17 22,17 22,20 25,20 25,17 28,17 28,35"' + line + "/>" +
            '<path d="M18 35 V29.5 A2 2 0 0 1 22 29.5 V35" fill="' + ink + '"/>'
        );
    }
    if (kind === "anchor") {
        return (
            inkLine("M20 17.5 V35 M15 22 H25 M11 28 Q12.5 35 20 35 Q27.5 35 29 28") +
            '<circle cx="20" cy="14.6" r="2.7" fill="#fff" stroke="' + ink + '" stroke-width="1.6"/>'
        );
    }
    if (kind === "bolt") {
        return '<polygon points="23.5,11 13,26 19.2,26 16,37 27.5,21.5 21.2,21.5"' + line + "/>";
    }
    if (kind === "wings") {
        const wing = '<path d="M19 33 C12 32 8 26 7 17 C10 20 13 21 16 20.5 C14.5 18 14.5 15.5 15.5 13 C17.5 17 19 19 19 22 Z"' + line + "/>";

        return wing + '<g transform="translate(40 0) scale(-1 1)">' + wing + "</g>";
    }
    if (kind === "tree") {
        return (
            '<rect x="18.4" y="29" width="3.2" height="7"' + line + "/>" +
            '<polygon points="20,10 27.5,21 23.5,21 29.5,30 10.5,30 16.5,21 12.5,21"' + line + "/>"
        );
    }
    if (kind === "mountain") {
        return (
            '<polygon points="7,35 17,15.5 22,25 25,20.5 33,35"' + line + "/>" +
            '<polygon points="17,15.5 14,21.5 16,20.5 17.5,22.5 19,20.5 20.4,21.8" fill="' + ink + '"/>'
        );
    }
    if (kind === "shieldcross") {
        return (
            '<path d="M13 13 H27 V25 C27 30.5 23.5 33.5 20 36 C16.5 33.5 13 30.5 13 25 Z"' + line + "/>" +
            '<path d="M20 16 V31 M15.5 21 H24.5" stroke="' + ink + '" stroke-width="2.6" fill="none"/>'
        );
    }
    if (kind === "laurel") {
        const dash = ' stroke-dasharray="3.4 1.6"';
        const arc = 'M14 35 C7.5 29 8 19 14 13';
        const half =
            '<path d="' + arc + '" stroke="' + ink + '" stroke-width="5.4" stroke-linecap="round" fill="none"/>' +
            '<path d="' + arc + '" stroke="#fff" stroke-width="3"' + dash + ' fill="none"/>';

        return half + '<g transform="translate(40 0) scale(-1 1)">' + half + "</g>";
    }
    if (kind === "ship") {
        return (
            '<polygon points="9,29 31,29 26.5,36 13.5,36"' + line + "/>" +
            '<path d="M20 12 V29" stroke="' + ink + '" stroke-width="1.8"/>' +
            '<polygon points="21.6,13.5 30,27 21.6,27"' + line + "/>" +
            '<polygon points="18.4,17 11,27 18.4,27"' + line + "/>"
        );
    }
    if (kind === "bull") {
        return (
            '<path d="M8.5 14 C8.5 24.5 13.5 29 20 29 C26.5 29 31.5 24.5 31.5 14 C28.5 21 24.5 23.5 20 23.5 C15.5 23.5 11.5 21 8.5 14 Z"' + line + "/>" +
            '<ellipse cx="20" cy="32" rx="5.2" ry="3.8"' + line + "/>"
        );
    }
    if (kind === "flame") {
        return (
            '<path d="M20 10.5 C21.5 17 28.5 20 28.5 28 C28.5 33.5 24.5 37 20 37 C15.5 37 11.5 33.5 11.5 28 ' +
            'C11.5 24 14.5 22 15.5 18.5 C17.5 20.5 18 22 19.2 22 C19.5 18 18 14.5 20 10.5 Z"' + line + "/>"
        );
    }
    if (kind === "wave") {
        return (
            inkLine("M8 21 q3 -4.5 6 0 t6 0 t6 0 t6 0") +
            inkLine("M8 29.5 q3 -4.5 6 0 t6 0 t6 0 t6 0")
        );
    }

    if (kind === "eagle") {
        const half = [
            [20, 9.2], [18.4, 10.8], [18.2, 13.4], [17, 15.4], [12.5, 13.6], [6.5, 13.6], [3.8, 17.4],
            [7.6, 17.2], [4.8, 21.6], [9, 20.8], [7.4, 25.2], [11.6, 23.8], [11.2, 27.8], [15.6, 25.6],
            [17.6, 29], [16.4, 36], [20, 39]
        ];
        const points = half.concat(half.slice(1, -1).reverse().map(([x, y]) => [40 - x, y]));

        return (
            '<polygon points="' + points.map(p => p[0] + "," + p[1]).join(" ") + '"' + line + "/>" +
            '<polygon points="18.6,12.4 21.4,12.4 20,16" fill="' + ink + '"/>'
        );
    }
    if (kind === "horse") {
        return (
            '<path d="M13.5 37 C13 31 14 25.5 16.8 21 C16 17.6 17 14 19.2 12 L19.4 8.4 L22 11 C26 11 29 14 31 18.4 ' +
            'L32.4 22.4 C32.8 24.4 31.6 25.6 30 25.4 L27.4 24.8 C26.4 26.4 25 27.4 23.4 27.8 C23.8 31 24.8 34 26.4 37 Z"' +
            line + "/>" +
            '<circle cx="23.4" cy="16.4" r="1.2" fill="' + ink + '"/>' +
            '<path d="M18 14 C15 18 15 26 16.4 31" stroke="' + ink + '" stroke-width="1.6" fill="none"/>'
        );
    }
    if (kind === "lion") {
        let mane = "";

        for (let i = 0; i < 10; i++) {
            const a = i * Math.PI / 5;

            mane += '<circle cx="' + (20 + 9.6 * Math.cos(a)).toFixed(1) + '" cy="' + (24 + 9.6 * Math.sin(a)).toFixed(1) +
                '" r="3.9"' + line + "/>";
        }

        return (
            mane +
            '<circle cx="20" cy="24" r="8.4"' + line + "/>" +
            '<circle cx="16.8" cy="21.6" r="1.1" fill="' + ink + '"/><circle cx="23.2" cy="21.6" r="1.1" fill="' + ink + '"/>' +
            '<polygon points="18,25 22,25 20,27.6" fill="' + ink + '"/>' +
            '<path d="M20 27.6 V29.4 M17.2 29.8 Q20 31.8 22.8 29.8" stroke="' + ink + '" stroke-width="1.2" fill="none"/>'
        );
    }
    if (kind === "key") {
        return (
            '<rect x="18.6" y="20" width="2.8" height="16"' + line + "/>" +
            '<rect x="21.4" y="29" width="4.6" height="2.8"' + line + "/>" +
            '<rect x="21.4" y="33.2" width="3.2" height="2.8"' + line + "/>" +
            '<circle cx="20" cy="15.4" r="5.4"' + line + "/>" +
            '<circle cx="20" cy="15.4" r="2" fill="' + ink + '"/>'
        );
    }
    if (kind === "trophy") {
        const handles = "M13 15.5 C7 15 7 23 14 24 M27 15.5 C33 15 33 23 26 24";

        return (
            '<path d="' + handles + '" stroke="' + ink + '" stroke-width="4" fill="none" stroke-linecap="round"/>' +
            '<path d="' + handles + '" stroke="#fff" stroke-width="1.6" fill="none" stroke-linecap="round"/>' +
            '<path d="M13 12.6 H27 V19 C27 24.6 24 27.6 20 28.4 C16 27.6 13 24.6 13 19 Z"' + line + "/>" +
            '<rect x="18.4" y="28.2" width="3.2" height="4.6"' + line + "/>" +
            '<rect x="14" y="32.4" width="12" height="3.6" rx="0.8"' + line + "/>"
        );
    }
    if (kind === "heart") {
        return (
            '<path d="M20 36 C7 27 9 14 16 14 C18.4 14 20 15.6 20 17.6 C20 15.6 21.6 14 24 14 C31 14 33 27 20 36 Z"' +
            line + "/>"
        );
    }
    if (kind === "compass") {
        const points = [];

        for (let i = 0; i < 16; i++) {
            const radius = i % 4 === 0 ? 12 : (i % 4 === 2 ? 7.4 : 3.6);
            const angle = -Math.PI / 2 + i * Math.PI / 8;

            points.push((20 + radius * Math.cos(angle)).toFixed(1) + "," + (24 + radius * Math.sin(angle)).toFixed(1));
        }

        return '<polygon points="' + points.join(" ") + '"' + line + "/>" +
            '<circle cx="20" cy="24" r="1.7" fill="' + ink + '"/>';
    }
    if (kind === "gate") {
        return (
            '<polygon points="9,36 9,15 11.2,15 11.2,17.4 13.6,17.4 13.6,15 15.8,15 15.8,21 24.2,21 24.2,15 ' +
            '26.4,15 26.4,17.4 28.8,17.4 28.8,15 31,15 31,36"' + line + "/>" +
            '<path d="M16.4 36 V29.6 A3.6 3.6 0 0 1 23.6 29.6 V36 Z" fill="' + ink + '"/>'
        );
    }
    if (kind === "hammer") {
        return (
            '<g transform="rotate(40 20 24)">' +
                '<rect x="18.6" y="13" width="2.8" height="24"' + line + "/>" +
                '<rect x="11.6" y="9.6" width="16.8" height="7" rx="1.4"' + line + "/>" +
            "</g>"
        );
    }
    if (kind === "swords") {
        const sword =
            '<polygon points="20,8 22.2,12 22.2,29 17.8,29 17.8,12"' + line + "/>" +
            '<rect x="14.4" y="29" width="11.2" height="2.6" rx="0.8"' + line + "/>" +
            '<rect x="18.9" y="31.6" width="2.2" height="5"' + line + "/>" +
            '<circle cx="20" cy="38.2" r="1.6"' + line + "/>";

        return '<g transform="rotate(42 20 24)">' + sword + "</g>" + '<g transform="rotate(-42 20 24)">' + sword + "</g>";
    }

    return "";
}

function crestStars(count, size) {
    if (!count || size < 18) return "";

    let out = "";
    const gap = 7.6;
    const start = 20 - gap * (count - 1) / 2;

    for (let i = 0; i < count; i++) {
        out += '<polygon points="' + crestStarPoints(start + i * gap, -2.6, 3.7, 1.6) +
            '" fill="#f2c230" stroke="#0b1118" stroke-width="0.8" stroke-linejoin="round"/>';
    }

    return out;
}

// =========================================================
// ESCUDOS V16: CINTAS, RAMAS, NOMBRE, ADORNOS Y BORDES
// =========================================================

// Tamaños mínimos (px) para dibujar cada detalle
const CREST_MIN_TEXT = 28;

const CREST_MIN_WREATH = 26;

const CREST_MIN_BORDER = 26;

const CREST_INK = "#0b1118";

const CREST_GOLD = "#f2c230";

function crestRibbonKind(spec) {
    return spec.ribbon_style || (spec.ribbon ? "straight" : "none");
}

function crestLuma(hex) {
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);

    return (0.299 * r + 0.587 * g + 0.114 * b) / 255;
}

// [color del texto, color del contorno] según el fondo
function crestTextColors(background) {
    return crestLuma(background) > 0.6 ? [CREST_INK, "#fff"] : ["#fff", CREST_INK];
}

function crestFit(label, max, width) {
    return Math.max(2.8, Math.min(max, width / (Math.max(label.length, 1) * 0.62))).toFixed(1);
}

// Texto del escudo: el personalizado o las iniciales
function crestLabel(spec, initials) {
    return spec.text ? spec.text.toUpperCase() : initials;
}

function crestTextStyle(fill, stroke, width) {
    return ' fill="' + fill + '" stroke="' + stroke + '" stroke-width="' + width + '" paint-order="stroke"' +
        ' stroke-linejoin="round" style="font-family:var(--font-display);letter-spacing:0.3px"';
}

function crestPathText(pathId, label, fontSize, fill, stroke) {
    return '<text font-size="' + fontSize + '"' + crestTextStyle(fill, stroke, 1) + ">" +
        '<textPath href="#' + pathId + '" startOffset="50%" text-anchor="middle">' + esc(label) + "</textPath></text>";
}

// ---------- ramas ----------

const CREST_BRANCH_END = 150;

function crestBranchPoint(degrees) {
    const angle = degrees * Math.PI / 180;
    const x = 20 - 21.5 * Math.sin(angle);
    const y = 24 + 24 * Math.cos(angle);
    let tx = -21.5 * Math.cos(angle);
    let ty = -24 * Math.sin(angle);
    const length = Math.hypot(tx, ty);

    tx /= length;
    ty /= length;

    // Normal hacia afuera del escudo
    const nx = (x - 20) / Math.hypot(x - 20, y - 24);
    const ny = (y - 24) / Math.hypot(x - 20, y - 24);

    return {x: x, y: y, tx: tx, ty: ty, nx: nx, ny: ny};
}

// Hoja puntiaguda (o redondeada) que sale del tallo
function crestLeaf(degrees, side, tilt, length, half, fill, round) {
    const p = crestBranchPoint(degrees);
    const rad = tilt * Math.PI / 180;
    const dx = Math.cos(rad) * p.tx + side * Math.sin(rad) * p.nx;
    const dy = Math.cos(rad) * p.ty + side * Math.sin(rad) * p.ny;
    const deg = Math.atan2(dy, dx) * 180 / Math.PI;
    const shape = round
        ? "M0 0 C" + (length * 0.2).toFixed(1) + " " + (-half * 1.33).toFixed(1) + " " + (length * 0.85).toFixed(1) +
          " " + (-half * 1.33).toFixed(1) + " " + length + " 0 C" + (length * 0.85).toFixed(1) + " " +
          (half * 1.33).toFixed(1) + " " + (length * 0.2).toFixed(1) + " " + (half * 1.33).toFixed(1) + " 0 0Z"
        : "M0 0 Q" + (length / 2).toFixed(1) + " " + (-half * 2).toFixed(1) + " " + length + " 0 Q" +
          (length / 2).toFixed(1) + " " + (half * 2).toFixed(1) + " 0 0Z";

    return '<path d="' + shape + '" transform="translate(' + p.x.toFixed(1) + " " + p.y.toFixed(1) +
        ") rotate(" + deg.toFixed(0) + ')" fill="' + fill + '" stroke="' + CREST_INK + '" stroke-width="0.45" stroke-linejoin="round"/>';
}

function crestBranch(kind, color) {
    const end = crestBranchPoint(CREST_BRANCH_END);
    const stem = "M20 48 A21.5 24 0 0 1 " + end.x.toFixed(1) + " " + end.y.toFixed(1);
    let leaves = "";

    if (kind === "laurel") {
        for (let i = 0; i < 8; i++) {
            const deg = 12 + i * 17;

            leaves += crestLeaf(deg, 1, 40, 6.2, 1.7, color) + crestLeaf(deg + 5, -1, 40, 5.4, 1.5, color);
        }

        leaves += crestLeaf(CREST_BRANCH_END, 1, 0, 6, 1.6, color);
    } else if (kind === "fern") {
        for (let i = 0; i < 17; i++) {
            const deg = 6 + i * 8.4;
            const taper = 1 - 0.62 * i / 16;

            leaves += crestLeaf(deg, 1, 66, 6.4 * taper, 0.85 * taper + 0.25, color) +
                crestLeaf(deg, -1, 66, 5.6 * taper, 0.8 * taper + 0.25, color);
        }

        leaves += crestLeaf(CREST_BRANCH_END, 1, 0, 3.2, 0.7, color);
    } else if (kind === "palm") {
        for (let i = 0; i < 10; i++) {
            const deg = 8 + i * 14.5;
            const taper = 1 - 0.3 * i / 9;

            leaves += crestLeaf(deg, 1, 34, 9.2 * taper, 1.15, color) +
                crestLeaf(deg + 4, -1, 34, 6.4 * taper, 1, color);
        }

        leaves += crestLeaf(CREST_BRANCH_END, 1, 0, 6, 1.1, color);
    } else if (kind === "wheat") {
        for (let i = 0; i < 7; i++) {
            const deg = 70 + i * 12;

            leaves += crestLeaf(deg, 1, 26, 4.6, 1.5, color, true) + crestLeaf(deg, -1, 26, 4.6, 1.5, color, true);
        }

        leaves += crestLeaf(CREST_BRANCH_END, 1, 0, 5, 1.4, color, true);
        leaves += crestLeaf(8, 1, 32, 9, 1, color) + crestLeaf(24, 1, 30, 8.4, 1, color) + crestLeaf(40, 1, 28, 7.6, 1, color);
    } else if (kind === "oak") {
        for (let i = 0; i < 6; i++) {
            const deg = 14 + i * 22;

            leaves += crestLeaf(deg, 1, 52, 6.6, 2.5, color, true) + crestLeaf(deg + 8, -1, 52, 5.6, 2.1, color, true);
        }

        leaves += crestLeaf(CREST_BRANCH_END, 1, 0, 5.4, 2.2, color, true);

        for (const deg of [20, 42]) {
            const p = crestBranchPoint(deg);
            const cx = (p.x - p.nx * 3.4).toFixed(1);
            const cy = (p.y - p.ny * 3.4).toFixed(1);

            leaves += '<circle cx="' + cx + '" cy="' + cy + '" r="1.8" fill="#a8743a" stroke="' + CREST_INK +
                '" stroke-width="0.45"/>' +
                '<path d="M' + (cx - 1.9) + " " + (cy - 0.4) + " A1.9 1.5 0 0 1 " + (parseFloat(cx) + 1.9) + " " + (cy - 0.4) +
                'Z" fill="#5a3a1a"/>';
        }
    }

    return (
        '<path d="' + stem + '" stroke="' + CREST_INK + '" stroke-width="1.9" fill="none" stroke-linecap="round"/>' +
        '<path d="' + stem + '" stroke="' + color + '" stroke-width="1" fill="none" stroke-linecap="round"/>' +
        leaves
    );
}

function crestWreath(kind, color) {
    if (!kind || kind === "none") return "";

    const branch = crestBranch(kind, color);

    return "<g>" + branch + '</g><g transform="translate(40 0) scale(-1 1)">' + branch + "</g>";
}

// ---------- adornos de arriba ----------

function crestTopper(kind) {
    const edge = ' stroke="' + CREST_INK + '" stroke-width="0.8" stroke-linejoin="round"';
    const gold = '<polygon points="' + "%s" + '" fill="' + CREST_GOLD + '"' + edge + "/>";

    if (kind === "crown") {
        return (
            '<polygon points="14,-1 13,-8 17,-4.6 20,-8.6 23,-4.6 27,-8 26,-1" fill="' + CREST_GOLD + '"' + edge + "/>" +
            '<circle cx="13" cy="-8" r="1" fill="#e63946"/><circle cx="20" cy="-8.6" r="1" fill="#e63946"/>' +
            '<circle cx="27" cy="-8" r="1" fill="#e63946"/>'
        );
    }
    if (kind === "star") return gold.replace("%s", crestStarPoints(20, -4.2, 4.8, 2));
    if (kind === "ball") {
        return (
            '<circle cx="20" cy="-4.2" r="4.2" fill="#fff"' + edge + "/>" +
            '<polygon points="' + crestStarPoints(20, -4.2, 2, 2).split(" ").filter((p, i) => i % 2 === 0).join(" ") +
            '" fill="' + CREST_INK + '"/>'
        );
    }
    if (kind === "laurel_crown") {
        let out = "";

        for (let i = 0; i < 5; i++) {
            const angle = (100 + i * 26) * Math.PI / 180;
            const x = 20 + 5.2 * Math.cos(angle);
            const y = -4.2 + 4.4 * Math.sin(angle);
            const deg = (angle * 180 / Math.PI) + 90;

            out += '<ellipse cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" rx="1.1" ry="2.3" transform="rotate(' +
                (deg - 180).toFixed(0) + " " + x.toFixed(1) + " " + y.toFixed(1) + ')" fill="#2fa84f"' + edge + "/>" +
                '<ellipse cx="' + (40 - x).toFixed(1) + '" cy="' + y.toFixed(1) + '" rx="1.1" ry="2.3" transform="rotate(' +
                (180 - deg).toFixed(0) + " " + (40 - x).toFixed(1) + " " + y.toFixed(1) + ')" fill="#2fa84f"' + edge + "/>";
        }

        return out + '<polygon points="' + crestStarPoints(20, -4.4, 2.4, 1) + '" fill="' + CREST_GOLD + '"/>';
    }
    if (kind === "three_stars") {
        return (
            gold.replace("%s", crestStarPoints(20, -5.4, 3.9, 1.6)) +
            gold.replace("%s", crestStarPoints(13.2, -3, 3, 1.3)) +
            gold.replace("%s", crestStarPoints(26.8, -3, 3, 1.3))
        );
    }

    return "";
}

// Estrellas en arco alrededor del adorno de arriba
function crestStarsArc(count) {
    const angles = [];

    if (count % 2 === 1) angles.push(0);

    for (let k = 1; angles.length < count; k++) {
        angles.push(-34 * k, 34 * k);
    }

    let out = "";

    for (const degrees of angles.slice(0, count)) {
        const a = degrees * Math.PI / 180;

        out += '<polygon points="' + crestStarPoints(20 + 17 * Math.sin(a), 5 - 17 * Math.cos(a), 3.3, 1.4) +
            '" fill="' + CREST_GOLD + '" stroke="' + CREST_INK + '" stroke-width="0.7" stroke-linejoin="round"/>';
    }

    return out;
}

// ---------- cintas ----------

// Texto de la cinta: el año si hay, si no el texto propio o las iniciales
function crestRibbonLabel(spec, initials) {
    return spec.year ? String(spec.year) : crestLabel(spec, initials);
}

function crestRibbonShape(kind, id, spec, size, label) {
    const band = CREST_COLORS[spec.secondary];
    const [fill, stroke] = crestTextColors(band);
    const edge = ' stroke="' + CREST_INK + '" stroke-width="1.1" stroke-linejoin="round"';
    const shade = '<path d="%s" fill="#000" fill-opacity="0.3"/>';
    let out = "";
    let textPath = "";

    if (kind === "curved") {
        const left = "M0.8 35.4 L9 38 V45.4 L0.8 42.6 L3.6 39 Z";
        const right = "M39.2 35.4 L31 38 V45.4 L39.2 42.6 L36.4 39 Z";

        out =
            '<path d="' + left + '" fill="' + band + '"' + edge + "/>" + shade.replace("%s", left) +
            '<path d="' + right + '" fill="' + band + '"' + edge + "/>" + shade.replace("%s", right) +
            '<path d="M7 36.5 Q20 43 33 36.5 V43.5 Q20 50 7 43.5 Z" fill="' + band + '"' + edge + "/>" +
            '<path d="M7 43.5 L9 45.4 V38 L7 36.5 Z" fill="#000" fill-opacity="0.25"/>' +
            '<path d="M33 43.5 L31 45.4 V38 L33 36.5 Z" fill="#000" fill-opacity="0.25"/>';
        textPath = "M9.5 42 Q20 48.5 30.5 42";
    } else if (kind === "top") {
        const left = "M0.8 9.4 L9 12 V19.4 L0.8 16.6 L3.6 13 Z";
        const right = "M39.2 9.4 L31 12 V19.4 L39.2 16.6 L36.4 13 Z";

        out =
            '<path d="' + left + '" fill="' + band + '"' + edge + "/>" + shade.replace("%s", left) +
            '<path d="' + right + '" fill="' + band + '"' + edge + "/>" + shade.replace("%s", right) +
            '<path d="M7 10.5 Q20 3 33 10.5 V17.5 Q20 10 7 17.5 Z" fill="' + band + '"' + edge + "/>" +
            '<path d="M7 17.5 L9 19.4 V12 L7 10.5 Z" fill="#000" fill-opacity="0.25"/>' +
            '<path d="M33 17.5 L31 19.4 V12 L33 10.5 Z" fill="#000" fill-opacity="0.25"/>';
        textPath = "M9 15.7 Q20 8.7 31 15.7";
    } else {
        out =
            '<path d="M7 36 C11 32.8 15 32.8 20 36 S29 39.2 33 36 V43.4 C29 46.6 25 46.6 20 43.4 S11 40.2 7 43.4 Z"' +
                ' fill="' + band + '"' + edge + "/>" +
            '<ellipse cx="6.2" cy="39.7" rx="2.7" ry="4.7" fill="' + band + '"' + edge + "/>" +
            '<ellipse cx="6.2" cy="39.7" rx="2.7" ry="4.7" fill="#000" fill-opacity="0.3"/>' +
            '<ellipse cx="6.2" cy="39.7" rx="0.9" ry="1.9" fill="' + CREST_INK + '"/>' +
            '<ellipse cx="33.8" cy="39.7" rx="2.7" ry="4.7" fill="' + band + '"' + edge + "/>" +
            '<ellipse cx="33.8" cy="39.7" rx="2.7" ry="4.7" fill="#000" fill-opacity="0.3"/>' +
            '<ellipse cx="33.8" cy="39.7" rx="0.9" ry="1.9" fill="' + CREST_INK + '"/>';
        textPath = "M9 41.7 C12.5 38.5 16 38.5 20 41.7 S27.5 44.9 31 41.7";
    }

    if (size >= CREST_MIN_TEXT && label) {
        out += '<path id="' + id + '-rb" d="' + textPath + '" fill="none"/>' +
            crestPathText(id + "-rb", label, crestFit(label, 6, 19), fill, stroke);
    }

    return out;
}

function crestRibbon(spec, initials, size) {
    const label = crestRibbonLabel(spec, initials);
    const text = size >= 28
        ? '<text x="20" y="42" text-anchor="middle" font-size="' + crestFit(label, 6.6, 28) + '" fill="#fff" stroke="#0b1118"' +
          ' stroke-width="1.6" paint-order="stroke" style="font-family:var(--font-display);letter-spacing:0.4px">' +
          esc(label) + "</text>"
        : "";

    return '<path d="M3 35 H37 L34 39.6 L37 44.2 H3 L6 39.6 Z" fill="' + CREST_COLORS[spec.secondary] +
        '" stroke="#0b1118" stroke-width="1.2" stroke-linejoin="round"/>' + text;
}

// ---------- nombre en el escudo ----------

// Banda que cruza el escudo (va dentro del recorte de la forma)
function crestNameBand(kind, spec) {
    if (kind !== "diag_up" && kind !== "diag_down" && kind !== "horizontal") return "";

    const turn = kind === "diag_up" ? -40 : (kind === "diag_down" ? 40 : 0);

    return '<g transform="rotate(' + turn + ' 20 23)"><rect x="-24" y="17.2" width="88" height="11.6" fill="' +
        CREST_COLORS[spec.secondary] + '" stroke="' + CREST_INK + '" stroke-width="0.9"/></g>';
}

function crestNameText(kind, id, spec, label) {
    if (kind === "none") return "";

    if (kind === "arc_top" || kind === "arc_bottom") {
        const top = kind === "arc_top";
        const [fill, stroke] = ["#fff", CREST_INK];

        return '<path id="' + id + '-nm" fill="none" d="' +
            (top ? "M6.5 16.5 Q20 4.5 33.5 16.5" : "M9 32 Q20 39 31 32") + '"/>' +
            crestPathText(id + "-nm", label, crestFit(label, 7.2, 23), fill, stroke);
    }

    const turn = kind === "diag_up" ? -40 : (kind === "diag_down" ? 40 : 0);
    const [fill, stroke] = crestTextColors(CREST_COLORS[spec.secondary]);
    const fs = crestFit(label, 8.6, kind === "horizontal" ? 34 : 33);

    return '<text transform="rotate(' + turn + ' 20 23)" x="20" y="' + (23 + fs * 0.36).toFixed(1) +
        '" text-anchor="middle" font-size="' + fs + '"' + crestTextStyle(fill, stroke, 1.1) + ">" + esc(label) + "</text>";
}

// ---------- bordes ----------

function crestBorder(kind, shape, border, light) {
    const edge = 'stroke="' + border + '"';

    if (kind === "none") return "";
    if (kind === "thick") return '<path d="' + shape + '" fill="none" ' + edge + ' stroke-width="3.8"/>';
    if (kind === "gold") {
        return '<path d="' + shape + '" fill="none" ' + edge + ' stroke-width="3.8"/>' +
            '<path d="' + shape + '" fill="none" stroke="#d4a017" stroke-width="2"/>';
    }
    if (kind === "dashed" && light) {
        return '<path d="' + shape + '" fill="none" ' + edge + ' stroke-width="2.4"/>' +
            '<path d="' + shape + '" fill="none" stroke="#fff" stroke-width="0.9" stroke-dasharray="2.6 2"/>';
    }

    return '<path d="' + shape + '" fill="none" ' + edge + ' stroke-width="2"/>';
}

// Anillo interior del borde doble (dentro del recorte)
function crestBorderInner(kind, shape, light) {
    if (kind !== "double" || !light) return "";

    return '<path d="' + shape + '" fill="none" stroke="' + CREST_INK + '" stroke-width="7.6"/>' +
        '<path d="' + shape + '" fill="none" stroke="#f4f1e6" stroke-width="5.2"/>' +
        '<path d="' + shape + '" fill="none" stroke="' + CREST_INK + '" stroke-width="2"/>';
}

const CREST_AUTO_SHAPES = [
    "classic", "round", "french", "modern", "badge", "oval", "hexagon", "banner", "iberian", "diamond"
];

const CREST_AUTO_EMBLEMS = [
    "initials", "initials", "initials", "star", "ball", "sun", "crown", "tower", "anchor", "bolt",
    "wings", "tree", "mountain", "shieldcross", "laurel", "ship", "bull", "flame", "wave"
];

function crestAutoSpec(name) {
    const h = crestHash(name);
    const count = CREST_COLORS.length;
    const first = h % count;
    let second = (h >>> 8) % count;

    if (second === first) {
        second = first === CREST_CREAM ? CREST_BLACK : CREST_CREAM;
    }

    const spec = {
        shape: CREST_AUTO_SHAPES[(h >>> 4) % CREST_AUTO_SHAPES.length],
        pattern: (h >>> 16) % 21,
        primary: first,
        secondary: second,
        emblem: CREST_AUTO_EMBLEMS[(h >>> 20) % CREST_AUTO_EMBLEMS.length]
    };

    if ((h >>> 12) % 3 === 0) {
        let third = (h >>> 24) % count;

        if (third === first || third === second) third = (third + 7) % count;
        if (third === first || third === second) third = (third + 1) % count;

        spec.tertiary = third;
    }

    return spec;
}

// Cuánto se corre y se achica el emblema para dejarle lugar a la cinta y al texto
function crestEmblemSpot(ribbon, nameKind) {
    let shift = ribbon === "none" ? 0 : (ribbon === "top" ? 3 : -2.5);
    let scale = 1;

    if (nameKind === "arc_top") {
        shift += 4;
        scale = 0.82;
    } else if (nameKind === "arc_bottom") {
        shift -= 4;
        scale = 0.82;
    } else if (nameKind === "horizontal") {
        shift = -12.5;
        scale = 0.6;
    }

    return {shift: shift, scale: scale};
}

function crestFromSpec(spec, initials, size, isMine, ctx) {
    const id = "cr" + crestHash(JSON.stringify(spec)) + "-" + (ctx || size);
    const border = isMine ? "#b6f04a" : "#0b1118";
    const shape = CREST_SHAPE_PATHS[spec.shape] || CREST_SHAPE_PATHS.classic;
    const ribbon = crestRibbonKind(spec);
    const wreath = size >= CREST_MIN_WREATH && spec.wreath ? spec.wreath : "none";
    const topper = size >= CREST_MIN_WREATH && spec.topper ? spec.topper : "none";
    const nameKind = size >= CREST_MIN_TEXT && spec.name_text ? spec.name_text : "none";
    const band = nameKind === "diag_up" || nameKind === "diag_down" || nameKind === "horizontal";
    const stars = spec.stars
        ? (topper === "none" ? crestStars(spec.stars, size) : (size >= 18 ? crestStarsArc(spec.stars) : ""))
        : "";
    // Si el nombre ya está escrito en el escudo, no se repiten las iniciales
    const emblemKind = nameKind !== "none" && spec.emblem === "initials" ? "none" : spec.emblem;
    const emblem = band && nameKind !== "horizontal" ? "" : crestEmblem(emblemKind, initials, size);
    const third = CREST_COLORS[crestThird(spec)];
    const light = size >= CREST_MIN_BORDER;
    const spot = crestEmblemSpot(ribbon, nameKind);
    const label = crestLabel(spec, initials);

    // Caja que contiene todo: más ancha con ramas, más alta con adornos y cintas curvas
    const padX = wreath === "none" ? 0 : 7;
    let padTop = 0;

    if (topper !== "none") padTop = stars ? 17 : 11;
    else if (stars) padTop = 7;

    const padBottom = wreath !== "none" ? 51 : (ribbon === "curved" || ribbon === "scroll" ? 48 : 46);
    const box = (-padX) + " " + (-padTop) + " " + (40 + 2 * padX) + " " + (padTop + padBottom);

    let emblemSvg = emblem;

    if (spot.scale !== 1) {
        emblemSvg = '<g transform="translate(20 ' + (24 + spot.shift) + ") scale(" + spot.scale + ') translate(-20 -24)">' +
            emblem + "</g>";
    } else if (spot.shift !== 0) {
        emblemSvg = '<g transform="translate(0 ' + spot.shift + ')">' + emblem + "</g>";
    }

    let ribbonSvg = "";

    if (ribbon === "straight") ribbonSvg = crestRibbon(spec, initials, size);
    else if (ribbon !== "none") ribbonSvg = crestRibbonShape(ribbon, id, spec, size, crestRibbonLabel(spec, initials));

    // Año chico abajo si no hay cinta
    let year = "";

    if (spec.year && ribbon === "none" && size >= CREST_MIN_TEXT) {
        year = '<text x="20" y="41" text-anchor="middle" font-size="4.8"' + crestTextStyle("#fff", CREST_INK, 1.3) + ">" +
            spec.year + "</text>";
    }

    return (
        '<svg class="crest' + (isMine ? " mine" : "") + '" viewBox="' + box +
        '" width="' + size + '" height="' + Math.round(size * 1.15) + '" aria-hidden="true">' +
            '<defs><clipPath id="' + id + '"><path d="' + shape + '"/></clipPath></defs>' +
            crestWreath(wreath, CREST_COLORS[spec.wreath_color === undefined ? 15 : spec.wreath_color]) +
            '<g clip-path="url(#' + id + ')">' +
                '<rect width="40" height="46" fill="' + CREST_COLORS[spec.primary] + '"/>' +
                crestPattern(spec.pattern, CREST_COLORS[spec.secondary], third, spec.shape) +
                (light ? crestBorderInner(spec.border, shape, light) : "") +
                (band ? crestNameBand(nameKind, spec) : "") +
            "</g>" +
            (spec.border && spec.border !== "single" ? crestBorder(spec.border, shape, border, light)
                : '<path d="' + shape + '" fill="none" stroke="' + border + '" stroke-width="2"/>') +
            emblemSvg +
            crestNameText(nameKind, id, spec, label) +
            year +
            (topper !== "none" ? crestTopper(topper) : "") +
            stars +
            ribbonSvg +
        "</svg>"
    );
}

// Escudos de identidad de los clubes reales (llegan en el estado)
function crestSpecFor(name) {
    const map = G && G.club_crests;

    return map && Object.prototype.hasOwnProperty.call(map, name) ? map[name] : null;
}

function crestSvg(name, size, isMine, ctx) {
    const club = G && name === G.club_name ? G.club : null;
    const spec = club && club.crest ? club.crest : (club ? null : crestSpecFor(name)) || crestAutoSpec(name);
    const initials = club && club.short ? club.short : crestInitials(name);

    return crestFromSpec(spec, initials, size, isMine, ctx);
}

// Escudo de un club que no es el activo (datos de un espacio de guardado)
function crestFromIdentity(name, club, size, ctx) {
    const spec = club && club.crest ? club.crest : crestAutoSpec(name);
    const initials = club && club.short ? club.short : crestInitials(name);

    return crestFromSpec(spec, initials, size, false, ctx);
}

// =========================================================
// V22: CARAS PROCEDURALES
// =========================================================

const FACE_SKINS = [
    "#fbe0c8", "#f3c9a0", "#e5ad7e", "#c98b5a", "#a96b3f", "#8a5230", "#6a3c22", "#4b2a18"
];

// negro, castaño oscuro, castaño, rubio, pelirrojo, gris, blanco
const FACE_HAIRS = ["#1c1a1f", "#3a2416", "#6b4528", "#d9b65e", "#a94a1f", "#b4b8bf", "#e8e8ea"];

const FACE_EYES = ["#2b1a10", "#5a3a1c", "#2f6b9a", "#3f7d4a", "#6b6b6b"];

const FACE_BACKS = ["#2a4259", "#3b3a5c", "#274a3d", "#4a3a2a", "#40324d", "#2b4a52"];

const FACE_STYLES = [
    "bald", "buzz", "short", "side", "curly", "afro",
    "long", "mohawk", "pony", "bun", "spiky", "receding"
];

const FACE_BEARDS = ["none", "stubble", "moustache", "beard", "goatee"];

// Sesgo suave del tono de piel según la región (siempre queda variedad)
const FACE_REGION_SKIN = {
    europa: [6, 6, 4, 1, 0.3, 0.1, 0, 0],
    sudamerica: [1, 3, 4, 4, 3, 2, 0.6, 0.1],
    africa: [0.1, 0.1, 0.3, 0.8, 2, 4, 4, 3],
    asia: [1, 4, 4, 3, 1, 0.3, 0.1, 0],
    norteamerica: [2, 3, 3, 3, 3, 2, 1, 0.5]
};

const FACE_DEFAULT_SKIN = [2, 3, 3, 3, 2, 2, 1.5, 1];

const FACE_NEUTRAL = {p: "#4a5361", s: "#a7b0ba"};

const faceCache = new Map();

function faceRng(seed) {
    let a = seed >>> 0;

    return function () {
        a = (a + 0x6d2b79f5) >>> 0;
        let t = a;
        t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
}

function facePick(rnd, weights) {
    let total = 0;

    for (const w of weights) total += w;

    let roll = rnd() * total;

    for (let i = 0; i < weights.length; i++) {
        roll -= weights[i];
        if (roll < 0) return i;
    }

    return weights.length - 1;
}

function faceShade(hex, amount) {
    const value = parseInt(hex.slice(1), 16);
    const target = amount < 0 ? 0 : 255;
    const k = Math.abs(amount);
    let out = "#";

    for (const shift of [16, 8, 0]) {
        const channel = (value >> shift) & 255;
        const mixed = Math.round(channel + (target - channel) * k);
        out += (mixed < 16 ? "0" : "") + mixed.toString(16);
    }

    return out;
}

// La cara sale solo del nombre (más la edad y la región): no toca el estado del juego
function faceSpec(name, age, region) {
    const rnd = faceRng(crestHash("rostro:" + name));
    const old = typeof age === "number" && age >= 33;
    const skin = facePick(rnd, FACE_REGION_SKIN[region] || FACE_DEFAULT_SKIN);

    let hairWeights;

    if (skin >= 5) hairWeights = [8, 3, 1, 0.1, 0.05, 0, 0];
    else if (skin >= 3) hairWeights = [5, 4, 3, 0.4, 0.3, 0, 0];
    else hairWeights = [3, 4, 4, 3, 1.2, 0, 0];

    let hair = facePick(rnd, hairWeights);
    const greyRoll = rnd();

    if (old && greyRoll < Math.min(0.85, (age - 30) * 0.13)) hair = rnd() < 0.7 ? 5 : 6;

    let styleWeights = [0.5, 1.5, 3, 2, 1.5, skin >= 4 ? 1.2 : 0.25, 1.2, 0.6, 1, 0.8, 1.2, 0];

    if (old) styleWeights = [2, 2, 2, 1.5, 0.5, 0.2, 0.3, 0.1, 0.3, 0.3, 0.3, 3.5];

    const style = FACE_STYLES[facePick(rnd, styleWeights)];
    const beard = FACE_BEARDS[facePick(rnd, old ? [3, 2, 1.5, 3, 1.5] : [5, 2.5, 1.2, 1.5, 1.2])];

    return {
        skin: FACE_SKINS[skin],
        hair: FACE_HAIRS[hair],
        style: style,
        beard: beard,
        shape: facePick(rnd, [4, 3, 3]),
        brows: facePick(rnd, [3, 3, 2, 2]),
        eyes: facePick(rnd, [4, 2, 2, 2]),
        eyeColor: FACE_EYES[facePick(rnd, skin >= 5 ? [8, 3, 0.1, 0.1, 0.5] : [3, 3, 2, 1.5, 0.5])],
        nose: facePick(rnd, [3, 3, 2]),
        mouth: facePick(rnd, [4, 2, 2, 2, 1]),
        band: rnd() < 0.08,
        freckles: rnd() < (skin <= 2 ? 0.16 : 0.04),
        back: FACE_BACKS[facePick(rnd, [1, 1, 1, 1, 1, 1])]
    };
}

function faceBackHair(spec, h) {
    switch (spec.style) {
    case "afro":
        return '<ellipse cx="50" cy="36" rx="31" ry="29" fill="' + h + '"/>';
    case "long":
        return '<path d="M25 46 Q20 12 50 13 Q80 12 75 46 L79 84 L21 84Z" fill="' + h + '"/>';
    case "pony":
        return '<path d="M68 28 Q95 30 86 70 Q80 50 68 44Z" fill="' + h + '"/>';
    case "bun":
        return '<circle cx="50" cy="12" r="9" fill="' + h + '"/>';
    case "curly":
        return '<g fill="' + h + '"><circle cx="31" cy="34" r="8"/><circle cx="69" cy="34" r="8"/>' +
            '<circle cx="38" cy="24" r="8"/><circle cx="62" cy="24" r="8"/><circle cx="50" cy="20" r="9"/></g>';
    default:
        return "";
    }
}

function faceFrontHair(spec, h) {
    const cap = '<path d="M28 47 Q24 16 50 16 Q76 16 72 47 Q69 33 60 29 Q50 35 40 29 Q31 33 28 47Z" fill="' + h + '"/>';

    switch (spec.style) {
    case "buzz":
        return '<path d="M29 46 Q26 18 50 18 Q74 18 71 46 Q66 30 50 29 Q34 30 29 46Z" fill="' + h + '" opacity="0.6"/>';
    case "side":
        return '<path d="M27 48 Q22 15 52 15 Q78 16 73 48 Q71 34 64 29 Q48 33 34 27 Q29 36 27 48Z" fill="' + h + '"/>';
    case "mohawk":
        return '<path d="M29 46 Q27 24 50 22 Q73 24 71 46 Q66 32 50 31 Q34 32 29 46Z" fill="' + h + '" opacity="0.35"/>' +
            '<path d="M43 30 Q43 8 50 4 Q57 8 57 30Z" fill="' + h + '"/>';
    case "spiky":
        return '<path d="M28 46 Q25 28 31 22 L35 12 L41 22 L48 9 L54 21 L62 10 L65 23 L72 20 Q75 30 72 46 ' +
            'Q68 33 60 29 Q50 35 40 29 Q31 33 28 46Z" fill="' + h + '"/>';
    case "receding":
        return '<path d="M28 46 Q25 26 38 20 Q34 32 35 38 Q31 40 28 46Z" fill="' + h + '"/>' +
            '<path d="M72 46 Q75 26 62 20 Q66 32 65 38 Q69 40 72 46Z" fill="' + h + '"/>' +
            '<path d="M38 20 Q50 13 62 20 Q50 17 38 20Z" fill="' + h + '"/>';
    case "bald":
        return "";
    default:
        return cap;
    }
}

function faceBeardBack(spec, h, small) {
    if (spec.beard === "beard") {
        return '<path d="M29 50 Q30 76 50 78 Q70 76 71 50 Q66 65 50 65 Q34 65 29 50Z" fill="' + h + '"/>';
    }

    if (spec.beard === "goatee") {
        return '<path d="M44 65 Q50 77 56 65 Q50 69 44 65Z" fill="' + h + '"/>';
    }

    if (spec.beard === "stubble" && !small) {
        return '<path d="M30 52 Q31 70 50 72 Q69 70 70 52 Q62 63 50 63 Q38 63 30 52Z" fill="' + h + '" opacity="0.22"/>';
    }

    return "";
}

function faceMoustache(spec, h) {
    if (spec.beard === "none" || spec.beard === "stubble") return "";

    return '<path d="M40 59 Q45 55 50 58 Q55 55 60 59 Q55 62 50 60 Q45 62 40 59Z" fill="' + h + '"/>';
}

function faceMouth(kind) {
    const ink = "#7a2f2f";

    if (kind === 1) return '<path d="M44 64 L56 64" stroke="' + ink + '" stroke-width="2" stroke-linecap="round"/>';
    if (kind === 2) {
        return '<path d="M42 62 Q50 71 58 62Z" fill="#fff" stroke="' + ink +
            '" stroke-width="1.6" stroke-linejoin="round"/>';
    }
    if (kind === 3) {
        return '<path d="M44 64 Q51 67 58 61" fill="none" stroke="' + ink +
            '" stroke-width="2" stroke-linecap="round"/>';
    }
    if (kind === 4) return '<ellipse cx="50" cy="65" rx="4" ry="3.2" fill="#6a2020"/>';

    return '<path d="M43 62 Q50 69 57 62" fill="none" stroke="' + ink + '" stroke-width="2" stroke-linecap="round"/>';
}

function faceEyes(spec, small) {
    const ink = "#1b1b22";

    if (small) {
        return '<circle cx="41" cy="47" r="2.6" fill="' + ink + '"/><circle cx="59" cy="47" r="2.6" fill="' + ink + '"/>';
    }

    const ry = [3.2, 2.1, 4, 3][spec.eyes];
    let out = "";

    for (const cx of [41, 59]) {
        out +=
            '<ellipse cx="' + cx + '" cy="47" rx="4.6" ry="' + ry + '" fill="#fff"/>' +
            '<circle cx="' + cx + '" cy="47" r="' + Math.min(2.5, ry - 0.2) + '" fill="' + spec.eyeColor + '"/>' +
            '<circle cx="' + cx + '" cy="47" r="1.1" fill="' + ink + '"/>' +
            '<circle cx="' + (cx + 0.9) + '" cy="46" r="0.7" fill="#fff"/>';

        if (spec.eyes === 3) {
            out += '<path d="M' + (cx - 5) + ' 46.4 Q' + cx + ' 42.6 ' + (cx + 5) + ' 46.4Z" fill="' +
                faceShade(spec.skin, -0.12) + '"/>';
        }
    }

    return out;
}

function faceBrows(spec, h) {
    const width = [1.8, 2.8, 2.2, 1.6][spec.brows];
    const lift = spec.brows === 2 ? 2 : 0;
    const dark = faceShade(h, -0.15);

    return (
        '<g stroke="' + dark + '" stroke-width="' + width + '" stroke-linecap="round" fill="none">' +
        '<path d="M35.5 ' + (41 + lift) + ' L46 39.6"/>' +
        '<path d="M54 39.6 L64.5 ' + (41 + lift) + '"/></g>'
    );
}

// Dibujos de camiseta (V40) dentro de una caja: rayas, franja, banda y mitades
function kitShapes(pattern, x, y, w, h) {
    const f = value => viewerNum(value);
    let svg = "";

    if (pattern === "rayas") {
        for (let i = 1; i < 7; i += 2) {
            svg += '<rect x="' + f(x + i * w / 7) + '" y="' + f(y) + '" width="' + f(w / 7) + '" height="' + f(h) + '"/>';
        }
    } else if (pattern === "franja") {
        svg += '<rect x="' + f(x) + '" y="' + f(y + h * 0.36) + '" width="' + f(w) + '" height="' + f(h * 0.28) + '"/>';
    } else if (pattern === "banda") {
        svg += '<polygon points="' + [
            [x, y], [x + w * 0.42, y], [x + w, y + h], [x + w * 0.58, y + h]
        ].map(p => f(p[0]) + "," + f(p[1])).join(" ") + '"/>';
    } else if (pattern === "mitades") {
        svg += '<rect x="' + f(x + w / 2) + '" y="' + f(y) + '" width="' + f(w / 2) + '" height="' + f(h) + '"/>';
    }

    return svg;
}

const FACE_SHIRT = "M8 100 Q10 78 36 74 L50 82 L64 74 Q90 78 92 100Z";

let faceKitId = 0;

function faceKitPatterned(colors) {
    return !!colors.pattern && colors.pattern !== "liso";
}

// La camiseta de la cara: lisa o con el dibujo de la camiseta del club
function faceShirt(colors) {
    const shirt = '<path d="' + FACE_SHIRT + '" fill="' + colors.p + '"/>';

    if (!faceKitPatterned(colors)) return shirt;

    const id = "fk" + (++faceKitId);

    return (
        '<clipPath id="' + id + '"><path d="' + FACE_SHIRT + '"/></clipPath>' + shirt +
        '<g clip-path="url(#' + id + ')" fill="' + colors.s + '">' + kitShapes(colors.pattern, 8, 72, 84, 28) + "</g>"
    );
}

function faceSvg(spec, size, colors) {
    const key = [
        size, spec.skin, spec.hair, spec.style, spec.beard, spec.shape, spec.brows, spec.eyes, spec.eyeColor,
        spec.nose, spec.mouth, spec.band, spec.freckles, spec.back, colors.p, colors.s
    ].join("|");
    const patterned = faceKitPatterned(colors);
    const cached = patterned ? null : faceCache.get(key);

    if (cached) return cached;

    const small = size <= 28;
    const skin = spec.skin;
    const skinDark = faceShade(skin, -0.14);
    const nosePath = [
        "M50 48 Q47 56 50 57 Q53 57 54 55",
        "M48 56 Q50 58 52 56",
        "M50 48 Q46 55 47 57 Q50 59 53 57 Q54 55 50 48"
    ][spec.nose];

    let head;

    if (spec.shape === 0) head = '<ellipse cx="50" cy="46" rx="21" ry="25" fill="' + skin + '"/>';
    else if (spec.shape === 1) head = '<ellipse cx="50" cy="46" rx="22.5" ry="23.5" fill="' + skin + '"/>';
    else head = '<rect x="29" y="21" width="42" height="49" rx="19" fill="' + skin + '"/>';

    const svg =
        '<svg class="face-svg" viewBox="0 0 100 100" width="' + size + '" height="' + size +
        '" role="img" aria-hidden="true" focusable="false">' +
        '<rect width="100" height="100" fill="' + spec.back + '"/>' +
        '<circle cx="50" cy="100" r="46" fill="#fff" opacity="0.06"/>' +
        faceBackHair(spec, spec.hair) +
        '<rect x="42" y="62" width="16" height="20" rx="5" fill="' + faceShade(skin, -0.12) + '"/>' +
        faceShirt(colors) +
        '<path d="M37 74 L50 90 L63 74 L58 72 L50 82 L42 72Z" fill="' + colors.s + '"/>' +
        '<circle cx="29" cy="48" r="4.4" fill="' + skin + '"/><circle cx="71" cy="48" r="4.4" fill="' + skin + '"/>' +
        head +
        faceBeardBack(spec, spec.hair, small) +
        (small ? "" : '<path d="' + nosePath + '" fill="none" stroke="' + skinDark +
            '" stroke-width="1.7" stroke-linecap="round"/>') +
        faceEyes(spec, small) +
        (small ? "" : faceBrows(spec, spec.hair)) +
        faceMouth(spec.mouth) +
        faceMoustache(spec, spec.hair) +
        faceFrontHair(spec, spec.hair) +
        (spec.band
            ? '<rect x="28" y="30" width="44" height="5" rx="2" fill="' + colors.s + '"/>'
            : "") +
        (spec.freckles && !small
            ? '<g fill="' + faceShade(skin, -0.3) + '" opacity="0.6"><circle cx="38" cy="53" r="0.9"/>' +
              '<circle cx="42" cy="55" r="0.9"/><circle cx="36" cy="56" r="0.9"/><circle cx="62" cy="53" r="0.9"/>' +
              '<circle cx="58" cy="55" r="0.9"/><circle cx="64" cy="56" r="0.9"/></g>'
            : "") +
        "</svg>";

    if (!patterned) faceCache.set(key, svg);

    return svg;
}

// Colores de la camiseta: los del escudo del club (o neutros si no hay club)
function crestColors(spec) {
    if (!spec || spec.primary === undefined) return FACE_NEUTRAL;

    return {p: CREST_COLORS[spec.primary] || FACE_NEUTRAL.p, s: CREST_COLORS[spec.secondary] || FACE_NEUTRAL.s};
}

// Camiseta guardada del club (V40): {pattern, c1, c2} -> colores de dibujo
function kitColors(side) {
    return {p: CREST_COLORS[side.c1] || FACE_NEUTRAL.p, s: CREST_COLORS[side.c2] || FACE_NEUTRAL.s, pattern: side.pattern};
}

// Camiseta alternativa: la guardada o, si no hay, la titular con los colores al revés
function clubAwayKit(name) {
    const base = clubColors(name);
    const club = G && name === G.club_name ? G.club : null;

    if (club && club.kit) return kitColors(club.kit.away);

    return {p: base.s, s: base.p};
}

function clubColors(name) {
    if (!G || !name) return FACE_NEUTRAL;

    const club = name === G.club_name ? G.club : null;

    if (club && club.kit) return kitColors(club.kit.home);
    const spec = club && club.crest ? club.crest : (club ? null : crestSpecFor(name)) || crestAutoSpec(name);

    return crestColors(spec);
}

function myColors() {
    return G && G.club_name ? clubColors(G.club_name) : FACE_NEUTRAL;
}

// person: {name, age, region}; colors: {p, s}; className opcional
function faceHtml(person, size, colors, className) {
    const spec = faceSpec(person.name || "?", person.age, person.country_region || person.region);

    return (
        '<span class="face' + (className ? " " + className : "") + (size <= 28 ? " tiny" : "") +
        (person.eternal ? " eternal-aura" : person.real_player ? " star-aura" : "") + '"' +
        ' style="width:' + size + "px;height:" + size + 'px">' +
        faceSvg(spec, size, colors || FACE_NEUTRAL) + "</span>"
    );
}


// =========================================================
// V22: FICHA DEL JUGADOR (DERIVADOS DETERMINISTAS)
// =========================================================

const DORSAL_PREFS = {
    ARQ: [1, 12, 13, 25, 31, 22],
    DEF: [2, 3, 4, 5, 6, 13, 14, 15, 16, 23, 24],
    MED: [5, 6, 8, 10, 14, 15, 16, 17, 18, 20, 21, 22],
    DEL: [7, 9, 10, 11, 17, 19, 20, 24, 27, 29]
};

const HEIGHT_BASE = {ARQ: 186, DEF: 182, MED: 176, DEL: 178};

let dorsalSig = "";
let dorsalMap = {};

function profileHash(player) {
    return crestHash("perfil:" + player.name);
}

function dorsalFirst(player) {
    const list = DORSAL_PREFS[player.position] || DORSAL_PREFS.MED;

    return list[(profileHash(player) >>> 3) % list.length];
}

// Dorsales únicos dentro del plantel (titulares y banco)
function dorsalOf(player) {
    const everyone = allPlayers();
    const sig = everyone.map(p => p.id).join(",");

    if (sig !== dorsalSig) {
        dorsalSig = sig;
        dorsalMap = {};

        const used = new Set();
        const sorted = everyone.slice().sort((a, b) => a.id - b.id);

        for (const item of sorted) {
            const list = DORSAL_PREFS[item.position] || DORSAL_PREFS.MED;
            const start = (profileHash(item) >>> 3) % list.length;
            let number = null;

            for (let i = 0; i < list.length && number === null; i++) {
                const option = list[(start + i) % list.length];
                if (!used.has(option)) number = option;
            }

            for (let n = 2; number === null && n < 100; n++) {
                if (!used.has(n)) number = n;
            }

            used.add(number);
            dorsalMap[item.id] = number;
        }
    }

    return dorsalMap[player.id] || dorsalFirst(player);
}

function footOf(player) {
    const roll = (profileHash(player) >>> 11) % 100;

    if (roll < 70) return "Derecho";
    if (roll < 92) return "Zurdo";
    return "Ambidiestro";
}

function heightOf(player) {
    const base = HEIGHT_BASE[player.position] || 177;

    return base + ((profileHash(player) >>> 17) % 13) - 6;
}

function roleOf(player) {
    const a = player.ataque;
    const d = player.defensa;
    const f = player.fisico;
    const top = Math.max(a, d, f);
    const spread = top - Math.min(a, d, f);

    if (player.position === "ARQ") return d >= f ? "Muralla bajo los palos" : "Arquero ágil";
    if (spread < 8) return "Equilibrado";
    if (top === a) return player.position === "DEL" ? "Goleador" : "Armador";
    if (top === d) return player.position === "DEF" ? "Muralla" : "Recuperador";

    return player.position === "MED" ? "Motor" : "Atleta";
}

function dorsalBadge(player) {
    return '<span class="dorsal" title="Dorsal">' + dorsalOf(player) + "</span>";
}

function miniBars(player) {
    let html = '<div class="mini-bars">';

    for (const [label, value] of [["A", player.ataque], ["D", player.defensa], ["F", player.fisico]]) {
        html +=
            '<span class="mb"><i>' + label + '</i><s><u style="width:' +
            Math.max(4, Math.min(100, value)) + '%"></u></s></span>';
    }

    return html + "</div>";
}

function radarSvg(player, size) {
    const cx = 50;
    const cy = 54;
    const radius = 34;
    const axes = [
        [-90, player.ataque, "ATA"],
        [30, player.fisico, "FIS"],
        [150, player.defensa, "DEF"]
    ];

    function point(angle, ratio) {
        const rad = angle * Math.PI / 180;

        return (cx + Math.cos(rad) * radius * ratio).toFixed(1) + "," +
            (cy + Math.sin(rad) * radius * ratio).toFixed(1);
    }

    let grid = "";

    for (const ratio of [0.5, 1]) {
        grid += '<polygon points="' + axes.map(a => point(a[0], ratio)).join(" ") + '" class="rd-grid"/>';
    }

    let spokes = "";
    let labels = "";

    for (const axis of axes) {
        const end = point(axis[0], 1).split(",");

        spokes += '<line x1="' + cx + '" y1="' + cy + '" x2="' + end[0] + '" y2="' + end[1] + '" class="rd-grid"/>';

        const lx = cx + Math.cos(axis[0] * Math.PI / 180) * (radius + 9);
        const ly = cy + Math.sin(axis[0] * Math.PI / 180) * (radius + 9) + 3;

        labels += '<text x="' + lx.toFixed(1) + '" y="' + ly.toFixed(1) + '" class="rd-label">' + axis[2] + "</text>";
    }

    const shape = axes.map(a => point(a[0], Math.max(0.08, Math.min(1, a[1] / 100)))).join(" ");

    return (
        '<svg class="radar" viewBox="0 0 100 100" width="' + size + '" height="' + size + '" role="img"' +
        ' aria-label="Ataque, defensa y físico">' + grid + spokes +
        '<polygon points="' + shape + '" class="rd-shape"/>' + labels + "</svg>"
    );
}

// =========================================================
// V23: ESTADO DE FORMA
// =========================================================

const FORM_ICONS = {good: "▲", medium: "–", bad: "▼"};

function formKey(player) {
    return player.form || "medium";
}

function formTitle(player) {
    let text = (player.form_name || "Normal") + " (x" + (player.form_factor || 1) + ")";

    if (player.motivated) text += " · motivado";

    return text;
}

function formIcon(player) {
    const key = formKey(player);

    return (
        '<span class="form-icon fi-' + key + '" title="' + esc(formTitle(player)) + '">' +
        FORM_ICONS[key] + (player.motivated ? '<i class="fi-spark">🔥</i>' : "") + "</span>"
    );
}

function motivationsLeft() {
    return G && typeof G.motivations_left === "number" ? G.motivations_left : 0;
}

function contractSheetHtml(player) {
    if (player.contract === null || player.contract === undefined) return "";

    let line;

    if (player.wants_out) {
        line = '<span class="contract-badge out">Sin contrato</span> Quiere irse: juega con mala cara hasta que renueve.';
    } else if (player.contract <= 1) {
        line = '<span class="contract-badge last">Último año</span> Se le vence a fin de temporada.';
    } else {
        line = '<span class="contract-badge">' + player.contract + " temporadas</span> de contrato.";
    }

    const action = player.can_renew
        ? '<button class="btn-small btn-positive" data-action="renew" data-id="' + player.id + '"' +
              (busy || G.coins < player.renew_cost ? " disabled" : "") + ">Renovar " + money(player.renew_cost) + "</button>"
        : "";

    return '<div class="contract-row">' + '<div class="dt-note">' + line + "</div>" + action + "</div>";
}

function dreamSheetHtml(player) {
    const dream = player.dream;

    if (!dream) return "";

    if (dream.done) {
        return '<div class="dream-row done"><b>Sueño cumplido:</b> ' + esc(dream.text) +
            " (+" + dream.bonus + " de techo)</div>";
    }

    return '<div class="dream-row"><b>Sueño:</b> ' + esc(dream.text) +
        (dream.target > 1 ? " (" + dream.progress + "/" + dream.target + ")" : "") +
        ' <small>Si lo cumple: +' + dream.bonus + " de techo y a jugar con alegría.</small></div>";
}

function formSheetNote(player) {
    const key = formKey(player);

    if (player.wants_out) {
        return '<div class="dt-note form-note bad">Quiere irse: no se lo puede motivar. Renovale el contrato.</div>';
    }

    if (key === "good") {
        return '<div class="dt-note form-note good">En forma: ' +
            (player.motivated ? "motivado, " : "") + "20% de chance de bajar después de cada partido</div>";
    }

    if (key === "medium") {
        return '<div class="dt-note form-note medium">Solo queda esperar que levante</div>';
    }

    const left = motivationsLeft();
    const label = left > 0
        ? "Motivar (quedan " + left + ")"
        : "Motivar (sin motivaciones este partido)";

    return (
        '<div class="dt-note form-note bad">Mal momento: rinde menos. Motivalo para que juegue bien el próximo partido.</div>' +
        '<button class="btn-train motivate-btn" data-action="motivate" data-id="' + player.id + '"' +
            (busy || left <= 0 ? " disabled" : "") + ">" + label + "</button>"
    );
}

function renderMotivateHint() {
    const hint = $("motivate-hint");

    if (!hint) return;

    const left = motivationsLeft();
    const limit = G.motivate_limit || 2;

    hint.textContent = "Motivaciones: " + left + "/" + limit + " este partido";
    hint.classList.toggle("spent", left <= 0);
}

function factCell(label, value) {
    return '<div class="fact"><small>' + label + "</small><b>" + value + "</b></div>";
}

function seasonsAtClub(player) {
    if (typeof player.joined_season !== "number" || !G) return null;

    return Math.max(1, G.season - player.joined_season + 1);
}

// =========================================================
// V24: ENTRENAMIENTO ESPECIAL
// =========================================================

function trainingTitle(player) {
    const n = player.special_training;

    return "En entrenamiento especial: vuelve en " + n + (n === 1 ? " partido" : " partidos");
}

function trainingIcon(player) {
    if (!player.in_special_training) return "";

    return '<span class="train-icon" title="' + trainingTitle(player) + '">🏋<b>' +
        player.special_training + "</b></span>";
}

// V44: lesionados y suspendidos
function hurtClass(player) {
    return player.unavailable && !player.in_special_training ? " hurt" : "";
}

function hurtTitle(player) {
    if (player.injured > 0) {
        return "Lesionado: vuelve en " + player.injured + (player.injured === 1 ? " partido" : " partidos");
    }

    return "Suspendido por roja: se pierde " + player.suspended + (player.suspended === 1 ? " partido" : " partidos");
}

function hurtIcon(player) {
    if (player.injured > 0) {
        return '<span class="train-icon hurt-icon" title="' + hurtTitle(player) + '">✚<b>' + player.injured + "</b></span>";
    }

    if (player.suspended > 0) {
        return '<span class="train-icon hurt-icon" title="' + hurtTitle(player) + '"><i class="redcard"></i><b>' +
            player.suspended + "</b></span>";
    }

    return "";
}

function hurtSheetHtml(player) {
    if (player.injured > 0) {
        const ok = !busy && G.coins >= player.heal_cost && !G.pending_match;

        return '<div class="dt-note hurt-note">' + esc(hurtTitle(player)) + ". No juega ni entra en el mejor equipo.</div>" +
            '<button class="btn-train heal-btn" data-action="heal" data-id="' + player.id + '"' + (ok ? "" : " disabled") + ">" +
            "Kinesiólogo ($" + player.heal_cost + ")</button>";
    }

    if (player.suspended > 0) {
        return '<div class="dt-note hurt-note">' + esc(hurtTitle(player)) + ".</div>";
    }

    return "";
}

function specialRange(player) {
    const range = player.special_train_gain_range || [0, 0];

    return "+" + range[0] + "–" + range[1];
}

function specialSheetHtml(player) {
    if (player.in_special_training) {
        return '<div class="dt-note special-badge">En entrenamiento especial · vuelve en ' +
            player.special_training + (player.special_training === 1 ? " partido" : " partidos") + "</div>";
    }

    if (!player.capped || player.max_level) return "";

    if (!player.can_special_train) {
        return player.special_train_reason
            ? '<div class="dt-note special-reason">' + esc(player.special_train_reason) + "</div>"
            : "";
    }

    return (
        '<div class="dt-note special-info">Rendimiento: ' + esc(player.performance_label || "") +
            ". No juega 5 partidos y su techo sube. Depende de su rendimiento esta temporada y la anterior. Llegar al nivel 200 da +5 de Gloria.</div>" +
        '<button class="btn-secondary special-btn" data-action="special-train" data-id="' + player.id + '"' +
            (busy ? " disabled" : "") + ">Entrenamiento especial ($" + player.special_train_cost +
            ") · techo " + specialRange(player) + "</button>"
    );
}

function playerSheetHtml(player) {
    const formClass = "form-" + formKey(player);
    const stay = seasonsAtClub(player);

    let awards = "";

    for (const award of player.awards || []) {
        awards += '<span class="award-chip" title="Temporada ' + award.season + '">' +
            esc(award.title) + " · T" + award.season + "</span>";
    }

    let status = "";

    if (player.never_retires && !player.eternal) {
        status += '<div class="dt-note eternal">' +
            "Estrella mundial: nunca se retira ni pierde nivel por la edad.</div>";
    }

    if (player.eternal) {
        status += '<div class="dt-note eternal">' +
            "Ídolo eterno: nunca se retira ni pierde nivel por la edad.</div>";
    }

    if (player.retires_in !== null && player.retires_in !== undefined) {
        status += '<div class="dt-note">' + (player.retires_in > 0
            ? "Se retira a los " + player.retire_age + " años (en " + player.retires_in +
              (player.retires_in === 1 ? " temporada)" : " temporadas)")
            : "Cuelga los botines al final de la temporada") + "</div>";
    }

    if (player.declining) status += '<div class="dt-note decline">' + declineText(player) + "</div>";

    return (
        '<div class="dt-hero">' +
            '<div class="dt-face">' + faceHtml(player, 96, myColors(), "big") + dorsalBadge(player) + "</div>" +
            '<div class="dt-id">' +
                "<h3>" + captainBadge(player) + esc(player.name) + "</h3>" +
                (player.country
                    ? '<div class="dt-line dt-country">' + playerFlagHtml(player.country, 20, 14) + " " +
                        esc(player.country_name || "") + "</div>"
                    : "") +
                '<div class="dt-line">' + positionChips(player) + " " +
                    rarityTag(player) + ' <span class="role-tag">' + esc(roleOf(player)) + "</span></div>" +
                '<div class="dt-line">' + (player.age ? player.age + " años" : "") +
                    (player.region ? " · Canterano de " + esc(player.region_name) : "") + "</div>" +
                '<div class="card-tags">' + traitChip(player) + retireChip(player) + ageChip(player) +
                    (player.legend_200 ? '<span class="cap-tag legend-200-tag">Leyenda 200 ★</span>' : (player.capped ? '<span class="cap-tag">En su techo</span>' : "")) +
                    (player.in_special_training ? '<span class="cap-tag special-tag">Entrenamiento especial</span>' : "") + "</div>" +
            "</div>" +
            '<div class="dt-ovr"><b>' + Math.round(player.overall) + "</b><small>OVR</small></div>" +
        "</div>" +
        (player.trait
            ? '<div class="detail-trait"><b>' + esc(player.trait_name) + ":</b> " + esc(player.trait_desc) + "</div>"
            : "") +
        '<div class="dt-facts">' +
            factCell("Dorsal", "#" + dorsalOf(player)) +
            factCell("Altura", (heightOf(player) / 100).toFixed(2).replace(".", ",") + " m") +
            factCell("Pie", footOf(player)) +
            factCell("Forma", '<span class="' + formClass + '">' + formIcon(player) + " " + esc(player.form_name || "Normal") + "</span>") +
        "</div>" +
        '<div class="dt-stats">' + radarSvg(player, 112) +
            '<div class="dt-bars">' +
                statBar("ATA", player.ataque) + statBar("DEF", player.defensa) + statBar("FIS", player.fisico) +
                '<div class="dt-pot">Potencial <b>' + pct(player.talent) + "</b> · Techo <b>Nv " +
                    player.level_cap + "</b></div>" +
            "</div>" +
        "</div>" +
        (player.in_special_training ? "" : formSheetNote(player)) +
        specialSheetHtml(player) + hurtSheetHtml(player) +
        '<div class="dt-level">Nv <b>' + player.level + " / " + player.level_cap + "</b></div>" +
        '<div class="bar"><div class="bar-fill" data-xp-fill="' + player.id + '"></div></div>' +
        '<div class="xp-text" data-xp-text="' + player.id + '"></div>' +
        payRowHtml(player, false) +
        '<div class="dt-money">' +
            factCell("Valor", "$" + player.value) +
            factCell("Venta", "$" + player.sell_value) +
            factCell("Ingreso", "$" + payText(player.income_payout) + " / " + seconds(player.income_interval)) +
        "</div>" +
        contractSheetHtml(player) +
        dreamSheetHtml(player) +
        '<h4 class="dt-h">Carrera</h4>' +
        '<div class="dt-facts career">' +
            factCell("Partidos", player.matches) +
            factCell("Goles", player.goals) +
            factCell("Temp. PJ", player.season_matches || 0) +
            factCell("Temp. goles", player.season_goals || 0) +
            factCell("Títulos", player.titles || 0) +
            factCell("En el club", stay === null ? "Desde el inicio" : stay + (stay === 1 ? " temporada" : " temporadas")) +
        "</div>" +
        (awards ? '<div class="award-chips">' + awards + "</div>" : "") +
        status
    );
}


// =========================================================
// FORMAS EXTRA DE LAS BANDERAS
// =========================================================

function starPoints(cx, cy, r) {
    let points = [];

    for (let i = 0; i < 10; i++) {
        const radius = i % 2 === 0 ? r : r * 0.4;
        const angle = -Math.PI / 2 + i * Math.PI / 5;
        points.push((cx + radius * Math.cos(angle)).toFixed(2) + "," + (cy + radius * Math.sin(angle)).toFixed(2));
    }

    return points.join(" ");
}

function flagShape(shape) {
    const c = shape.color;

    if (shape.t === "cross") {
        const half = shape.len || 40;
        const x = shape.x === undefined ? 15 : shape.x;
        const y = shape.y === undefined ? 10 : shape.y;
        const hw = shape.width / 2;

        return '<rect x="' + (x - half) + '" y="' + (y - hw) + '" width="' + (half * 2) +
            '" height="' + shape.width + '" fill="' + c + '"/>' +
            '<rect x="' + (x - hw) + '" y="' + (y - half) + '" width="' + shape.width +
            '" height="' + (half * 2) + '" fill="' + c + '"/>';
    }

    if (shape.t === "saltire") {
        return '<path d="M0,0 L30,20 M30,0 L0,20" stroke="' + c + '" stroke-width="' + shape.width + '"/>';
    }

    if (shape.t === "canton") {
        return '<rect x="0" y="0" width="' + shape.w + '" height="' + shape.h + '" fill="' + c + '"/>';
    }

    if (shape.t === "rect") {
        return '<rect x="' + shape.x + '" y="' + shape.y + '" width="' + shape.w +
            '" height="' + shape.h + '" fill="' + c + '"/>';
    }

    if (shape.t === "poly") {
        return '<polygon points="' + shape.points + '" fill="' + c + '"/>';
    }

    if (shape.t === "star") {
        return '<polygon points="' + starPoints(shape.x, shape.y, shape.r) + '" fill="' + c + '"/>';
    }

    if (shape.t === "disc") {
        return '<circle cx="' + shape.x + '" cy="' + shape.y + '" r="' + shape.r + '" fill="' + c + '"/>';
    }

    if (shape.t === "crescent") {
        return '<circle cx="' + shape.x + '" cy="' + shape.y + '" r="' + shape.r + '" fill="' + c + '"/>' +
            '<circle cx="' + (shape.x + shape.r * 0.35) + '" cy="' + shape.y + '" r="' + (shape.r * 0.8) +
            '" fill="' + shape.cut + '"/>';
    }

    if (shape.t === "jack") {
        const w = shape.w;
        const h = shape.h;
        const cx = w / 2;
        const cy = h / 2;

        return '<rect x="0" y="0" width="' + w + '" height="' + h + '" fill="#012169"/>' +
            '<path d="M0,0 L' + w + ',' + h + ' M' + w + ',0 L0,' + h + '" stroke="#ffffff" stroke-width="2"/>' +
            '<path d="M0,0 L' + w + ',' + h + ' M' + w + ',0 L0,' + h + '" stroke="#c8102e" stroke-width="0.8"/>' +
            '<rect x="0" y="' + (cy - 1.6) + '" width="' + w + '" height="3.2" fill="#ffffff"/>' +
            '<rect x="' + (cx - 1.6) + '" y="0" width="3.2" height="' + h + '" fill="#ffffff"/>' +
            '<rect x="0" y="' + (cy - 0.9) + '" width="' + w + '" height="1.8" fill="#c8102e"/>' +
            '<rect x="' + (cx - 0.9) + '" y="0" width="1.8" height="' + h + '" fill="#c8102e"/>';
    }

    return "";
}

function flagSvg(flag, w, h) {
    const count = flag.stripes.length;
    let body = "";

    flag.stripes.forEach((color, i) => {
        if (flag.dir === "v") {
            body += '<rect x="' + (i * 30 / count) + '" y="0" width="' + (30 / count + 0.2) +
                '" height="20" fill="' + color + '"/>';
        } else {
            body += '<rect x="0" y="' + (i * 20 / count) + '" width="30" height="' + (20 / count + 0.2) +
                '" fill="' + color + '"/>';
        }
    });

    if (flag.diamond) {
        body += '<polygon points="15,2 28,10 15,18 2,10" fill="' + flag.diamond + '"/>';
    }

    if (flag.dot) {
        const radius = flag.diamond ? 4.6 : (count === 1 ? 6 : 3);
        body += '<circle cx="15" cy="10" r="' + radius + '" fill="' + flag.dot + '"/>';
    }

    for (const shape of (flag.shapes || [])) {
        body += flagShape(shape);
    }

    return (
        '<svg class="flag" viewBox="0 0 30 20" width="' + w + '" height="' + h +
        '" preserveAspectRatio="none" aria-hidden="true">' + body +
        '<rect x="0.5" y="0.5" width="29" height="19" fill="none" stroke="rgba(0,0,0,0.4)"/></svg>'
    );
}

// Bandera del país de un club (llega en G.club_countries)
function countryOf(name) {
    const code = G && G.club_countries ? G.club_countries[name] : null;
    const found = code && G.countries ? G.countries.find(c => c.code === code) : null;

    return found || null;
}

function countryFlagHtml(name, w, h) {
    const country = countryOf(name);

    if (!country) return "";

    return '<span class="cf" title="País: ' + esc(country.name) + '">' +
        flagSvg(country.flag, w || 16, h || 11) + "</span>";
}


// =========================================================
// V30: NACIONALIDAD DE LOS JUGADORES
// =========================================================

function playerCountry(code) {
    return code && G && G.countries ? G.countries.find(c => c.code === code) || null : null;
}

// Banderita de la nacionalidad de un jugador (vacía si no hay dato)
function playerFlagHtml(code, w, h) {
    const country = playerCountry(code);

    if (!country) return "";

    return '<span class="pf" title="Nacionalidad: ' + esc(country.name) + '">' +
        flagSvg(country.flag, w || 14, h || 10) + "</span>";
}

function sideHtml(name, size, ctx) {
    return crestSvg(name, size, name === G.club_name, ctx) +
        '<span class="side-name">' + esc(name) + "</span>" + countryFlagHtml(name);
}


// =========================================================
// AVISOS (TOASTS)
// =========================================================

function toast(text, kind) {
    const box = $("toasts");
    const item = document.createElement("div");
    item.className = "toast " + kind;
    item.textContent = text;
    box.appendChild(item);

    const life = kind === "gold" ? 5200 : 2700;

    setTimeout(() => item.classList.add("leaving"), life);
    setTimeout(() => item.remove(), life + 400);
}


// =========================================================
// RED
// =========================================================

async function loadGame() {
    try {
        const response = await fetch("api/state");
        updateGame(await response.json());
    } catch (error) {
        console.error(error);
    }
}

async function post(url, body, quiet) {
    setBusy(true);
    try {
        const response = await fetch(url, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(body || {})
        });
        const data = await response.json();

        if (data.game) {
            actionFlag = true;
            updateGame(data.game);
            actionFlag = false;
        }

        if (data.message) {
            if (data.success === false) toast(data.message, "error");
            else if (!quiet) toast(data.message, "ok");
        }

        return data;
    } catch (error) {
        console.error(error);
        toast("No se pudo conectar con el servidor.", "error");
    } finally {
        setBusy(false);
    }
}


// =========================================================
// ACTUALIZAR TODO
// =========================================================

function updateGame(game) {
    // Mientras se mira un partido el resultado espera: nada de spoilers
    if (watchPending || watching) {
        pendingGame = game;
        return;
    }

    if (game.notice) {
        resetClientState();
        toast(game.notice, "error");
    }

    G = game;
    receivedAt = Date.now();

    detectLevelUps();
    detectMarketChange();
    detectArrivals();
    syncPayCycles();

    renderHeader();
    renderSquad();
    renderBench();
    renderMatch();
    renderLeague();
    renderIdentity();
    renderLoans();
    renderFacilities();
    renderMarket();
    renderBids();
    renderSearch();
    renderAcademy();
    renderMessages();
    renderOffline();
    renderGoals();
    renderEffects();
    renderEvent();
    renderAlerts();
    renderCooldown();
    renderPausePanel();
    renderEconomy();
    renderXp();
    detectTitles();
    detectBids();
    detectGoals();
    renderUser();
    maybeShowMenu();

    prevCoins = G.coins;
    loaded = true;
}

function detectTitles() {
    if (loaded && prevTitles !== null && G.titles > prevTitles) {
        const fresh = G.trophies.recent.slice(0, G.titles - prevTitles).reverse();
        for (const trophy of fresh) titleQueue.push(trophy);
    }

    prevTitles = G.titles;
    flushTitles();
}

function flushTitles() {
    if (revealing) return;

    while (titleQueue.length) {
        const trophy = titleQueue.shift();
        toast("¡Campeones de la " + trophy.name + "!", "gold");
    }
}

function matchesText(count) {
    return count + (count === 1 ? " partido" : " partidos");
}

function detectLevelUps() {
    const ups = [];

    for (const player of allPlayers()) {
        const before = prevLevels[player.id];
        if (loaded && before !== undefined && player.level > before) {
            ups.push(player);
        }
        prevLevels[player.id] = player.level;
    }

    if (ups.length) {
        pendingLevelUps = ups;
    }
}

function waitProgress(item) {
    return item.matches_total > 0
        ? Math.min(1, Math.max(0, 1 - item.matches_left / item.matches_total)) : 1;
}

function searchOffers() {
    const list = [];

    for (const search of G.market.searches) {
        for (const offer of search.offers) list.push([search, offer]);
    }

    return list;
}

function findOffer(id) {
    const own = G.market.offers.find(o => o.id === id);
    if (own) return own;

    const found = searchOffers().find(pair => pair[1].id === id);
    return found ? found[1] : null;
}

function allYouths() {
    const list = G.academy.youths.slice();

    for (const mission of G.academy.missions) {
        if (mission.youth) list.push(mission.youth);
    }

    return list;
}

function maxYouthId() {
    return allYouths().reduce((max, y) => Math.max(max, y.id), 0);
}

function searchLabel(search) {
    return search.position ? search.position : "cualquier posición";
}

function detectArrivals() {
    const youths = allYouths();
    const done = G.market.searches.filter(s => s.status === "done").map(s => s.id);
    const quiet = !loaded || !!G.offline_report;

    if (knownYouths !== null && !quiet) {
        for (const youth of youths) {
            if (!knownYouths.includes(youth.id)) {
                toast(
                    "Volvió tu ojeador de " + youth.region_name + " con " +
                    youth.name + " (" + youth.rarity_name + ")",
                    "info"
                );
            }
        }
    }

    if (knownDone !== null && !quiet) {
        for (const search of G.market.searches) {
            if (search.status === "done" && !knownDone.includes(search.id)) {
                const count = search.offers.length;
                toast(
                    "Búsqueda de " + searchLabel(search) + " lista: " +
                    count + (count === 1 ? " jugador" : " jugadores"),
                    "info"
                );
            }
        }
    }

    knownYouths = youths.map(y => y.id);
    knownDone = done;

    if (youthSeenMax === null) {
        youthSeenMax = maxYouthId();
        storeSet("potrero-youth-seen", String(youthSeenMax));
    }
}

function detectBids() {
    const ids = G.bids.map(b => b.id);

    if (knownBids !== null && loaded && !G.offline_report) {
        for (const bid of G.bids) {
            if (!knownBids.includes(bid.id)) {
                toast(
                    bid.club + " ofrece " + money(bid.amount) + " por " + bid.player.name,
                    "info"
                );
            }
        }
    }

    knownBids = ids;
}

function detectMarketChange() {
    const ids = G.market.offers.map(o => o.id)
        .concat(searchOffers().map(pair => pair[1].id));
    const fresh = ids.some(id => !marketIds.includes(id));

    if (marketSig !== null && fresh && activeTab !== "market") {
        $("dot-market").classList.remove("hidden");
    }

    // Mientras haya ofertas por tus jugadores, el punto sigue prendido
    if (G.bids.length && activeTab !== "market") {
        $("dot-market").classList.remove("hidden");
    }

    marketIds = ids;
    marketSig = ids.join(",");
}

function syncPayCycles() {
    for (const player of allPlayers()) {
        const value = player.income_progress;
        lastFrac[player.id] = value - Math.floor(value);
        payBuf[player.id] = player.income_frac || 0;
    }
}


// =========================================================
// CABECERA
// =========================================================

function renderHeader() {
    $("club-name").textContent = G.club_name;
    setHtml($("club-crest"), crestSvg(G.club_name, 32, true, "hd"));
    setHtml($("club-flag"), flagSvg(G.club.flag, 22, 15));
    $("division").textContent = G.division_name;
    $("division").title = G.division_tier || "";
    $("season").textContent = G.season;
    $("titles").textContent = G.titles;
    $("titles").title = G.league_titles + " de liga · " + G.cup_titles + " de copa";
    $("strength").textContent = G.team.strength;
    $("gloria-meta").classList.toggle("hidden", !G.prestige.visible);
    $("gloria-count").textContent = G.prestige.gloria;
    $("idle-rate").textContent = String(Math.round(G.idle_xp_per_sec * 100) / 100).replace(".", ",");
    renderCoins();
}

function renderCoins() {
    if (!G) return;

    const element = $("coins");
    element.textContent = "$" + displayCoins();

    const perMinute = ((G.income.players || 0) + (G.income.bench || 0)) * 60;
    $("squad-per-min").textContent = "$" + perMinute.toLocaleString("es-AR", {
        minimumFractionDigits: 1,
        maximumFractionDigits: 1
    });

    const total = G.income.total;
    const button = $("coins-rate");
    button.textContent = total > 0 ? perSecond(total) + " ▾" : "";
    button.classList.toggle("hidden", !(total > 0));

    const eraChip = $("era-chip");
    eraChip.classList.toggle("hidden", !(G.prestige.income_mult > 1));
    eraChip.textContent = "x" + G.prestige.income_mult + " Refundación";

    const chip = $("loan-chip");
    const cut = G.loans ? G.loans.cut : 0;

    chip.textContent = "Préstamos −" + cut + "%";
    chip.classList.toggle("hidden", !(cut > 0));

    if (actionFlag && prevCoins !== null && G.coins > prevCoins) {
        element.classList.remove("bump");
        void element.offsetWidth;
        element.classList.add("bump");
    }
}

function cupPlayable() {
    return !!G.cup && G.cup.status === "alive" && G.cup.available;
}

function renderAlerts() {
    const done = (G.season_result || cupPlayable()) && activeTab !== "league";
    $("dot-league").classList.toggle("hidden", !done);

    const fresh = activeTab !== "academy" && youthSeenMax !== null &&
        maxYouthId() > youthSeenMax;
    $("dot-academy").classList.toggle("hidden", !fresh);

    $("dot-goals").classList.toggle("hidden", !(G.claimable_goals > 0 && activeTab !== "goals"));
}


// =========================================================
// PLANTEL
// =========================================================

function rarityTag(player) {
    return '<span class="rarity-tag' + (player.eternal ? " eternal" : "") + '">' +
        esc(player.rarity_name) + "</span>" + realTag(player);
}

function realTag(player) {
    if (!player.real_player) return "";
    const tier = player.real_tier || 3;
    const stars = "★".repeat(Math.max(1, 5 - tier));
    return ' <span class="real-tag tier-' + tier + '" title="Jugador real (' +
        esc(player.real_tier_name || "Estrella") + '): hay uno solo en todo el juego">' +
        stars + " " + esc(player.real_tier_name || "Estrella") + "</span>";
}

function traitChip(item, small) {
    if (!item.trait) return "";

    return (
        '<span class="trait-chip trait-' + item.trait + (small ? " small" : "") + '"' +
        ' title="' + esc(item.trait_desc || item.trait_name) + '">' +
        esc(item.trait_name) + "</span>"
    );
}

function retireText(player) {
    if (player.retires_in === 1) return "Última temporada";
    if (player.retires_in === 2) return "Se retira en 2 temporadas";
    return "";
}

function retireChip(player) {
    const text = retireText(player);

    if (!text) return "";

    return (
        '<span class="retire-chip ' + (player.retires_in === 1 ? "last" : "soon") + '"' +
        ' title="Se retira a los ' + player.retire_age + ' años">' + text + "</span>"
    );
}

function declineText(player) {
    const lost = Math.round((1 - player.age_factor) * 100);

    return "Veterano: -3% por año (ahora -" + lost + "%)";
}

function ageChip(player) {
    if (!player.declining) return "";

    return '<span class="age-chip" title="' + declineText(player) + '">▼ Veterano</span>';
}

function tokenFlags(player) {
    let flags = "";

    if (player.retires_in === 1 || player.retires_in === 2) {
        flags +=
            '<span class="token-flag ' + (player.retires_in === 1 ? "last" : "soon") + '"' +
            ' title="' + retireText(player) + '">' + (player.retires_in === 1 ? "!" : "2") + "</span>";
    }

    if (player.declining) {
        flags += '<span class="token-flag old" title="' + declineText(player) + '">▼</span>';
    }

    return flags;
}

function slotLeft(count, index) {
    const step = SLOT_STEP[count] === undefined ? 20 : SLOT_STEP[count];

    return 50 + (index - (count - 1) / 2) * step;
}

function tokenHtml(player, index, count) {
    const left = slotLeft(count, index);
    const top = SLOT_Y[player.position];
    const selected = player.id === selectedId ? " selected" : "";

    return (
        '<button class="token rarity-' + player.rarity + selected + (player.in_special_training ? " training" : "") + hurtClass(player) +
            (player.eternal ? " eternal" : player.real_player ? " star" : "") + '"' +
        (player.in_special_training ? ' title="' + trainingTitle(player) + '"' : "") +
        ' style="left:' + left + "%;top:" + top + '%"' +
        ' data-action="select" data-id="' + player.id + '"' +
        ' data-float="' + player.id + '">' +
            tokenFlags(player) + formIcon(player) + trainingIcon(player) + hurtIcon(player) +
            (player.is_captain ? '<span class="cap-armband token-cap" title="Capitán del club">C</span>' : "") +
            '<span class="token-ring" data-pay-ring="' + player.id + '">' +
                '<span class="token-core">' + faceHtml(player, 44, myColors(), "token-face") +
                    '<b class="token-ovr">' + Math.round(player.overall) + "</b></span>" +
            "</span>" +
            '<span class="token-name">' + playerFlagHtml(player.country, 11, 8) + esc(lastName(player.name)) + "</span>" +
            traitChip(player, true) +
            '<span class="token-lvl' + (player.capped ? " capped" : "") + '" data-xp-lvl="' + player.id + '">Nv ' +
                player.level + "/" + player.level_cap + "</span>" +
            effectChips(player.id) +
        "</button>"
    );
}

function trainLabel(player) {
    if (player.in_special_training) return "Entrenamiento especial";
    if (player.max_level) return "Nivel máximo";
    if (player.capped) return "En su techo";
    if (multiplier === "max") return "Entrenar al máx ($" + player.train_max_cost + ")";
    return "Entrenar ($" + player.train_cost * multiplier + ")";
}

function trainDisabled(player) {
    return busy || player.in_special_training || player.max_level || player.capped || G.coins < player.train_cost;
}

function payText(value) {
    return trimNumber(value).replace(".", ",");
}

function payRowHtml(player, short) {
    const text = short
        ? "$" + payText(player.income_payout) + " / " + seconds(player.income_interval)
        : "Cobra $" + payText(player.income_payout) + " cada " + seconds(player.income_interval);

    return (
        '<div class="pay-row' + (short ? " short" : "") + '">' + text + "</div>" +
        '<div class="bar thin"><div class="bar-fill pay" data-pay-fill="' + player.id + '"></div></div>'
    );
}

// ==== V41: capitán, puestos secundarios, química y DT leyenda ====

function positionChips(player) {
    let html = '<span class="pos-chips"><span class="card-pos">' + player.position + "</span>";

    if (player.out_of_position) {
        html += '<span class="card-pos alt played" title="Juega de ' + player.position +
            " pero su puesto es " + player.natural_position + ': −5% a sus estadísticas">de ' +
            player.natural_position + "</span>";
    } else if (player.position2) {
        html += '<span class="card-pos alt" title="También puede jugar de ' + player.position2 +
            ' (con −5% a sus estadísticas)">/ ' + player.position2 + "</span>";
    }

    return html + "</span>";
}

function captainBadge(player) {
    return player.is_captain
        ? '<span class="cap-armband" title="Capitán del club">C</span>'
        : "";
}

function ageLine(player) {
    return player.age ? '<span class="age-tag">' + player.age + " años</span>" : "";
}

function listCardHtml(player) {
    return (
        '<div class="card rarity-' + player.rarity + (player.in_special_training ? " training" : "") + hurtClass(player) + '" data-float="' + player.id + '"' +
            (player.in_special_training ? ' title="' + trainingTitle(player) + '"' : "") + ">" +
            '<div class="card-top">' +
                faceHtml(player, 48, myColors(), "card-face") +
                '<div class="card-id"><span class="card-name">' + captainBadge(player) + playerFlagHtml(player.country) + esc(player.name) + "</span>" +
                    '<span class="card-sub">' + dorsalBadge(player) + roleOf(player) +
                    (player.age ? " · " + player.age + " años" : "") + "</span></div>" +
                formIcon(player) + trainingIcon(player) + hurtIcon(player) +
                positionChips(player) +
            "</div>" +
            '<div class="card-level">Nv <b>' + player.level + " / " + player.level_cap + "</b> · OVR <b>" +
                Math.round(player.overall) + "</b> · " + rarityTag(player) + "</div>" +
            '<div class="card-tags">' + ageLine(player) + traitChip(player) + retireChip(player) + ageChip(player) + "</div>" +
            '<div class="card-stats">ATA <b>' + player.ataque + "</b> DEF <b>" +
                player.defensa + "</b> FIS <b>" + player.fisico + "</b></div>" + miniBars(player) +
            '<div class="bar"><div class="bar-fill" data-xp-fill="' + player.id + '"></div></div>' +
            '<div class="xp-text" data-xp-text="' + player.id + '"></div>' +
            payRowHtml(player, false) +
            '<div class="card-actions">' +
                '<button class="btn-train" data-action="train" data-id="' + player.id + '"' +
                    (trainDisabled(player) ? " disabled" : "") + ">" +
                    trainLabel(player) + "</button>" +
                '<button class="btn-ghost" data-action="select" data-id="' + player.id + '">Detalle</button>' +
            "</div>" +
        "</div>"
    );
}

function renderSquad() {
    const counters = {};
    const totals = {};
    let tokens = "";

    for (const player of G.players) {
        totals[player.position] = (totals[player.position] || 0) + 1;
    }

    for (const player of G.players) {
        const index = counters[player.position] || 0;
        counters[player.position] = index + 1;
        tokens += tokenHtml(player, index, totals[player.position]);
    }

    setHtml($("pitch-tokens"), tokens);
    $("pitch").dataset.maxline = String(Math.max(...Object.values(totals)));

    renderTactics();
    renderSquadMeta();
    renderRetireHint();
    renderMotivateHint();

    const capHint = $("cap-hint");
    capHint.classList.toggle("hidden", !G.capped_starters);
    capHint.textContent = G.capped_starters === 1
        ? "1 titular llegó a su techo: buscá reemplazos o, si tiene 24 o menos, probá el entrenamiento especial."
        : G.capped_starters + " titulares llegaron a su techo: buscá reemplazos o, los de 24 o menos, el entrenamiento especial.";

    const trainHint = $("training-hint");
    const training = G.training_starters || 0;

    trainHint.classList.toggle("hidden", !training);
    trainHint.textContent = training === 1
        ? "1 titular en entrenamiento especial: el puesto juega vacío, cambialo por un suplente."
        : training + " titulares en entrenamiento especial: los puestos juegan vacíos, cambialos por suplentes.";

    let list = "";

    for (const [position, label] of POSITION_LINES) {
        list += '<div class="line"><h3 class="line-title">' + label + '</h3><div class="cards">';
        for (const player of startersOf(position)) list += listCardHtml(player);
        list += "</div></div>";
    }

    setHtml($("squad-list"), list);

    $("pitch-wrap").classList.toggle("hidden", view !== "pitch");
    $("squad-list").classList.toggle("hidden", view !== "list");

    document.querySelectorAll(".switch-btn[data-view]").forEach(button => {
        button.classList.toggle("active", button.dataset.view === view);
    });

    renderDetail();
    applyLevelUps();
    paintPlayers();
}

function pctText(value) {
    return (Math.round(value * 10) / 10).toString().replace(".", ",");
}

function captainButtonHtml(player) {
    const note = player.is_captain
        ? "Es el capitán: +1% al ataque y la defensa mientras sea titular y esté disponible."
        : "El capitán suma +1% al ataque y la defensa si es titular, y su buen o mal momento contagia al plantel.";

    return (
        '<div class="captain-box">' +
            '<button class="btn-secondary captain-btn' + (player.is_captain ? " active" : "") + '"' +
                ' data-action="' + (player.is_captain ? "captain-clear" : "captain") + '" data-id="' + player.id + '"' +
                (busy ? " disabled" : "") + ">" +
                '<span class="cap-armband">C</span> ' + (player.is_captain ? "Quitar capitán" : "Hacer capitán") + "</button>" +
            '<p class="note">' + note + "</p>" +
        "</div>"
    );
}

function chemistryTip(chem) {
    return "La química sube con las temporadas que llevan juntos los titulares en el club (hasta 4 por jugador, " +
        "+0,4% por temporada de promedio) y con los compatriotas del once (+0,2% por cada uno desde el cuarto " +
        "del mismo país). Suma hasta +" + pctText(chem.cap * 100) + "% al ataque y la defensa. Hoy: " +
        String(chem.tenure_mean).replace(".", ",") + " temporadas de promedio" +
        (chem.group_country ? " y " + chem.group_size + " de " + (chem.group_country_name || chem.group_country) : "") + ".";
}

function renderSquadMeta() {
    const chem = G.chemistry;
    const coach = G.legend_coach;
    const captain = allPlayers().find(p => p.is_captain) || null;
    const tip = chemistryTip(chem);

    let captainChip;

    if (!captain) {
        captainChip = '<span class="meta-chip muted" title="Elegilo en el detalle de un jugador: Hacer capitán">Sin capitán</span>';
    } else if (!captain.is_starter) {
        captainChip = '<span class="meta-chip" title="Solo suma si es titular"><span class="cap-armband">C</span> ' +
            esc(lastName(captain.name)) + " · en el banco</span>";
    } else {
        captainChip = '<span class="meta-chip on" title="Capitán: +1% al ataque y la defensa"><span class="cap-armband">C</span> ' +
            esc(lastName(captain.name)) + " · +1%</span>";
    }

    let coachChip;

    if (coach.coach) {
        coachChip = '<button class="meta-chip on meta-link" data-action="goto-hall" title="DT leyenda: +2% a las estadísticas de su línea">' +
            "DT " + esc(coach.coach.name) + " · " + coach.coach.position + " +2%</button>";
    } else if (G.hall_of_fame.length) {
        coachChip = '<button class="meta-chip meta-link" data-action="goto-hall" title="Contratá a una leyenda del Salón como DT de una línea">' +
            "Sin DT leyenda · elegir</button>";
    } else {
        coachChip = '<span class="meta-chip muted" title="Cuando se retire una gloria del club vas a poder contratarla como DT">Sin DT leyenda</span>';
    }

    setHtml($("squad-meta"),
        '<div class="chem-row" title="' + esc(tip) + '">' +
            '<span class="tactics-label">Química</span>' +
            '<div class="chem-bar"><div class="chem-fill" style="width:' + Math.max(2, chem.pct) + '%"></div></div>' +
            '<b class="chem-val">+' + pctText(chem.bonus_pct) + "%</b>" +
            '<button class="chem-help" data-action="chem-tip" aria-label="Qué es la química" aria-expanded="' + chemTipOpen + '">?</button>' +
        "</div>" +
        (chemTipOpen ? '<p class="chem-tip">' + esc(tip) + "</p>" : "") +
        '<div class="meta-chips">' + captainChip + coachChip + "</div>");
}

function renderTactics() {
    const tactics = G.tactics;
    let formations = "";

    for (const item of tactics.formations) {
        const active = item.key === tactics.formation;
        const title = item.available
            ? item.hint
            : "Te falta " + (item.missing_count > 1 ? item.missing_count + " " : "un ") +
              item.missing + " en el banco";

        formations +=
            '<button class="tactic-btn' + (active ? " active" : "") +
            (item.available ? "" : " unavailable") + '"' +
            ' data-action="tactic-formation" data-key="' + item.key + '"' +
            ' title="' + esc(title) + '"' +
            (item.available ? "" : ' aria-disabled="true"') + ">" + item.key + "</button>";
    }

    let styles = "";
    let hint = "";

    for (const item of tactics.styles) {
        const active = item.key === tactics.style;
        if (active) hint = item.hint;

        styles +=
            '<button class="tactic-btn' + (active ? " active" : "") + '"' +
            ' data-action="tactic-style" data-key="' + item.key + '"' +
            ' title="' + esc(item.hint) + '">' + esc(item.name) + "</button>";
    }

    const current = tactics.formations.find(f => f.key === tactics.formation);

    // ==== V29: mejor equipo ====
    const gain = G.best_xi_gain || 0;
    const bestBtn =
        '<button class="tactic-btn best-xi-btn' + (gain > 0 ? " best-xi-pending" : "") + '"' +
        ' data-action="best-xi"' +
        ' title="Pone a los mejores disponibles (no cuenta a los que están en entrenamiento especial)">' +
        "Mejor equipo" + (gain > 0 ? ' <span class="best-xi-dot">+' + gain.toFixed(1) + "</span>" : "") +
        "</button>";

    setHtml($("tactics"),
        '<div class="tactics-row"><span class="tactics-label">Equipo</span>' + bestBtn + "</div>" +
        '<div class="tactics-row"><span class="tactics-label">Formación</span>' +
            '<div class="switch tactics-switch">' + formations + "</div>" +
            '<span class="tactics-hint">' + esc(current ? current.hint : "") + "</span></div>" +
        '<div class="tactics-row"><span class="tactics-label">Estilo</span>' +
            '<div class="switch tactics-switch">' + styles + "</div>" +
            '<span class="tactics-hint">' + esc(hint) + "</span></div>");
}

function retiringNames(rows) {
    return rows.map(r => r.name + " (" + r.position + ")").join(", ");
}

function renderRetireHint() {
    const hint = $("retire-hint");
    const starters = G.retiring.filter(r => r.is_starter);

    hint.classList.toggle("hidden", !G.retiring.length);

    if (!G.retiring.length) return;

    let text = "";

    if (starters.length === 1) {
        text = starters[0].name + " juega su última temporada: buscale reemplazo.";
    } else if (starters.length > 1) {
        text = starters.map(r => r.name).join(", ") +
            " juegan su última temporada: buscales reemplazo.";
    } else {
        text = retiringNames(G.retiring) + " se retira al terminar la temporada.";
    }

    hint.textContent = text;
}

function applyLevelUps() {
    if (!pendingLevelUps.length) return;

    const ups = pendingLevelUps;
    pendingLevelUps = [];

    for (const player of ups) {
        document.querySelectorAll('[data-float="' + player.id + '"]').forEach(element => {
            element.classList.remove("level-up");
            void element.offsetWidth;
            element.classList.add("level-up");
            setTimeout(() => element.classList.remove("level-up"), 1000);
        });
    }

    if (ups.length === 1) floatText(ups[0].id, "¡Nivel " + ups[0].level + "!", "gold");
}

function floatText(id, text, kind) {
    document.querySelectorAll('[data-float="' + id + '"]').forEach(element => {
        const label = document.createElement("span");
        label.className = "float-text " + (kind || "");
        label.textContent = text;
        element.appendChild(label);
        setTimeout(() => label.remove(), 1000);
    });
}

function pulse(id) {
    document.querySelectorAll('[data-float="' + id + '"]').forEach(element => {
        element.classList.remove("pulse");
        void element.offsetWidth;
        element.classList.add("pulse");
        setTimeout(() => element.classList.remove("pulse"), 400);
    });
}

function statBar(label, value) {
    const width = Math.max(4, Math.min(100, value));
    return (
        '<div class="stat-row"><span>' + label + '</span>' +
        '<div class="bar thin"><div class="bar-fill" style="width:' + width + '%"></div></div>' +
        "<b>" + value + "</b></div>"
    );
}

function renderDetail() {
    const panel = $("detail");
    const player = selectedId === null ? null : findPlayer(selectedId);

    if (!player) {
        selectedId = null;
        panel.classList.remove("open");
        setHtml($("detail-body"),
            '<p class="detail-empty">Tocá un jugador para ver el detalle, ' +
            "entrenarlo o cambiarlo por un suplente.</p>");
        return;
    }

    panel.classList.add("open");

    let swap = "";

    if (player.is_starter) {
        const options = benchSorted(G.bench).filter(b =>
            (b.position === player.position || b.position2 === player.position) && !b.in_special_training);

        swap = '<button class="btn-secondary" data-action="swap-toggle">Cambiar por suplente</button>';

        if (swapOpen) {
            if (!options.length) {
                swap += '<p class="note">No tenés suplentes de esa posición.</p>';
            } else {
                swap += '<div class="choices">';
                for (const option of options) {
                    const alt = option.position !== player.position;
                    swap +=
                        '<button class="choice rarity-' + option.rarity + '" data-action="swap"' +
                        ' data-starter="' + player.id + '" data-bench="' + option.id + '"' +
                        (alt ? ' title="Es ' + option.position + ' y jugaría de ' + player.position + ' con −5%"' : "") + ">" +
                        esc(option.name) + " · OVR " + Math.round(alt && option.alt_overall ? option.alt_overall : option.overall) +
                        (alt ? " (de " + option.position + ")" : "") + "</button>";
                }
                swap += "</div>";
            }
        }
    }

    setHtml($("detail-body"),
        '<div class="detail-card rarity-' + player.rarity + '" data-float="' + player.id + '">' +
            playerSheetHtml(player) +
            (player.in_special_training ? "" :
                '<button class="btn-train" data-action="train" data-id="' + player.id + '"' +
                    (trainDisabled(player) ? " disabled" : "") + ">" +
                    trainLabel(player) + "</button>") +
            '<p class="detail-value">Valor de mercado: <b>$' + player.value + "</b></p>" +
            captainButtonHtml(player) +
            swap +
        "</div>"
    );
}

function offlineOpen() {
    return !$("offline-modal").classList.contains("hidden");
}

function renderIncome(player, elapsed, canFloat) {
    const value = player.income_progress + elapsed / player.income_interval;
    let frac = value - Math.floor(value);
    const last = lastFrac[player.id];

    if (last !== undefined) {
        if (frac < last - 0.5) {
            if (canFloat) payFlash(player);
        } else if (frac > last + 0.5) {
            frac = 0;
            paintPay(player.id, frac);
            return;
        }
    }

    lastFrac[player.id] = frac;
    paintPay(player.id, frac);
}

function paintPay(id, frac) {
    document.querySelectorAll('[data-pay-ring="' + id + '"]').forEach(el => {
        el.style.setProperty("--pay", (frac * 100) + "%");
    });

    document.querySelectorAll('[data-pay-fill="' + id + '"]').forEach(el => {
        el.style.width = (frac * 100) + "%";
    });
}

function payFlash(player) {
    // El pago por ciclo tiene decimales: solo se muestra cuando se acredita una moneda
    const total = (payBuf[player.id] || 0) + player.income_payout;
    const coins = Math.floor(total + 1e-9);

    payBuf[player.id] = Math.max(0, total - coins);

    if (coins > 0) floatText(player.id, "+$" + coins, "gold");

    document.querySelectorAll('[data-pay-ring="' + player.id + '"]').forEach(el => {
        el.classList.remove("paid");
        void el.offsetWidth;
        el.classList.add("paid");
        setTimeout(() => el.classList.remove("paid"), 500);
    });
}

function paintPlayers() {
    if (!G) return;

    const elapsed = elapsedSeconds();
    const canFloat = loaded && !document.hidden && activeTab === "squad" && !offlineOpen();

    for (const player of allPlayers()) {

        let xp = player.xp + G.idle_xp_per_sec * elapsed;
        xp = Math.min(xp, player.xp_needed);
        const full = player.max_level || player.capped;
        if (full) xp = 0;

        const percent = full ? 100 : (xp / player.xp_needed) * 100;
        const text = player.max_level
            ? "MAX"
            : (player.capped ? "Techo" : Math.floor(xp) + " / " + player.xp_needed + " XP");

        document.querySelectorAll('[data-xp-fill="' + player.id + '"]').forEach(el => {
            el.style.width = percent + "%";
            el.classList.toggle("capped", !!player.capped);
        });

        document.querySelectorAll('[data-xp-text="' + player.id + '"]').forEach(el => {
            el.textContent = text;
        });

        document.querySelectorAll('[data-xp-lvl="' + player.id + '"]').forEach(el => {
            el.style.setProperty("--xp", percent + "%");
        });

        renderIncome(player, elapsed, canFloat);
    }
}

function renderXp() {
    if (!G) return;

    paintPlayers();
    paintYouths();
    renderCoins();
    renderCooldown();
}


// =========================================================
// ECONOMIA
// =========================================================

function economyHtml() {
    const income = G.income;
    const total = income.total;

    const rows = [
        ["players", "Titulares", income.players],
        ["bench", "Suplentes", income.bench],
        ["stadium", "Estadio", income.stadium]
    ];

    let list = "";
    let bar = "";

    for (const [key, label, value] of rows) {
        const share = total > 0 ? (value / total) * 100 : 0;

        list +=
            '<div class="econ-row"><i class="econ-dot ' + key + '"></i>' +
            "<span>" + label + "</span><b>" + perSecond(value) + "</b></div>";

        bar += '<i class="econ-seg ' + key + '" style="width:' + share + '%"></i>';
    }

    const hours = income.offline_cap / 3600;
    const cut = G.loans ? G.loans.cut : 0;
    const cutLine = cut > 0
        ? '<div class="econ-cut">Préstamos: −' + cut + "% de los ingresos van a pagar deudas " +
            "(te quedan " + perSecond(total * G.loans.income_mult) + ")</div>"
        : "";

    return (
        '<div class="econ">' +
            '<div class="econ-total">' + perSecond(total) + "<span>en total</span></div>" +
            list +
            '<div class="econ-bar">' + bar + "</div>" +
            cutLine +
            '<div class="econ-sums">' +
                "<span>Por hora</span><b>≈ " + money(total * 3600) + "</b>" +
                "<span>" + hours + " h offline</span><b>≈ " + money(total * income.offline_cap) + "</b>" +
                "<span>Por fecha ganada</span><b>" + money(income.match_win) + "</b>" +
            "</div>" +
        "</div>"
    );
}

function renderEconomy() {
    const pop = $("econ-pop");

    pop.classList.toggle("hidden", !econOpen);
    $("coins-rate").setAttribute("aria-expanded", econOpen ? "true" : "false");

    if (econOpen) setHtml(pop, economyHtml());
}

function toggleEconomy(force) {
    econOpen = force === undefined ? !econOpen : force;
    if (G) renderEconomy();
}


// =========================================================
// BANCO
// =========================================================

function benchCardHtml(player) {
    const armed = sellArmed && sellArmed.id === player.id && Date.now() < sellArmed.until;
    const same = startersFor(player);

    let picker = "";

    if (benchPick === player.id) {
        picker = '<div class="choices">';
        for (const starter of same) {
            picker +=
                '<button class="choice rarity-' + starter.rarity + '" data-action="promote"' +
                ' data-bench="' + player.id + '" data-starter="' + starter.id + '"' +
                (starter.position !== player.position ? ' title="Jugaría de ' + starter.position + ' con −5%"' : "") + ">" +
                esc(lastName(starter.name)) + " · " + Math.round(starter.overall) +
                (starter.position !== player.position ? " (" + starter.position + ")" : "") + "</button>";
        }
        picker += "</div>";
    }

    return (
        '<div class="mini rarity-' + player.rarity + (player.in_special_training ? " training" : "") + hurtClass(player) + '" data-float="' + player.id + '"' +
            (player.in_special_training ? ' title="' + trainingTitle(player) + '"' : "") + ">" +
            '<div class="mini-top">' +
                faceHtml(player, 40, myColors(), "mini-face") +
                '<b class="mini-ovr">' + Math.round(player.overall) + "</b>" +
                formIcon(player) + trainingIcon(player) + hurtIcon(player) +
                positionChips(player) +
            "</div>" +
            '<div class="mini-name">' + captainBadge(player) + dorsalBadge(player) + playerFlagHtml(player.country) + esc(player.name) + "</div>" + miniBars(player) +
            '<div class="mini-sub">Nv ' + player.level + " / " + player.level_cap + " · " +
                (player.eternal ? rarityTag(player) : esc(player.rarity_name)) + "</div>" +
            '<div class="card-tags">' + ageLine(player) + traitChip(player) + retireChip(player) + ageChip(player) + "</div>" +
            payRowHtml(player, true) +
            '<div class="mini-actions">' +
                '<button class="btn-ghost" data-action="promote-toggle" data-id="' + player.id + '"' +
                    (busy || player.in_special_training ? " disabled" : "") + ">" +
                    (player.in_special_training ? "En entrenamiento" : "Poner de titular") + "</button>" +
                picker +
                '<button class="btn-ghost" data-action="train" data-id="' + player.id + '"' +
                    (trainDisabled(player) ? " disabled" : "") + ">" + trainLabel(player) + "</button>" +
                '<button class="btn-ghost danger' + (armed ? " armed" : "") + '"' +
                    ' data-action="sell" data-id="' + player.id + '"' +
                    (busy || player.in_special_training ? " disabled" : "") + ">" +
                    (armed ? "¿Seguro?" : "Vender $" + player.sell_value) + "</button>" +
            "</div>" +
        "</div>"
    );
}

function benchHtml() {
    let html = "";

    const sorted = benchSorted(G.bench);

    for (let i = 0; i < G.bench_size; i++) {
        const player = sorted[i];
        html += player
            ? benchCardHtml(player)
            : '<div class="mini empty-slot">Lugar libre</div>';
    }

    return html;
}

function renderBench() {
    const count = G.bench.length + "/" + G.bench_size;
    $("bench-count").textContent = count;
    $("market-bench-count").textContent = count;

    const html = benchHtml();
    setHtml($("bench-strip"), html);
    setHtml($("market-bench"), html);
    paintPlayers();
}


// =========================================================
// PARTIDO
// =========================================================

function remainingCooldown() {
    return Math.max(0, G.cooldown_remaining - elapsedSeconds());
}

function paintPlayButton(button, label, fill, text, progress, state) {
    label.textContent = text;
    fill.style.transform = "scaleX(" + progress + ")";

    button.classList.toggle("is-finished", state === "finished");
    button.classList.toggle("is-resting", state === "resting");
    button.classList.toggle("is-ready", state === "ready");
}

function cupButtonInfo(remaining) {
    const cup = G.cup;

    if (cup.status === "champion") {
        return {text: "Copa ganada", state: "finished", note: "¡Campeones de la " + cup.name + "!"};
    }

    if (cup.status === "eliminated") {
        return {
            text: "Copa terminada",
            state: "finished",
            note: "Quedaste afuera en " + (cup.exit_stage_name || "la copa").toLowerCase() + "."
        };
    }

    if (cup.status !== "alive") {
        return {text: "Copa abandonada", state: "finished", note: "Dejaste la copa sin terminar."};
    }

    if (!cup.available) {
        return {
            text: "Copa · " + cup.stage_name,
            state: "locked",
            note: "Se habilita tras la fecha " + cup.unlock_round +
                " (van " + G.league.round + ")."
        };
    }

    const next = cup.next_match;
    const note = "Si pasás: $" + (next ? next.prize : 0) + " · si perdés: $" + cup.prizes.loss +
        (next && next.classic ? " · ¡Es el clásico! " + classicPays() + "." : "");

    if (remaining > 0) {
        return {
            text: "Descansando... " + Math.ceil(remaining) + "s",
            state: "resting",
            progress: 1 - remaining / COOLDOWN_SECONDS,
            note: note
        };
    }

    return {text: playVerb() + " copa · " + cup.stage_name, state: "ready", note: note};
}

function classicPays() {
    const mult = G && G.classic ? G.classic.reward_mult : 2;

    return mult === 2 ? "Paga doble" : "Paga +" + Math.round((mult - 1) * 100) + "%";
}

function clockText(total) {
    const whole = Math.max(0, Math.ceil(total));
    const minutes = Math.floor(whole / 60);
    const rest = whole % 60;
    return String(minutes).padStart(2, "0") + ":" + String(rest).padStart(2, "0");
}

function renderAutoChip() {
    const chip = $("auto-chip");
    const note = $("auto-note");
    const show = !!G.auto && G.auto.available;

    chip.classList.toggle("hidden", !show);
    note.classList.toggle("hidden", !show);

    if (!show) return;

    let text;

    if (!G.auto.enabled) {
        text = "Cuerpo técnico en pausa";
    } else if (G.auto.waiting) {
        text = "Cuerpo técnico: te espera para arrancar la temporada";
    } else {
        text = "Cuerpo técnico: próxima fecha en " +
            clockText((G.auto.next_in || 0) - elapsedSeconds());
    }

    chip.textContent = text;
    chip.classList.toggle("paused", !G.auto.enabled);
    chip.disabled = busy;
    chip.title = G.auto.enabled ? "Tocá para pausar" : "Tocá para activar";
}

function renderCooldown() {
    if (!G) return;

    renderAutoChip();

    const button = $("match-btn");
    const remaining = remainingCooldown();
    const finished = G.league.finished;
    const resting = !finished && remaining > 0;

    if (finished) {
        paintPlayButton(button, $("match-btn-label"), $("match-btn-fill"),
            "Temporada terminada", 0, "finished");
    } else if (resting) {
        paintPlayButton(button, $("match-btn-label"), $("match-btn-fill"),
            "Descansando... " + Math.ceil(remaining) + "s",
            1 - remaining / COOLDOWN_SECONDS, "resting");
    } else {
        paintPlayButton(button, $("match-btn-label"), $("match-btn-fill"),
            playVerb() + " fecha", 0, "ready");
    }

    button.disabled = busy || G.league.finished || remaining > 0;

    renderConfinesButton(remaining);
    renderTournamentButtons(remaining);

    const cupButton = $("cup-btn");
    const note = $("cup-note");

    cupButton.classList.toggle("hidden", !G.cup);
    note.classList.toggle("hidden", !G.cup);

    if (!G.cup) return;

    const info = cupButtonInfo(remaining);

    paintPlayButton(cupButton, $("cup-btn-label"), $("cup-btn-fill"),
        info.text, info.progress || 0, info.state);

    cupButton.classList.toggle("is-locked", info.state === "locked");
    cupButton.disabled = busy || info.state !== "ready";
    cupButton.title = info.state === "ready" ? "" : info.note;
    note.textContent = info.note;
}

function duelLabel(mine, rival) {
    const ratio = rival > 0 ? mine / rival : 2;

    if (ratio > 1.1) return "Sos banca";
    if (ratio < 0.9) return "Sos punto";
    return "Partido parejo";
}

function fixtureSide(name, isHome) {
    return (
        '<div class="fx-side team-click"' + teamAttrs(teamIdByName(name)) + ">" +
            crestSvg(name, 64, name === G.club_name, "fx") +
            '<span class="fx-name">' + esc(name) + "</span>" +
            '<span class="fx-chip">' + (isHome ? "Local" : "Visitante") + "</span>" +
        "</div>"
    );
}

function renderMatch() {
    const next = G.league.next_match;

    renderHalftimeToggle();

    if (next) {
        const mine = G.team.strength;
        const rival = next.rival_strength;
        const share = mine + rival > 0 ? (mine / (mine + rival)) * 100 : 50;

        $("next-match").className = "next-match" + (next.classic ? " is-classic" : "");

        $("next-match").innerHTML =
            (next.classic
                ? '<div class="classic-banner"><b class="classic-badge">CLÁSICO</b>' +
                  "<span>" + classicPays() + "</span></div>"
                : "") +
            '<div class="fixture">' +
                fixtureSide(next.home, true) +
                '<div class="fx-mid"><b>VS</b><span>Fecha ' + (G.league.round + 1) +
                    " de " + G.league.total_rounds + "</span></div>" +
                fixtureSide(next.away, false) +
            "</div>" +
            '<div class="power-duel">' +
                '<b class="duel-num">' + mine + "</b>" +
                '<div class="duel-bar"><i style="width:' + share + '%"></i></div>' +
                '<b class="duel-num rival">' + rival + "</b>" +
            "</div>" +
            '<div class="duel-label">' + duelLabel(mine, rival) + "</div>";
    } else {
        $("next-match").className = "next-match";
        $("next-match").innerHTML =
            "<strong>Se terminó la temporada.</strong>" +
            "<span>Pasá por la pestaña Liga para empezar la siguiente.</span>";
    }

    renderRoundResults();
    renderMiniTable();
    renderLastMatch();
}

function roundResultsHtml(ctx) {
    let html = "";

    for (const result of G.last_round) {
        html +=
            '<li><span class="rr-side team-click"' + teamAttrs(teamIdByName(result.home)) + ">" + crestSvg(result.home, 18, result.home === G.club_name, ctx) +
            "<em>" + esc(result.home) + "</em>" + countryFlagHtml(result.home) + "</span>" +
            '<b class="mono">' + result.home_goals + " - " +
            result.away_goals + "</b>" +
            '<span class="rr-side away team-click"' + teamAttrs(teamIdByName(result.away)) + "><em>" + esc(result.away) + "</em>" + countryFlagHtml(result.away) +
            crestSvg(result.away, 18, result.away === G.club_name, ctx) + "</span></li>";
    }

    return html;
}

function renderRoundResults() {
    setHtml($("round-results"), roundResultsHtml("rm"));
    setHtml($("league-results"), roundResultsHtml("rl"));
}

function renderMiniTable() {
    let html = "";

    for (const row of G.league.standings) {
        html +=
            '<div class="mt-row team-click' + (row.is_player ? " me" : "") + '"' + teamAttrs(row.id) + ">" +
            "<span>" + row.pos + "</span>" +
            crestSvg(row.name, 22, row.is_player, "mt") +
            '<span class="nm"><em>' + esc(row.name) + "</em>" + countryFlagHtml(row.name) + "</span>" +
            "<b>" + row.pts + "</b></div>";
    }

    setHtml($("mini-table"), html);
}

function clearReveal() {
    for (const timer of revealTimers) clearTimeout(timer);
    revealTimers = [];

    if (revealClock !== null) {
        clearInterval(revealClock);
        revealClock = null;
    }

    revealing = false;
    $("skip-reveal").classList.add("hidden");
    flushTitles();
}

function drawScoreboard(match, homeGoals, awayGoals, clock, pens) {
    setHtml($("sb-home"), sideHtml(match.home, 36, "sb"));
    setHtml($("sb-away"), sideHtml(match.away, 36, "sb"));
    $("sb-score").textContent = homeGoals + " : " + awayGoals;
    $("sb-clock").textContent = clock;

    const pen = $("sb-pen");
    pen.classList.toggle("hidden", !pens);
    pen.textContent = pens ? "(" + pens[0] + "-" + pens[1] + " pen)" : "";
}

function flashScoreboard() {
    const board = $("scoreboard");
    board.classList.remove("goal");
    void board.offsetWidth;
    board.classList.add("goal");
    setTimeout(() => board.classList.remove("goal"), 800);
}

// Un evento sin "kind" es un gol (guardados viejos)
function isGoalEvent(event) {
    return event.kind === undefined || event.kind === "goal";
}

function commentaryItem(event) {
    const item = document.createElement("li");
    item.textContent = event.text;
    item.className = "enter ev-" + (event.kind || (event.taker !== undefined ? "penalty" : "goal")) +
        (event.is_player && (isGoalEvent(event) || event.taker !== undefined) ? " mine" : "");
    return item;
}

function appendCommentary(event) {
    $("commentary").prepend(commentaryItem(event));
}

function showFinishedMatch(match) {
    for (const event of match.events) appendCommentary(event);
    for (const event of match.penalty_events || []) appendCommentary(event);
    drawScoreboard(match, match.home_goals, match.away_goals, "FIN", match.penalties);
    showMatchSummary(match);
}

function autoToastText(match) {
    const mine = match.player_is_home ? match.home_goals : match.away_goals;
    const theirs = match.player_is_home ? match.away_goals : match.home_goals;
    const words = {win: "ganaste", draw: "empataste", loss: "perdiste"};
    const label = match.competition !== "league" ? " (" + match.stage_name + ")" : "";

    return "El cuerpo técnico jugó" + label + ": " + words[match.result] + " " +
        mine + "-" + theirs + " (+$" + match.reward + ")";
}

function skipReveal() {
    if (!G || !G.last_match) return;

    clearReveal();
    $("commentary").innerHTML = "";
    showFinishedMatch(G.last_match);
    renderEvent();
}

function matchKey(match) {
    return [match.competition || "league",
            match.stage === undefined ? "" : match.stage,
            match.round, match.home, match.away,
            match.home_goals, match.away_goals, match.reward].join("|");
}

function finishReveal(match) {
    if (revealClock !== null) {
        clearInterval(revealClock);
        revealClock = null;
    }

    drawScoreboard(match, match.home_goals, match.away_goals, "FIN", match.penalties);
    showMatchSummary(match);
    revealing = false;
    $("skip-reveal").classList.add("hidden");
    flushTitles();
    if (G) renderEvent();
}

function renderLastMatch() {
    const match = G.last_match;

    $("scoreboard").classList.toggle("hidden", !match);
    $("no-match").classList.toggle("hidden", !!match);

    if (!match) {
        $("commentary").innerHTML = "";
        return;
    }

    const key = matchKey(match);

    if (key === revealKey) return;

    const firstLoad = revealKey === null;
    revealKey = key;

    clearReveal();
    $("commentary").innerHTML = "";

    const shootout = match.penalty_events || [];

    // Primera carga, fechas del cuerpo técnico y "Simular": se muestra completo, sin animación
    if (firstLoad || match.auto || instantNext) {
        showFinishedMatch(match);
        if (!firstLoad && match.auto) toast(autoToastText(match), "info");
        return;
    }

    $("skip-reveal").classList.remove("hidden");

    let homeGoals = 0;
    let awayGoals = 0;
    const started = Date.now();

    revealing = true;

    drawScoreboard(match, 0, 0, "0'", null);

    revealClock = setInterval(() => {
        const minute = Math.min(90, Math.floor((Date.now() - started) / REVEAL_MS * 90));
        $("sb-clock").textContent = minute + "'";
    }, 100);

    for (const event of match.events) {
        const delay = (event.minute / 90) * REVEAL_MS;
        revealTimers.push(setTimeout(() => {
            const goal = isGoalEvent(event);

            if (goal) {
                if (event.side === "home") homeGoals++; else awayGoals++;
            }

            drawScoreboard(match, homeGoals, awayGoals, event.minute + "'", null);
            if (goal) flashScoreboard();
            appendCommentary(event);
        }, delay));
    }

    // Después del 90': si hubo penales se revelan uno a uno sin tocar el marcador
    const regular = REVEAL_MS + 200;

    revealTimers.push(setTimeout(() => {
        if (revealClock !== null) {
            clearInterval(revealClock);
            revealClock = null;
        }
        drawScoreboard(match, match.home_goals, match.away_goals,
            shootout.length ? "PEN" : "FIN", shootout.length ? [0, 0] : null);
        if (!shootout.length) finishReveal(match);
    }, regular));

    shootout.forEach((event, index) => {
        revealTimers.push(setTimeout(() => {
            drawScoreboard(match, match.home_goals, match.away_goals, "PEN",
                [event.home, event.away]);
            appendCommentary(event);
        }, regular + (index + 1) * PEN_MS));
    });

    if (shootout.length) {
        revealTimers.push(setTimeout(
            () => finishReveal(match),
            regular + (shootout.length + 1) * PEN_MS + 200
        ));
    }
}

function cupLastStage(match) {
    return match.stages ? match.stages - 1 : CUP_STAGES.length - 1;
}

function cupSummaryText(match) {
    let head;

    if (match.advanced && match.stage >= cupLastStage(match)) {
        head = "¡CAMPEONES " + (match.cup_article === "el" ? "DEL " : "DE LA ") + match.cup_name.toUpperCase() + "!";
    } else if (match.advanced) {
        head = "¡Pasaste a " + (match.next_stage_name
            ? "la " + match.next_stage_name.toLowerCase()
            : (match.stage === 0 ? "la semifinal" : "la final")) + "!";
    } else {
        head = "Quedaste eliminado en " + match.stage_name.toLowerCase() + ".";
    }

    return match.cup_name + ", " + match.stage_name + ": " + head;
}

function matchSummaryInfo(match) {
    const words = {win: "¡Ganaste!", draw: "Empate.", loss: "Perdiste."};
    let detail = "";
    if (match.goal_bonus > 0) {
        detail = " ($" + match.base_reward + " por el resultado + $" +
            match.goal_bonus + " por los goles)";
    }

    const classic = match.classic ? "¡Clásico! " : "";
    const reward = "Premio $" + match.reward + detail + ".";

    if (match.competition !== "league") {
        const crowned = match.advanced && match.stage >= cupLastStage(match);

        return {
            cls: "cup" + (crowned ? " champion" : ""),
            headline: classic + cupSummaryText(match),
            reward: reward,
            text: classic + cupSummaryText(match) + " " + reward
        };
    }

    return {
        cls: "",
        headline: classic + words[match.result],
        reward: reward,
        text: classic + "Final: " + words[match.result] + " " + reward
    };
}

function showMatchSummary(match) {
    const info = matchSummaryInfo(match);
    const item = document.createElement("li");
    item.className = "summary enter " + match.result + (info.cls ? " " + info.cls : "");
    item.textContent = info.text;

    $("commentary").prepend(item);
}


// =========================================================
// PARTIDO EN VIVO (V33)
// =========================================================

const VIEWER_LINE_X = [6, 20, 38, 57];

const VIEWER_RIVAL_LINES = [1, 4, 4, 2];

function viewerInk(hex) {
    const n = parseInt(String(hex).replace("#", ""), 16);

    if (isNaN(n)) return "#ffffff";

    const lum = (0.299 * ((n >> 16) & 255) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)) / 255;

    return lum > 0.6 ? "#10151c" : "#ffffff";
}

function viewerNum(value) {
    return (Math.round(value * 100) / 100).toString();
}

// Si los dos visten del mismo color, el visitante usa el secundario
function viewerKits(tl) {
    const home = clubColors(tl.home.name);
    let away = clubColors(tl.away.name);

    if (String(home.p).toLowerCase() === String(away.p).toLowerCase()) {
        away = clubAwayKit(tl.away.name);
    }

    return {home: home, away: away};
}

function viewerGenericLines() {
    let number = 0;

    return VIEWER_RIVAL_LINES.map(count => {
        const list = [];

        for (let i = 0; i < count; i++) list.push({id: null, name: null, num: ++number});

        return list;
    });
}

function viewerMyLines(tl) {
    const groups = {ARQ: [], DEF: [], MED: [], DEL: []};

    for (const player of tl.lineup) {
        (groups[player.position] || groups.MED).push({
            id: player.id,
            name: player.name,
            num: dorsalOf(player)
        });
    }

    if (tl.lineup.length !== 11 || groups.ARQ.length !== 1) return viewerGenericLines();

    return [groups.ARQ, groups.DEF, groups.MED, groups.DEL];
}

function viewerSlots(side, lines) {
    const dots = [];

    lines.forEach((list, line) => {
        list.forEach((person, index) => {
            let x = VIEWER_LINE_X[line];
            let y = 9 + (index + 0.5) * 46 / list.length;

            if (side === "away") {
                x = 100 - x;
                y = 64 - y;
            }

            dots.push({
                side: side, line: line, person: person,
                bx: x, by: y, px: x, py: y, el: null,
                vx: 0, vy: 0, tx: x, ty: y, sm: 1, cue: null, st: null, dir: 1,
                ph: dots.length * 1.7 + (side === "home" ? 0 : 2.1)
            });
        });
    });

    return dots;
}

// ---- V34: jugadas con guion (centros, córners, faltas, contras...) ----

const VIEWER_RUN = 0.0125;

const VIEWER_PUSH = [0.05, 0.5, 0.62, 0.7];

const VIEWER_SQUEEZE = [0.2, 0.2, 0.17, 0.12];

const VIEWER_LIMIT = [4, 50, 80, 94];

const VIEWER_FLOOR = [3, 11, 16, 22];

function viewerRand(seed) {
    let a = seed >>> 0;

    return function () {
        a = (a + 0x6D2B79F5) >>> 0;

        let t = a;

        t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);

        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
}

function viewerFind(team, key) {
    return team.find(dot => dot.person.id !== null && dot.person.id !== undefined
        ? dot.person.id === key : dot.person.num === key) || null;
}

function viewerDist(dot, point) {
    return Math.hypot(dot.px - point[0], dot.py - point[1]);
}

// El contexto de una jugada: todo en "marco de ataque" (el que ataca
// lo hace hacia x=100) y c.m() lo espeja a la cancha real.
function viewerCtx(v, play, index) {
    const home = play.side === "home";
    const rand = viewerRand(index * 7919 + play.m * 131 + 17);
    const flip = rand() < 0.5;
    const sx = home ? 1 : -1;
    const atk = v.teams[play.side];
    const def = v.teams[home ? "away" : "home"];
    const sc = {ball: [], cues: [], marks: [], tail: [], after: [], press: true, shooter: null};
    const used = new Set();

    const c = {
        v: v, play: play, rand: rand, sx: sx, atk: atk, def: def,
        sc: sc, sgn: rand() < 0.5 ? 1 : -1, gk: def[0], agk: atk[0],

        m(x, y) {
            const yy = flip ? 64 - y : y;

            return home ? [x, yy] : [100 - x, 64 - yy];
        },

        take(team, lines) {
            let list = team.filter(d => lines.includes(d.line) && !used.has(d));

            if (!list.length) list = team.filter(d => d.line > 0 && !used.has(d));
            if (!list.length) list = team.filter(d => d.line > 0);

            const dot = list[Math.floor(rand() * list.length)];

            used.add(dot);

            return dot;
        },

        actor(i, lines) {
            const key = play.actors[i];
            let dot = key !== undefined && key !== null ? viewerFind(atk, key) : null;

            if (!dot || used.has(dot) || dot.line === 0) return c.take(atk, lines);

            used.add(dot);

            return dot;
        },

        nearDef(point, n) {
            const list = def.filter(d => d.line > 0 && !used.has(d))
                .sort((a, b) => viewerDist(a, point) - viewerDist(b, point))
                .slice(0, n);

            list.forEach(d => used.add(d));

            return list;
        },

        // pelota: t (0..1 de la jugada), destino (dot o [x, y]), tipo
        B(t, to, kind, opt) {
            const o = opt || {};

            sc.ball.push({t: t, to: to, k: kind || "g", peak: o.peak || 0, ctrl: o.ctrl || null, off: o.off || null, sx: sx});
        },

        T(ms, to, kind, opt) {
            const o = opt || {};

            sc.tail.push({t: ms, to: to, k: kind || "g", peak: o.peak || 0, ctrl: o.ctrl || null, off: o.off || null, sx: sx});
        },

        go(t, dot, point, speed, st, dir) {
            sc.cues.push({t: t, d: dot, x: point[0], y: point[1], f: null, s: speed || 1, st: st || null, dir: dir || 1});
        },

        follow(t, dot, target, ox, oy, speed) {
            sc.cues.push({t: t, d: dot, x: ox, y: oy, f: target, s: speed || 1, st: null, dir: 1});
        },

        later(dot, point, speed, target, ox, oy) {
            sc.after.push({t: 0, d: dot, x: target ? ox : point[0], y: target ? oy : point[1], f: target || null, s: speed || 1, st: null, dir: 1});
        },

        banner(t, text) {
            sc.marks.push({t: t, text: text, card: null});
        },

        card(t, dot) {
            sc.marks.push({t: t, text: null, card: dot});
        }
    };

    return c;
}

// Remate (o desenlace) desde t0 hasta el final de la jugada (t = 1).
// La pelota ya está con `shooter` en t0.
function viewerShoot(c, t0, shooter, outcome, opt) {
    const o = opt || {};
    const s = c.sgn;
    const gk = c.gk;
    const mid = t0 + (1 - t0) * 0.3;
    const side = (y) => (c.m(96, y)[1] > c.m(96, 32)[1] ? 1 : -1);

    c.sc.shooter = shooter;

    if (outcome === "goal") {
        const y = 32 + s * (2.4 + c.rand() * 1.4);

        c.B(1, c.m(99.3, y), o.kind || "g", {peak: o.peak, ctrl: o.ctrl});
        c.go(mid, gk, c.m(96.4, 32 - s * 3.4), 2.6, "dive", side(32 - s * 3.4));
        c.T(500, c.m(99.7, y), "g");

        const mates = [c.take(c.atk, [2, 3]), c.take(c.atk, [2, 3])];

        c.later(shooter, c.m(92, 3), 1.8);
        mates.forEach((mate, i) => c.later(mate, null, 1.5, shooter, -c.sx * (4 + i * 3), 3 + i * 2));
    } else if (outcome === "save") {
        const y = 32 + s * 3.4;

        c.B(1, c.m(97.5, y), o.kind || "g", {peak: o.peak, ctrl: o.ctrl});
        c.go(mid, gk, c.m(97.3, y), 3, "dive", side(y));

        if (c.rand() < 0.5) c.T(450, c.m(91, y + s * 9), "g");
    } else if (outcome === "post") {
        const y = 32 + s * 4.6;

        c.B(1, c.m(98.3, y), o.kind || "g", {peak: o.peak, ctrl: o.ctrl});
        c.go(mid, gk, c.m(97, 32 + s * 3), 2.6, "dive", side(32 + s * 3));
        c.banner(0.92, "¡AL PALO!");
        c.T(380, c.m(92, 32 + s * 14), "g");
    } else if (outcome === "wide") {
        const y = 32 + s * (10 + c.rand() * 4);

        c.B(1, c.m(99.5, y), o.kind || "g", {peak: o.peak, ctrl: o.ctrl});
        c.go(mid, gk, c.m(96.5, 32 + s * 2), 1.4);
        c.T(600, c.m(100, y + s * 1.5), "g");
    } else if (outcome === "keep") {
        c.B(t0 + (1 - t0) * 0.55, gk, "g", {peak: o.peak});
        c.B(1, gk, "g");
        c.go(mid, gk, c.m(96, 32 + s * 2.5), 2.2);
    } else {
        // despeje: un defensor la corta y la manda lejos
        const dd = c.nearDef([shooter.px + c.sx * 8, shooter.py], 1)[0];

        c.follow(t0, dd, shooter, c.sx * 1.1, 0, 2.6);
        c.B(t0 + (1 - t0) * 0.5, dd, "g", {peak: o.peak});
        c.B(1, c.m(72, 32 + s * 17), "a", {peak: 1.8});
        c.T(600, c.m(64, 32 + s * 19), "g");
    }
}

function viewerWall(c, F, count) {
    const goal = c.m(98, 32);
    const dx = goal[0] - F[0];
    const dy = goal[1] - F[1];
    const len = Math.hypot(dx, dy) || 1;
    const ux = dx / len;
    const uy = dy / len;
    const players = c.nearDef(F, count);
    const base = [F[0] + ux * 8.5, F[1] + uy * 8.5];

    players.forEach((dot, i) => {
        const k = (i - (count - 1) / 2) * 2.5;

        c.go(0.34, dot, [base[0] - uy * k, base[1] + ux * k], 2);
    });

    return {players: players, ux: ux, uy: uy};
}

const VIEWER_PLAYS = {
    // Toque y toque: varios pases cortos de línea en línea
    tiki(c, outcome) {
        const chain = [c.actor(1, [1, 2]), c.take(c.atk, [2]), c.actor(0, [2, 3]), c.take(c.atk, [3, 2]), c.take(c.atk, [3, 2])];
        const ys = [20, 42, 26, 44, 32].map(y => y + (c.sgn > 0 ? 0 : (32 - y) * 0.4));

        chain.forEach((dot, i) => {
            c.go(0, dot, c.m(30 + i * 9, ys[i]), 1.7);
            c.go(Math.max(0, i * 0.2 - 0.02), dot, c.m(38 + i * 9, ys[i] + (i % 2 ? -4 : 4)), 1.2);
        });

        c.B(0, chain[0]);
        chain.forEach((dot, i) => { if (i) c.B(i * 0.2, dot, "g"); });

        if (outcome === "clear") {
            const dd = c.nearDef([chain[4].px + c.sx * 8, chain[4].py], 1)[0];

            c.go(0.55, dd, c.m(66, ys[4] + 3), 2.6);
            c.B(0.92, dd, "g");
            c.B(1, dd);
        } else {
            c.B(1, chain[4]);
        }
    },

    // Ataque por banda + centro + cabezazo
    banda(c, outcome) {
        const fin = c.actor(0, [3, 2]);
        const wing = c.actor(1, [2, 3]);
        const mid = c.take(c.atk, [2, 1]);
        const back = c.take(c.atk, [1]);
        const sec = c.take(c.atk, [3, 2]);
        const wy = 5;
        const down = c.m(0, wy)[1] < 32 ? 1 : -1;
        const d1 = c.nearDef(c.m(88, wy), 1)[0];
        const box = c.nearDef(c.m(92, 30), 3);

        c.B(0, mid);
        c.go(0, wing, c.m(62, wy + 3), 1.8);
        c.go(0, fin, c.m(80, 24), 1.5);
        c.go(0, sec, c.m(78, 42), 1.5);
        c.B(0.2, wing, "g");
        c.go(0.2, wing, c.m(90, wy), 2.2);
        c.go(0.2, back, c.m(80, wy + 2), 2);
        c.B(0.55, wing, "g");
        c.follow(0.3, d1, wing, c.sx * 2.4, down * 1.6, 1.5);
        c.go(0.4, fin, c.m(91, 29), 2.2);
        c.go(0.4, sec, c.m(92, 38), 2);
        c.go(0.4, box[0], c.m(94, 25), 1.8);
        c.follow(0.45, box[1], fin, c.sx * 1.6, 0, 1.8);
        c.follow(0.45, box[2], sec, c.sx * 1.6, 0, 1.8);
        c.B(0.85, fin, "a", {peak: 1.6, ctrl: c.m(92, 14)});

        if (outcome === "keep") {
            c.go(0.5, c.gk, c.m(94, 30), 2);
            c.B(0.88, c.gk, "a", {peak: 1.2});
            c.B(1, c.gk);
        } else {
            viewerShoot(c, 0.85, fin, outcome, {peak: 0.35});
        }
    },

    // Córner: pelota al banderín, área llena, centro cerrado
    corner(c, outcome) {
        const head = c.actor(0, [3, 1, 2]);
        const taker = c.actor(1, [2, 3]);
        const flag = c.m(98.6, 1.8);
        const spots = [c.m(90, 29), c.m(92, 36), c.m(88, 22), c.m(85, 33), c.m(82, 27)];
        const attackers = [head];

        c.sc.press = false;

        while (attackers.length < 5) attackers.push(c.take(c.atk, [3, 1, 2]));

        attackers.forEach((dot, i) => c.go(0.05, dot, spots[i], 1.9));
        c.go(0.5, head, c.m(91.5, 30), 2.4);

        const guards = c.nearDef(spots[0], 6);

        guards.slice(0, 5).forEach((dot, i) => c.follow(0.1, dot, attackers[i], c.sx * 1.5, 0, 1.9));
        c.go(0.1, guards[5], c.m(96.6, 25), 1.9);
        c.go(0.2, c.gk, c.m(96.2, 31), 1.2);
        c.go(0, taker, c.m(97, 4), 2.4);
        c.banner(0.02, "CÓRNER");
        c.B(0, flag);
        c.B(0.42, flag);
        c.B(0.78, head, "a", {peak: 1.7, ctrl: c.m(97, 15)});

        viewerShoot(c, 0.78, head, outcome, {peak: 0.35});
    },

    // Falta: silbato, barrera de 3-4 y tiro libre
    falta(c, outcome) {
        const direct = ["goal", "save", "post", "wide"].includes(outcome);
        const F = direct
            ? c.m(76 + c.rand() * 3, 32 + c.sgn * (5 + c.rand() * 9))
            : c.m(66 + c.rand() * 8, c.rand() < 0.5 ? 12 : 32 + c.sgn * 12);
        const fouled = c.actor(1, [3, 2]);
        const taker = c.actor(0, [2, 3]);
        const fouler = c.nearDef(F, 1)[0];
        const sx = c.sx;

        c.sc.press = false;
        c.B(0, fouled);
        c.go(0, fouled, F, 1.6);
        c.follow(0, fouler, fouled, sx * 1.4, 0.6, 2.2);
        c.go(0.14, fouled, [F[0] - sx * 0.6, F[1] + 1], 1, "down");
        c.go(0.14, fouler, [F[0] + sx * 2.2, F[1] - 1], 1);
        c.banner(0.14, "¡FALTA!");

        if (outcome === "card") {
            c.card(0.28, fouler);
            c.banner(0.28, "AMARILLA");
        }

        c.go(0.3, fouled, [F[0] - sx * 3, F[1] + 3], 1);
        c.B(0.3, F, "g");
        c.banner(0.36, "TIRO LIBRE");

        const wall = viewerWall(c, F, direct ? 4 : 3);
        const goal = c.m(98, 32);
        const a1 = c.take(c.atk, [3]);
        const a2 = c.take(c.atk, [3, 2]);
        const marks = c.nearDef(c.m(90, 32), 2);

        c.go(0.4, a1, c.m(90, 26), 1.8);
        c.go(0.4, a2, c.m(90, 38), 1.8);
        c.follow(0.45, marks[0], a1, sx * 1.5, 0, 1.8);
        c.follow(0.45, marks[1], a2, sx * 1.5, 0, 1.8);
        c.go(0.4, c.gk, c.m(97, 32 - (F[1] - 32) * 0.2), 1.3);
        c.go(0.36, taker, [F[0] - sx * 3.4, F[1] - 3], 1.6);
        c.go(0.66, taker, [F[0] + sx * 0.9, F[1] - 0.4], 2.4);
        c.B(0.68, F, "g");

        if (direct) {
            const bend = c.sgn * 6;
            const ctrl = [F[0] + (goal[0] - F[0]) * 0.55 - wall.uy * bend, F[1] + (goal[1] - F[1]) * 0.55 + wall.ux * bend];

            viewerShoot(c, 0.68, taker, outcome, {kind: "c", peak: 1.5, ctrl: ctrl});
        } else if (outcome === "keep") {
            c.B(0.88, c.gk, "a", {peak: 1.6});
            c.B(1, c.gk);
        } else {
            c.B(0.9, a1, "a", {peak: 1.7});
            viewerShoot(c, 0.9, a1, "clear", {});
        }
    },

    // Contraataque: robo, pelotazo largo, carrera y mano a mano
    contra(c, outcome) {
        const runner = c.actor(0, [3, 2]);
        const passer = c.actor(1, [2, 1]);
        const mate = c.take(c.atk, [3, 2]);
        const chasers = c.nearDef(c.m(60, 30), 2);

        c.banner(0.02, "CONTRAATAQUE");
        c.B(0, passer);
        c.go(0, runner, c.m(58, 14), 2);
        c.B(0.22, runner, "a", {peak: 0.9});
        c.go(0.22, runner, c.m(90, 29), 2.7);
        c.B(0.6, runner, "g");
        c.go(0.22, mate, c.m(82, 44), 2.3);
        c.follow(0.25, chasers[0], runner, -c.sx * 3, 0, 1.8);
        c.follow(0.25, chasers[1], runner, -c.sx * 5, 3, 1.6);
        c.go(0.5, c.gk, c.m(93, 32), 1.7);

        viewerShoot(c, 0.62, runner, outcome === "keep" ? "keep" : outcome, {});
    },

    // Pase filtrado entre los centrales
    filtrado(c, outcome) {
        const striker = c.actor(0, [3]);
        const passer = c.actor(1, [2, 3]);
        const pair = c.nearDef(c.m(80, 30), 2);

        c.B(0, passer);
        c.go(0, passer, c.m(62, 32), 1.4);
        c.go(0, striker, c.m(72, 39), 1.5);
        c.go(0.3, striker, c.m(87, 30), 3);
        c.go(0.1, pair[0], c.m(80, 25), 1.4);
        c.go(0.1, pair[1], c.m(80, 36), 1.4);
        c.go(0.4, pair[0], c.m(86, 26), 1.3);
        c.go(0.4, pair[1], c.m(86, 35), 1.3);
        c.banner(0.28, "PASE FILTRADO");
        c.B(0.3, passer, "g");
        c.B(0.56, c.m(86, 31), "g");
        c.B(0.6, striker);

        if (outcome === "keep") {
            c.go(0.4, c.gk, c.m(90, 31), 2.2);
            c.B(0.7, c.gk);
            c.B(1, c.gk);
        } else {
            viewerShoot(c, 0.62, striker, outcome, {});
        }
    },

    // Remate de media distancia
    distancia(c, outcome) {
        const shooter = c.actor(0, [2, 3]);
        const passer = c.actor(1, [2, 3]);
        const sup = c.take(c.atk, [3]);
        const near = c.nearDef(c.m(72, 32), 2);

        c.B(0, passer);
        c.go(0, shooter, c.m(66, 32 + c.sgn * 8), 1.4);
        c.go(0.28, shooter, c.m(72, 32 + c.sgn * 3), 1.5);
        c.go(0.1, sup, c.m(88, 34), 1.5);
        c.B(0.28, shooter, "g");
        c.follow(0.3, near[0], shooter, c.sx * 2.4, 1.5, 1.7);
        c.follow(0.3, near[1], shooter, c.sx * 2.4, -1.5, 1.6);
        c.B(0.55, shooter, "g");

        viewerShoot(c, 0.55, shooter, outcome === "keep" ? "wide" : outcome, {peak: 0.5});
    },

    // Jugada individual: gambeta a dos defensores
    gambeta(c, outcome) {
        const dribbler = c.actor(0, [3, 2]);
        const pair = c.nearDef(c.m(80, 30), 2);
        const sx = c.sx;
        const sg = c.sgn;

        c.B(0, dribbler, "g", {off: [sx * 1.9, 0]});
        c.B(0.15, dribbler, "g", {off: [sx * 1.9, 1.2]});
        c.B(0.3, dribbler, "g", {off: [sx * 1.9, -1.2]});
        c.B(0.45, dribbler, "g", {off: [sx * 1.9, 1.2]});
        c.B(0.6, dribbler, "g", {off: [sx * 1.9, 0]});
        c.go(0, dribbler, c.m(72, 32 - sg * 12), 1.3);
        c.follow(0.1, pair[0], dribbler, sx * 3, 0, 1.4);
        c.go(0.3, dribbler, c.m(78, 32), 2.8);
        c.go(0.42, pair[0], c.m(74, 32 - sg * 10), 0.6, "down", sg);
        c.follow(0.35, pair[1], dribbler, sx * 2.3, 0, 1.5);
        c.go(0.5, dribbler, c.m(86, 29), 2.4);
        c.go(0.66, pair[1], c.m(82, 36), 0.6, "down", sg);

        if (outcome === "keep") {
            c.B(1, dribbler, "g", {off: [sx * 1.9, 0]});
        } else if (outcome === "clear") {
            c.go(0.55, pair[1], c.m(84, 29), 2.2);
            c.B(0.8, pair[1], "g");
            c.B(1, c.m(72, 32 + sg * 14), "a", {peak: 1.2});
        } else {
            viewerShoot(c, 0.62, dribbler, outcome, {});
        }
    },

    saque_arco(c, outcome) {
        const target = c.actor(0, [3, 2]);
        const rival = c.nearDef(c.m(60, 32), 1)[0];

        c.sc.press = false;
        c.banner(0.02, "SAQUE DE ARCO");
        c.B(0, c.agk);
        c.B(0.3, c.agk);
        c.go(0, c.agk, c.m(4, 32), 1.4);
        c.go(0, target, c.m(58, 32 + c.sgn * 10), 1.5);
        c.follow(0.3, rival, target, c.sx * 1.6, 0, 1.6);

        if (outcome === "clear") {
            c.B(0.72, rival, "a", {peak: 2.2});
            c.B(1, rival);
        } else {
            c.B(0.72, target, "a", {peak: 2.2});
            c.B(1, target);
        }
    },

    saque_lateral(c) {
        const x = 40 + c.rand() * 22;
        const spot = c.m(x, 1.4);
        const thrower = c.actor(1, [1, 2]);
        const r1 = c.actor(0, [2, 3]);
        const r2 = c.take(c.atk, [2, 3]);
        const guard = c.nearDef(c.m(x + 9, 14), 1)[0];

        c.sc.press = false;
        c.banner(0.02, "SAQUE LATERAL");
        c.go(0, thrower, c.m(x, 3.6), 2.2);
        c.go(0, r1, c.m(x + 9, 14), 1.8);
        c.go(0.35, r1, c.m(x + 12, 18), 1.2);
        c.go(0.4, r2, c.m(x + 15, 30), 1.7);
        c.follow(0.3, guard, r1, c.sx * 2, 0, 1.4);
        c.B(0, spot);
        c.B(0.35, spot);
        c.B(0.5, r1, "a", {peak: 0.5});
        c.B(0.82, r2, "g");
        c.B(1, r2);
    },

    // Despeje: pelotazo al área y el central la saca lejos
    despeje(c) {
        const mid = c.actor(0, [2]);
        const a1 = c.take(c.atk, [3]);
        const a2 = c.take(c.atk, [3, 2]);
        const m2 = c.take(c.atk, [2]);
        const dd = c.nearDef(c.m(88, 30), 1)[0];
        const out = c.m(63, 32 + c.sgn * 16);

        c.B(0, mid);
        c.go(0, mid, c.m(70, 16), 1.2);
        c.go(0, a1, c.m(89, 27), 1.8);
        c.go(0, a2, c.m(89, 37), 1.8);
        c.follow(0.1, dd, a1, c.sx * 1.4, 0, 1.8);
        c.go(0.4, m2, out, 1.8);
        c.B(0.35, mid, "g");
        c.B(0.62, dd, "a", {peak: 1.8});
        c.B(0.9, m2, "a", {peak: 2.2});
        c.B(1, m2);
    },

    // Remate directo al arquero: ataja
    atajada(c, outcome) {
        const shooter = c.actor(0, [3, 2]);
        const passer = c.actor(1, [2, 3]);

        c.B(0, passer);
        c.go(0, shooter, c.m(78, 32 + c.sgn * 6), 1.6);
        c.B(0.3, shooter, "g");
        c.B(0.5, shooter, "g");

        viewerShoot(c, 0.5, shooter, outcome, {});
    }
};

function viewerScript(v, play, index) {
    const c = viewerCtx(v, play, index);
    const make = VIEWER_PLAYS[play.type] || VIEWER_PLAYS.tiki;
    const outcome = play.outcome === "card" ? "card" : play.outcome;

    make(c, outcome);

    const byTime = (a, b) => a.t - b.t;

    c.sc.ball.sort(byTime);
    c.sc.cues.sort(byTime);
    c.sc.marks.sort(byTime);
    c.sc.tail.sort(byTime);

    return c.sc;
}

const VIEWER_SCRATCH = [0, 0];

function viewerPoint(kf, out) {
    const to = kf.to;

    if (Array.isArray(to)) {
        out[0] = to[0];
        out[1] = to[1];
    } else {
        out[0] = to.px + (kf.off ? kf.off[0] : kf.sx * 1.6);
        out[1] = to.py + (kf.off ? kf.off[1] : 0);
    }
}

// Posición de la pelota (x, y, altura) en el instante t del guion
function viewerBallAt(kfs, t, out) {
    let i = 0;

    while (i + 1 < kfs.length && kfs[i + 1].t <= t) i++;

    const a = kfs[i];
    const b = kfs[i + 1];
    const p0 = [0, 0];

    viewerPoint(a, p0);

    if (!b) {
        out[0] = p0[0];
        out[1] = p0[1];
        out[2] = 0;
        return;
    }

    const p1 = [0, 0];

    viewerPoint(b, p1);

    const span = b.t - a.t;
    const s = span > 1e-6 ? Math.max(0, Math.min(1, (t - a.t) / span)) : 1;
    const e = b.k === "a" ? s : 1 - Math.pow(1 - s, 1.6);

    if (b.ctrl) {
        const q = 1 - e;

        out[0] = q * q * p0[0] + 2 * q * e * b.ctrl[0] + e * e * p1[0];
        out[1] = q * q * p0[1] + 2 * q * e * b.ctrl[1] + e * e * p1[1];
    } else {
        out[0] = p0[0] + (p1[0] - p0[0]) * e;
        out[1] = p0[1] + (p1[1] - p0[1]) * e;
    }

    out[2] = b.peak ? b.peak * 4 * s * (1 - s) : 0;
}

function viewerStartRun(play, index) {
    const v = viewer;

    v.run = {
        play: play, idx: index, ci: 0, mi: 0, u: 0, done: false, endMs: 0, hold: 700,
        sc: v.static ? null : viewerScript(v, play, index), tail: null
    };

    v.poss = play.side;
    v.blend = {x: v.bx, y: v.by, at: v.ms, dur: 450};

    if (play.text && (play.event === null || play.event === undefined)) {
        viewerPush({kind: "play", minute: Math.floor(v.t), text: Math.floor(v.t) + "' " + play.text, side: play.side});
    }
}

function viewerEndRun() {
    const v = viewer;
    const run = v.run;

    run.done = true;
    run.u = 1;
    run.endMs = v.ms;

    const event = run.play.event !== null && run.play.event !== undefined ? v.events[run.play.event] : null;

    run.hold = event && event.kind === "goal" ? VIEW_GOAL_MS : 750;

    if (!run.sc) return;

    const last = run.sc.ball[run.sc.ball.length - 1];

    run.tail = [{t: 0, to: last ? last.to : [50, 32], k: "g", peak: 0, ctrl: null, off: last ? last.off : null, sx: last ? last.sx : 1}]
        .concat(run.sc.tail);

    for (const team of ["home", "away"]) {
        for (const dot of v.teams[team]) {
            dot.cue = null;

            if (dot.st !== "dive") dot.st = null;
        }
    }

    for (const cue of run.sc.after) {
        cue.d.cue = cue;
        cue.d.st = null;
    }
}

function viewerReleaseRun() {
    const v = viewer;

    for (const team of ["home", "away"]) {
        for (const dot of v.teams[team]) {
            dot.cue = null;
            dot.st = null;
        }
    }

    v.run = null;
}

// Arranca y termina las jugadas según el reloj del partido
function viewerRuns() {
    const v = viewer;

    if (v.run && !v.run.done && v.t >= v.run.play.end) viewerEndRun();

    while (v.pl < v.plays.length && v.plays[v.pl].m <= v.t) {
        const play = v.plays[v.pl];

        if (v.run && !v.run.done) viewerEndRun();
        if (v.run) viewerReleaseRun();

        viewerStartRun(play, v.pl);
        v.pl++;

        if (v.t >= play.end) viewerEndRun();
    }

    if (v.run && v.run.done && v.ms - v.run.endMs > v.run.hold && v.pause <= 0) viewerReleaseRun();
}

// A dónde quiere ir cada jugador cuando no tiene órdenes del guion
function viewerShape(v, press) {
    const bx = v.bx;
    const by = v.by;

    for (const side of ["home", "away"]) {
        const home = side === "home";
        const has = side === v.poss;
        const progress = home ? bx : 100 - bx;
        const lead = (progress - 50) * (has ? 1.12 : 0.88);
        const team = v.teams[side];

        for (const dot of team) {
            const k = VIEWER_PUSH[dot.line];
            const w = dot.ph;
            let x = dot.bx + (home ? 1 : -1) * lead * k;
            let y = dot.by;

            if (dot.line === 0) {
                y = 32 + (by - 32) * 0.22;
                y = Math.max(27, Math.min(37, y));
            } else {
                y += (by - dot.by) * VIEWER_SQUEEZE[dot.line] * (has ? 0.85 : 1.15);

                const run = dot.line === 3 ? 4.2 : dot.line === 2 ? 2.6 : 1.1;
                const forward = has ? run : run * 0.35;

                x += (home ? 1 : -1) * (Math.sin(v.ms * 0.0009 + w) * forward + (has && dot.line >= 2 ? 1.5 : 0));
                y += Math.cos(v.ms * 0.0011 + w * 1.3) * (dot.line === 3 ? 4.6 : 2.2);
            }

            const rel = home ? x : 100 - x;
            const cap = Math.max(VIEWER_FLOOR[dot.line], Math.min(rel, VIEWER_LIMIT[dot.line]));

            x = home ? cap : 100 - cap;
            dot.tx = Math.max(3, Math.min(97, x));
            dot.ty = Math.max(3, Math.min(61, y));
            dot.sm = 1;
        }

        if (press && !has) {
            const list = team.filter(dot => dot.line > 0)
                .sort((a, b) => Math.hypot(a.px - bx, a.py - by) - Math.hypot(b.px - bx, b.py - by))
                .slice(0, 2);
            const back = home ? -1 : 1;

            list.forEach((dot, i) => {
                dot.tx = bx + back * (i ? 6 : 2.4);
                dot.ty = by + (i ? (dot.py > by ? 3 : -3) : 0);
                dot.sm = i ? 1.2 : 1.5;
            });
        }
    }
}

function viewerStep(dot, sdt) {
    const n = Math.max(1, Math.ceil(sdt / 40));
    const h = sdt / n;
    const k = 1 - Math.exp(-h / 130);

    for (let i = 0; i < n; i++) {
        const dx = dot.tx - dot.px;
        const dy = dot.ty - dot.py;
        const d = Math.hypot(dx, dy) || 1e-6;
        const speed = Math.min(VIEWER_RUN * dot.sm, d * 0.0035);

        dot.vx += (dx / d * speed - dot.vx) * k;
        dot.vy += (dy / d * speed - dot.vy) * k;
        dot.px += dot.vx * h;
        dot.py += dot.vy * h;
    }
}

function viewerBanner(text) {
    const v = viewer;

    v.banner = {text: text, until: v.ms + 1100 * Math.min(2, v.speed)};
    v.bannerEl.firstElementChild.nextElementSibling.textContent = text;
    v.bannerEl.setAttribute("opacity", "1");
}

// Mueve a los 22 y a la pelota: formación, jugada y desenlace
function viewerMove(sdt) {
    const v = viewer;
    const run = v.run;
    const sc = run && run.sc;
    let u = 0;

    if (run) {
        const span = run.play.end - run.play.m;

        u = run.done ? 1 : (span > 0 ? Math.max(0, Math.min(1, (v.t - run.play.m) / span)) : 1);
    }

    if (sc && !run.done) {
        while (run.ci < sc.cues.length && sc.cues[run.ci].t <= u) {
            const cue = sc.cues[run.ci++];

            cue.d.cue = cue;
            cue.d.st = cue.st;
            cue.d.dir = cue.dir;
        }

        while (run.mi < sc.marks.length && sc.marks[run.mi].t <= u) {
            const mark = sc.marks[run.mi++];

            if (mark.text) viewerBanner(mark.text);
            if (mark.card) v.card = {dot: mark.card, until: v.ms + 1500 * Math.min(2, v.speed)};
        }
    }

    if (v.banner && v.ms > v.banner.until) {
        v.banner = null;
        v.bannerEl.setAttribute("opacity", "0");
    }

    if (v.card && v.ms > v.card.until) {
        v.card = null;
        v.cardEl.setAttribute("opacity", "0");
    }

    viewerShape(v, !sc || sc.press);

    for (const side of ["home", "away"]) {
        v.teams[side].forEach(dot => {
            const cue = dot.cue;

            if (cue) {
                dot.tx = cue.f ? cue.f.px + cue.x : cue.x;
                dot.ty = cue.f ? cue.f.py + cue.y : cue.y;
                dot.sm = cue.s;
            }

            viewerStep(dot, sdt);

            const speed = Math.hypot(dot.vx, dot.vy);
            const bob = Math.sin(v.ms * 0.014 + dot.ph * 3) * Math.min(0.5, speed * 40) + Math.sin(v.ms * 0.003 + dot.ph) * 0.18;
            let extra = "";

            if (dot.st === "dive") extra = " rotate(" + (dot.dir * 70) + ") scale(1.2 0.85)";
            else if (dot.st === "down") extra = " rotate(" + (dot.dir * 80) + ") scale(1.1 0.85)";
            else if (v.scorer === dot && v.cardOn) extra = " scale(1.45)";

            dot.el.setAttribute("transform", "translate(" + dot.px.toFixed(2) + " " + (dot.py + bob).toFixed(2) + ")" + extra);
        });
    }

    const out = [v.bx, v.by, 0];
    const legacy = v.act && v.ms < v.act.until;

    if (legacy) {
        const chase = 1 - Math.exp(-sdt / 110);

        out[0] = v.bx + (v.act.to[0] - v.bx) * chase;
        out[1] = v.by + (v.act.to[1] - v.by) * chase;
    } else if (sc) {
        if (!run.done) {
            viewerBallAt(sc.ball, u, out);
        } else if (run.tail) {
            viewerBallAt(run.tail, v.ms - run.endMs, out);
        }

        const e = Math.max(0, Math.min(1, (v.ms - v.blend.at) / v.blend.dur));
        const k = e * e * (3 - 2 * e);

        out[0] = v.blend.x + (out[0] - v.blend.x) * k;
        out[1] = v.blend.y + (out[1] - v.blend.y) * k;
    }

    v.bx = out[0];
    v.by = out[1];

    const lift = out[2];

    v.ballEl.setAttribute("transform", "translate(" + v.bx.toFixed(2) + " " + v.by.toFixed(2) + ")");
    v.ballBody.setAttribute("transform", "translate(0 " + (-lift * 3.4).toFixed(2) + ") scale(" + (1 + lift * 0.25).toFixed(3) + ")");
    v.ballShade.setAttribute("transform", "scale(" + (1 - Math.min(0.5, lift * 0.2)).toFixed(3) + ")");

    if (v.card) {
        v.cardEl.setAttribute("transform", "translate(" + (v.card.dot.px + 2.6).toFixed(2) + " " + (v.card.dot.py - 4.2).toFixed(2) + ")");
        v.cardEl.setAttribute("opacity", "1");
    }
}

function viewerEventPlays(plays) {
    const map = {};

    plays.forEach(play => {
        if (play.event !== null && play.event !== undefined) map[play.event] = play;
    });

    return map;
}

// Fichas del visor: 28% más chicas que la medida original
const VIEW_DOT_SCALE = 0.72;

function viewerPitchSvg(teams, kits) {
    let svg = "";

    for (let i = 0; i < 10; i++) {
        svg += '<rect x="' + (i * 10) + '" y="0" width="10" height="64" fill="' +
            (i % 2 ? "#23743f" : "#1f6b3a") + '"/>';
    }

    svg +=
        '<g fill="none" stroke="rgba(255,255,255,0.55)" stroke-width="0.35">' +
        '<rect x="2" y="2" width="96" height="60"/>' +
        '<path d="M50 2V62"/>' +
        '<circle cx="50" cy="32" r="7"/>' +
        '<rect x="2" y="16" width="15" height="32"/>' +
        '<rect x="83" y="16" width="15" height="32"/>' +
        '<rect x="2" y="25" width="5.5" height="14"/>' +
        '<rect x="92.5" y="25" width="5.5" height="14"/>' +
        '<path d="M17 25.5A8 8 0 0 1 17 38.5M83 25.5A8 8 0 0 0 83 38.5"/>' +
        "</g>" +
        '<circle cx="50" cy="32" r="0.6" fill="rgba(255,255,255,0.7)"/>' +
        '<rect x="0.3" y="27.5" width="1.7" height="9" fill="rgba(255,255,255,0.16)" stroke="rgba(255,255,255,0.8)" stroke-width="0.3"/>' +
        '<rect x="98" y="27.5" width="1.7" height="9" fill="rgba(255,255,255,0.16)" stroke="rgba(255,255,255,0.8)" stroke-width="0.3"/>';

    svg += '<clipPath id="vw-dot-clip"><circle r="2.45"/></clipPath>';

    for (const side of ["away", "home"]) {
        const kit = kits[side];

        teams[side].forEach((dot, index) => {
            const keeper = dot.line === 0;
            const fill = keeper ? kit.s : kit.p;
            const edge = keeper ? kit.p : kit.s;
            const patterned = !keeper && faceKitPatterned(kit);
            const ink = viewerInk(fill);

            svg +=
                '<g class="vw-dot" data-d="' + side + index + '"><g transform="scale(' + VIEW_DOT_SCALE + ')">' +
                '<ellipse cx="0.3" cy="2.1" rx="2.3" ry="0.9" fill="rgba(0,0,0,0.3)"/>' +
                '<circle r="2.45" fill="' + fill + '" stroke="' + edge + '" stroke-width="0.7"/>' +
                (patterned
                    ? '<g clip-path="url(#vw-dot-clip)" fill="' + kit.s + '">' + kitShapes(kit.pattern, -2.45, -2.45, 4.9, 4.9) + "</g>"
                    : "") +
                '<text y="0.95" text-anchor="middle" font-size="3.6" font-weight="700" fill="' + ink + '"' +
                (patterned
                    ? ' stroke="' + (ink === "#ffffff" ? "rgba(10,16,24,0.7)" : "rgba(255,255,255,0.7)") +
                      '" stroke-width="0.45" paint-order="stroke"'
                    : "") +
                ">" + dot.person.num + "</text></g></g>";
        });
    }

    svg +=
        '<g class="vw-ball" data-ball="1">' +
        '<g data-shade="1"><ellipse cx="0.3" cy="1.2" rx="1.2" ry="0.5" fill="rgba(0,0,0,0.35)"/></g>' +
        '<g data-body="1"><circle r="1.15" fill="#ffffff" stroke="#10151c" stroke-width="0.35"/></g></g>' +
        '<g class="vw-banner" data-banner="1" opacity="0">' +
        '<rect x="30" y="4.5" width="40" height="7" rx="1.6" fill="rgba(10,16,24,0.8)" stroke="rgba(255,255,255,0.35)" stroke-width="0.25"/>' +
        '<text x="50" y="9.5" text-anchor="middle" font-size="4" font-weight="800" letter-spacing="0.2" fill="#ffffff"></text></g>' +
        '<g class="vw-card" data-card="1" opacity="0">' +
        '<rect x="-1.2" y="-1.7" width="2.4" height="3.4" rx="0.3" fill="#ffd21f" stroke="#10151c" stroke-width="0.25"/></g>';

    return svg;
}

function viewerBuild(tl, match) {
    const kits = viewerKits(tl);
    const mineHome = !!tl.home.mine;

    const teams = {
        home: viewerSlots("home", mineHome ? viewerMyLines(tl) : viewerGenericLines()),
        away: viewerSlots("away", mineHome ? viewerGenericLines() : viewerMyLines(tl))
    };

    const pitch = $("vw-pitch");

    pitch.innerHTML = viewerPitchSvg(teams, kits);

    for (const side of ["home", "away"]) {
        teams[side].forEach((dot, index) => {
            dot.el = pitch.querySelector('[data-d="' + side + index + '"]');
        });
    }

    return {
        tl: tl,
        match: match,
        kits: kits,
        teams: teams,
        ballEl: pitch.querySelector("[data-ball]"),
        ballBody: pitch.querySelector("[data-body]"),
        ballShade: pitch.querySelector("[data-shade]"),
        bannerEl: pitch.querySelector("[data-banner]"),
        cardEl: pitch.querySelector("[data-card]"),
        plays: tl.plays || [],
        evPlay: viewerEventPlays(tl.plays || []),
        run: null,
        pl: 0,
        poss: "home",
        blend: {x: 50, y: 32, at: 0, dur: 1},
        banner: null,
        card: null,
        events: tl.events,
        phases: tl.phases,
        penalties: tl.penalties || [],
        stage: "play",
        speed: 1,
        last: null,
        raf: 0,
        ms: 0,
        t: 0,
        pause: 0,
        half: false,
        evIdx: 0,
        pi: -1,
        score: [0, 0],
        kicks: {home: [], away: []},
        pk: 0,
        pkAt: 0,
        penNow: [0, 0],
        act: null,
        bx: 50,
        by: 32,
        scorer: null,
        cardOn: false,
        clock: "",
        replay: null,
        ended: false,
        decide: false,
        manualPens: false,
        static: !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches)
    };
}

function viewerCompLabel(match) {
    if (match.competition === "league") return "Liga · Fecha " + match.round;

    return match.cup_name + " · " + match.stage_name;
}

function viewerScore() {
    const v = viewer;
    const pens = v.stage !== "play" && v.penalties.length > 0;
    const shown = v.ended ? v.match.penalties : v.penNow;

    $("vw-score").textContent = v.score[0] + " : " + v.score[1];

    const pen = $("vw-pen");

    pen.classList.toggle("hidden", !pens);
    pen.textContent = pens && shown ? "(" + shown[0] + "-" + shown[1] + " pen)" : "";
}

function viewerClock(text) {
    if (viewer.clock === text) return;

    viewer.clock = text;
    $("vw-clock").textContent = text;
}

function viewerPush(event) {
    const feed = $("vw-feed");

    feed.prepend(commentaryItem(event));

    while (feed.children.length > 4) feed.lastElementChild.remove();
}

function viewerAct(kind, side, minute) {
    const v = viewer;
    const right = side === "home";
    const goalX = right ? 98.4 : 1.6;
    const wiggle = ((minute * 7) % 5) - 2;
    let to;
    let hold;

    if (kind === "goal") {
        to = [goalX, 32 + wiggle * 1.1];
        hold = VIEW_GOAL_MS;
    } else if (kind === "chance") {
        to = [goalX + (right ? 1.6 : -1.6), 32 + (wiggle >= 0 ? 12 : -12)];
        hold = 650;
    } else if (kind === "post") {
        to = [goalX, wiggle >= 0 ? 27.6 : 36.4];
        hold = 600;
    } else if (kind === "corner") {
        to = [right ? 97 : 3, minute % 2 ? 3 : 61];
        hold = 1100;
    } else {
        const keeper = v.teams[side][0];

        to = [keeper.px, keeper.py];
        hold = 700;
    }

    v.act = {to: to, until: v.ms + hold};
}

function viewerGoal(event, hasPlay) {
    const v = viewer;
    const side = event.side;
    const kit = v.kits[side];
    const team = v.teams[side];

    if (side === "home") v.score[0]++; else v.score[1]++;

    viewerScore();

    const board = $("vw-board");

    board.classList.remove("goal");
    void board.offsetWidth;
    board.classList.add("goal");

    v.pause = VIEW_GOAL_MS;
    v.cardOn = true;

    if (!hasPlay) viewerAct("goal", side, event.minute);

    let dot = null;

    if (event.scorer_id !== null && event.scorer_id !== undefined) {
        dot = team.find(item => item.person.id === event.scorer_id) || null;
    }

    if (!dot) {
        const forwards = team.filter(item => item.line === 3);
        const pool = forwards.length ? forwards : team.slice(1);

        dot = pool[crestHash(event.scorer || String(event.minute)) % pool.length];
    }

    v.scorer = dot;

    const known = event.scorer_id !== null && event.scorer_id !== undefined ? findPlayer(event.scorer_id) : null;
    const name = event.scorer || (side === "home" ? v.tl.home.name : v.tl.away.name);
    const club = side === "home" ? v.tl.home.name : v.tl.away.name;
    const mine = !!event.is_player;

    $("vw-goal").className = "vw-goal" + (mine ? " mine" : " against");
    $("vw-goal").style.setProperty("--gp", kit.p);
    $("vw-goal").style.setProperty("--gs", kit.s);
    $("vw-goal").innerHTML =
        faceHtml(known || {name: name}, 56, kit, "vw-goal-face") +
        '<div class="vw-goal-text">' +
            '<b class="vw-goal-word">' + (mine ? "¡GOOOL!" : "Gol rival") + "</b>" +
            '<span class="vw-goal-name">' + esc(name) + "</span>" +
            '<span class="vw-goal-min">' + event.minute + "' · " + esc(club) + "</span>" +
        "</div>";
}

function viewerApply(event, index) {
    const v = viewer;
    const play = v.evPlay[index] || null;

    viewerPush(event);

    if (play && play.text) {
        viewerPush({kind: "play", minute: event.minute, text: event.minute + "' " + play.text, side: play.side});
    }

    if (event.kind === "halftime") {
        v.half = true;

        if (v.decide) {
            viewerStartDecision();
            return;
        }

        v.pause = 1500;
    } else if (event.kind === "red" || event.kind === "injury") {
        viewerIncident(event);
    } else if (isGoalEvent(event)) {
        viewerGoal(event, !!play);
    } else if (!play && event.side && ["chance", "post", "corner", "save"].includes(event.kind)) {
        viewerAct(event.kind, event.side, event.minute);
    }
}

function viewerResume() {
    const v = viewer;

    v.half = false;
    v.cardOn = false;
    v.scorer = null;
}

function viewerShootHtml() {
    const v = viewer;
    let html = "";

    for (const side of ["home", "away"]) {
        const kicks = v.kicks[side];
        const name = side === "home" ? v.tl.home.name : v.tl.away.name;
        const slots = Math.max(5, kicks.length);
        let pips = "";

        for (let i = 0; i < slots; i++) {
            const kick = kicks[i];

            if (kick === undefined) pips += '<i class="vw-pip"></i>';
            else pips += '<i class="vw-pip ' + (kick.scored ? "in" : "out") + '">' + (kick.scored ? "●" : "✕") + "</i>";
        }

        html +=
            '<div class="vw-shoot-row">' +
                crestSvg(name, 22, !!(side === "home" ? v.tl.home.mine : v.tl.away.mine), "vws") +
                '<span class="vw-shoot-pips">' + pips + "</span>" +
            "</div>";
    }

    setHtml($("vw-shoot"), html);
}

function viewerKick(event) {
    const v = viewer;

    v.kicks[event.side].push(event);
    v.penNow = [event.home, event.away];
    viewerShootHtml();
    viewerPush(event);
    viewerScore();

    const right = event.side === "home";

    v.act = {
        to: event.scored ? [right ? 98.4 : 1.6, 32 + (v.pk % 3 - 1) * 2.4] : [right ? 100.5 : -0.5, 32 + (v.pk % 2 ? 11 : -11)],
        until: v.ms + PEN_MS * 2
    };
}

function viewerEndRegular() {
    const v = viewer;

    if (v.manualPens) {
        viewerStartPenalties();
        return;
    }

    if (!v.penalties.length) {
        viewerFinish();
        return;
    }

    viewerReleaseRun();
    v.stage = "pens";
    v.pk = 0;
    v.pkAt = v.ms + 1200;
    v.cardOn = false;
    v.scorer = null;

    viewerClock("PEN");
    viewerShootHtml();
    $("vw-shoot").classList.remove("hidden");
    viewerScore();
}

function viewerPlay(sdt) {
    const v = viewer;

    if (v.pause > 0) {
        v.pause -= sdt;

        if (v.pause <= 0) {
            v.pause = 0;
            viewerResume();
        }
    } else if (v.t < 90) {
        v.t = Math.min(90, v.t + sdt / VIEW_MS * 90);
    }

    if (v.replay && v.evIdx > v.replay.goal && v.pause <= 0) {
        viewerReplayStep();
        return;
    }

    viewerRuns();

    if (v.pause <= 0) {
        const event = v.events[v.evIdx];

        if (event && event.minute <= v.t) {
            v.evIdx++;
            viewerApply(event, v.evIdx - 1);
        } else if (!event && v.t >= 90) {
            viewerEndRegular();
            return;
        }
    }

    while (v.pi + 1 < v.phases.length && v.phases[v.pi + 1].m <= v.t) v.pi++;

    $("vw-goal").classList.toggle("hidden", !v.cardOn);
    viewerClock(v.half ? "ET" : Math.min(90, Math.floor(v.t)) + "'");
}

function viewerPens() {
    const v = viewer;

    if (v.pk < v.penalties.length) {
        if (v.ms >= v.pkAt) {
            viewerKick(v.penalties[v.pk]);
            v.pk++;
            v.pkAt = v.ms + PEN_MS * 2;
        }
    } else if (v.ms >= v.pkAt + 500) {
        viewerFinish();
    }
}

function viewerTick(stamp) {
    const v = viewer;

    if (!v || v.ended) return;

    const dt = v.last === null ? 0 : Math.max(0, Math.min(100, stamp - v.last));
    const sdt = dt * v.speed;

    v.last = stamp;
    v.ms += sdt;

    try {
        if (v.stage === "play") viewerPlay(sdt); else if (v.stage === "pens") viewerPens();

        if (!v.ended && !v.static) viewerMove(sdt);
    } catch (error) {
        console.error(error);
        viewerFinish();
        return;
    }

    if (!v.ended) v.raf = requestAnimationFrame(viewerTick);
}

function viewerStatRow(label, home, away, suffix) {
    const total = home + away;
    const share = total > 0 ? Math.round(home / total * 100) : 50;

    return (
        '<div class="vw-stat">' +
            "<b>" + home + suffix + "</b><span>" + label + "</span><b>" + away + suffix + "</b>" +
            '<div class="vw-bar"><i style="width:' + share + '%"></i></div>' +
        "</div>"
    );
}

function viewerStatsHtml(v) {
    const [home, away] = v.tl.stats;

    return (
        '<div class="vw-stats" style="--a:' + v.kits.home.p + ";--b:" + v.kits.away.p + '">' +
            viewerStatRow("Posesión", home.possession, away.possession, "%") +
            viewerStatRow("Remates", home.shots, away.shots, "") +
            viewerStatRow("Al arco", home.on_target, away.on_target, "") +
            viewerStatRow("Córners", home.corners, away.corners, "") +
            viewerStatRow("Amarillas", home.yellows, away.yellows, "") +
        "</div>"
    );
}

function viewerScorersHtml(v) {
    const mine = new Map();

    for (const event of v.events) {
        if (!isGoalEvent(event) || !event.is_player) continue;

        const key = event.scorer_id === null || event.scorer_id === undefined ? event.scorer : event.scorer_id;

        if (!mine.has(key)) mine.set(key, {event: event, minutes: []});

        mine.get(key).minutes.push(event.minute + "'");
    }

    if (!mine.size) return "";

    const side = v.tl.home.mine ? "home" : "away";
    let html = '<ul class="vw-scorers">';

    for (const entry of mine.values()) {
        const known = entry.event.scorer_id !== null && entry.event.scorer_id !== undefined
            ? findPlayer(entry.event.scorer_id) : null;

        html +=
            "<li>" + faceHtml(known || {name: entry.event.scorer || "?"}, 34, v.kits[side]) +
            "<span>" + esc(entry.event.scorer || "") + "</span><em>" + entry.minutes.join(" ") + "</em></li>";
    }

    return html + "</ul>";
}

// ---- V40: repetición de goles (a cámara lenta, solo en el visor) ----

const VIEWER_REPLAY_SPEED = 0.5;

function viewerGoalIndexes(v) {
    const list = [];

    v.events.forEach((event, index) => {
        if (isGoalEvent(event)) list.push(index);
    });

    return list;
}

// Salta al arranque de la jugada del gol número `pos` de la repetición
function viewerReplayJump(pos) {
    const v = viewer;
    const index = v.replay.goals[pos];
    const event = v.events[index];
    const play = v.evPlay[index] || null;
    const start = Math.max(0, play ? play.m : event.minute - 2);

    viewerReleaseRun();

    v.replay.pos = pos;
    v.replay.goal = index;
    v.evIdx = index;
    v.t = start;
    v.pause = 0;
    v.half = false;
    v.cardOn = false;
    v.scorer = null;
    v.act = null;
    v.banner = null;
    v.card = null;
    v.bannerEl.setAttribute("opacity", "0");
    v.cardEl.setAttribute("opacity", "0");
    v.pi = -1;
    v.pl = v.plays.length;
    v.poss = event.side || "home";
    v.bx = 50;
    v.by = 32;
    v.blend = {x: 50, y: 32, at: v.ms, dur: 1};
    v.score = [0, 0];

    for (let i = 0; i < index; i++) {
        const before = v.events[i];

        if (isGoalEvent(before)) v.score[before.side === "home" ? 0 : 1]++;
    }

    for (let i = 0; i < v.plays.length; i++) {
        if (v.plays[i].m >= start - 1e-9) {
            v.pl = i;
            break;
        }
    }

    for (const side of ["home", "away"]) {
        for (const dot of v.teams[side]) {
            dot.px = dot.bx;
            dot.py = dot.by;
            dot.vx = 0;
            dot.vy = 0;
            dot.cue = null;
            dot.st = null;
        }
    }

    $("vw-feed").innerHTML = "";
    $("vw-goal").classList.add("hidden");
    $("vw-replay").textContent = "Repetición " + (pos + 1) + "/" + v.replay.goals.length + " · cámara lenta";
    viewerScore();
    viewerClock(Math.floor(start) + "'");
}

function viewerReplayStart() {
    const v = viewer;

    if (!v || !v.ended || v.replay) return;

    const goals = viewerGoalIndexes(v);

    if (!goals.length) return;

    v.replay = {goals: goals, pos: 0, goal: goals[0]};
    v.ended = false;
    v.stage = "play";
    v.speed = VIEWER_REPLAY_SPEED;
    v.last = null;
    v.kicks = {home: [], away: []};
    v.penNow = [0, 0];

    $("vw-end").classList.add("hidden");
    $("vw-shoot").classList.add("hidden");
    $("vw-pen").classList.add("hidden");
    $("vw-replay").classList.remove("hidden");
    $("viewer-box").classList.remove("is-done");
    $("viewer-box").classList.add("is-replay");
    $("vw-close").classList.add("hidden");
    $("vw-skip").textContent = "Saltar repetición";
    $("vw-skip").classList.remove("hidden");
    $("vw-skip").focus();

    viewerReplayJump(0);

    v.raf = requestAnimationFrame(viewerTick);
}

// Cuando el gol de la repetición ya se vio, sigue el próximo (o termina)
function viewerReplayStep() {
    const v = viewer;
    const next = v.replay.pos + 1;

    if (next >= v.replay.goals.length) {
        viewerFinish();
        return;
    }

    viewerReplayJump(next);
}

function viewerFinish() {
    const v = viewer;

    if (!v || v.ended) return;

    if (v.stage === "decide" || v.stage === "penalty") return;

    if (v.replay) {
        v.replay = null;
        v.speed = 1;
        $("vw-replay").classList.add("hidden");
        $("viewer-box").classList.remove("is-replay");
        viewerReleaseRun();
    }

    v.ended = true;
    cancelAnimationFrame(v.raf);
    v.stage = "done";
    v.score = [v.match.home_goals, v.match.away_goals];
    v.pk = v.penalties.length;
    v.kicks = {home: [], away: []};

    for (const kick of v.penalties) v.kicks[kick.side].push(kick);

    const info = matchSummaryInfo(v.match);

    $("vw-clock").textContent = "FIN";
    viewerScore();
    $("vw-goal").classList.add("hidden");

    const feed = $("vw-feed");

    feed.innerHTML = "";

    for (const event of v.events.concat(v.penalties)) feed.prepend(commentaryItem(event));

    if (v.penalties.length) {
        viewerShootHtml();
        $("vw-shoot").classList.remove("hidden");
    }

    $("vw-end").innerHTML =
        '<div class="vw-result ' + v.match.result + '">' + esc(info.headline) + "</div>" +
        '<div class="vw-reward">' + esc(info.reward) + "</div>" +
        viewerScorersHtml(v) + viewerStatsHtml(v) +
        (viewerGoalIndexes(v).length
            ? '<button class="vw-btn vw-replay-btn" data-vw="replay">&#9654; Repetición de goles</button>'
            : "");

    $("vw-end").classList.remove("hidden");
    $("viewer-box").classList.add("is-done");
    $("vw-speed").classList.add("hidden");
    $("vw-skip").classList.add("hidden");
    $("vw-close").classList.remove("hidden");
    $("vw-close").focus();
}

function setViewerSpeed(value) {
    if (!viewer) return;

    viewer.speed = value;

    for (const button of $("vw-speed").querySelectorAll("[data-speed]")) {
        button.classList.toggle("active", parseInt(button.dataset.speed, 10) === value);
    }
}

function openViewer(tl, match, paused) {
    const built = viewerBuild(tl, match);

    built.decide = !!paused && paused.phase === "halftime";
    built.manualPens = !!paused && paused.phase === "shootout";

    viewer = built;

    $("vw-pause").classList.add("hidden");

    $("vw-comp").textContent = viewerCompLabel(match);
    $("vw-classic").classList.toggle("hidden", !match.classic);
    $("vw-home").innerHTML = sideHtml(tl.home.name, 36, "vw");
    $("vw-away").innerHTML = sideHtml(tl.away.name, 36, "vw");
    $("vw-score").textContent = "0 : 0";
    $("vw-clock").textContent = "0'";
    $("vw-pen").classList.add("hidden");
    $("vw-goal").classList.add("hidden");
    $("vw-shoot").classList.add("hidden");
    $("vw-end").classList.add("hidden");
    $("vw-feed").innerHTML = "";
    $("vw-speed").classList.remove("hidden");
    $("vw-skip").classList.remove("hidden");
    $("vw-skip").textContent = "Saltar al final";
    $("vw-replay").classList.add("hidden");
    $("vw-close").classList.add("hidden");
    $("viewer-box").classList.remove("is-done", "is-replay");
    $("viewer-box").classList.toggle("is-static", built.static);
    $("viewer-modal").classList.remove("hidden");

    setViewerSpeed(1);

    built.clock = "0'";
    built.raf = requestAnimationFrame(viewerTick);
    $("vw-skip").focus();
}

// Cierra el visor. Con apply muestra el partido en la pestaña y aplica
// lo que llegó mientras tanto; sin apply (reinicio de partida) lo descarta.
function closeViewer(apply) {
    const v = viewer;

    viewer = null;
    watching = false;

    $("viewer-modal").classList.add("hidden");

    const game = pendingGame;

    pendingGame = null;

    if (!v) return;

    cancelAnimationFrame(v.raf);

    if (!apply) {
        revealing = false;
        return;
    }

    revealKey = matchKey(v.match);
    clearReveal();
    $("commentary").innerHTML = "";
    showFinishedMatch(v.match);

    if (game) {
        actionFlag = true;
        updateGame(game);
        actionFlag = false;
    }

    loadGame();
}

function setMatchMode(mode) {
    matchMode = mode === "sim" ? "sim" : "watch";
    storeSet("potrero-match-mode", matchMode);

    for (const button of document.querySelectorAll("#match-mode [data-mode]")) {
        const on = button.dataset.mode === matchMode;

        button.classList.toggle("active", on);
        button.setAttribute("aria-pressed", on ? "true" : "false");
    }

    if (G) renderCooldown();

    renderHalftimeToggle();
}

function playVerb() {
    return matchMode === "watch" ? "Ver" : "Simular";
}

async function playMatch(url, extra) {
    if (matchMode !== "watch") {
        instantNext = true;

        try {
            await post(url, extra || {}, true);
        } finally {
            instantNext = false;
        }

        return;
    }

    watchPending = true;
    pendingGame = null;
    setBusy(true);

    let data = null;

    try {
        const response = await fetch(url, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(Object.assign(
                {watch: true}, G && G.halftime_decide ? {halftime: true} : {}, extra || {}
            ))
        });

        data = await response.json();
    } catch (error) {
        console.error(error);
        watchPending = false;
        pendingGame = null;
        toast("No se pudo conectar con el servidor.", "error");
        setBusy(false);
        return;
    }

    let opened = false;

    const paused = data.game ? data.game.pending_match : null;

    if (data.success && data.timeline && data.game && (paused || data.game.last_match)) {
        pendingGame = data.game;
        watching = true;
        watchPending = false;
        revealing = true;

        try {
            openViewer(data.timeline, paused ? paused.match : data.game.last_match, paused);
            opened = true;
        } catch (error) {
            console.error(error);
            viewer = null;
            watching = false;
            revealing = false;
            pendingGame = null;
            $("viewer-modal").classList.add("hidden");
        }
    }

    if (!opened) {
        watchPending = false;
        pendingGame = null;

        if (data.game) {
            actionFlag = true;
            instantNext = data.success !== false;
            updateGame(data.game);
            instantNext = false;
            actionFlag = false;
        }

        if (data.message && data.success === false) toast(data.message, "error");
    }

    setBusy(false);
}

// =========================================================
// V44: ENTRETIEMPO, PENALES A MANO E INCIDENCIAS
// =========================================================

let decide = null;
let decideKey = "";
let penPick = {shot: null, dive: null};

function liveGame() {
    return (watching || watchPending) && pendingGame ? pendingGame : G;
}

function pausedMatch() {
    const g = liveGame();

    return g ? g.pending_match : null;
}

function pauseKey(pend) {
    return pend.phase + "|" + pend.label + "|" + pend.match.home + "|" + pend.match.away;
}

function pauseOption(value, label, selected, disabled) {
    return '<option value="' + value + '"' + (selected ? " selected" : "") + (disabled ? " disabled" : "") + ">" + esc(label) + "</option>";
}

function pauseSubRow(g, row, index) {
    const used = decide.subs.reduce((all, item) => all.concat([item.out, item.in]), []);
    const out = g.players.find(p => p.id === row.out) || null;
    let outs = pauseOption("", "Sale…", row.out === null, false);

    for (const p of g.players) {
        const taken = used.includes(p.id) && p.id !== row.out;

        outs += pauseOption(p.id, p.name + " (" + p.position + " " + Math.round(p.overall) + ")", p.id === row.out, taken);
    }

    let ins = pauseOption("", "Entra…", row.in === null, false);

    for (const b of g.bench) {
        const fits = !out || b.position === out.position || b.position2 === out.position;
        const taken = used.includes(b.id) && b.id !== row.in;

        if (!fits) continue;

        ins += pauseOption(b.id, b.name + " (" + b.position + " " + Math.round(b.overall) + ")" +
            (b.unavailable ? " · no disponible" : ""), b.id === row.in, taken || b.unavailable);
    }

    return (
        '<div class="pz-row">' +
            '<select class="pz-select" data-pz="out" data-i="' + index + '" aria-label="Sale">' + outs + "</select>" +
            '<span class="pz-arrow">→</span>' +
            '<select class="pz-select" data-pz="in" data-i="' + index + '" aria-label="Entra">' + ins + "</select>" +
            '<button type="button" class="pz-x" data-pz="drop" data-i="' + index + '" aria-label="Sacar cambio">×</button>' +
        "</div>"
    );
}

function pauseHalftimeHtml(g, pend) {
    const tactics = g.tactics;
    const match = pend.match;
    const mine = match.player_is_home ? match.home_goals : match.away_goals;
    const theirs = match.player_is_home ? match.away_goals : match.home_goals;
    const rival = match.player_is_home ? match.away : match.home;
    const formationChanged = decide.formation !== tactics.formation;
    let styles = "";
    let formations = "";

    for (const s of tactics.styles) styles += pauseOption(s.key, s.name, s.key === decide.style, false);

    for (const f of tactics.formations) {
        formations += pauseOption(f.key, f.key + (f.available ? "" : " (falta " + f.missing + ")"), f.key === decide.formation, !f.available);
    }

    let subs = "";

    if (formationChanged) {
        subs = '<p class="pz-note">Con otra formación no se hacen cambios: elegí una cosa o la otra.</p>';
    } else {
        decide.subs.forEach((row, index) => { subs += pauseSubRow(g, row, index); });

        if (decide.subs.length < pend.max_subs) {
            subs += '<button type="button" class="pz-add" data-pz="add">+ Agregar cambio (' +
                decide.subs.length + "/" + pend.max_subs + ")</button>";
        }
    }

    return (
        '<div class="pz-head"><b>Entretiempo</b><span class="pz-score">' + mine + " - " + theirs + " vs " + esc(rival) + "</span></div>" +
        '<div class="pz-grid">' +
            '<label class="pz-field"><span>Estilo</span><select class="pz-select" data-pz="style">' + styles + "</select></label>" +
            '<label class="pz-field"><span>Formación</span><select class="pz-select" data-pz="formation">' + formations + "</select></label>" +
        "</div>" +
        '<div class="pz-subs">' + subs + "</div>" +
        '<button type="button" class="vw-btn pz-go" data-pz="resume">Seguir</button>' +
        '<p class="pz-note">Si no elegís nada, el partido sigue solo en ' + Math.round(pend.timeout / 60) + " minutos.</p>"
    );
}

function pauseSideButtons(name, current) {
    const labels = {L: "Izquierda", C: "Centro", R: "Derecha"};
    let html = "";

    for (const side of ["L", "C", "R"]) {
        html += '<button type="button" class="pz-pick' + (current === side ? " active" : "") + '" data-pz="' + name +
            '" data-side="' + side + '" aria-pressed="' + (current === side ? "true" : "false") + '">' + labels[side] + "</button>";
    }

    return html;
}

function pausePenaltyHtml(pend) {
    const so = pend.shootout;
    const match = pend.match;
    const mineHome = match.player_is_home;
    const mine = mineHome ? so.home : so.away;
    const theirs = mineHome ? so.away : so.home;
    const total = Math.max(so.kicks, so.pairs + 1);
    const sudden = so.pairs >= so.kicks;
    const ready = penPick.shot && penPick.dive;

    return (
        '<div class="pz-head"><b>' + (sudden ? "Muerte súbita" : "Penal " + Math.min(so.pairs + 1, total) + " de " + so.kicks) + "</b>" +
            '<span class="pz-score">' + mine + " - " + theirs + "</span></div>" +
        '<div class="pz-label">Tu pateador: ¿hacia dónde tira?</div>' +
        '<div class="pz-picks" role="group" aria-label="Tu tiro">' + pauseSideButtons("shot", penPick.shot) + "</div>" +
        '<div class="pz-label">Tu arquero: ¿hacia dónde se tira?</div>' +
        '<div class="pz-picks" role="group" aria-label="Tu arquero">' + pauseSideButtons("dive", penPick.dive) + "</div>" +
        '<button type="button" class="vw-btn pz-go" data-pz="kick"' + (ready ? "" : " disabled") + ">Patear</button>" +
        '<p class="pz-note">Si el arquero rival se tira para el mismo lado, el tiro casi seguro se ataja. Lo mismo te pasa a vos.</p>'
    );
}

function pauseHtml(g, pend) {
    return pend.phase === "halftime" ? pauseHalftimeHtml(g, pend) : pausePenaltyHtml(pend);
}

function pauseHost() {
    return viewer && !viewer.ended ? $("vw-pause") : $("pending-panel");
}

function renderPausePanel() {
    const page = $("pending-panel");
    const inViewer = $("vw-pause");
    const g = liveGame();
    const pend = g ? g.pending_match : null;
    const host = pauseHost();
    const other = host === page ? inViewer : page;

    other.classList.add("hidden");
    document.body.classList.toggle("has-pending", !!(G && G.pending_match));

    // La pausa del visor solo se muestra en la decisión; el resto del partido corre
    const showable = pend && (host === page ? !viewer && !watchPending
        : viewer.stage === "decide" || viewer.stage === "penalty");

    if (!showable) {
        host.classList.add("hidden");
        return;
    }

    if (decideKey !== pauseKey(pend) || !decide) {
        decideKey = pauseKey(pend);
        decide = {style: g.tactics.style, formation: g.tactics.formation, subs: []};
        penPick = {shot: null, dive: null};
    }

    host.className = (host === page ? "pause-panel" : "vw-pause") + " pz-" + pend.phase;
    host.innerHTML = '<div class="pz-label-top">' + esc(pend.label) + "</div>" + pauseHtml(g, pend);
}

function pauseHandle(data) {
    if (!data || data.success === false) return;

    const v = viewer;

    if (v && !v.ended) {
        const paused = data.game ? data.game.pending_match : null;

        if (paused && data.timeline) {
            viewerContinue(data.timeline, paused.match, paused.phase === "shootout");
        } else if (!paused && data.timeline && data.game.last_match) {
            viewerContinue(data.timeline, data.game.last_match, false);
        } else if (!paused && data.game && data.game.last_match) {
            v.match = data.game.last_match;
            v.stage = "play";
            viewerFinish();
        }

        return;
    }

    renderPausePanel();
}

async function pauseSend(url, body) {
    instantNext = !viewer;

    let data = null;

    try {
        data = await post(url, body, true);
    } finally {
        instantNext = false;
    }

    pauseHandle(data);
}

function pauseSubsBody() {
    const subs = [];

    for (const row of decide.subs) {
        if (row.out !== null && row.in !== null) subs.push({out: row.out, in: row.in});
    }

    return subs;
}

function pauseChange(event) {
    const el = event.target.closest("[data-pz]");

    if (!el || !decide) return;

    const kind = el.dataset.pz;
    const index = parseInt(el.dataset.i, 10);
    const value = el.value === "" ? null : parseInt(el.value, 10);

    if (kind === "style") decide.style = el.value;
    else if (kind === "formation") decide.formation = el.value;
    else if (kind === "out") {
        decide.subs[index].out = value;
        decide.subs[index].in = null;
    } else if (kind === "in") decide.subs[index].in = value;
    else return;

    renderPausePanel();
}

function pauseClick(event) {
    const el = event.target.closest("[data-pz]");

    if (!el || el.tagName === "SELECT" || !decide) return;

    const kind = el.dataset.pz;
    const g = liveGame();
    const pend = pausedMatch();

    if (!pend) return;

    if (kind === "add") {
        decide.subs.push({out: null, in: null});
        renderPausePanel();
    } else if (kind === "drop") {
        decide.subs.splice(parseInt(el.dataset.i, 10), 1);
        renderPausePanel();
    } else if (kind === "shot" || kind === "dive") {
        penPick[kind] = el.dataset.side;
        renderPausePanel();
    } else if (kind === "resume") {
        const body = {};

        if (decide.style !== g.tactics.style) body.style = decide.style;
        if (decide.formation !== g.tactics.formation) body.formation = decide.formation;
        else if (pauseSubsBody().length) body.subs = pauseSubsBody();

        el.disabled = true;
        pauseSend("api/match/resume", body).then(renderPausePanel);
    } else if (kind === "kick" && penPick.shot && penPick.dive) {
        const pick = penPick;

        penPick = {shot: null, dive: null};
        el.disabled = true;
        pauseSend("api/match/penalty", {shot: pick.shot, dive: pick.dive}).then(renderPausePanel);
    }
}

// ---- visor: entretiempo y penales a mano ----

function viewerStartDecision() {
    const v = viewer;

    v.stage = "decide";
    v.t = 45;
    v.half = true;
    v.cardOn = false;
    v.scorer = null;

    viewerReleaseRun();
    viewerClock("ET");

    $("vw-skip").classList.add("hidden");
    $("vw-goal").classList.add("hidden");

    decideKey = "";
    renderPausePanel();
}

function viewerStartPenalties() {
    const v = viewer;

    viewerReleaseRun();

    v.stage = "penalty";
    v.cardOn = false;
    v.scorer = null;
    v.kicks = {home: [], away: []};
    v.penalties = [];
    v.penNow = [0, 0];

    viewerClock("PEN");
    viewerShootHtml();
    $("vw-shoot").classList.remove("hidden");
    $("vw-skip").classList.add("hidden");
    $("vw-goal").classList.add("hidden");
    viewerScore();

    decideKey = "";
    renderPausePanel();
}

// Sigue con la línea de tiempo completa (después del entretiempo o de una tanda)
function viewerContinue(tl, match, manualPens) {
    const v = viewer;

    if (v.stage === "penalty") {
        viewerPenaltyUpdate(tl, match, manualPens);
        return;
    }

    viewerReleaseRun();

    v.tl = tl;
    v.match = match;
    v.plays = tl.plays || [];
    v.evPlay = viewerEventPlays(v.plays);
    v.events = tl.events;
    v.phases = tl.phases;
    v.penalties = tl.penalties || [];
    v.decide = false;
    v.manualPens = manualPens;
    v.stage = "play";
    v.half = false;
    v.pause = 0;
    v.t = 45;
    v.pl = 0;
    v.pi = -1;
    v.evIdx = 0;

    while (v.pl < v.plays.length && v.plays[v.pl].m <= 45) v.pl++;
    while (v.pi + 1 < v.phases.length && v.phases[v.pi + 1].m <= 45) v.pi++;

    const half = v.events.findIndex(e => e.kind === "halftime");

    v.evIdx = half < 0 ? v.events.length : half + 1;

    $("vw-pause").classList.add("hidden");
    $("vw-skip").classList.remove("hidden");
    viewerClock("46'");
}

function viewerPenaltyUpdate(tl, match, manualPens) {
    const v = viewer;
    const g = liveGame();
    const pend = g ? g.pending_match : null;

    if (manualPens && pend && pend.shootout) {
        const events = pend.shootout.events;
        const seen = v.kicks.home.length + v.kicks.away.length;

        for (const kick of events.slice(seen)) {
            v.kicks[kick.side].push(kick);
            v.penNow = [kick.home, kick.away];
            viewerPush(kick);
        }

        v.penalties = events.slice();
        viewerShootHtml();
        viewerScore();
        renderPausePanel();
        return;
    }

    v.match = match;
    v.penalties = tl.penalties || [];
    v.manualPens = false;
    v.stage = "pens";
    $("vw-pause").classList.add("hidden");
    viewerFinish();
}

// Saltar al final: en el primer tiempo con decisión, hasta el entretiempo
function viewerSkip() {
    const v = viewer;

    if (!v || v.ended) return;

    if (v.replay) {
        viewerFinish();
        return;
    }

    if (v.stage === "decide" || v.stage === "penalty") return;

    if (v.decide) {
        while (v.evIdx < v.events.length) {
            const event = v.events[v.evIdx++];

            viewerPush(event);

            if (isGoalEvent(event)) v.score[event.side === "home" ? 0 : 1]++;

            if (event.kind === "halftime") break;
        }

        viewerScore();
        viewerStartDecision();
        return;
    }

    if (v.manualPens) {
        v.score = [v.match.home_goals, v.match.away_goals];
        viewerScore();
        viewerEndRegular();
        return;
    }

    viewerFinish();
}

function viewerIncident(event) {
    const v = viewer;
    const red = event.kind === "red";
    const team = v.teams[event.side];
    let dot = null;

    if (event.scorer_id !== null && event.scorer_id !== undefined) {
        dot = team.find(item => item.person.id === event.scorer_id) || null;
    }

    if (!dot) dot = team[1 + crestHash(event.scorer || String(event.minute)) % (team.length - 1)];

    if (dot && dot.el) dot.el.classList.add(red ? "is-red" : "is-hurt");

    v.pause = 1300;
    viewerBanner(red ? "ROJA · " + event.minute + "'" : "LESIÓN · " + event.minute + "'");
}

function setHalftimeSetting(enabled) {
    post("api/settings/halftime", {enabled: enabled}, true);
}

function renderHalftimeToggle() {
    const box = $("halftime-toggle");

    if (!box) return;

    box.classList.toggle("hidden", matchMode !== "watch");
    $("halftime-check").checked = !!(G && G.halftime_decide);
}


// =========================================================
// LIGA
// =========================================================

function trophyMark() {
    return (
        '<svg class="pos-trophy" viewBox="0 0 16 16" width="12" height="12" aria-hidden="true">' +
        '<path d="M4 2h8v4c0 2.5-1.8 4-4 4S4 8.5 4 6zM4 3H1.5c0 2.2 1 3.4 2.8 3.8M12 3h2.5c0 2.2-1 3.4-2.8 3.8M7 10h2v2H7zM5 13h6v1.5H5z"/>' +
        "</svg>"
    );
}

function clubLifeHtml() {
    const fans = G.fans;
    const board = G.board;
    let html = "";

    if (fans && fans.enabled) {
        const tip = "Hinchada " + fans.value + "/100. Estadio " + (fans.income_pct >= 0 ? "+" : "") +
            String(fans.income_pct).replace(".", ",") + "% de ingresos; de local " +
            (fans.attack_pct >= 0 ? "+" : "") + String(fans.attack_pct).replace(".", ",") + "% de ataque.";

        html +=
            '<div class="life-item fans-meter" title="' + tip + '">' +
                '<span class="life-label">Hinchada</span>' +
                '<div class="progress"><div class="progress-fill fans-fill" style="transform:scaleX(' + (fans.value / 100) + ')"></div></div>' +
                '<span class="life-value">' + esc(fans.label) + " · " + fans.value + "</span>" +
            "</div>";
    }

    if (board) {
        let state = "";

        if (board.met === true) state = " met";
        else if (board.met === false) state = " missed";
        else if (board.position !== null && board.position !== undefined) state = board.on_track ? " on" : " off";

        html +=
            '<div class="life-item board-goal' + state + '" title="Si terminás en el puesto ' + board.target +
                " o mejor, la directiva te da " + money(board.reward) + ". Si no, te descuenta el " +
                board.penalty_pct + '% del premio de la temporada.">' +
                '<span class="life-label">Directiva</span>' +
                '<span class="life-value">Puesto ' + board.target + " o mejor" +
                    (board.position ? " · hoy " + board.position + "°" : "") +
                    " · +" + money(board.reward) + "</span>" +
            "</div>";
    }

    return html;
}

function rivalBoostMark(name) {
    const boosted = G.rivals && G.rivals.boosted ? G.rivals.boosted.find(r => r.name === name) : null;

    if (!boosted) return "";

    return ' <span class="boost-mark" title="Se reforzó con fichajes: +' + boosted.boost_pct +
        '% de fuerza">▲ +' + boosted.boost_pct + "%</span>";
}

function renderLeague() {
    const league = G.league;

    setHtml($("club-life"), clubLifeHtml());

    $("league-progress").textContent =
        "Fecha " + league.round + " de " + league.total_rounds;
    $("league-bar").style.transform =
        "scaleX(" + (league.total_rounds ? league.round / league.total_rounds : 0) + ")";

    const total = league.standings.length;
    let html = "";

    for (const row of league.standings) {

        const classes = [];
        if (row.is_player) classes.push("me");
        if (row.pos <= 2 && G.division > 1) classes.push("zone-up");
        if (row.pos > total - 2 && G.division < G.lowest_division) classes.push("zone-down");
        if (row.pos === 1) classes.push("leader");

        let form = "";
        for (const letter of (row.form || [])) {
            form += '<i class="form-pip ' + letter.toLowerCase() + '" title="' +
                (FORM_LABELS[letter] || "") + '"><b>' + letter + "</b></i>";
        }

        html +=
            '<tr class="team-click ' + classes.join(" ") + '"' + teamAttrs(row.id) + ">" +
            "<td>" + (row.pos === 1 ? trophyMark() : "") + row.pos + "</td>" +
            '<td class="left"><span class="team-cell">' +
                crestSvg(row.name, 22, row.is_player, "lg") +
                "<span>" + esc(row.name) + "</span>" +
                (row.classic
                    ? '<span class="classic-mark" title="Tu clásico: ' + classicPays().toLowerCase() + '">' + CLASSIC_FLAME + "</span>"
                    : "") +
                countryFlagHtml(row.name) + rivalBoostMark(row.name) + "</span></td>" +
            "<td>" + row.pj + '</td><td class="hide-sm">' + row.g + '</td><td class="hide-sm">' + row.e +
            '</td><td class="hide-sm">' + row.p + '</td><td class="hide-sm">' + row.gf +
            '</td><td class="hide-sm">' + row.gc + "</td><td>" + row.dg +
            "</td><td><b>" + row.pts + '</b></td><td class="hide-sm">' + row.strength +
            '</td><td><span class="form">' + form + "</span></td></tr>";
    }

    setHtml($("standings"), html);

    renderClassicCard();
    renderScorers();
    renderSeasonEnd();
    renderCupView();
    renderTrophies();
    renderLeagueView();
}

function classicResult(item) {
    let mine = item.mine;
    let theirs = item.theirs;

    if (mine === theirs && item.penalties) {
        mine = item.penalties[0];
        theirs = item.penalties[1];
    }

    if (mine > theirs) return "G";
    if (mine < theirs) return "P";
    return "E";
}

function renderClassicCard() {
    const card = $("classic-card");
    const classic = G.classic;

    if (!classic) {
        card.classList.add("hidden");
        return;
    }

    card.classList.remove("hidden");

    let recent = "";

    for (const item of classic.history.slice(-5).reverse()) {
        const letter = classicResult(item);
        recent +=
            '<li class="cl-res ' + letter.toLowerCase() + '">' +
            "<b>" + letter + "</b> " + item.mine + "-" + item.theirs +
            (item.penalties ? " (pen " + item.penalties[0] + "-" + item.penalties[1] + ")" : "") +
            " · " + esc(item.label) + " · T" + item.season + "</li>";
    }

    setHtml(card,
        '<h3 class="section-title">Tu clásico: ' + esc(classic.name) + "</h3>" +
        '<div class="classic-body">' +
            crestSvg(classic.name, 44, false, "cl") +
            '<div class="classic-stats">' +
                "<span><b>" + classic.played + "</b>PJ</span>" +
                "<span><b>" + classic.won + "</b>G</span>" +
                "<span><b>" + classic.drawn + "</b>E</span>" +
                "<span><b>" + classic.lost + "</b>P</span>" +
                "<span><b>" + classic.gf + " - " + classic.gc + "</b>Goles</span>" +
            "</div>" +
        "</div>" +
        (recent
            ? '<ul class="classic-history">' + recent + "</ul>"
            : '<p class="note">Todavía no se enfrentaron esta vez. ' + classicPays() + ".</p>"));
}

function renderScorers() {
    const data = G.league.scorers;

    function rowHtml(row) {
        return (
            '<li class="sc-row' + (row.mine ? " me" : "") + '">' +
            "<span>" + row.pos + "</span>" +
            crestSvg(row.club, 22, row.mine, "sc") +
            faceHtml(row, 28, clubColors(row.club), "sc-face") +
            '<span class="sc-who"><em>' + playerFlagHtml(row.country) + esc(row.name) + "</em><small><span class=\"sc-club\">" + esc(row.club) + "</span>" + countryFlagHtml(row.club, 14, 10) + "</small></span>" +
            "<b>" + row.goals + "</b></li>"
        );
    }

    if (!data.top.length) {
        setHtml($("lg-scorers"), '<p class="empty">Todavía no hubo goles esta temporada.</p>');
        return;
    }

    let html = '<ul class="scorer-list">';

    for (const row of data.top) html += rowHtml(row);

    if (data.mine_best) {
        html += '<li class="sc-sep">Tu mejor goleador</li>' + rowHtml(data.mine_best);
    }

    html += "</ul>";

    setHtml($("lg-scorers"), html);
}

function hallYears(entry) {
    if (entry.from_season === null || entry.from_season === undefined) {
        return "hasta T" + entry.to_season;
    }

    return "T" + entry.from_season + "–" + "T" + entry.to_season;
}

// ---- V41: DT leyenda ----

function coachIsEntry(entry) {
    const coach = G.legend_coach.coach;

    return !!coach && coach.name === entry.name && coach.position === entry.position;
}

function coachPanelHtml() {
    const info = G.legend_coach;
    const coach = info.coach;
    const line = coach ? coach.position : "";

    let state;

    if (coach) {
        state = '<b>' + esc(coach.name) + "</b> dirige la línea " + line + ": +" + pctText(info.bonus_pct) +
            "% a sus estadísticas (≈ +" + pctText(info.offense_pct) + "% ataque, +" + pctText(info.defense_pct) +
            "% defensa del equipo). " + (info.can_change ? "Podés cambiarlo." : "Se puede cambiar desde la próxima temporada.");
    } else {
        state = "Todavía no tenés DT leyenda.";
    }

    return (
        '<div class="coach-panel' + (coach ? " on" : "") + '">' +
            "<h4>DT leyenda</h4>" +
            "<p>" + state + "</p>" +
            '<p class="note">Contratá a una gloria del Salón como DT de una línea: sube un ' + pctText(info.bonus_pct) +
            "% las estadísticas de esa línea. Cuesta " + info.cost + " de Gloria (tenés " + info.gloria +
            ") y se cambia una vez por temporada.</p>" +
        "</div>"
    );
}

function coachButtonHtml(entry, index) {
    const info = G.legend_coach;

    if (coachIsEntry(entry)) {
        return '<div class="hall-coach"><span class="meta-chip on">Es tu DT · ' + entry.position + "</span></div>";
    }

    let reason = "";

    if (!info.can_change) reason = "Ya cambiaste de DT esta temporada";
    else if (!info.can_afford) reason = "Te falta Gloria (" + info.cost + ")";

    return (
        '<div class="hall-coach"><button class="btn-ghost coach-btn" data-action="hire-coach" data-index="' + index + '"' +
            (reason || busy ? " disabled" : "") + (reason ? ' title="' + reason + '"' : "") + ">" +
            "Contratar de DT · " + info.cost + " Gloria</button>" +
            (reason ? '<small class="hall-coach-note">' + reason + "</small>" : "") + "</div>"
    );
}

function renderHall() {
    if (!G.hall_of_fame.length) {
        setHtml($("lg-hall"), '<p class="empty">' + HALL_EMPTY_TEXT + "</p>");
        return;
    }

    let html = coachPanelHtml() + '<div class="hall-grid">';

    G.hall_of_fame.forEach((entry, index) => {
        html +=
            '<article class="hall-card rarity-' + entry.rarity + '">' +
                '<div class="hall-head">' +
                    faceHtml(entry, 52, myColors(), "hall-face") +
                    '<h4 class="hall-name">' + playerFlagHtml(entry.country, 16, 11) + esc(entry.name) + "</h4>" +
                    '<span class="card-pos">' + entry.position + "</span>" +
                "</div>" +
                '<div class="hall-sub"><span class="rarity-tag">' + esc(entry.rarity_name) + "</span> " +
                    (entry.trait ? traitChip({
                        trait: entry.trait, trait_name: entry.trait_name, trait_desc: ""
                    }) + " " : "") +
                    '<span class="hall-years">' + hallYears(entry) + " · " + entry.age + " años</span></div>" +
                '<div class="hall-stats">' +
                    "<span><b>" + entry.matches + "</b>PJ</span>" +
                    "<span><b>" + entry.goals + "</b>Goles</span>" +
                    "<span><b>" + entry.titles + "</b>Títulos</span>" +
                    "<span><b>" + entry.awards + "</b>Premios</span>" +
                "</div>" +
                '<div class="hall-score">Puntaje <b>' + entry.score + "</b></div>" +
                coachButtonHtml(entry, index) +
            "</article>";
    });

    html += "</div>";

    setHtml($("lg-hall"), html);
}

// ---- V40: Historia del club (récords, goleadores de siempre y temporadas) ----

function recordTileHtml(label, match, empty) {
    let body = '<span class="rec-empty">' + empty + "</span>";

    if (match) {
        body =
            '<b class="rec-score">' + match.mine + "-" + match.theirs + "</b>" +
            '<span class="rec-sub">vs ' + esc(match.rival) + "</span>" +
            '<span class="rec-sub">T' + match.season + " · " + esc(match.competition) + " · " + (match.home ? "local" : "visitante") + "</span>";
    }

    return '<div class="rec-tile"><small>' + label + "</small>" + body + "</div>";
}

function historyPeopleHtml(rows, empty, byMatches) {
    if (!rows.length) return '<p class="empty">' + empty + "</p>";

    let html = '<ul class="rec-list">';

    rows.forEach((row, index) => {
        html +=
            "<li>" +
                '<span class="rec-pos">' + (index + 1) + "</span>" +
                faceHtml({name: row.name, country_region: row.country_region}, 28, myColors(), "inline-face") +
                '<span class="rec-name">' + playerFlagHtml(row.country, 14, 10) + esc(row.name) +
                    (row.active ? "" : ' <em class="rec-tag">leyenda</em>') + "</span>" +
                (byMatches
                    ? '<b class="mono">' + row.matches + " PJ</b>" + '<small class="mono">' + row.goals + " goles</small>"
                    : '<b class="mono">' + row.goals + (row.goals === 1 ? " gol" : " goles") + "</b>" +
                      '<small class="mono">' + row.matches + " PJ</small>") +
            "</li>";
    });

    return html + "</ul>";
}

function historySeasonHtml(row) {
    let badges = "";

    if (row.league) badges += '<span class="his-badge gold">Liga</span>';
    if (row.cup) badges += '<span class="his-badge">Copa</span>';
    if (row.confines) badges += '<span class="his-badge">Confines</span>';

    for (const kind of row.tournaments || []) {
        badges += '<span class="his-badge">' + esc(tournamentName(kind)) + "</span>";
    }

    return (
        '<li class="his-row' + (row.league ? " title" : "") + '">' +
            '<span class="his-season">T' + row.season + "</span>" +
            '<span class="his-main"><b>' + esc(row.division_name) + " · " + row.position + ".º</b>" +
                '<small>' + row.points + " pts · GF " + row.gf + " / GC " + row.ga +
                (row.scorer ? " · " + esc(row.scorer) + " (" + row.scorer_goals + ")" : "") + "</small></span>" +
            '<span class="his-badges">' + badges + "</span>" +
        "</li>"
    );
}

function renderHistory() {
    const data = G.records;
    const totals = data.totals;
    const tiles = [
        ["PJ", totals.matches], ["G", totals.wins], ["E", totals.draws], ["P", totals.losses],
        ["GF", totals.goals_for], ["GC", totals.goals_against]
    ];
    let html = '<div class="rec-totals">';

    for (const [label, value] of tiles) html += "<span><b>" + value.toLocaleString("es-AR") + "</b>" + label + "</span>";

    html +=
        "</div>" +
        '<div class="rec-grid">' +
            recordTileHtml("Mayor goleada", data.biggest_win, "Todavía no hubo goleadas") +
            recordTileHtml("Peor derrota", data.worst_loss, "Sin derrotas, por ahora") +
            recordTileHtml("Más goles en un partido", data.top_score_match, "Sin goles todavía") +
            '<div class="rec-tile"><small>Mejor racha</small>' +
                '<b class="rec-score">' + data.best_streak + "</b>" +
                '<span class="rec-sub">victorias seguidas</span>' +
                '<span class="rec-sub">Ahora: ' + data.streak + "</span></div>" +
        "</div>" +
        '<h3 class="his-title">Goleadores de siempre</h3>' +
        historyPeopleHtml(data.scorers, "Todavía no hay goleadores en la historia del club.") +
        '<h3 class="his-title">Más partidos</h3>' +
        historyPeopleHtml(data.appearances, "Todavía no jugó nadie.", true) +
        '<h3 class="his-title">Temporadas</h3>';

    if (!data.seasons.length) {
        html += '<p class="empty">Cuando termine la primera temporada vas a ver acá cómo te fue.</p>';
    } else {
        html += '<ul class="his-list">';

        for (const row of data.seasons) html += historySeasonHtml(row);

        html += "</ul>";
    }

    setHtml($("lg-history"), html);
}

function renderLeagueView() {
    renderHall();
    renderHistory();

    for (const name of ["table", "scorers", "cup", "trophies", "hall", "history"]) {
        $("lg-" + name).classList.toggle("hidden", name !== leagueView);
    }

    document.querySelectorAll("#league-switch .lg-btn").forEach(button => {
        button.classList.toggle("active", button.dataset.lview === leagueView);
    });
}

function boardResultHtml(result) {
    const board = result.board;

    if (!board) return "";

    return board.met
        ? '<p class="board-result met">La directiva está contenta: pediste el puesto ' + board.target +
          " o mejor y lo lograste. Bono: +" + money(board.bonus) + ".</p>"
        : '<p class="board-result missed">La directiva pedía el puesto ' + board.target +
          " o mejor. Te descontó " + money(board.cut) + " del premio.</p>";
}

function contractsPanelHtml() {
    const info = G.contracts;

    if (!info || !info.enabled || !info.expiring.length) return "";

    let rows = "";
    let affordable = 0;

    for (const item of info.expiring) {
        if (item.can_afford) affordable++;

        rows +=
            '<li class="contract-item' + (item.wants_out ? " out" : "") + '">' +
                '<span class="ct-name"><b>' + esc(item.name) + '</b> <em>' + item.position + "</em></span>" +
                '<span class="ct-left">' + (item.wants_out
                    ? "quiere irse"
                    : (item.left <= 0 ? "sin contrato" : "último año")) + "</span>" +
                '<button class="btn-small btn-positive" data-action="renew" data-id="' + item.id + '"' +
                    (busy || !item.can_afford ? " disabled" : "") + ">Renovar " + money(item.cost) + "</button>" +
            "</li>";
    }

    return (
        '<div class="contracts"><h3>Contratos por vencer</h3>' +
            '<p class="note">Renovar suma ' + info.seasons + ' temporadas. Si el contrato llega a cero y no lo renovaste, ' +
            "el jugador quiere irse. El cuerpo técnico renueva solo si alcanza la plata.</p>" +
            "<ul>" + rows + "</ul>" +
            (info.expiring.length > 1
                ? '<button class="btn-small btn-positive" data-action="renew-all"' +
                    (busy || !affordable ? " disabled" : "") + ">Renovar a todos los que alcance</button>"
                : "") +
        "</div>"
    );
}

function renderSeasonEnd() {
    const panel = $("season-end");
    const result = G.season_result;

    if (!result) {
        panel.classList.add("hidden");
        htmlCache.delete(panel);
        return;
    }

    const titles = {
        campeon: "¡CAMPEONES!",
        ascenso: result.champion ? "¡Campeones y ascenso!" : "¡Ascenso!",
        descenso: "Descenso",
        permanece: "Seguimos en la categoría"
    };

    let cupLine = "";

    if (G.cup && G.cup.status === "alive") {
        cupLine = '<p class="season-cup">Te queda la copa por jugar: ' +
            esc(G.cup.stage_name) + ". Si arrancás otra temporada la perdés.</p>";
    }

    let awards = "";

    if (result.awards && result.awards.length) {
        awards = '<div class="awards"><h3>Premios de la temporada</h3><ul>';

        for (const award of result.awards) {
            const who = award.player
                ? faceHtml({name: award.player}, 24, clubColors(award.club), "inline-face") +
                  "<b>" + esc(award.player) + "</b>" + (award.club ? " <em>" + esc(award.club) + "</em>" : "")
                : "<em>" + (award.club ? esc(award.club) : "Sin ganador") + "</em>";

            awards +=
                '<li class="award' + (award.mine ? " won" : "") + '">' +
                '<span class="aw-title">' + esc(award.title) + "</span>" +
                '<span class="aw-who">' + who + "</span>" +
                '<span class="aw-detail">' + esc(award.detail) + "</span>" +
                (award.mine ? '<b class="aw-reward">+$' + award.reward + "</b>" : "") +
                "</li>";
        }

        awards += "</ul></div>";
    }

    panel.className = "season-end outcome-" + result.outcome +
        (result.champion ? " is-champion" : "");

    const retiring = G.retiring.length
        ? '<p class="season-retire">Al pasar de temporada se retiran: <b>' +
          esc(retiringNames(G.retiring)) + "</b></p>"
        : "";

    setHtml(panel,
        "<h2>" + titles[result.outcome] + "</h2>" +
        "<p>Terminaste en el puesto " + result.position +
        ". Premio de temporada: $" + result.prize + ".</p>" +
        boardResultHtml(result) +
        awards +
        contractsPanelHtml() +
        cupLine +
        retiring +
        '<button class="btn-main" data-action="next-season">Nueva temporada</button>');
}


// =========================================================
// COPA
// =========================================================

function cupStatusText(cup) {
    if (cup.status === "champion") return "Campeón";
    if (cup.status === "eliminated") {
        return "Eliminado en " + (cup.exit_stage_name || "la copa").toLowerCase();
    }
    if (cup.status === "abandoned") return "Abandonada";
    return "En carrera";
}

function bracketTeamHtml(name, goals, pens, won, isMe) {
    if (name === null) {
        return '<div class="br-team tbd"><em>Por definir</em></div>';
    }

    const pen = pens === null || pens === undefined ? "" : '<small>(' + pens + ")</small>";

    return (
        '<div class="br-team' + (won ? " won" : "") + (isMe ? " me" : "") + '">' +
            crestSvg(name, 18, name === G.club_name, "br") +
            "<em>" + esc(name) + "</em>" + countryFlagHtml(name, 14, 10) +
            pen +
            "<b>" + (goals === null ? "" : goals) + "</b>" +
        "</div>"
    );
}

function bracketTieHtml(tie, col, index, total) {
    const span = Math.pow(2, col);
    const rowStart = 2 + index * span;
    const rowEnd = rowStart + span;
    const played = tie.winner !== null;
    const pens = tie.penalties;

    return (
        '<div class="br-tie c' + col + (col === total - 1 ? " last" : "") + (index % 2 === 0 ? " odd" : " even") +
        (tie.has_player ? " mine" : "") + (played ? " played" : "") + '"' +
        ' style="--col:' + (col + 1) + ";--rs:" + rowStart + ";--re:" + rowEnd + '">' +
            bracketTeamHtml(tie.home, tie.home_goals, pens ? pens[0] : null,
                played && tie.winner === tie.home, tie.home === G.club_name) +
            bracketTeamHtml(tie.away, tie.away_goals, pens ? pens[1] : null,
                played && tie.winner === tie.away, tie.away === G.club_name) +
        "</div>"
    );
}

function bracketHtml(cup) {
    const names = cup.stage_names || CUP_STAGES;
    const rows = Math.max(1, cup.rounds[0].length);
    let html = '<div class="bracket" style="grid-template-columns:repeat(' + cup.rounds.length +
        ',minmax(0,1fr));grid-template-rows:auto repeat(' + rows + ',auto)">';

    cup.rounds.forEach((ties, col) => {
        html +=
            '<h4 class="br-title' + (cup.status === "alive" && cup.stage === col ? " now" : "") + '"' +
            ' style="--col:' + (col + 1) + '">' + names[col] + "</h4>";

        ties.forEach((tie, index) => {
            html += bracketTieHtml(tie, col, index, cup.rounds.length);
        });
    });

    return html + "</div>";
}

function cupInfoHtml(cup) {
    const prizes = cup.prizes;
    let next = "";

    if (cup.status === "alive" && cup.next_match) {
        const match = cup.next_match;
        const rival = match.player_is_home ? match.away : match.home;
        const when = cup.available
            ? "Ya se puede jugar desde la pestaña Partido."
            : "Se habilita tras la fecha " + cup.unlock_round + ".";

        next =
            '<div class="cup-next">' +
                "<span>Próximo: <b>" + esc(match.stage_name) + "</b> contra " +
                    crestSvg(rival, 18, false, "cn") + " <b>" + esc(rival) + "</b> " + countryFlagHtml(rival, 14, 10) +
                    " (fuerza " + match.rival_strength + ")</span>" +
                "<small>" + when + "</small>" +
            "</div>";
    } else if (cup.status === "champion") {
        next = '<div class="cup-next gold"><span>¡Campeones de la ' + esc(cup.name) + "!</span></div>";
    } else if (cup.champion_name) {
        next = '<div class="cup-next"><span>Campeón: <b>' + esc(cup.champion_name) + "</b></span></div>";
    }

    return (
        next +
        '<p class="cup-prizes">Premios por pasar: cuartos $' + prizes.win[0] +
        " · semi $" + prizes.win[1] + " · final $" + prizes.win[2] +
        " · si perdés $" + prizes.loss + ". La copa se juega con tus 7 rivales de liga.</p>"
    );
}

function renderCupView() {
    const box = $("lg-cup");
    const cup = G.cup;

    if (!cup) {
        setHtml(box, '<p class="empty">No hay copa en juego.</p>' + confinesHtml() + tournamentsHtml());
        return;
    }

    setHtml(box,
        '<div class="cup-head status-' + cup.status + '">' +
            '<h3 class="cup-name">' + esc(cup.name) + "</h3>" +
            '<span class="cup-status">' + cupStatusText(cup) + "</span>" +
        "</div>" +
        cupInfoHtml(cup) +
        bracketHtml(cup) +
        confinesHtml() +
        tournamentsHtml());
}


// =========================================================
// VITRINA
// =========================================================

function polyPoints(cx, cy, outer, inner, count, start) {
    const points = [];
    const steps = inner ? count * 2 : count;

    for (let i = 0; i < steps; i++) {
        const radius = inner && i % 2 === 1 ? inner : outer;
        const angle = (start + (360 / steps) * i) * Math.PI / 180;
        points.push((cx + radius * Math.cos(angle)).toFixed(1) + "," +
            (cy + radius * Math.sin(angle)).toFixed(1));
    }

    return points.join(" ");
}

function trophySvg(kind, division, size, locked) {
    const c = kind === "confines" ? CONFINES_COLORS : (TROPHY_COLORS[division] || TROPHY_COLORS[8]);
    const stars = !locked && kind !== "confines" && division <= 3 ? 4 - division : 0;
    const fill = locked ? "none" : c.main;
    const edge = locked ? "#4a5f78" : c.dark;
    const light = locked ? "none" : c.light;
    const dash = locked ? ' stroke-dasharray="2 3"' : "";
    let body;

    if (kind === "confines") {
        body =
            '<circle cx="24" cy="19" r="15" fill="' + fill + '" stroke="' + edge +
                '" stroke-width="2"' + dash + "/>" +
            '<path d="M13 12C17 8 23 7 28 8C22 10 17 14 15 21C13 18 12 15 13 12Z" fill="' + light + '" opacity="0.55"/>' +
            '<ellipse cx="24" cy="19" rx="7" ry="15" fill="none" stroke="' + edge + '" stroke-width="1.6"' + dash + "/>" +
            '<path d="M9 19H39M12 11H36M12 27H36" fill="none" stroke="' + edge + '" stroke-width="1.6"' + dash + "/>" +
            '<path d="M21.5 34H26.5V39H21.5Z" fill="' + fill + '" stroke="' + edge + '" stroke-width="2"' + dash + "/>" +
            '<path d="M14 39H34L36 45H12Z" fill="' + fill + '" stroke="' + edge + '" stroke-width="2" stroke-linejoin="round"' + dash + "/>";
    } else if (kind === "cup") {
        const handle = locked ? "#4a5f78" : c.main;

        body =
            '<path d="M12 9H6C6 19 9 24 16 26M36 9H42C42 19 39 24 32 26" fill="none" stroke="' +
                handle + '" stroke-width="3" stroke-linecap="round"' + dash + "/>" +
            '<path d="M11 4H37V16C37 27 31 32 24 33C17 32 11 27 11 16Z" fill="' + fill +
                '" stroke="' + edge + '" stroke-width="2" stroke-linejoin="round"' + dash + "/>" +
            '<path d="M15 7H20V16C20 24 22 28 24 30C19 28 15 24 15 16Z" fill="' + light + '" opacity="0.5"/>' +
            '<path d="M21.5 33H26.5V39H21.5Z" fill="' + fill + '" stroke="' + edge + '" stroke-width="2"' + dash + "/>" +
            '<path d="M14 39H34L36 45H12Z" fill="' + fill + '" stroke="' + edge + '" stroke-width="2" stroke-linejoin="round"' + dash + "/>";
    } else {
        body =
            '<path d="M24 2L42 7V24C42 36 34 43 24 46C14 43 6 36 6 24V7Z" fill="' + fill +
                '" stroke="' + edge + '" stroke-width="2" stroke-linejoin="round"' + dash + "/>" +
            '<path d="M24 6L38 10V24C38 33 32 39 24 42Z" fill="' + light + '" opacity="0.4"/>' +
            '<circle cx="24" cy="23" r="9" fill="none" stroke="' + edge + '" stroke-width="2"' + dash + "/>" +
            '<polygon points="' + polyPoints(24, 23, 4, 0, 5, -90) + '" fill="' + edge + '"' +
                (locked ? ' fill-opacity="0.4"' : "") + "/>";
    }

    let starsHtml = "";

    for (let i = 0; i < stars; i++) {
        const cx = 24 + (i - (stars - 1) / 2) * 9;
        starsHtml += '<polygon points="' + polyPoints(cx, 51.5, 4, 1.7, 5, -90) +
            '" fill="' + c.light + '" stroke="' + c.dark + '" stroke-width="0.8"/>';
    }

    const height = Math.round(size * 56 / 48);

    return (
        '<svg class="trophy-svg' + (locked ? " locked" : "") + '" viewBox="0 0 48 56"' +
        ' width="' + size + '" height="' + height + '" role="img" aria-hidden="true">' +
        body + starsHtml + "</svg>"
    );
}

function trophyCellHtml(item) {
    const locked = item.count === 0;
    const label = item.kind === "cup" ? "Copa" : (item.kind === "confines" ? "Intercontinental" : "Liga");
    let sub;

    if (locked) sub = "Sin ganar";
    else if (item.last_season === null) sub = "Título histórico";
    else sub = "Última: temporada " + item.last_season;

    return (
        '<div class="trophy-cell d' + item.division + " " + item.kind + (locked ? " locked" : "") + '">' +
            (item.count >= 2 ? '<span class="trophy-count">×' + item.count + "</span>" : "") +
            trophySvg(item.kind, item.division, 54, locked) +
            '<b class="trophy-name">' + esc(item.name) + "</b>" +
            "<small>" + label + " · " + sub + "</small>" +
        "</div>"
    );
}

function renderTrophies() {
    const trophies = G.trophies;
    let shelf = "";

    for (const item of trophies.shelf) shelf += trophyCellHtml(item);

    shelf += trophyCellHtml(trophies.confines);

    let recent = "";

    for (const item of trophies.recent) {
        recent +=
            "<li>" + trophySvg(item.kind, item.division, 22, false) +
            "<span>" + esc(item.name) + "</span>" +
            "<em>" + (item.season === null ? "histórico" : "temporada " + item.season) + "</em></li>";
    }

    setHtml($("lg-trophies"),
        '<div class="trophy-totals">' +
            '<span class="stat-chip"><i>Títulos</i><b>' + G.titles + "</b></span>" +
            '<span class="stat-chip"><i>Ligas</i><b>' + G.league_titles + "</b></span>" +
            '<span class="stat-chip"><i>Copas</i><b>' + G.cup_titles + "</b></span>" +
            (trophies.confines.count
                ? '<span class="stat-chip"><i>Confines</i><b>' + trophies.confines.count + "</b></span>"
                : "") +
        "</div>" +
        '<div class="shelf">' + shelf + "</div>" +
        '<h3 class="section-title">Últimos títulos</h3>' +
        (recent
            ? '<ul class="trophy-recent">' + recent + "</ul>"
            : '<p class="empty">Todavía no ganaste ningún título.</p>') +
        individualAwardsHtml());
}


// =========================================================
// PREMIOS INDIVIDUALES (VITRINA)
// =========================================================

let awardFilter = null;

function awardSvg(key, size, locked) {
    const dash = locked ? ' stroke-dasharray="2 3"' : "";
    let body;

    if (key === "boot") {
        const main = locked ? "none" : "#ffd24a";
        const dark = locked ? "#4a5f78" : "#a67c00";
        const light = locked ? "none" : "#fff0a8";

        // Botín: caña, suela con tapones y costuras
        body =
            '<path d="M10 8H24L26 22C34 24 42 28 42 36V40H8Z" fill="' + main + '" stroke="' + dark +
                '" stroke-width="2" stroke-linejoin="round"' + dash + "/>" +
            '<path d="M12 10H22L23 20L13 18Z" fill="' + light + '" opacity="0.55"/>' +
            '<path d="M8 40H42V44H8Z" fill="' + dark + '"' + (locked ? ' fill-opacity="0.35"' : "") + "/>" +
            '<path d="M12 44V47M20 44V47M30 44V47M38 44V47" stroke="' + dark +
                '" stroke-width="2.4" stroke-linecap="round"/>' +
            '<path d="M17 26L23 28M19 31L26 33" stroke="' + dark + '" stroke-width="1.8" stroke-linecap="round"/>';
    } else if (key === "glove") {
        const main = locked ? "none" : "#7fd1ff";
        const dark = locked ? "#4a5f78" : "#1d6fa5";
        const light = locked ? "none" : "#d6f1ff";

        // Guante: cuatro dedos, pulgar y puño
        body =
            '<path d="M14 24V10C14 7 18 7 18 10V21M18 21V6C18 3 22 3 22 6V21M22 21V6C22 3 26 3 26 6V22M26 22V10C26 7 30 7 30 10V30' +
                'L36 24C38 22 41 24 39 27L32 38C30 42 28 44 24 44H20C16 44 14 40 14 36Z" fill="' + main +
                '" stroke="' + dark + '" stroke-width="2" stroke-linejoin="round"' + dash + "/>" +
            '<path d="M15 36H29V42H15Z" fill="' + light + '" opacity="0.6"/>' +
            '<path d="M15 46H31V51H15Z" fill="' + dark + '"' + (locked ? ' fill-opacity="0.35"' : "") + "/>";
    } else {
        const main = locked ? "none" : "#ff9d5c";
        const dark = locked ? "#4a5f78" : "#b24d12";
        const light = locked ? "none" : "#ffd9b8";

        // Revelación: medalla con estrella y cinta
        body =
            '<path d="M14 2H22L26 18H18Z" fill="' + main + '" stroke="' + dark +
                '" stroke-width="1.8" stroke-linejoin="round"' + dash + "/>" +
            '<path d="M34 2H26L22 18H30Z" fill="' + light + '" stroke="' + dark +
                '" stroke-width="1.8" stroke-linejoin="round"' + dash + "/>" +
            '<circle cx="24" cy="33" r="14" fill="' + main + '" stroke="' + dark +
                '" stroke-width="2"' + dash + "/>" +
            '<circle cx="24" cy="33" r="10" fill="none" stroke="' + dark + '" stroke-width="1.2"' + dash + "/>" +
            '<polygon points="' + polyPoints(24, 33, 8, 3.4, 5, -90) + '" fill="' +
                (locked ? "none" : light) + '" stroke="' + dark + '" stroke-width="1.4" stroke-linejoin="round"/>';
    }

    return (
        '<svg class="trophy-svg award-svg' + (locked ? " locked" : "") + '" viewBox="0 0 48 56"' +
        ' width="' + size + '" height="' + Math.round(size * 56 / 48) + '" role="img" aria-hidden="true">' +
        body + "</svg>"
    );
}

function individualAwardsHtml() {
    const data = G.individual_awards;
    if (!data) return "";

    let cells = "";

    for (const key of ["boot", "glove", "breakthrough"]) {
        const item = data.items[key];
        const locked = item.count === 0;
        const sub = locked
            ? "Sin ganar"
            : (item.last_season === null ? "Premio histórico" : "Último: temporada " + item.last_season);

        cells +=
            '<button class="trophy-cell award-cell ' + key + (locked ? " locked" : "") +
                (awardFilter === key ? " active" : "") + '" data-award="' + key + '"' +
                ' aria-pressed="' + (awardFilter === key) + '">' +
                (item.count >= 2 ? '<span class="trophy-count">×' + item.count + "</span>" : "") +
                awardSvg(key, 54, locked) +
                '<b class="trophy-name">' + esc(item.title) + "</b>" +
                "<small>" + sub + "</small>" +
            "</button>";
    }

    const entries = data.entries.filter(entry => !awardFilter || entry.key === awardFilter);
    let list = "";

    for (const entry of entries) {
        list +=
            "<li>" + awardSvg(entry.key, 20, false) +
            "<span>" + faceHtml({name: entry.player}, 24, myColors(), "inline-face") + "<b>" + esc(entry.player) + "</b> · " + esc(entry.title) +
                (entry.detail ? " (" + esc(entry.detail) + ")" : "") + "</span>" +
            "<em>T" + entry.season + " · " + esc(entry.league) + "</em></li>";
    }

    return (
        '<h3 class="section-title">Premios individuales</h3>' +
        '<div class="shelf award-shelf">' + cells + "</div>" +
        (list
            ? '<ul class="trophy-recent award-list">' + list + "</ul>"
            : '<p class="empty">' + (awardFilter
                ? "Todavía ningún jugador tuyo ganó este premio."
                : "Todavía ningún jugador tuyo ganó un premio individual.") + "</p>")
    );
}

$("lg-trophies").addEventListener("click", event => {
    const cell = event.target.closest("[data-award]");
    if (!cell) return;

    awardFilter = awardFilter === cell.dataset.award ? null : cell.dataset.award;
    if (G) renderTrophies();
});


// =========================================================
// INSTALACIONES
// =========================================================

function autoSwitchHtml(field, label, checked) {
    return (
        '<button class="auto-switch' + (checked ? " on" : "") + '" data-action="auto-toggle"' +
        ' data-field="' + field + '" role="switch" aria-checked="' + checked + '"' +
        (busy ? " disabled" : "") + ">" +
        "<i></i><span>" + label + "</span></button>"
    );
}

function facilityMaxHtml(facility) {
    const none = facility.max_steps === 0;
    return (
        '<button class="btn-main fac-max" data-action="upgrade-max" data-key="' + facility.key + '"' +
        (busy || none ? " disabled" : "") + ">" +
        (none ? "Max" : "Max ($" + facility.max_cost + ") &middot; +" + facility.max_steps) +
        "</button>"
    );
}

function facilityHtml(facility) {
    let ticks = "";
    for (let i = 0; i < facility.max_level; i++) {
        ticks += '<i class="tick' + (i < facility.level ? " on" : "") + '"></i>';
    }

    const unbuilt = facility.level === 0;
    let action;

    if (facility.maxed) {
        action = '<button class="btn-main" disabled>Al máximo</button>';
    } else {
        const poor = G.coins < facility.cost;
        const verb = unbuilt ? "Construir" : "Mejorar";
        action =
            '<button class="btn-main" data-action="upgrade" data-key="' + facility.key + '"' +
            (busy || poor ? " disabled" : "") +
            (poor ? ' title="Te faltan $' + (facility.cost - G.coins) + '"' : "") + ">" +
            verb + " ($" + facility.cost + ")</button>" +
            facilityMaxHtml(facility);
    }

    const effect = facility.maxed
        ? "<b>" + esc(facility.effect) + "</b>"
        : esc(facility.effect) + ' <span class="arrow">&rarr;</span> <b>' +
          esc(facility.next_effect) + "</b>";

    const featured = facility.key === "stadium";

    const switches = facility.key === "staff" && G.auto.available
        ? '<div class="auto-switches">' +
              autoSwitchHtml("enabled", "Jugar solo", G.auto.enabled) +
              autoSwitchHtml("season", "Pasar de temporada solo", G.auto.season) +
              '<p class="note">Las fechas automáticas pagan el ' +
                  Math.round(G.auto.reward_ratio * 100) + "%.</p>" +
          "</div>"
        : "";

    return (
        '<article class="facility k-' + facility.key + (unbuilt ? " unbuilt" : "") +
            (featured ? " featured" : "") + '" data-float="fac-' + facility.key + '">' +
            '<div class="facility-icon">' + (FACILITY_ICONS[facility.key] || "") + "</div>" +
            '<div class="facility-body">' +
                "<h3>" + esc(facility.name) + "</h3>" +
                '<div class="facility-level">' +
                    (unbuilt ? "Sin construir" : "Nivel " + facility.level + " / " + facility.max_level) + "</div>" +
                '<div class="ticks">' + ticks + "</div>" +
                '<div class="facility-effect">' + effect + "</div>" +
                '<p class="facility-desc">' + esc(facility.description) + "</p>" +
                (featured ? '<div class="facility-econ">' + economyHtml() + "</div>" : "") +
                switches +
                action +
            "</div>" +
        "</article>"
    );
}

// =========================================================
// ESTADIO (V40): crece con el nivel de la instalación
// =========================================================

const STADIUM_TIER_NAMES = [
    "El potrero", "Cancha con tribuna", "Estadio chico", "Estadio de tres lados",
    "Estadio con luces", "Estadio techado", "Monumental"
];

// Escalones según la fracción del nivel máximo (con máximo 20: 0, 1-3, 4-7, 8-11, 12-15, 16-19, 20)
function stadiumTier(level, max) {
    if (level <= 0) return 0;

    const share = level / Math.max(1, max);

    if (share >= 1) return 6;
    if (share >= 0.8) return 5;
    if (share >= 0.6) return 4;
    if (share >= 0.4) return 3;
    if (share >= 0.2) return 2;

    return 1;
}

// Hinchada: puntos de colores sobre un rectángulo, ralo o lleno según el hash
function stadiumCrowd(x, y, w, h, step, colors, seed, fill) {
    let svg = "";
    const palette = [colors.p, colors.s, "#eef3ea", colors.p];
    let n = 0;

    for (let cy = y + step / 2; cy < y + h; cy += step) {
        for (let cx = x + step / 2; cx < x + w; cx += step) {
            n++;

            if (((n * 2654435761 + seed * 40503) >>> 0) % 100 >= fill) continue;

            svg += '<circle cx="' + viewerNum(cx) + '" cy="' + viewerNum(cy) + '" r="1.35" fill="' +
                palette[((n * 7 + seed) >>> 0) % palette.length] + '"/>';
        }
    }

    return svg;
}

function stadiumLights(x, side) {
    const dir = side === "left" ? 1 : -1;

    return (
        '<g class="stad-light">' +
        '<polygon points="' + (x + dir * 4) + ",32 " + (x + dir * 46) + ",96 " + (x + dir * 8) + ',100" fill="#ffe9a0" opacity="0.1"/>' +
        '<rect x="' + (x - 1.2) + '" y="34" width="2.4" height="62" fill="#47566a"/>' +
        '<rect x="' + (x - 7) + '" y="28" width="14" height="7" rx="1.5" fill="#2a3646" stroke="#6b7c92" stroke-width="0.6"/>' +
        '<g fill="#fff4c2"><circle cx="' + (x - 4) + '" cy="31.5" r="1.6"/><circle cx="' + x + '" cy="31.5" r="1.6"/>' +
        '<circle cx="' + (x + 4) + '" cy="31.5" r="1.6"/></g></g>'
    );
}

function stadiumSvg(level, max, colors, name) {
    const tier = stadiumTier(level, max);
    const stand = colors.p;
    const trim = colors.s;
    const ink = viewerInk(stand) === "#ffffff" ? "rgba(255,255,255,0.18)" : "rgba(0,0,0,0.28)";
    let svg =
        '<defs><linearGradient id="stad-sky" x1="0" y1="0" x2="0" y2="1">' +
        '<stop offset="0" stop-color="#0a1320"/><stop offset="1" stop-color="#1b2f46"/></linearGradient></defs>' +
        '<rect width="320" height="130" fill="url(#stad-sky)"/>' +
        '<g fill="#fff" opacity="0.5"><circle cx="30" cy="14" r="0.8"/><circle cx="96" cy="22" r="0.7"/>' +
        '<circle cx="190" cy="10" r="0.9"/><circle cx="262" cy="20" r="0.7"/><circle cx="300" cy="9" r="0.8"/></g>' +
        '<rect y="110" width="320" height="20" fill="#0d1722"/>';

    // Luces: se dibujan antes que las tribunas, atrás
    if (tier >= 4) svg += stadiumLights(52, "left") + stadiumLights(268, "right");

    // Tribunas laterales (tres lados desde el escalón 3)
    if (tier >= 3) {
        const left = "40,72 78,78 78,92 58,114 28,114 28,90";
        const right = "280,72 242,78 242,92 262,114 292,114 292,90";

        svg +=
            '<polygon points="' + left + '" fill="' + stand + '" stroke="' + trim + '" stroke-width="1.2"/>' +
            '<polygon points="' + right + '" fill="' + stand + '" stroke="' + trim + '" stroke-width="1.2"/>' +
            '<polygon points="' + left + '" fill="' + ink + '"/><polygon points="' + right + '" fill="' + ink + '"/>' +
            stadiumCrowd(32, 82, 38, 28, 5, colors, 3, 70) + stadiumCrowd(250, 82, 38, 28, 5, colors, 5, 70);
    }

    // Tribuna de atrás: un tramo, completa, o dos pisos
    if (tier >= 1) {
        const top = tier >= 6 ? 50 : (tier >= 2 ? 66 : 76);
        const x0 = tier >= 2 ? 78 : 96;
        const x1 = tier >= 2 ? 242 : 176;

        svg +=
            '<rect x="' + x0 + '" y="' + top + '" width="' + (x1 - x0) + '" height="' + (92 - top) + '" fill="' + stand +
            '" stroke="' + trim + '" stroke-width="1.2"/>' +
            '<rect x="' + x0 + '" y="' + top + '" width="' + (x1 - x0) + '" height="' + (92 - top) + '" fill="' + ink + '"/>' +
            stadiumCrowd(x0 + 1, top + 2, x1 - x0 - 2, 92 - top - 3, 5, colors, 11, tier >= 2 ? 78 : 55);

        if (tier >= 6) {
            svg += '<rect x="' + x0 + '" y="70" width="' + (x1 - x0) + '" height="2.4" fill="' + trim + '"/>';
        }
    }

    // Techo sobre la tribuna de atrás
    if (tier >= 5) {
        const roofTop = tier >= 6 ? 40 : 56;

        svg +=
            '<polygon points="70,' + roofTop + " 250," + roofTop + " 258," + (roofTop + 9) + " 62," + (roofTop + 9) +
            '" fill="#222f40" stroke="' + trim + '" stroke-width="1.2"/>' +
            '<rect x="62" y="' + (roofTop + 9) + '" width="196" height="2" fill="' + trim + '"/>' +
            '<rect x="78" y="' + (roofTop + 11) + '" width="2.4" height="' + (66 - roofTop - 11 + 14) + '" fill="#47566a"/>' +
            '<rect x="239.6" y="' + (roofTop + 11) + '" width="2.4" height="' + (66 - roofTop - 11 + 14) + '" fill="#47566a"/>';
    }

    // Monumental: cartel y banderas
    if (tier >= 6) {
        svg +=
            '<rect x="140" y="26" width="40" height="12" rx="2" fill="#0a1320" stroke="' + "#ffd24a" + '" stroke-width="1"/>' +
            '<text x="160" y="35" text-anchor="middle" font-size="8" font-weight="800" fill="#ffd24a" font-family="monospace">0 : 0</text>' +
            '<g stroke="#8fa3b5" stroke-width="0.8"><path d="M70 40V24M250 40V24"/></g>' +
            '<path d="M70 24 L84 28 L70 32Z" fill="' + stand + '"/><path d="M250 24 L236 28 L250 32Z" fill="' + stand + '"/>';
    }

    // Césped
    svg +=
        '<polygon points="80,92 240,92 262,114 58,114" fill="#1f6b3a"/>' +
        '<polygon points="120,92 160,92 160,114 100,114" fill="#25793f"/>' +
        '<polygon points="200,92 240,92 262,114 216,114" fill="#25793f"/>' +
        '<g fill="none" stroke="rgba(255,255,255,0.6)" stroke-width="0.8">' +
        '<polygon points="80,92 240,92 262,114 58,114"/><path d="M160 92V114"/>' +
        '<ellipse cx="160" cy="103" rx="13" ry="5.5"/></g>' +
        '<rect x="152" y="86" width="16" height="6" fill="none" stroke="#eef3ea" stroke-width="1"/>';

    // Potrero: alambrado y un ombú
    if (tier === 0) {
        svg += '<g stroke="#6b7c92" stroke-width="0.8"><path d="M70 88H250"/>';

        for (let x = 70; x <= 250; x += 12) svg += '<path d="M' + x + " 83V92" + '"/>';

        svg +=
            '</g><rect x="22" y="76" width="3" height="32" fill="#4a3320"/>' +
            '<ellipse cx="23.5" cy="70" rx="17" ry="13" fill="#1c4a2c"/>' +
            '<ellipse cx="292" cy="96" rx="9" ry="6" fill="#1c4a2c"/>' +
            '<rect x="268" y="84" width="22" height="18" fill="#2a3646"/><polygon points="265,84 279,74 293,84" fill="#4a3320"/>';
    }

    // Piso de adelante y cartel con el nombre
    svg += '<rect y="114" width="320" height="2" fill="' + trim + '" opacity="0.5"/>';

    return (
        '<svg class="stadium-svg" viewBox="0 0 320 130" role="img" aria-label="' + esc(name) + ", nivel " + level +
        '" preserveAspectRatio="xMidYMid meet">' + svg + "</svg>"
    );
}

function stadiumHtml() {
    const facility = G.facilities.find(f => f.key === "stadium");

    if (!facility) return "";

    const club = G.club;
    const spec = club.crest || crestAutoSpec(G.club_name);
    const name = club.stadium || "El potrero";
    const tier = stadiumTier(facility.level, facility.max_level);

    return (
        '<div class="stadium-card tier-' + tier + '">' +
            stadiumSvg(facility.level, facility.max_level, crestColors(spec), name) +
            '<div class="stadium-info">' +
                '<b class="stadium-name">' + esc(name) + "</b>" +
                '<span class="stadium-tier">' + STADIUM_TIER_NAMES[tier] + " · nivel " + facility.level + " / " + facility.max_level + "</span>" +
            "</div>" +
        "</div>"
    );
}

function renderFacilities() {
    let html = "";
    for (const facility of G.facilities) html += facilityHtml(facility);

    setHtml($("stadium-view"), stadiumHtml());

    setHtml($("facilities-grid"), html);

    if (pendingPulse) {
        pulse("fac-" + pendingPulse);
        pendingPulse = null;
    }
}


// =========================================================
// MERCADO
// =========================================================

function potentialPips(talent) {
    return Math.max(1, Math.min(5, 1 + Math.floor((talent - 0.85) / 0.11)));
}

function pipsHtml(talent) {
    const on = potentialPips(talent);
    let pips = "";

    for (let i = 0; i < 5; i++) pips += '<i class="pip' + (i < on ? " on" : "") + '"></i>';

    return (
        '<span class="potential" title="Multiplica todas sus stats">' +
            "<span>Potencial</span>" +
            '<span class="pips">' + pips + "</span>" +
            "<small>" + pct(talent) + "</small>" +
        "</span>"
    );
}

function snowSvg(size) {
    return (
        '<svg class="snow" viewBox="0 0 24 24" width="' + size + '" height="' + size + '" aria-hidden="true">' +
        '<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
        '<path d="M12 2V22M3.3 7L20.7 17M3.3 17L20.7 7"/>' +
        '<path d="M9 4.5L12 7L15 4.5M9 19.5L12 17L15 19.5"/>' +
        "</g></svg>"
    );
}

function offerHtml(offer, tag) {
    const same = startersOf(offer.position);
    const weakest = same.reduce((a, b) => (b.overall < a.overall ? b : a), same[0]);
    const diff = Math.round((offer.overall - weakest.overall) * 10) / 10;
    const diffClass = diff > 0 ? "up" : (diff < 0 ? "down" : "");
    const diffText = (diff > 0 ? "+" : "") + diff + " OVR";

    const poor = G.coins < offer.price;
    const full = benchFull();
    let reason = "";
    if (full) reason = "El banco está lleno";
    else if (poor) reason = "Te faltan $" + (offer.price - G.coins);

    const disabled = busy || poor || full;
    const attrs = (disabled ? " disabled" : "") +
        (reason ? ' title="' + reason + '"' : "");

    const frozen = !!offer.frozen;
    const noSlot = !frozen && G.market.frozen_count >= G.market.freeze_slots;
    const freezeTitle = frozen
        ? "Descongelar: se va con la próxima renovación"
        : (noSlot ? "Ya tenés " + G.market.freeze_slots + " congelados" : "Congelar: se queda cuando se renueve la vidriera");

    let picker = "";

    if (marketPick === offer.id) {
        picker = '<div class="choices">';
        for (const starter of same) {
            picker +=
                '<button class="choice rarity-' + starter.rarity + '" data-action="buy-replace"' +
                ' data-offer="' + offer.id + '" data-starter="' + starter.id + '">' +
                esc(lastName(starter.name)) + " · " + Math.round(starter.overall) + "</button>";
        }
        picker += "</div>";
    }

    return (
        '<article class="offer rarity-' + offer.rarity + (frozen ? " frozen" : "") + (offer.special ? " special" : "") + '">' +
            '<button class="freeze-btn' + (frozen ? " on" : "") + '" data-action="freeze"' +
                ' data-offer="' + offer.id + '" data-frozen="' + (frozen ? "1" : "0") + '"' +
                ' title="' + freezeTitle + '" aria-label="' + (frozen ? "Descongelar" : "Congelar") + '"' +
                (busy || noSlot ? " disabled" : "") + ">" + snowSvg(15) +
                "<span>" + (frozen ? "Descongelar" : "Congelar") + "</span></button>" +
            '<div class="offer-head">' +
                faceHtml(offer, 52, FACE_NEUTRAL, "offer-face") +
                '<div class="offer-ovr">' + Math.round(offer.overall) + "</div>" +
                '<div class="offer-id">' +
                    '<h4 class="offer-name">' + playerFlagHtml(offer.country, 16, 11) + esc(offer.name) + "</h4>" +
                    '<div class="offer-level">Nivel ' + offer.level + " · Techo: nivel " + offer.level_cap +
                        ' <span class="card-pos">' + offer.position + "</span></div>" +
                    '<span class="rarity-tag">' + esc(offer.rarity_name) + "</span>" + realTag(offer) +
                    (offer.age ? ' <span class="age-tag" title="' + offerAgeTitle(offer) + '">' + offer.age + " años</span>" : "") +
                    (offer.trait ? " " + traitChip(offer) : "") +
                    (tag ? ' <span class="found-tag">' + esc(tag) + "</span>" : "") +
                    (offer.special ? ' <span class="special-tag">Especial -' + G.market.window.discount_pct + "%</span>" : "") +
                    (frozen ? ' <span class="frozen-tag">Congelado</span>' : "") +
                "</div>" +
            "</div>" +
            '<div class="stat-chips">' +
                '<span class="stat-chip"><i>ATA</i><b>' + offer.ataque + "</b></span>" +
                '<span class="stat-chip"><i>DEF</i><b>' + offer.defensa + "</b></span>" +
                '<span class="stat-chip"><i>FIS</i><b>' + offer.fisico + "</b></span>" +
            "</div>" +
            pipsHtml(offer.talent) +
            '<div class="offer-diff ' + diffClass + '">' + diffText + " vs titular más flojo</div>" +
            '<div class="offer-pay">$' + payText(offer.income_payout) + " cada " + seconds(offer.income_interval) + "</div>" +
            '<div class="offer-foot">' +
                '<div class="offer-price">' +
                    (offer.special ? '<s class="old-price">$' + offer.list_price + "</s> " : "") +
                    "$" + offer.price + "</div>" +
                '<div class="offer-actions">' +
                    '<button class="btn-secondary" data-action="buy" data-offer="' + offer.id + '"' +
                        attrs + ">Al banco</button>" +
                    '<button class="btn-main" data-action="buy-starter" data-offer="' + offer.id + '"' +
                        attrs + ">De titular</button>" +
                "</div>" +
            "</div>" +
            picker +
        "</article>"
    );
}

function offerAgeTitle(offer) {
    if (offer.age >= 31) return "Veterano: ya está en declive";
    if (offer.age >= 29) return "Más barato por la edad";
    return "Edad";
}

function bidHtml(bid) {
    const player = bid.player;
    const blocked = bid.needs_replacement;
    const title = blocked ? "No tenés reemplazo en el banco para ese puesto" : "";

    return (
        '<article class="bid rarity-' + player.rarity + '">' +
            '<div class="bid-club">' + crestSvg(bid.club, 30, false, "bid") +
                '<span class="bid-club-name">' + esc(bid.club) + "</span></div>" +
            '<div class="bid-body">' +
                '<h4 class="offer-name">' + faceHtml(player, 28, myColors(), "inline-face") + playerFlagHtml(player.country) + esc(player.name) +
                    ' <span class="card-pos">' + player.position + "</span></h4>" +
                '<div class="offer-level">Nv ' + player.level + " · " + esc(player.rarity_name) +
                    (player.age ? " · " + player.age + " años" : "") +
                    (player.is_starter ? " · titular" : " · suplente") + "</div>" +
                (player.trait ? traitChip(player) : "") +
                (bid.wants_out ? '<div class="dt-note decline">Quiere irse: no tiene contrato.</div>' : "") +
            "</div>" +
            '<div class="bid-offer">' +
                '<div class="bid-amount">' + money(bid.amount) + "</div>" +
                '<div class="bid-sub">Si lo vendés directo: ' + money(bid.sell_value) + "</div>" +
                '<div class="bid-left">vence en ' + matchesText(bid.matches_left) + "</div>" +
            "</div>" +
            '<div class="bid-actions">' +
                '<button class="btn-main" data-action="bid-accept" data-id="' + bid.id + '"' +
                    (busy || blocked ? " disabled" : "") +
                    (title ? ' title="' + title + '"' : "") + ">Aceptar</button>" +
                '<button class="btn-ghost" data-action="bid-reject" data-id="' + bid.id + '"' +
                    (busy ? " disabled" : "") + ">Rechazar</button>" +
            "</div>" +
            (blocked ? '<p class="note bid-note">Necesitás un suplente de ' + player.position +
                " para aceptarla.</p>" : "") +
        "</article>"
    );
}

function renderBids() {
    const has = G.bids.length > 0;
    let html = "";

    for (const bid of G.bids) html += bidHtml(bid);

    $("bids-title").classList.toggle("hidden", !has);
    $("bids").classList.toggle("hidden", !has);
    setHtml($("bids"), html);

    if (!has && activeTab === "market") $("dot-market").classList.add("hidden");
}

function renderMarket() {
    const market = G.market;
    let html = "";

    const regular = market.offers.filter(o => !o.special);
    const specials = market.offers.filter(o => o.special);

    for (const offer of regular) html += offerHtml(offer);

    const holes = Math.max(0, market.size - regular.length);

    for (let i = 0; i < holes; i++) {
        html += '<article class="offer sold">Fichado</article>';
    }

    setHtml($("market-offers"), html);

    renderWindowBanner(market, specials);

    const found = searchOffers();
    let foundHtml = "";

    for (const [search, offer] of found) {
        foundHtml += offerHtml(
            offer,
            search.position ? "Búsqueda " + search.position : "Búsqueda libre"
        );
    }

    $("found-title").classList.toggle("hidden", !found.length);
    $("market-found").classList.toggle("hidden", !found.length);
    setHtml($("market-found"), foundHtml);

    const left = market.refresh_matches;

    $("market-timer").textContent = left <= 0 ? "el próximo partido" : matchesText(left);
    $("market-bar").style.transform =
        "scaleX(" + (market.refresh_total > 0
            ? Math.min(1, Math.max(0, 1 - left / market.refresh_total)) : 1) + ")";

    const reroll = $("market-reroll");

    if (reroll) {
        reroll.textContent = "Volver a ojear · " + money(market.reroll_cost);
        reroll.disabled = G.coins < market.reroll_cost;
    }

    const counter = $("freeze-count");

    counter.textContent = "Congelados " + market.frozen_count + "/" + market.freeze_slots;
    counter.classList.toggle("on", market.frozen_count > 0);
}

function positionSwitchHtml(action, current, region) {
    let html = "";

    for (const key of POS_KEYS) {
        html +=
            '<button class="pos-btn' + (key === current ? " active" : "") + '"' +
            ' data-action="' + action + '" data-pos="' + key + '">' + POS_LABELS[key] +
            positionMark(region, key) + "</button>";
    }

    return html;
}

function positionMark(region, position) {
    if (!region || !region.position_talent || position === "ANY") return "";

    if (region.specialties.includes(position)) return ' <i class="pos-star">★</i>';
    if (region.weak.includes(position)) return ' <i class="pos-weak">▼</i>';

    return "";
}

function specialtyChipsHtml(region) {
    let html = "";

    for (const position of region.specialties) {
        html += '<span class="spec-chip star">★ ' + position + "</span>";
    }

    for (const position of region.weak) {
        html += '<span class="spec-chip weak">▼ ' + position + "</span>";
    }

    return html ? '<div class="spec-chips">' + html + "</div>" : "";
}

function specialtyHint(region) {
    const names = {ARQ: "arqueros", DEF: "defensores", MED: "mediocampistas", DEL: "delanteros"};
    const stars = [...region.specialties].sort((a, b) =>
        region.position_talent[b] - region.position_talent[a] ||
        region.weights[G.positions.indexOf(b)] - region.weights[G.positions.indexOf(a)]
    ).map(p => names[p]);

    if (!stars.length) return "";

    return region.name + ": más talento en " + stars.join(" y ") + ".";
}

function renderSearch() {
    const market = G.market;

    setHtml($("search-positions"), positionSwitchHtml("search-pos", searchPos));

    const button = $("search-btn");
    const full = market.searches.length >= market.search_slots;
    const poor = G.coins < market.search_cost;

    button.textContent = "Buscar ($" + market.search_cost + " · " +
        matchesText(market.search_matches) + ")";
    button.disabled = busy || full || poor;
    button.title = full
        ? "Tenés todas las búsquedas en marcha"
        : (poor ? "Te faltan $" + (market.search_cost - G.coins) : "");

    $("search-note").textContent =
        "Posición: " + market.search_offers + " jugadores · Cualquiera: " +
        market.search_offers_any;

    let slots = "";

    for (const search of market.searches) {
        const pos = search.position || POS_LABELS.ANY;

        if (search.status === "done") {
            const count = search.offers.length;
            const hasFrozen = search.offers.some(o => o.frozen);

            slots +=
                '<div class="search-slot done">' +
                    '<span class="card-pos">' + pos + "</span>" +
                    "<b>" + count + (count === 1 ? " encontrado" : " encontrados") + "</b>" +
                    '<button class="btn-ghost" data-action="search-clear" data-id="' + search.id + '"' +
                        (busy || hasFrozen ? " disabled" : "") +
                        (hasFrozen ? ' title="Descongelá a los jugadores primero"' : "") +
                        ">Descartar</button>" +
                "</div>";
        } else {
            slots +=
                '<div class="search-slot searching">' +
                    '<div class="slot-line">' +
                        '<span class="card-pos">' + pos + "</span>" +
                        '<span>Vuelve en ' + matchesText(search.matches_left) + "</span>" +
                    "</div>" +
                    '<div class="progress"><div class="progress-fill" style="transform:scaleX(' +
                        waitProgress(search) + ')"></div></div>' +
                "</div>";
        }
    }

    for (let i = market.searches.length; i < market.search_slots; i++) {
        slots += '<div class="search-slot idle">Búsqueda libre</div>';
    }

    setHtml($("search-slots"), slots);
}


// =========================================================
// CANTERA
// =========================================================

function regionData(key) {
    return G.academy.regions.find(r => r.key === key) || null;
}

function freeScouts() {
    return G.academy.scout_slots - G.academy.missions.length;
}

function signedPct(value) {
    const rounded = Math.round(value * 100);
    if (rounded === 0) return "=";
    return (rounded > 0 ? "+" : "−") + Math.abs(rounded) + "%";
}

function mapGridHtml() {
    let html = "";

    for (let x = 50; x < 600; x += 50) {
        html += '<line class="map-grid" x1="' + x + '" y1="0" x2="' + x + '" y2="300"/>';
    }

    for (let y = 50; y < 300; y += 50) {
        html += '<line class="map-grid" x1="0" y1="' + y + '" x2="600" y2="' + y + '"/>';
    }

    return html;
}

function facetPath(key) {
    const pin = REGION_POINTS[key];
    const points = REGION_SHAPES[key].match(/-?\d+ -?\d+/g) || [];
    let d = "";

    for (const point of points) {
        d += "M" + pin[0] + " " + pin[1] + " L" + point + " ";
    }

    return d;
}

function lerp(a, b, t) {
    return a + (b - a) * t;
}

function dotAt(mission, to) {
    const p = waitProgress(mission);
    const leg = p < 0.5 ? p * 2 : (1 - p) * 2;

    return [lerp(HOME_POINT[0], to[0], leg).toFixed(1), lerp(HOME_POINT[1], to[1], leg).toFixed(1)];
}

function regionMapHtml() {
    let nodes = "";

    for (const key of REGION_KEYS) {
        const data = regionData(key);
        const pin = REGION_POINTS[key];
        const name = data ? data.name : key;

        nodes +=
            '<g class="region-node k-' + key + (key === regionPick ? " selected" : "") + '"' +
            ' data-action="region" data-key="' + key + '" role="button" tabindex="0"' +
            ' aria-label="' + esc(name) + '">' +
                '<path class="shape" d="' + REGION_SHAPES[key] + '"/>' +
                '<path class="facet" d="' + facetPath(key) + '"/>' +
                '<circle class="pin" cx="' + pin[0] + '" cy="' + pin[1] + '" r="5"/>' +
                '<text x="' + pin[0] + '" y="' + (pin[1] + 20) + '" text-anchor="middle">' +
                    esc(name) + "</text>" +
            "</g>";
    }

    let routes = "";
    let dots = "";

    for (const mission of G.academy.missions) {
        if (mission.status !== "traveling") continue;

        const to = REGION_POINTS[mission.region];

        routes +=
            '<line class="route k-' + mission.region + '" x1="' + HOME_POINT[0] + '" y1="' + HOME_POINT[1] +
            '" x2="' + to[0] + '" y2="' + to[1] + '"/>';

        dots +=
            '<circle class="scout-dot k-' + mission.region + '" data-scout-dot="' + mission.id +
            '" cx="' + dotAt(mission, to)[0] + '" cy="' + dotAt(mission, to)[1] + '" r="5"/>';
    }

    const home =
        '<g class="home-node"><circle cx="' + HOME_POINT[0] + '" cy="' + HOME_POINT[1] + '" r="6"/>' +
        '<text x="' + (HOME_POINT[0] + 12) + '" y="' + (HOME_POINT[1] + 4) + '">Club</text></g>';

    return (
        '<svg viewBox="0 0 600 300" role="img" aria-label="Tablero de ojeadores">' +
            mapGridHtml() + nodes + routes + home + dots +
        "</svg>"
    );
}

function regionChipsHtml() {
    let html = "";

    for (const key of REGION_KEYS) {
        const data = regionData(key);

        html +=
            '<button class="region-chip k-' + key + (key === regionPick ? " selected" : "") + '"' +
            ' data-action="region" data-key="' + key + '">' + esc(data ? data.name : key) + "</button>";
    }

    return html;
}

function styleLine(region) {
    const labels = ["ATA", "DEF", "FIS"];
    const parts = [];

    region.style.forEach((value, i) => {
        const delta = Math.round((value - 1) * 100);
        if (delta !== 0) {
            parts.push(labels[i] + " " + (delta > 0 ? "+" : "−") + Math.abs(delta) + " %");
        }
    });

    let line = parts.length ? parts.join(" · ") : "Sin sesgo de estilo";

    if (region.xp !== 1) {
        line += " · Crecen +" + Math.round((region.xp - 1) * 100) + " %";
    }

    return line;
}

function regionCardHtml() {
    const region = regionData(regionPick);
    if (!region) return "";

    const free = freeScouts();
    const poor = G.coins < region.cost;
    let reason = "";

    if (free <= 0) reason = "No tenés ojeadores libres";
    else if (poor) reason = "Te faltan $" + (region.cost - G.coins);

    const arrive = region.level > 0 ? "más hechos" : (region.level < 0 ? "verdes" : "=");

    return (
        '<div class="region-head k-' + region.key + '">' +
            "<h4>" + esc(region.name) + "</h4>" +
            "<span>" + esc(region.tagline) + "</span>" +
        "</div>" +
        '<div class="stat-chips">' +
            '<span class="stat-chip"><i>Costo</i><b>$' + region.cost + "</b></span>" +
            '<span class="stat-chip"><i>Viaje</i><b>' + matchesText(region.matches) + "</b></span>" +
            '<span class="stat-chip"><i>Talento</i><b>' + signedPct(region.talent) + "</b></span>" +
            '<span class="stat-chip"><i>Llegan</i><b>' + arrive + "</b></span>" +
        "</div>" +
        '<div class="region-style">' + esc(styleLine(region)) + "</div>" +
        specialtyChipsHtml(region) +
        '<div class="switch">' + positionSwitchHtml("scout-pos", scoutPos, region) + "</div>" +
        '<p class="note spec-hint">' + esc(specialtyHint(region)) + "</p>" +
        '<p class="note">Cualquiera: +2 % de talento' +
            (region.age_min > 16 ? " · Desde los " + region.age_min + " años" : "") + "</p>" +
        '<button class="btn-main" data-action="scout"' +
            (busy || free <= 0 || poor ? " disabled" : "") +
            (reason ? ' title="' + reason + '"' : "") + ">" +
            "Mandar ojeador ($" + region.cost + " · " + matchesText(region.matches) + ")</button>"
    );
}

function miniYouthHtml(youth) {
    return (
        '<div class="slot-youth rarity-' + youth.rarity + '">' +
            faceHtml(youth, 28, myColors(), "slot-face") +
            '<b class="mini-ovr">' + Math.round(youth.overall) + "</b>" +
            '<span class="slot-youth-name">' + playerFlagHtml(youth.country) + esc(youth.name) + "</span>" +
            '<span class="card-pos">' + youth.position + "</span>" +
            '<span class="rarity-tag">' + esc(youth.rarity_name) + "</span>" +
            (youth.trait ? traitChip(youth, true) : "") +
        "</div>"
    );
}

function scoutSlotsHtml() {
    let html = "";
    const missions = G.academy.missions;

    for (const mission of missions) {
        const where = esc(mission.region_name) + " · " + (mission.position || "Cualq.");

        if (mission.status === "waiting") {
            html +=
                '<div class="scout-slot waiting k-' + mission.region + '">' +
                    '<div class="slot-line"><span>' + where + "</span></div>" +
                    miniYouthHtml(mission.youth) +
                    '<span class="note">Esperando lugar en la cantera' +
                        (mission.waiting_count > 1
                            ? ": " + mission.waiting_count + " juveniles"
                            : "") + "</span>" +
                "</div>";
        } else {
            html +=
                '<div class="scout-slot traveling k-' + mission.region + '">' +
                    '<div class="slot-line"><span>' + where + "</span>" +
                        '<b class="mono">Vuelve en ' + matchesText(mission.matches_left) + "</b></div>" +
                    '<div class="progress"><div class="progress-fill" style="transform:scaleX(' +
                        waitProgress(mission) + ')"></div></div>' +
                "</div>";
        }
    }

    for (let i = missions.length; i < G.academy.scout_slots; i++) {
        html += '<div class="scout-slot idle">Ojeador libre</div>';
    }

    return html;
}

// =========================================================
// V14: ENTRENAR JUVENILES
// =========================================================

function youthTrainHtml(youth) {
    const isMax = multiplier === "max";
    const cost = isMax ? youth.train_max_cost : youth.train_cost * multiplier;
    let reason = "";

    if (youth.loan) reason = "Está a préstamo: no entrena acá";
    else if (!youth.can_train) reason = "Ya no puede mejorar en la cantera: subilo al plantel";
    else if (G.coins < youth.train_cost) reason = "Te faltan $" + (youth.train_cost - G.coins);
    else if (!isMax && G.coins < cost) reason = "Alcanza para menos de x" + multiplier;

    const disabled = busy || !youth.can_train || G.coins < youth.train_cost;
    const maxed = youth.trained_talent + youth.talent_room;
    const share = maxed > 0 ? Math.round(youth.trained_talent / maxed * 100) : 100;

    return (
        '<div class="youth-train">' +
            '<div class="youth-train-head"><span>Mejorado entrenando +' +
                (youth.trained_talent * 100).toFixed(1) + "%</span>" +
                "<small>" + (youth.talent_room > 0
                    ? "faltan +" + (youth.talent_room * 100).toFixed(1) + "%"
                    : "al máximo") + "</small></div>" +
            '<div class="bar"><div class="bar-fill potential-room" style="width:' + share + '%"></div></div>' +
            '<button class="btn-secondary youth-train-btn" data-action="youth-train" data-id="' + youth.id + '"' +
                (disabled ? " disabled" : "") + (reason ? ' title="' + reason + '"' : "") + ">" +
                (youth.can_train ? (isMax ? "Entrenar al máx" : "Entrenar x" + multiplier) + " ($" + cost + ")" : (youth.loan ? "Está afuera" : "Sin margen")) +
            "</button>" +
        "</div>"
    );
}

function youthLoanHtml(youth) {
    if (youth.loan) {
        return '<div class="youth-loan away">' +
            '<span>A préstamo en <b>' + esc(youth.loan.club) + "</b> · XP x" + youth.loan.xp_mult +
                " · vuelve en " + matchesText(youth.loan.matches_left) + "</span>" +
            '<button class="btn-small" data-action="youth-recall" data-id="' + youth.id + '"' +
                (busy ? " disabled" : "") + ">Repatriar</button>" +
        "</div>";
    }

    if (youth.age < 17) {
        return '<div class="youth-loan"><span>Se puede prestar desde los 17.</span></div>';
    }

    return '<div class="youth-loan">' +
        "<span>Prestalo 20 partidos: rinde el doble de XP, pero no entrena ni sube.</span>" +
        '<button class="btn-small" data-action="youth-loan" data-id="' + youth.id + '"' +
            (busy || !youth.can_loan ? " disabled" : "") +
            (!youth.can_loan ? ' title="Ya hay 2 juveniles a préstamo"' : "") + ">Prestar</button>" +
    "</div>";
}

function youthHtml(youth) {
    const full = benchFull();
    const poor = G.coins < youth.promote_cost;
    let reason = "";

    if (youth.loan) reason = "Está a préstamo";
    else if (full) reason = "El banco está lleno";
    else if (poor) reason = "Te faltan $" + (youth.promote_cost - G.coins);

    const disabled = busy || full || poor || !!youth.loan;
    const attrs = (disabled ? " disabled" : "") + (reason ? ' title="' + reason + '"' : "");
    const armed = youthSellArmed && youthSellArmed.id === youth.id && Date.now() < youthSellArmed.until;

    let picker = "";

    if (youthPick === youth.id) {
        picker = '<div class="choices">';
        for (const starter of startersOf(youth.position)) {
            picker +=
                '<button class="choice rarity-' + starter.rarity + '" data-action="youth-replace"' +
                ' data-id="' + youth.id + '" data-starter="' + starter.id + '">' +
                esc(lastName(starter.name)) + " · " + Math.round(starter.overall) + "</button>";
        }
        picker += "</div>";
    }

    const xpLine = youth.capped
        ? "Nv " + youth.level + " · en el tope"
        : "Nv " + youth.level + " → tope " + G.academy.level_cap;

    const capLine = youth.promote_level_cap === youth.promote_level_cap_full
        ? "Techo si sube: " + youth.promote_level_cap
        : "Techo si sube ahora: " + youth.promote_level_cap +
          " · con cantera completa: " + youth.promote_level_cap_full;

    return (
        '<article class="youth offer rarity-' + youth.rarity + '" data-youth="' + youth.id + '">' +
            '<div class="offer-head">' +
                faceHtml(youth, 52, myColors(), "offer-face") +
                '<div class="offer-ovr">' + Math.round(youth.overall) + "</div>" +
                '<div class="offer-id">' +
                    '<h4 class="offer-name">' + playerFlagHtml(youth.country, 16, 11) + esc(youth.name) + "</h4>" +
                    '<div class="offer-level">' + youth.age + " años · " + esc(youth.region_name) +
                        ' <span class="card-pos">' + youth.position + "</span></div>" +
                    '<span class="rarity-tag">' + esc(youth.rarity_name) + "</span>" +
                    (youth.trait ? " " + traitChip(youth) : "") +
                    (youth.loan ? ' <span class="loan-tag">A préstamo</span>' : (youth.capped ? ' <span class="ready-tag">Listo para subir</span>' : "")) +
                "</div>" +
            "</div>" +
            '<div class="stat-chips">' +
                '<span class="stat-chip"><i>ATA</i><b>' + youth.ataque + "</b></span>" +
                '<span class="stat-chip"><i>DEF</i><b>' + youth.defensa + "</b></span>" +
                '<span class="stat-chip"><i>FIS</i><b>' + youth.fisico + "</b></span>" +
            "</div>" +
            pipsHtml(youth.talent) +
            '<div class="bar"><div class="bar-fill" data-yxp-fill="' + youth.id + '"></div></div>' +
            '<div class="xp-text"><span>' + xpLine + '</span> <span data-yxp-text="' + youth.id + '"></span></div>' +
            '<div class="cap-line">' + capLine + "</div>" +
            youthTrainHtml(youth) +
            youthLoanHtml(youth) +
            '<div class="youth-actions">' +
                '<button class="btn-secondary" data-action="youth-promote" data-id="' + youth.id + '"' +
                    attrs + ">Al banco ($" + youth.promote_cost + ")</button>" +
                '<button class="btn-main" data-action="youth-starter" data-id="' + youth.id + '"' +
                    attrs + ">De titular</button>" +
                '<button class="btn-ghost danger' + (armed ? " armed" : "") + '"' +
                    ' data-action="youth-sell" data-id="' + youth.id + '"' +
                    (busy || youth.loan ? " disabled" : "") + ">" +
                    (armed ? "¿Seguro?" : "Vender $" + youth.sell_value) + "</button>" +
            "</div>" +
            picker +
        "</article>"
    );
}

function academyYouthsHtml() {
    let html = "";
    const youths = G.academy.youths;

    for (let i = 0; i < G.academy.size; i++) {
        html += youths[i]
            ? youthHtml(youths[i])
            : '<div class="youth empty-slot">Lugar libre</div>';
    }

    return html;
}

function renderAcademy() {
    const academy = G.academy;

    $("academy-cap").textContent = academy.level_cap;
    $("academy-count").textContent = academy.youths.length + "/" + academy.size;
    $("scout-count").textContent = academy.missions.length + "/" + academy.scout_slots;

    setHtml($("region-map"), regionMapHtml());
    setHtml($("region-chips"), regionChipsHtml());
    setHtml($("region-card"), regionCardHtml());
    setHtml($("scout-slots"), scoutSlotsHtml());
    setHtml($("academy-youths"), academyYouthsHtml());

    paintYouths();
}

function paintYouths() {
    if (!G) return;

    const elapsed = elapsedSeconds();

    for (const youth of G.academy.youths) {
        let xp = youth.xp + youth.xp_per_sec * elapsed;
        xp = Math.min(xp, youth.xp_needed);

        const percent = youth.capped ? 100 : (xp / youth.xp_needed) * 100;
        const text = youth.capped ? "" : Math.floor(xp) + " / " + youth.xp_needed + " XP";

        document.querySelectorAll('[data-yxp-fill="' + youth.id + '"]').forEach(el => {
            el.style.width = percent + "%";
        });

        document.querySelectorAll('[data-yxp-text="' + youth.id + '"]').forEach(el => {
            el.textContent = text;
        });
    }
}


// =========================================================
// MENSAJES Y MODAL
// =========================================================

function renderMessages() {
    let html = "";

    for (const message of [...G.messages].reverse()) {
        html += "<li>" + esc(message) + "</li>";
    }

    setHtml($("messages"), html);
}

function plural(count, one, many) {
    return count + " " + (count === 1 ? one : many);
}

function renderOfflineAuto(auto) {
    const box = $("offline-auto");

    if (!auto || (!auto.played && !auto.waiting)) {
        box.classList.add("hidden");
        return;
    }

    let html = "";

    if (auto.played) {
        html +=
            "<p>Mientras no estabas, el cuerpo técnico jugó <b>" + plural(auto.played, "partido", "partidos") +
            "</b>: " + auto.won + "-" + auto.drawn + "-" + auto.lost +
            ", <b>+$" + auto.coins + "</b>.</p>";
    }

    if (auto.log && auto.log.length) {
        html += '<ul class="auto-log">';
        for (const line of auto.log) html += "<li>" + esc(line) + "</li>";
        html += "</ul>";
    }

    const extra = [];

    if (auto.promotions) extra.push("Ascendiste " + plural(auto.promotions, "vez", "veces") + ".");
    if (auto.relegations) extra.push("Descendiste " + plural(auto.relegations, "vez", "veces") + ".");
    if (auto.seasons) extra.push("Se jugaron " + plural(auto.seasons, "temporada nueva", "temporadas nuevas") + ".");
    if (auto.trophies && auto.trophies.length) extra.push("Ganaste: " + auto.trophies.join(", ") + ".");
    if (auto.retired && auto.retired.length) extra.push("Se retiraron: " + auto.retired.join(", ") + ".");
    if (auto.waiting) extra.push("El cuerpo técnico te espera para arrancar la temporada.");

    for (const line of extra) html += '<p class="auto-extra">' + esc(line) + "</p>";

    box.classList.remove("hidden");
    setHtml(box, html);
}

function renderOffline() {
    const report = G.offline_report;
    const modal = $("offline-modal");

    if (!report) {
        modal.classList.add("hidden");
        return;
    }

    $("offline-time").textContent = formatDuration(report.seconds);
    $("offline-xp").textContent = report.xp_each;
    $("offline-levels").textContent = "+" + report.levels_gained;
    const stadium = report.coins || 0;
    const players = report.player_coins || 0;

    $("offline-coins").textContent = "+$" + stadium;
    $("offline-coins-row").classList.toggle("hidden", !(stadium > 0));
    $("offline-player-coins").textContent = "+$" + players;
    $("offline-player-coins-row").classList.toggle("hidden", !(players > 0));
    const loanPaid = report.loan_paid || 0;

    $("offline-loan").textContent = "-$" + loanPaid;
    $("offline-loan-row").classList.toggle("hidden", !(loanPaid > 0));
    $("offline-total").textContent = "+$" + (stadium + players);
    $("offline-total-row").classList.toggle("hidden", !(stadium > 0 && players > 0));
    $("offline-cap").textContent =
        "El progreso offline tiene un tope de " + (G.income.offline_cap / 3600) + " horas.";
    $("offline-cap").classList.toggle("hidden", !report.capped);

    renderOfflineAuto(report.auto);

    modal.classList.remove("hidden");
}


// =========================================================
// BOTONES
// =========================================================

function renderButtons() {
    if (!G) return;

    renderSquad();
    renderBench();
    renderFacilities();
    renderMarket();
    renderBids();
    renderSearch();
    renderAcademy();
    renderCooldown();
    renderEconomy();
    renderXp();
}


// =========================================================
// IDENTIDAD DEL CLUB
// =========================================================

const CREST_SHAPE_LABELS = {
    classic: "Clásico", round: "Redondo", french: "Francés", modern: "Moderno",
    badge: "Insignia", oval: "Óvalo", hexagon: "Hexágono", banner: "Estandarte",
    iberian: "Ibérico", diamond: "Rombo"
};

const CREST_PATTERN_LABELS = [
    "Liso", "Bastones", "Franja", "Banda", "Mitad", "Cuartos", "Chevrón", "Aros",
    "Pinstripe", "Doble", "Banda inversa", "Ajedrez", "Tricolor horizontal",
    "Tricolor vertical", "Franja central", "Cruz", "Aspa", "Chevrón y franja",
    "Mitad y franja", "Borde", "Estrellas", "Estrellitas",
    "Estrellas medianas", "Lunares", "Ondas", "Zigzag", "Rombos", "Rayos",
    "Diagonal izquierda", "Diagonal derecha", "Cuña", "Chevrones", "Aros finos",
    "Cuadrícula", "Cruz en X"
];

const CREST_EMBLEM_LABELS = {
    initials: "Iniciales", star: "Estrella", ball: "Pelota",
    sun: "Sol", crown: "Corona", none: "Nada",
    tower: "Castillo", anchor: "Ancla", bolt: "Rayo", wings: "Alas", tree: "Árbol",
    mountain: "Montaña", shieldcross: "Cruz", laurel: "Laurel", ship: "Barco",
    bull: "Cuernos", flame: "Llama", wave: "Olas",
    eagle: "Águila", horse: "Caballo", lion: "León", key: "Llave", trophy: "Copa",
    heart: "Corazón", compass: "Brújula", gate: "Puerta", hammer: "Martillo",
    swords: "Espadas"
};

const CREST_RIBBON_LABELS = {
    none: "Sin cinta", straight: "Recta", curved: "Curva", top: "Arriba", scroll: "Pergamino"
};

const CREST_WREATH_LABELS = {
    none: "Sin ramas", laurel: "Laurel", fern: "Helechos", palm: "Palmas", wheat: "Trigo", oak: "Roble"
};

const CREST_NAME_LABELS = {
    none: "Sin nombre", diag_up: "Diagonal ↗", diag_down: "Diagonal ↘",
    arc_top: "Arco arriba", arc_bottom: "Arco abajo", horizontal: "Horizontal"
};

const CREST_TOPPER_LABELS = {
    none: "Nada", crown: "Corona", star: "Estrella", ball: "Pelota",
    laurel_crown: "Laurel", three_stars: "Tres estrellas"
};

const CREST_BORDER_LABELS = {
    single: "Simple", double: "Doble", thick: "Grueso", gold: "Dorado", dashed: "Punteado", none: "Sin borde"
};

const CREST_SECTIONS = [
    ["shape", "Forma y diseño"], ["colors", "Colores"], ["kit", "Camisetas"],
    ["emblem", "Emblema y texto"], ["extras", "Adornos"]
];

const KIT_PATTERNS = [
    ["liso", "Lisa"], ["rayas", "Rayas"], ["franja", "Franja"], ["banda", "Banda"], ["mitades", "Mitades"]
];

const KIT_SIDES = [["home", "Titular"], ["away", "Alternativa"]];

const KIT_BODY = "M30 8 L10 20 L2 44 L18 52 L24 40 L24 92 L76 92 L76 40 L82 52 L98 44 L90 20 L70 8 Q50 24 30 8Z";

// Camiseta dibujada (editor): kit = {p, s, pattern}; el id evita choques entre recortes
function kitShirtSvg(kit, size, id) {
    const patterned = faceKitPatterned(kit);

    return (
        '<svg class="kit-shirt" viewBox="0 0 100 100" width="' + size + '" height="' + size + '" aria-hidden="true" focusable="false">' +
        (patterned ? '<clipPath id="' + id + '"><path d="' + KIT_BODY + '"/></clipPath>' : "") +
        '<path d="' + KIT_BODY + '" fill="' + kit.p + '"/>' +
        (patterned ? '<g clip-path="url(#' + id + ')" fill="' + kit.s + '">' + kitShapes(kit.pattern, 2, 8, 96, 84) + "</g>" : "") +
        '<path d="M30 8 Q50 24 70 8" fill="none" stroke="' + kit.s + '" stroke-width="5" stroke-linecap="round"/>' +
        '<path d="' + KIT_BODY + '" fill="none" stroke="rgba(0,0,0,0.5)" stroke-width="2" stroke-linejoin="round"/>' +
        "</svg>"
    );
}

// Las camisetas por defecto salen de los colores del escudo
function kitFromCrest(spec) {
    const p = spec.primary === undefined ? 0 : spec.primary;
    const s = spec.secondary === undefined ? 10 : spec.secondary;

    return {
        home: {pattern: "liso", c1: p, c2: s},
        away: {pattern: "liso", c1: s, c2: p}
    };
}

function draftKit() {
    return clubDraft.kitCustom ? clubDraft.kit : kitFromCrest(draftCrestSpec());
}

function kitEditorHtml() {
    const kit = draftKit();
    let html =
        '<button type="button" class="btn-ghost ce-auto' + (clubDraft.kitCustom ? "" : " active") +
            '" data-ce="kit" data-kit="auto">Colores del escudo</button>' +
        '<span class="ce-hint">La alternativa se usa de visitante cuando los dos visten parecido.</span>';

    for (const [side, title] of KIT_SIDES) {
        const item = kit[side];
        const colors = kitColors(item);
        let patterns = "";
        let c1 = "";
        let c2 = "";

        for (const [pattern, label] of KIT_PATTERNS) {
            patterns += '<button type="button" class="ce-opt ce-emblem' + (item.pattern === pattern ? " active" : "") +
                '" data-ce="kit" data-kit="' + side + '" data-field="pattern" data-value="' + pattern + '">' +
                kitShirtSvg({...colors, pattern: pattern}, 34, "ks-" + side + "-" + pattern) + "<span>" + label + "</span></button>";
        }

        for (let i = 0; i < CREST_COLORS.length; i++) {
            c1 += '<button type="button" class="swatch' + (i === item.c1 ? " active" : "") +
                '" data-ce="kit" data-kit="' + side + '" data-field="c1" data-value="' + i +
                '" style="background:' + CREST_COLORS[i] + '" aria-label="Color ' + (i + 1) + '"></button>';
            c2 += '<button type="button" class="swatch' + (i === item.c2 ? " active" : "") +
                '" data-ce="kit" data-kit="' + side + '" data-field="c2" data-value="' + i +
                '" style="background:' + CREST_COLORS[i] + '" aria-label="Color ' + (i + 1) + '"></button>';
        }

        html +=
            '<div class="kit-row"><div class="kit-preview">' + kitShirtSvg(colors, 64, "kp-" + side) + "</div>" +
            "<h4>" + title + "</h4></div>" +
            '<div class="ce-grid">' + patterns + "</div>" +
            '<span class="ce-hint">Color de la camiseta</span><div class="ce-swatches">' + c1 + "</div>" +
            '<span class="ce-hint">Color del dibujo y el cuello</span><div class="ce-swatches">' + c2 + "</div>";
    }

    return html;
}

function clubEditorKit(side, field, value) {
    if (side === "auto") {
        clubDraft.kitCustom = false;
        renderClubEditor();
        return;
    }

    const kit = JSON.parse(JSON.stringify(draftKit()));
    const item = kit[side];

    if (field === "pattern") {
        item.pattern = value;
    } else {
        const index = parseInt(value, 10);
        const other = field === "c1" ? "c2" : "c1";

        // Los dos colores son distintos: si chocan, se intercambian
        if (item[other] === index) item[other] = item[field];

        item[field] = index;
    }

    clubDraft.kit = kit;
    clubDraft.kitCustom = true;
    renderClubEditor();
}

let clubDraft = null;

function clubEditorOpen() {
    return !$("club-modal").classList.contains("hidden");
}

function renderIdentity() {
    const club = G.club;
    const nickname = club.nickname
        ? '<p class="identity-nick">' + esc(club.nickname) + "</p>"
        : '<p class="identity-nick blank">Sin apodo</p>';
    const stadium = club.stadium
        ? "Estadio: <b>" + esc(club.stadium) + "</b>"
        : "Sin nombre de estadio";

    setHtml($("identity-card"),
        '<button class="identity-crest" data-club-edit title="Personalizar club">' +
            crestSvg(G.club_name, 64, true, "id") +
        "</button>" +
        '<div class="identity-body">' +
            '<p class="identity-kicker">Identidad del club</p>' +
            '<h3 class="identity-name">' + esc(G.club_name) + "</h3>" +
            nickname +
            '<p class="identity-line">' + stadium + "</p>" +
            '<p class="identity-line identity-country">' +
                flagSvg(club.flag, 24, 16) + "<span>" + esc(club.country_name) + "</span></p>" +
        "</div>" +
        '<button class="btn-ghost identity-btn" data-club-edit>Personalizar</button>'
    );
}

// =========================================================
// PRESTAMOS
// =========================================================

function renderLoans() {
    const loans = G.loans;

    if (!loans) return;

    const full = !loans.can_take;
    let offers = "";

    for (const offer of loans.offers) {
        offers +=
            '<button class="btn-secondary loan-offer" data-action="loan-take" data-size="' + offer.size + '"' +
                (full ? " disabled" : "") + ">" +
                "<span>" + offer.label + "</span>" +
                "<b>" + money(offer.amount) + "</b>" +
                "<small>Devolvés " + money(offer.debt) + "</small>" +
            "</button>";
    }

    let active = "";

    for (const loan of loans.active) {
        active +=
            '<div class="loan-row">' +
                '<div class="loan-info">' +
                    "<b>Préstamo de " + money(loan.amount) + "</b>" +
                    "<span>Faltan " + money(loan.remaining) + " de " + money(loan.debt) + "</span>" +
                    '<div class="bar thin"><div class="bar-fill" style="width:' + loan.percent + '%"></div></div>' +
                "</div>" +
                '<button class="btn-ghost" data-action="loan-payoff" data-id="' + loan.id + '"' +
                    (G.coins < loan.remaining ? " disabled" : "") + ">Cancelar (" + money(loan.remaining) + ")</button>" +
            "</div>";
    }

    setHtml($("loans-card"),
        '<p class="identity-kicker">Préstamos</p>' +
        '<p class="loan-text">Cada préstamo activo te descuenta el 20% de los ingresos para pagarlo (con 25% de interés). ' +
            "Hasta " + loans.max + " a la vez." +
            (loans.cut > 0 ? " Ahora: −" + loans.cut + "%." : "") + "</p>" +
        '<div class="loan-offers">' + offers + "</div>" +
        (active ? '<div class="loan-list">' + active + "</div>" : "")
    );
}

async function doLoanTake(size) {
    const offer = G.loans.offers.find(o => o.size === size);

    if (!offer) return;

    const cut = G.loans.cut + 20;

    if (!confirm("¿Pedir un préstamo de " + money(offer.amount) + "? Vas a devolver " + money(offer.debt) +
        " y los ingresos bajan al " + (100 - cut) + "% hasta pagarlo.")) return;

    await post("api/loan/take", {size: size});
}

async function doLoanPayoff(id) {
    await post("api/loan/payoff", {loan_id: id});
}

function draftCrestSpec() {
    if (clubDraft.auto) return crestAutoSpec(clubDraft.name.trim() || G.club_name);

    return clubDraft.spec;
}

function draftInitials() {
    const short = clubDraft.short.trim().toUpperCase();

    return short || crestInitials(clubDraft.name.trim() || G.club_name);
}

function openClubEditor() {
    if (!G || clubEditorOpen()) return;

    const club = G.club;

    clubDraft = {
        name: G.club_name,
        short: club.short,
        nickname: club.nickname,
        stadium: club.stadium,
        country: club.country,
        auto: !club.crest,
        open: {shape: true},
        kit: club.kit ? JSON.parse(JSON.stringify(club.kit)) : null,
        kitCustom: !!club.kit,
        spec: club.crest ? {...club.crest} : crestAutoSpec(G.club_name)
    };

    let options = "";

    const sortedCountries = [...G.countries].sort((a, b) => a.name.localeCompare(b.name, "es"));

    for (const country of sortedCountries) {
        options += '<option value="' + country.code + '"' +
            (country.code === clubDraft.country ? " selected" : "") + ">" +
            esc(country.name) + "</option>";
    }

    setHtml($("club-form"),
        '<label class="ce-field">Nombre del club' +
            '<input type="text" id="ce-name" maxlength="30" autocomplete="off" value="' + esc(clubDraft.name) + '"></label>' +
        '<div class="ce-row">' +
            '<label class="ce-field ce-short">Iniciales' +
                '<input type="text" id="ce-short" maxlength="3" autocomplete="off" value="' + esc(clubDraft.short) + '"></label>' +
            '<label class="ce-field">Apodo' +
                '<input type="text" id="ce-nickname" maxlength="24" autocomplete="off" value="' + esc(clubDraft.nickname) + '"></label>' +
        "</div>" +
        '<label class="ce-field">Estadio' +
            '<input type="text" id="ce-stadium" maxlength="30" autocomplete="off" value="' + esc(clubDraft.stadium) + '"></label>' +
        '<label class="ce-field">País' +
            '<span class="ce-country"><span id="ce-flag"></span>' +
            '<select id="ce-country">' + options + "</select></span>" +
            '<span class="ce-hint">Los rivales cambian según el país a partir de la próxima temporada.</span></label>'
    );

    $("club-error").textContent = "";
    $("club-modal").classList.remove("hidden");

    renderClubEditor();
    $("ce-name").focus();
}

function closeClubEditor() {
    $("club-modal").classList.add("hidden");
    clubDraft = null;
}

function swatchesHtml(kind, current) {
    let html = "";

    if (kind === "tertiary") {
        html += '<button type="button" class="swatch swatch-none' + (current === undefined || current === null ? " active" : "") +
            '" data-ce="tertiary" data-value="none" title="Sin tercer color" aria-label="Sin tercer color">Sin tercer color</button>';
    }

    for (let i = 0; i < CREST_COLORS.length; i++) {
        html += '<button type="button" class="swatch' + (i === current ? " active" : "") +
            '" data-ce="' + kind + '" data-value="' + i + '" style="background:' +
            CREST_COLORS[i] + '" aria-label="Color ' + (i + 1) + '"></button>';
    }

    return html;
}

function renderClubEditor() {
    if (!clubDraft) return;

    const spec = draftCrestSpec();
    const initials = draftInitials();
    const mini = (changes, ctx) =>
        crestFromSpec({...spec, ...changes}, initials, 34, false, ctx);

    // Las formas, diseños y emblemas se muestran sin adornos para que se lean
    const bare = {
        wreath: undefined, topper: undefined, ribbon: undefined, ribbon_style: undefined,
        name_text: undefined, year: undefined, text: undefined, stars: undefined
    };

    let shapes = "";
    for (const shape of G.crest_options.shapes) {
        shapes += '<button type="button" class="ce-opt' + (spec.shape === shape ? " active" : "") +
            '" data-ce="shape" data-value="' + shape + '" title="' + CREST_SHAPE_LABELS[shape] + '">' +
            mini({...bare, shape: shape, emblem: "none"}, "ces-" + shape) + "</button>";
    }

    let patterns = "";
    for (let i = 0; i < G.crest_options.patterns; i++) {
        patterns += '<button type="button" class="ce-opt' + (spec.pattern === i ? " active" : "") +
            '" data-ce="pattern" data-value="' + i + '" title="' + CREST_PATTERN_LABELS[i] + '">' +
            mini({...bare, pattern: i, emblem: "none"}, "cep-" + i) + "</button>";
    }

    let emblems = "";
    for (const emblem of G.crest_options.emblems) {
        emblems += '<button type="button" class="ce-opt ce-emblem' + (spec.emblem === emblem ? " active" : "") +
            '" data-ce="emblem" data-value="' + emblem + '">' +
            (emblem === "none" ? '<span class="ce-none"></span>' : mini({...bare, emblem: emblem}, "cee-" + emblem)) +
            "<span>" + CREST_EMBLEM_LABELS[emblem] + "</span></button>";
    }

    let starsHtml = "";
    for (let n = 0; n <= 5; n++) {
        starsHtml += '<button type="button" class="ce-opt ce-star-opt' + ((spec.stars || 0) === n ? " active" : "") +
            '" data-ce="stars" data-value="' + n + '">' + (n === 0 ? "Sin" : n + "&#9733;") + "</button>";
    }

    // Botones con mini escudo para las opciones de adornos
    const options = (kind, values, labels, current, changes) => {
        let html = "";

        for (const value of values) {
            html += '<button type="button" class="ce-opt ce-emblem' + (current === value ? " active" : "") +
                '" data-ce="' + kind + '" data-value="' + value + '">' +
                mini({...bare, ...changes(value)}, "ce" + kind + "-" + value) + "<span>" + labels[value] + "</span></button>";
        }

        return '<div class="ce-grid">' + html + "</div>";
    };
    const opts = G.crest_options;
    const ribbonNow = crestRibbonKind(spec);
    const hasYear = spec.year !== undefined && spec.year !== null;
    const wreathColors = swatchesHtml("wreath_color", spec.wreath_color === undefined ? 15 : spec.wreath_color);

    const sections = {
        shape:
            '<button type="button" class="btn-ghost ce-auto' + (clubDraft.auto ? " active" : "") +
                '" data-ce="auto">Escudo automático</button>' +
            '<h4>Forma</h4><div class="ce-grid">' + shapes + "</div>" +
            '<h4>Diseño</h4><div class="ce-grid">' + patterns + "</div>" +
            "<h4>Borde</h4>" + options("border", opts.borders, CREST_BORDER_LABELS, spec.border || "single",
                v => ({border: v === "single" ? undefined : v, emblem: "none"})),
        colors:
            '<h4>Color principal</h4><div class="ce-swatches">' + swatchesHtml("primary", spec.primary) + "</div>" +
            '<h4>Color secundario</h4><div class="ce-swatches">' + swatchesHtml("secondary", spec.secondary) + "</div>" +
            '<h4>Tercer color</h4><div class="ce-swatches">' + swatchesHtml("tertiary", spec.tertiary) + "</div>",
        kit: kitEditorHtml(),
        emblem:
            '<h4>Emblema</h4><div class="ce-grid">' + emblems + "</div>" +
            '<h4>Texto</h4><input type="text" class="ce-input" id="ce-text" maxlength="' + opts.text_max +
                '" autocomplete="off" placeholder="Iniciales" value="' + esc(spec.text || "") + '">' +
            '<span class="ce-hint">Hasta ' + opts.text_max + " letras, números o espacios. Vacío usa las iniciales.</span>" +
            "<h4>Nombre en el escudo</h4>" +
            options("name_text", opts.name_texts, CREST_NAME_LABELS, spec.name_text || "none",
                v => ({name_text: v === "none" ? undefined : v})) +
            '<span class="ce-hint">Las diagonales tapan el emblema.</span>' +
            '<h4>Año de fundación</h4><div class="ce-year-row">' +
                '<input type="number" class="ce-input" id="ce-year" min="' + opts.year_min + '" max="' + opts.year_max +
                    '" inputmode="numeric" value="' + (hasYear ? spec.year : "") + '"' + (hasYear ? "" : " disabled") + ">" +
                '<label class="ce-check"><input type="checkbox" data-ce="no_year"' + (hasYear ? "" : " checked") +
                    "> Sin año</label></div>",
        extras:
            '<h4>Estrellas</h4><div class="ce-grid ce-stars">' + starsHtml + "</div>" +
            "<h4>Cinta</h4>" + options("ribbon_style", opts.ribbons, CREST_RIBBON_LABELS, ribbonNow,
                v => ({
                    ribbon: v === "straight" ? true : undefined,
                    ribbon_style: v === "none" || v === "straight" ? undefined : v
                })) +
            "<h4>Ramas</h4>" + options("wreath", opts.wreaths, CREST_WREATH_LABELS, spec.wreath || "none",
                v => ({wreath: v === "none" ? undefined : v})) +
            '<div class="ce-swatches ce-wreath-colors">' + wreathColors + "</div>" +
            "<h4>Adorno arriba</h4>" + options("topper", opts.toppers, CREST_TOPPER_LABELS, spec.topper || "none",
                v => ({topper: v === "none" ? undefined : v}))
    };

    let body = "";

    for (const [key, title] of CREST_SECTIONS) {
        body += '<details class="ce-sec" data-sec="' + key + '"' + (clubDraft.open[key] ? " open" : "") + "><summary>" +
            title + "</summary>" + sections[key] + "</details>";
    }

    const focus = document.activeElement;
    const keep = focus && focus.id && $("ce-crest").contains(focus)
        ? {id: focus.id, value: focus.value, start: focus.selectionStart} : null;

    setHtml($("ce-preview"), crestFromSpec(spec, initials, 96, true, "cev"));
    setHtml($("ce-crest"), body);

    if (keep && $(keep.id)) {
        const field = $(keep.id);

        field.value = keep.value;
        field.focus();

        try {
            field.setSelectionRange(keep.start, keep.start);
        } catch (error) {
            // los campos numéricos no tienen selección
        }
    }

    const country = G.countries.find(c => c.code === clubDraft.country);
    setHtml($("ce-flag"), country ? flagSvg(country.flag, 30, 20) : "");
}

function clubEditorPick(kind, value) {
    if (kind === "auto") {
        clubDraft.auto = true;
        renderClubEditor();
        return;
    }

    const spec = {...draftCrestSpec()};

    if (kind === "pattern") {
        spec.pattern = parseInt(value, 10);
    } else if (kind === "primary" || kind === "secondary" || kind === "tertiary") {
        const index = value === "none" ? null : parseInt(value, 10);

        if (index === null) {
            delete spec.tertiary;
        } else {
            // Los tres colores son distintos: si chocan, se intercambian
            for (const other of ["primary", "secondary", "tertiary"]) {
                if (other !== kind && spec[other] === index) {
                    if (kind === "tertiary") return;

                    spec[other] = spec[kind];
                }
            }

            spec[kind] = index;
        }
    } else if (kind === "stars") {
        const count = parseInt(value, 10);

        if (count > 0) spec.stars = count; else delete spec.stars;
    } else if (kind === "ribbon") {
        if (value) spec.ribbon = true; else delete spec.ribbon;
    } else if (kind === "ribbon_style") {
        delete spec.ribbon;
        delete spec.ribbon_style;

        if (value === "straight") spec.ribbon = true;
        else if (value !== "none") spec.ribbon_style = value;
    } else if (["wreath", "name_text", "topper", "border"].includes(kind)) {
        if (value === (kind === "border" ? "single" : "none")) delete spec[kind]; else spec[kind] = value;
    } else if (kind === "wreath_color") {
        spec.wreath_color = parseInt(value, 10);
    } else if (kind === "no_year") {
        if (value) {
            clubDraft.lastYear = spec.year;
            delete spec.year;
        } else {
            spec.year = clubDraft.lastYear || 2000;
        }
    } else {
        spec[kind] = value;
    }

    clubDraft.spec = spec;
    clubDraft.auto = false;
    renderClubEditor();
}

async function saveClubEditor() {
    if (!clubDraft) return;

    const data = await post("api/club/customize", {
        name: clubDraft.name,
        short: clubDraft.short,
        nickname: clubDraft.nickname,
        stadium: clubDraft.stadium,
        country: clubDraft.country,
        crest: clubDraft.auto ? null : clubDraft.spec,
        kit: clubDraft.kitCustom ? clubDraft.kit : null
    }, true);

    if (!data) return;

    if (data.success) {
        toast(data.message, "ok");
        closeClubEditor();
    } else if (clubDraft) {
        $("club-error").textContent = data.message || "";
    }
}


// =========================================================
// METAS: OBJETIVOS, LOGROS Y GLORIA
// =========================================================

function resetText(seconds) {
    const total = Math.max(0, Math.floor(seconds));
    const hours = Math.floor(total / 3600);
    const minutes = Math.floor((total % 3600) / 60);

    if (hours > 0) return hours + " h " + minutes + " min";
    if (minutes > 0) return minutes + " min";
    return "menos de 1 min";
}

function chestSvg() {
    return (
        '<svg class="chest-svg" viewBox="0 0 32 28" width="34" height="30" aria-hidden="true">' +
        '<path d="M3 11C3 5 8 2 16 2S29 5 29 11Z" class="chest-lid"/>' +
        '<rect x="3" y="11" width="26" height="15" rx="2" class="chest-body"/>' +
        '<rect x="14" y="9" width="4" height="8" rx="1" class="chest-lock"/>' +
        "</svg>"
    );
}

function objectiveCardHtml(item, index) {
    const state = item.claimed ? " claimed" : (item.done ? " done" : "");
    const frac = item.target > 0 ? Math.min(1, item.progress / item.target) : 0;
    const count = item.key === "cash"
        ? money(item.progress) + " / " + money(item.target)
        : item.progress + " / " + item.target;

    return (
        '<div class="goal-card ' + item.level + state + '">' +
            '<div class="goal-top">' +
                '<span class="goal-level">' + (item.level === "easy" ? "Fácil" : "Difícil") + "</span>" +
                '<b class="goal-reward">+' + money(item.reward) + "</b>" +
            "</div>" +
            '<p class="goal-text">' + esc(item.text) + "</p>" +
            '<div class="progress"><div class="progress-fill" style="transform:scaleX(' + frac + ')"></div></div>' +
            '<div class="goal-foot">' +
                '<span class="goal-count">' + count + "</span>" +
                (item.claimed
                    ? '<span class="goal-claimed">Cobrado</span>'
                    : '<button class="btn-main goal-claim" data-action="claim-objective" data-id="' + index + '"' +
                      (item.done && !busy ? "" : " disabled") + ">Cobrar</button>") +
            "</div>" +
        "</div>"
    );
}

function challengeCardHtml(challenge) {
    const state = challenge.claimed ? " claimed" : (challenge.done ? " done" : "");

    return (
        '<div class="goal-card challenge' + state + '">' +
            '<div class="goal-top">' +
                '<span class="goal-level">Desafío del día</span>' +
                '<b class="goal-reward">+' + money(challenge.reward) + "</b>" +
            "</div>" +
            '<p class="goal-text">' + esc(challenge.text) + "</p>" +
            '<div class="goal-foot">' +
                '<span class="goal-count">' + (challenge.done ? "¡Cumplido!" : "Se cumple en un solo partido") + "</span>" +
                (challenge.claimed
                    ? '<span class="goal-claimed">Cobrado</span>'
                    : '<button class="btn-main goal-claim" data-action="claim-challenge"' +
                      (challenge.done && !busy ? "" : " disabled") + ">Cobrar</button>") +
            "</div>" +
        "</div>"
    );
}

function renderObjectives() {
    const goals = G.objectives;

    if (!goals.items.length) {
        setHtml($("goals-objectives"), '<p class="empty">Todavía no hay objetivos para hoy.</p>');
        return;
    }

    const bonus = goals.bonus;
    let cards = "";

    goals.items.forEach((item, index) => {
        cards += objectiveCardHtml(item, index);
    });

    const left = goals.resets_in - elapsedSeconds();

    setHtml($("goals-objectives"),
        '<p class="hint">Tres objetivos por día, a tu medida. Se renuevan a medianoche y lo que no cobres se pierde. ' +
            "Las fechas del cuerpo técnico también cuentan.</p>" +
        '<div class="goal-list">' + cards + "</div>" +
        (goals.challenge ? '<div class="goal-list challenge-list">' + challengeCardHtml(goals.challenge) + "</div>" : "") +
        '<div class="goal-bonus' + (bonus.available ? " ready" : "") + (bonus.claimed ? " claimed" : "") + '">' +
            '<span class="goal-chest">' + chestSvg() + "</span>" +
            '<div class="goal-bonus-text">' +
                "<b>Completá los 3: +" + money(bonus.reward) + "</b>" +
                "<small>" + (bonus.claimed ? "Cofre cobrado por hoy." : "Cobrá los tres objetivos y se abre el cofre.") + "</small>" +
            "</div>" +
            (bonus.claimed
                ? ""
                : '<button class="btn-main" data-action="claim-bonus"' + (bonus.available && !busy ? "" : " disabled") +
                  ">Abrir cofre</button>") +
        "</div>" +
        '<p class="goal-reset">Se renuevan en <b>' + resetText(left) + "</b></p>"
    );
}

function medalSvg(state) {
    return (
        '<svg class="ach-medal-svg ' + state + '" viewBox="0 0 48 48" width="46" height="46" aria-hidden="true">' +
        '<circle cx="24" cy="24" r="20" class="medal-ring"/>' +
        '<circle cx="24" cy="24" r="15" class="medal-core"/>' +
        '<polygon points="' + polyPoints(24, 24, 11, 4.6, 5, -90) + '" class="medal-star"/>' +
        "</svg>"
    );
}

function achievementCardHtml(item) {
    const state = item.complete ? "complete" : (item.claimable ? "claimable" : "locked");
    const frac = item.complete ? 1 : Math.min(1, item.value / item.target);
    const prefix = item.key === "ahorro" || item.key === "bolsa" ? "$" : "";
    const shown = Math.min(item.value, item.target);
    let pips = "";

    for (let i = 0; i < item.tiers; i++) {
        pips += '<i class="ach-pip' + (i < item.tier ? " on" : "") + '"></i>';
    }

    let foot;

    if (item.complete) {
        foot = '<span class="goal-claimed">Completo</span>';
    } else if (item.claimable) {
        foot = '<button class="btn-main" data-action="claim-achievement" data-key="' + item.key + '"' +
            (busy ? " disabled" : "") + ">Cobrar +" + money(item.reward) + "</button>";
    } else {
        foot = '<span class="goal-count">' + prefix + shown.toLocaleString("es-AR") + " / " +
            prefix + item.target.toLocaleString("es-AR") + "</span>";
    }

    return (
        '<div class="ach-card ' + state + '">' +
            '<span class="ach-medal">' + medalSvg(state) + "</span>" +
            '<div class="ach-body">' +
                '<b class="ach-name">' + esc(item.name) + "</b>" +
                '<span class="ach-text">' + esc(item.text) + "</span>" +
                '<div class="progress"><div class="progress-fill" style="transform:scaleX(' + frac + ')"></div></div>' +
                '<div class="ach-foot">' +
                    '<span class="ach-pips" title="Escalones cobrados">' + pips + "</span>" +
                    (item.glory && !item.complete ? '<span class="ach-glory">+' + item.glory + " Gloria</span>" : "") +
                    foot +
                "</div>" +
            "</div>" +
        "</div>"
    );
}

function renderAchievements() {
    const list = G.achievements;
    const done = list.filter(a => a.complete).length;
    let cards = "";

    for (const item of list) cards += achievementCardHtml(item);

    setHtml($("goals-achievements"),
        '<p class="hint">Medallas permanentes: cada escalón paga plata y algunos dan Gloria. ' +
            "Completos <b>" + done + " de " + list.length + "</b>.</p>" +
        '<div class="ach-grid">' + cards + "</div>"
    );
}

function gloryRowHtml(upgrade) {
    const maxed = upgrade.level >= upgrade.max;
    const affordable = !maxed && G.prestige.gloria >= upgrade.cost;
    let pips = "";

    for (let i = 0; i < upgrade.max; i++) {
        pips += '<i class="glory-pip' + (i < upgrade.level ? " on" : "") + '"></i>';
    }

    return (
        '<div class="glory-row' + (maxed ? " maxed" : "") + '">' +
            '<div class="glory-info">' +
                "<b>" + esc(upgrade.name) + "</b>" +
                "<small>" + esc(upgrade.effect) + (upgrade.max > 1 ? " por nivel" : "") + "</small>" +
                '<span class="glory-pips">' + pips + "</span>" +
            "</div>" +
            (maxed
                ? '<span class="goal-claimed">Máximo</span>'
                : '<button class="btn-main glory-buy" data-action="glory-buy" data-key="' + upgrade.key + '"' +
                  (affordable && !busy ? "" : " disabled") + ">Mejorar · " + upgrade.cost + " de Gloria</button>") +
        "</div>"
    );
}

function renderGlory() {
    const prestige = G.prestige;
    let detail = "";

    for (const part of prestige.gain_detail) {
        detail += "<li><span>" + esc(part.label) + "</span><b>+" + part.value + "</b></li>";
    }

    let rows = "";

    for (const upgrade of prestige.upgrades) rows += gloryRowHtml(upgrade);

    const action = prestige.unlocked
        ? '<button class="btn-main danger glory-refound" data-action="refound-open">Refundar el club</button>'
        : '<button class="btn-main glory-refound" disabled>Refundar el club</button>' +
          '<p class="glory-locked">Jugá una temporada completa en la Liga Eterna para refundar.</p>';

    setHtml($("goals-glory"),
        '<div class="glory-head">' +
            '<span class="stat-chip"><i>Gloria</i><b>' + prestige.gloria + "</b></span>" +
            '<span class="stat-chip"><i>Era</i><b>' + prestige.era + "</b></span>" +
            '<span class="stat-chip"><i>Refundaciones</i><b>' + G.stats.refounds + "</b></span>" +
        "</div>" +
        '<div class="glory-explain">' +
            "<h3>Refundar el club</h3>" +
            '<p class="hint legend-glory-note">Cada jugador que llega a nivel 200: +5 de Gloria (una vez por jugador).</p>' +
            '<p class="hint legend-glory-note">Fuerza del once en 200 (cuenta el estado de forma): +20 de Gloria, una vez por era.</p>' +
            '<p class="hint glory-income-note">Al refundar, todos tus ingresos pasan a valer x' + prestige.era_income_mult + " (para siempre, no se acumula).</p>" +
            "<p>Refundar: volvés a la Liga del Baldío con plantel nuevo. Conservás vitrina, Salón de la Fama, logros, clásico y Gloria.</p>" +
            '<p class="glory-warn"><b>No es lo mismo que Reiniciar</b> (el botón de arriba a la derecha): ' +
            "Reiniciar borra toda la partida, también la Gloria. Refundar te deja mejoras permanentes para la próxima era.</p>" +
            '<ul class="glory-gain"><li class="glory-total"><span>Gloria si refundás ahora</span><b>+' + prestige.gain + "</b></li>" +
                detail + "</ul>" +
            action +
        "</div>" +
        '<h3 class="section-title">Mejoras de Gloria</h3>' +
        '<div class="glory-list">' + rows + "</div>"
    );
}

function renderGoalsView() {
    for (const name of ["objectives", "achievements", "glory"]) {
        $("goals-" + name).classList.toggle("hidden", name !== goalsView);
    }

    document.querySelectorAll("#goals-switch .lg-btn").forEach(button => {
        button.classList.toggle("active", button.dataset.gview === goalsView);
    });
}

function renderGoals() {
    renderObjectives();
    renderAchievements();
    renderGlory();
    renderGoalsView();

    const readyObjectives = G.objectives.items.some(i => i.done && !i.claimed) || G.objectives.bonus.available;
    const readyAchievements = G.achievements.some(a => a.claimable);

    $("dot-objectives").classList.toggle("hidden", !readyObjectives);
    $("dot-achievements").classList.toggle("hidden", !readyAchievements);
}

function detectGoals() {
    const count = G.claimable_goals;

    if (loaded && knownGoals !== null && !G.offline_report && count > knownGoals) {
        toast("Tenés metas para cobrar en la pestaña Metas.", "info");
    }

    knownGoals = count;
}


// =========================================================
// REFUNDACIÓN
// =========================================================

function refoundOpen() {
    return !$("refound-modal").classList.contains("hidden");
}

function refoundPickHtml(player, active) {
    return (
        '<button class="refound-pick' + (active ? " active" : "") + '" data-keep="' + player.id + '">' +
            "<b>" + esc(player.name) + "</b>" +
            "<small>" + player.position + " · Nv " + player.level + " · " + esc(player.rarity_name) + "</small>" +
        "</button>"
    );
}

function openRefound() {
    if (!G || !G.prestige.unlocked || refoundOpen()) return;

    const prestige = G.prestige;
    let picker = "";

    refoundKeep = null;

    if (prestige.can_keep) {
        picker =
            '<h4>Ídolo eterno: ¿quién se queda?</h4>' +
            '<div class="refound-picks">' +
                '<button class="refound-pick active" data-keep="">' +
                    "<b>Nadie</b><small>Plantel todo nuevo</small></button>";

        for (const player of allPlayers()) picker += refoundPickHtml(player, false);

        picker += "</div>";
    }

    $("refound-box").innerHTML =
        "<h2>Refundar el club</h2>" +
        '<p class="modal-lead">Vas a empezar de nuevo en la <b>Liga del Baldío</b> y ganás ' +
            '<b class="refound-gain">+' + prestige.gain + " de Gloria</b>.</p>" +
        '<div class="refound-cols">' +
            '<div class="refound-lost"><h4>Se pierde</h4><ul>' +
                "<li>Monedas, plantel, suplentes y cantera</li>" +
                "<li>Instalaciones" + (G.prestige.upgrades.find(u => u.key === "cuerpo").level ? " (menos el cuerpo técnico)" : "") + "</li>" +
                "<li>División, copa, mercado y búsquedas</li>" +
                "<li>Ofertas, efectos y eventos pendientes</li>" +
            "</ul></div>" +
            '<div class="refound-kept"><h4>Se conserva</h4><ul>' +
                "<li>Vitrina y Salón de la Fama</li>" +
                "<li>Logros y objetivos</li>" +
                "<li>Clásico y su historia</li>" +
                "<li>Gloria y sus mejoras</li>" +
            "</ul></div>" +
        "</div>" +
        '<p class="refound-warn">Esto <b>no</b> es el botón Reiniciar: ahí se pierde absolutamente todo.</p>' +
        picker +
        '<label class="refound-label"><span>Escribí <b>' + esc(prestige.word) + "</b> para confirmar</span>" +
            '<input class="refound-input" id="refound-input" autocomplete="off" spellcheck="false"></label>' +
        '<div class="ce-footer">' +
            '<button class="btn-ghost" id="refound-cancel">Cancelar</button>' +
            '<button class="btn-main danger" id="refound-confirm" disabled>Refundar</button>' +
        "</div>";

    $("refound-modal").classList.remove("hidden");
    $("refound-input").focus();
}

function closeRefound() {
    $("refound-modal").classList.add("hidden");
    if (G) renderEvent();
}

async function confirmRefound() {
    const input = $("refound-input");

    if (!input || !G || input.value !== G.prestige.word) return;

    const body = {confirm: input.value};

    if (refoundKeep !== null) body.keep_id = refoundKeep;

    closeRefound();
    resetClientState();

    const data = await post("api/refound", body);

    if (data && data.success) {
        goalsView = "glory";
        showTab("goals");
    }
}


// =========================================================
// EVENTOS
// =========================================================

function eventChoiceHtml(choice) {
    const cost = choice.cost > 0 ? " · " + money(choice.cost) : "";

    return (
        '<button class="event-choice' + (choice.default ? " default" : "") + '" data-action="event-choice"' +
        ' data-key="' + choice.key + '"' + (choice.enabled && !busy ? "" : " disabled") + ">" +
            "<b>" + esc(choice.label) + cost + "</b>" +
            "<small>" + esc(choice.detail) + "</small>" +
            (choice.default ? '<em class="event-default">Si no elegís, pasa esto</em>' : "") +
            (!choice.enabled && choice.reason ? '<em class="event-reason">' + esc(choice.reason) + "</em>" : "") +
        "</button>"
    );
}

function renderEvent() {
    const modal = $("event-modal");
    const chip = $("event-chip");
    const strip = $("event-strip");
    const event = G.event;

    if (!event) {
        modal.classList.add("hidden");
        strip.classList.add("hidden");
        eventDismissed = null;
        return;
    }

    const blocked = revealing || !!G.offline_report || clubEditorOpen() || refoundOpen();
    const open = eventDismissed !== event.id && !blocked;

    modal.classList.toggle("hidden", !open);
    strip.classList.toggle("hidden", open);

    chip.textContent = "Evento: te quedan " + matchesText(event.matches_left);

    if (!open) return;

    $("event-title").textContent = event.title;
    $("event-text").textContent = event.text;
    $("event-left").textContent = "Te quedan " + matchesText(event.matches_left) + " para decidir.";

    let html = "";

    for (const choice of event.choices) html += eventChoiceHtml(choice);

    setHtml($("event-choices"), html);
}

function effectsLineHtml() {
    let html = "";

    for (const effect of G.effects) {
        html +=
            '<span class="effect-chip e-' + effect.key + '">' +
                esc(effect.label) +
                (effect.player ? " · " + esc(lastName(effect.player)) : "") +
                (effect.detail ? " · " + esc(effect.detail) : "") +
                "<small>" + matchesText(effect.matches_left) + "</small>" +
            "</span>";
    }

    return html;
}

function renderEffects() {
    const line = $("effects-line");

    line.classList.toggle("hidden", !G.effects.length);
    setHtml(line, effectsLineHtml());
}

function effectChips(playerId) {
    let html = "";

    for (const effect of G.effects || []) {
        if (effect.player_id === playerId) {
            html +=
                '<span class="token-effect e-' + effect.key + '" title="' +
                esc(effect.label + " · " + matchesText(effect.matches_left)) + '">' +
                esc(effect.label) + "</span>";
        }
    }

    return html;
}


// =========================================================
// COPA DE LOS CONFINES
// =========================================================

function confinesButtonInfo(remaining) {
    const conf = G.confines.cup;

    if (conf.status === "champion") {
        return {text: "Confines ganada", state: "finished", note: "¡Campeones de la " + conf.name + "!"};
    }

    if (conf.status === "eliminated") {
        return {
            text: "Confines terminada",
            state: "finished",
            note: "Quedaste afuera en " + (conf.exit_stage_name || "la copa").toLowerCase() + "."
        };
    }

    if (conf.status !== "alive") {
        return {text: "Confines abandonada", state: "finished", note: "Dejaste la Copa de los Confines sin terminar."};
    }

    if (!conf.available) {
        return {
            text: "Confines · " + conf.stage_name,
            state: "locked",
            note: "Se habilita tras la fecha " + conf.unlock_round + " (van " + G.league.round + ")."
        };
    }

    const next = conf.next_match;
    const note = "Si pasás: $" + (next ? next.prize : 0) + " · si perdés: $" + conf.prizes.loss +
        " · campeón: +" + G.confines.glory + " de Gloria";

    if (remaining > 0) {
        return {
            text: "Descansando... " + Math.ceil(remaining) + "s",
            state: "resting",
            progress: 1 - remaining / COOLDOWN_SECONDS,
            note: note
        };
    }

    return {text: playVerb() + " Confines · " + conf.stage_name, state: "ready", note: note};
}

function renderConfinesButton(remaining) {
    const button = $("confines-btn");
    const note = $("confines-note");
    const conf = G.confines && G.confines.cup;

    button.classList.toggle("hidden", !conf);
    note.classList.toggle("hidden", !conf);

    if (!conf) return;

    const info = confinesButtonInfo(remaining);

    paintPlayButton(button, $("confines-btn-label"), $("confines-btn-fill"),
        info.text, info.progress || 0, info.state);

    button.classList.toggle("is-locked", info.state === "locked");
    button.disabled = busy || info.state !== "ready";
    button.title = info.state === "ready" ? "" : info.note;
    note.textContent = info.note;
}

function confinesCountdownText(conf) {
    if (conf.cup) return "La " + conf.name + " de esta temporada está en juego.";

    if (conf.edition) {
        return "Esta temporada se juega la " + conf.name + ", pero solo entran campeones de liga y no ganaste ningún título.";
    }

    const seasons = conf.seasons_to_next;

    return "Próxima " + conf.name + ": en " + seasons + (seasons === 1 ? " temporada" : " temporadas") +
        (conf.qualified ? " (clasificado ✔)" : " (te falta un título de liga)");
}

function confinesHtml() {
    const conf = G.confines;

    if (!conf) return "";

    if (conf.cup) {
        return (
            '<div class="cup-head status-' + conf.cup.status + ' confines-head">' +
                '<h3 class="cup-name">' + esc(conf.cup.name) + "</h3>" +
                '<span class="cup-status">' + cupStatusText(conf.cup) + "</span>" +
            "</div>" +
            confinesInfoHtml(conf.cup) +
            bracketHtml(conf.cup)
        );
    }

    return (
        '<div class="confines-card' + (conf.qualified ? " qualified" : "") + '">' +
            "<h3>" + esc(conf.name) + "</h3>" +
            "<p>" + confinesCountdownText(conf) + "</p>" +
            '<small>Cada ' + conf.every + " temporadas juegan los campeones de liga de todo el mundo. " +
                "Se entra con un título de liga y los rivales son duros. Ganarla da +" + conf.glory + " de Gloria.</small>" +
        "</div>"
    );
}

function confinesInfoHtml(cup) {
    const prizes = cup.prizes;
    let next = "";

    if (cup.status === "alive" && cup.next_match) {
        const match = cup.next_match;
        const rival = match.player_is_home ? match.away : match.home;
        const when = cup.available
            ? "Ya se puede jugar desde la pestaña Partido."
            : "Se habilita tras la fecha " + cup.unlock_round + ".";

        next =
            '<div class="cup-next">' +
                "<span>Próximo: <b>" + esc(match.stage_name) + "</b> contra " +
                    crestSvg(rival, 18, false, "cn") + " <b>" + esc(rival) + "</b> " + countryFlagHtml(rival, 14, 10) +
                    " (fuerza " + match.rival_strength + ")</span>" +
                "<small>" + when + "</small>" +
            "</div>";
    } else if (cup.status === "champion") {
        next = '<div class="cup-next gold"><span>¡Campeones de la ' + esc(cup.name) + "!</span></div>";
    } else if (cup.champion_name) {
        next = '<div class="cup-next"><span>Campeón: <b>' + esc(cup.champion_name) + "</b></span></div>";
    }

    return (
        next +
        '<p class="cup-prizes">Premios por pasar: cuartos $' + prizes.win[0] +
        " · semi $" + prizes.win[1] + " · final $" + prizes.win[2] +
        " · si perdés $" + prizes.loss + ".</p>"
    );
}


// =========================================================
// TORNEOS (SUPERCOPA, VERANO, MUNDIAL) Y VENTANAS DE PASES
// =========================================================

function tournamentList() {
    return (G.tournaments && G.tournaments.enabled && G.tournaments.list) || [];
}

function tournamentName(kind) {
    const found = tournamentList().find(t => t.kind === kind);
    const names = {supercup: "Supercopa", summer: "Verano", worlds: "Mundial"};

    return found ? found.name : (names[kind] || kind);
}

function tournamentButtonInfo(item, remaining) {
    const cup = item.cup;

    if (cup.status === "champion") {
        return {text: item.name + " ganado", state: "finished", note: "¡Campeones del torneo!"};
    }

    if (cup.status === "eliminated") {
        return {
            text: item.name + " terminado",
            state: "finished",
            note: "Quedaste afuera en " + (cup.exit_stage_name || "el torneo").toLowerCase() + "."
        };
    }

    if (cup.status !== "alive") return null;

    if (!cup.available) {
        return {
            text: item.name + " · " + cup.stage_name,
            state: "locked",
            note: "Se habilita tras la fecha " + cup.unlock_round + " (van " + G.league.round + ")."
        };
    }

    const next = cup.next_match;
    const limit = item.deadline === null || item.deadline === undefined
        ? ""
        : " · se juega antes de la fecha " + (item.deadline + 1);
    const note = "Si pasás: $" + (next ? next.prize : 0) + " · si perdés: $" + cup.prizes.loss + limit;

    if (remaining > 0) {
        return {
            text: "Descansando... " + Math.ceil(remaining) + "s",
            state: "resting",
            progress: 1 - remaining / COOLDOWN_SECONDS,
            note: note
        };
    }

    return {text: playVerb() + " " + item.name + " · " + cup.stage_name, state: "ready", note: note};
}

function renderTournamentButtons(remaining) {
    const list = tournamentList();

    for (const kind of TOURNAMENT_KINDS) {
        const button = $("tour-" + kind + "-btn");
        const note = $("tour-" + kind + "-note");
        const item = list.find(t => t.kind === kind);
        const info = item && item.cup ? tournamentButtonInfo(item, remaining) : null;

        button.classList.toggle("hidden", !info);
        note.classList.toggle("hidden", !info);

        if (!info) continue;

        paintPlayButton(button, $("tour-" + kind + "-label"), $("tour-" + kind + "-fill"),
            info.text, info.progress || 0, info.state);

        button.classList.toggle("is-locked", info.state === "locked");
        button.disabled = busy || info.state !== "ready";
        button.title = info.state === "ready" ? "" : info.note;
        note.textContent = info.note;
    }
}

function tournamentInfoHtml(item) {
    const cup = item.cup;
    const prizes = cup.prizes;
    let next = "";

    if (cup.status === "alive" && cup.next_match) {
        const match = cup.next_match;
        const rival = match.player_is_home ? match.away : match.home;
        const when = cup.available
            ? "Ya se puede jugar desde la pestaña Partido."
            : "Se habilita tras la fecha " + cup.unlock_round + ".";

        next =
            '<div class="cup-next">' +
                "<span>Próximo: <b>" + esc(match.stage_name) + "</b> contra " +
                    crestSvg(rival, 18, false, "cn") + " <b>" + esc(rival) + "</b> " + countryFlagHtml(rival, 14, 10) +
                    " (fuerza " + match.rival_strength + ")</span>" +
                "<small>" + when + "</small>" +
            "</div>";
    } else if (cup.status === "champion") {
        next = '<div class="cup-next gold"><span>¡Campeones: ' + esc(cup.name) + "!</span></div>";
    } else if (cup.champion_name) {
        next = '<div class="cup-next"><span>Campeón: <b>' + esc(cup.champion_name) + "</b></span></div>";
    }

    const names = cup.stage_names || CUP_STAGES;
    const wins = prizes.win.map((p, i) => names[i].toLowerCase() + " $" + p).join(" · ");

    return next + '<p class="cup-prizes">Premios por pasar: ' + wins + " · si perdés $" + prizes.loss + ".</p>";
}

function tournamentsHtml() {
    let html = "";

    for (const item of tournamentList()) {
        if (item.cup) {
            html +=
                '<div class="cup-head status-' + item.cup.status + ' confines-head tournament-head">' +
                    '<h3 class="cup-name">' + esc(item.cup.name) + "</h3>" +
                    '<span class="cup-status">' + cupStatusText(item.cup) + "</span>" +
                "</div>" +
                tournamentInfoHtml(item) +
                bracketHtml(item.cup);
            continue;
        }

        let when;

        if (item.next_season) {
            when = "Próxima edición: temporada " + item.next_season +
                (item.eligible ? "." : ", si para entonces estás en las dos primeras categorías o tenés un título de los Confines.");
        } else if (!item.eligible) {
            when = item.kind === "supercup"
                ? "Se juega si salís campeón de liga o de copa: esta temporada no te toca."
                : "Esta temporada no te toca.";
        } else {
            when = "Todavía no empezó.";
        }

        html +=
            '<div class="confines-card tournament-card">' +
                "<h3>" + esc(item.name) + (item.titles ? " · " + item.titles + (item.titles === 1 ? " título" : " títulos") : "") + "</h3>" +
                "<p>" + esc(when) + "</p>" +
                "<small>" + esc(item.info) + "</small>" +
            "</div>";
    }

    return html;
}

function renderWindowBanner(market, specials) {
    const banner = $("window-banner");
    const grid = $("market-window");
    const win = market.window;

    if (!win || !win.enabled) {
        banner.classList.add("hidden");
        grid.classList.add("hidden");
        return;
    }

    banner.classList.remove("hidden");
    banner.classList.toggle("open", win.open);

    if (win.open) {
        banner.innerHTML =
            "<b>Ventana de pases " + esc(win.label || "") + " abierta</b>" +
            "<span>Ofertas especiales con " + win.discount_pct + "% de descuento. " +
            "Se cierran en " + matchesText(win.matches_left) + ".</span>";
    } else if (win.next) {
        banner.innerHTML =
            "<b>Próxima ventana de pases " + esc(win.next.name) + "</b>" +
            "<span>" + (win.next.now
                ? "Se abre con el próximo partido."
                : "Se abre tras la fecha " + win.next.round + ".") +
            " Trae ofertas especiales con " + win.discount_pct + "% de descuento.</span>";
    } else {
        banner.classList.add("hidden");
    }

    let html = "";

    for (const offer of specials) html += offerHtml(offer);

    grid.classList.toggle("hidden", !specials.length);
    setHtml(grid, html);
}


// =========================================================
// ACCIONES
// =========================================================

async function doTrain(id) {
    const player = findPlayer(id);
    if (!player) return;

    const gained = multiplier === "max" ? player.train_xp * player.train_max_steps : player.train_xp * multiplier;
    const data = await post("api/train", {player_id: id, times: multiplier}, true);

    if (data && data.success) {
        pulse(id);
        floatText(id, "+" + gained + " XP", "lime");
    }
}

async function doBuy(offerId, replaceId) {
    const data = await post("api/market/buy", {
        offer_id: offerId,
        replace_id: replaceId === undefined ? null : replaceId
    });

    marketPick = null;

    if (data && data.success) renderMarket();
}

function doSell(id) {
    const now = Date.now();

    if (sellArmed && sellArmed.id === id && now < sellArmed.until) {
        sellArmed = null;
        post("api/squad/sell", {player_id: id});
        return;
    }

    sellArmed = {id: id, until: now + 3000};
    renderBench();
    setTimeout(renderBench, 3100);
}

function doYouthSell(id) {
    const now = Date.now();

    if (youthSellArmed && youthSellArmed.id === id && now < youthSellArmed.until) {
        youthSellArmed = null;
        post("api/academy/sell", {youth_id: id});
        return;
    }

    youthSellArmed = {id: id, until: now + 3000};
    renderAcademy();
    setTimeout(renderAcademy, 3100);
}

// Lo que la pantalla recuerda de la partida: se limpia al reiniciar o refundar
function resetClientState() {
    closeViewer(false);
    clearReveal();
    revealKey = null;
    prevTitles = null;
    titleQueue = [];
    prevLevels = {};
    loaded = false;
    selectedId = null;
    swapOpen = false;
    benchPick = null;
    marketPick = null;
    marketSig = null;
    marketIds = [];
    lastFrac = {};
    payBuf = {};
    youthPick = null;
    youthSellArmed = null;
    knownYouths = null;
    knownDone = null;
    knownBids = null;
    knownGoals = null;
    eventDismissed = null;
    youthSeenMax = 0;
    storeSet("potrero-youth-seen", "0");
}

async function handleAction(button) {
    const action = button.dataset.action;
    const id = parseInt(button.dataset.id, 10);

    if (action === "select") {
        selectedId = id === selectedId ? null : id;
        swapOpen = false;
        renderSquad();
    } else if (action === "motivate") {
        post("api/player/motivate", {player_id: id});
    } else if (action === "heal") {
        post("api/player/heal", {player_id: id});
    } else if (action === "special-train") {
        post("api/player/special-training", {player_id: id});
    } else if (action === "train") {
        doTrain(id);
    } else if (action === "loan-take") {
        doLoanTake(button.dataset.size);
    } else if (action === "loan-payoff") {
        doLoanPayoff(id);
    } else if (action === "swap-toggle") {
        swapOpen = !swapOpen;
        renderDetail();
    } else if (action === "swap") {
        swapOpen = false;
        post("api/squad/swap", {
            starter_id: parseInt(button.dataset.starter, 10),
            bench_id: parseInt(button.dataset.bench, 10)
        });
    } else if (action === "promote-toggle") {
        const player = findPlayer(id);
        const options = startersFor(player);
        if (options.length === 1) {
            post("api/squad/swap", {starter_id: options[0].id, bench_id: id});
        } else {
            benchPick = benchPick === id ? null : id;
            renderBench();
        }
    } else if (action === "promote") {
        benchPick = null;
        post("api/squad/swap", {
            starter_id: parseInt(button.dataset.starter, 10),
            bench_id: parseInt(button.dataset.bench, 10)
        });
    } else if (action === "sell") {
        doSell(id);
    } else if (action === "upgrade") {
        pendingPulse = button.dataset.key;
        const data = await post("api/facility/upgrade", {key: button.dataset.key});
        if (!data || !data.success) pendingPulse = null;
    } else if (action === "upgrade-max") {
        pendingPulse = button.dataset.key;
        const data = await post("api/facility/upgrade", {key: button.dataset.key, times: "max"});
        if (!data || !data.success) pendingPulse = null;
    } else if (action === "buy") {
        doBuy(parseInt(button.dataset.offer, 10));
    } else if (action === "buy-starter") {
        const offerId = parseInt(button.dataset.offer, 10);
        const offer = findOffer(offerId);
        if (!offer) return;
        const options = startersOf(offer.position);
        if (options.length === 1) {
            doBuy(offerId, options[0].id);
        } else {
            marketPick = marketPick === offerId ? null : offerId;
            renderMarket();
        }
    } else if (action === "buy-replace") {
        doBuy(parseInt(button.dataset.offer, 10), parseInt(button.dataset.starter, 10));
    } else if (action === "auto-toggle") {
        const next = {enabled: G.auto.enabled, season: G.auto.season};
        next[button.dataset.field] = !next[button.dataset.field];
        post("api/auto", next, true);
    } else if (action === "next-season") {
        post("api/next-season");
    } else if (action === "region") {
        regionPick = button.dataset.key;
        storeSet("potrero-region", regionPick);
        renderAcademy();
    } else if (action === "scout-pos") {
        scoutPos = button.dataset.pos;
        renderAcademy();
    } else if (action === "scout") {
        post("api/academy/scout", {region: regionPick, position: scoutPos});
    } else if (action === "search-pos") {
        searchPos = button.dataset.pos;
        renderSearch();
    } else if (action === "search") {
        marketPick = null;
        post("api/market/search", {position: searchPos});
    } else if (action === "market-reroll") {
        marketPick = null;
        post("api/market/reroll", {});
    } else if (action === "freeze") {
        const offerId = parseInt(button.dataset.offer, 10);
        marketPick = null;
        post("api/market/freeze", {offer_id: offerId, frozen: button.dataset.frozen !== "1"});
    } else if (action === "search-clear") {
        marketPick = null;
        post("api/market/search/clear", {search_id: id});
    } else if (action === "youth-train") {
        post("api/academy/train", {youth_id: id, times: multiplier});
    } else if (action === "youth-promote") {
        youthPick = null;
        post("api/academy/promote", {youth_id: id, replace_id: null});
    } else if (action === "youth-starter") {
        const youth = G.academy.youths.find(y => y.id === id);
        if (!youth) return;
        const options = startersOf(youth.position);
        if (options.length === 1) {
            youthPick = null;
            post("api/academy/promote", {youth_id: id, replace_id: options[0].id});
        } else {
            youthPick = youthPick === id ? null : id;
            renderAcademy();
        }
    } else if (action === "youth-replace") {
        youthPick = null;
        post("api/academy/promote", {
            youth_id: id,
            replace_id: parseInt(button.dataset.starter, 10)
        });
    } else if (action === "youth-sell") {
        doYouthSell(id);
    } else if (action === "youth-loan") {
        post("api/academy/loan", {youth_id: id, action: "loan"});
    } else if (action === "youth-recall") {
        post("api/academy/loan", {youth_id: id, action: "recall"});
    } else if (action === "renew") {
        post("api/squad/renew", {player_id: id});
    } else if (action === "renew-all") {
        post("api/squad/renew", {all: true});
    } else if (action === "best-xi") {
        post("api/lineup/best", {});
    } else if (action === "captain") {
        post("api/squad/captain", {player_id: id});
    } else if (action === "captain-clear") {
        post("api/squad/captain", {player_id: null});
    } else if (action === "chem-tip") {
        chemTipOpen = !chemTipOpen;
        renderSquadMeta();
    } else if (action === "goto-hall") {
        leagueView = "hall";
        storeSet("potrero-league-view", leagueView);
        showTab("league");
        renderLeagueView();
    } else if (action === "hire-coach") {
        post("api/hall/coach", {index: parseInt(button.dataset.index, 10)});
    } else if (action === "tactic-formation") {
        post("api/tactics", {formation: button.dataset.key}, true);
    } else if (action === "tactic-style") {
        post("api/tactics", {style: button.dataset.key}, true);
    } else if (action === "bid-accept") {
        post("api/bids/accept", {bid_id: id});
    } else if (action === "bid-reject") {
        post("api/bids/reject", {bid_id: id});
    } else if (action === "claim-objective") {
        post("api/objectives/claim", {index: id}, true);
    } else if (action === "claim-bonus") {
        post("api/objectives/claim", {bonus: true});
    } else if (action === "claim-challenge") {
        post("api/objectives/claim", {challenge: true}, true);
    } else if (action === "claim-achievement") {
        post("api/achievements/claim", {key: button.dataset.key});
    } else if (action === "event-choice") {
        post("api/event", {choice: button.dataset.key});
    } else if (action === "glory-buy") {
        post("api/glory/upgrade", {key: button.dataset.key});
    } else if (action === "refound-open") {
        openRefound();
    }
}


// =========================================================
// PESTAÑAS
// =========================================================

function showTab(name) {
    activeTab = name;

    document.querySelectorAll(".tab").forEach(button => {
        button.classList.toggle("active", button.dataset.tab === name);
    });

    document.querySelectorAll(".panel").forEach(panel => {
        const visible = panel.id === "tab-" + name;
        panel.classList.toggle("hidden", !visible);
        if (visible) {
            panel.classList.remove("panel-in");
            void panel.offsetWidth;
            panel.classList.add("panel-in");
        }
    });

    if (name === "market") $("dot-market").classList.add("hidden");

    if (name === "academy" && G) {
        youthSeenMax = maxYouthId();
        storeSet("potrero-youth-seen", String(youthSeenMax));
    }

    if (G) renderAlerts();
}


// =========================================================
// EVENTOS
// =========================================================

document.querySelectorAll(".tab").forEach(button => {
    button.addEventListener("click", () => showTab(button.dataset.tab));
});

document.querySelectorAll(".mult-btn").forEach(button => {
    button.addEventListener("click", () => {
        multiplier = button.dataset.mult === "max" ? "max" : parseInt(button.dataset.mult, 10);
        document.querySelectorAll(".mult-btn").forEach(b => b.classList.remove("active"));
        button.classList.add("active");
        if (G) renderButtons();
    });
});

document.querySelectorAll(".switch-btn[data-view]").forEach(button => {
    button.addEventListener("click", () => {
        view = button.dataset.view;
        storeSet("potrero-view", view);
        if (G) renderSquad();
    });
});

document.addEventListener("click", event => {
    const button = event.target.closest("[data-action]");
    if (!button || button.disabled || !G) return;
    handleAction(button);
});

$("detail-close").addEventListener("click", () => {
    selectedId = null;
    swapOpen = false;
    if (G) renderSquad();
});

$("coins-rate").addEventListener("click", event => {
    event.stopPropagation();
    toggleEconomy();
});

document.addEventListener("click", event => {
    if (!econOpen) return;
    if (event.target.closest("#econ-pop")) return;
    toggleEconomy(false);
});

document.addEventListener("keydown", event => {
    if (event.key === "Escape" && econOpen) toggleEconomy(false);
    if (event.key === "Escape" && clubEditorOpen()) closeClubEditor();
    if (event.key === "Escape" && refoundOpen()) closeRefound();
});

document.addEventListener("click", event => {
    if (event.target.closest("[data-club-edit]")) openClubEditor();
});

$("club-crest").addEventListener("click", openClubEditor);

$("club-name").addEventListener("click", openClubEditor);

$("club-modal").addEventListener("click", event => {
    if (event.target === $("club-modal")) closeClubEditor();

    const button = event.target.closest("[data-ce]");
    if (button && clubDraft && button.dataset.ce === "kit") {
        clubEditorKit(button.dataset.kit, button.dataset.field, button.dataset.value);
    } else if (button && clubDraft) {
        clubEditorPick(button.dataset.ce, button.type === "checkbox" ? button.checked : button.dataset.value);
    }
});

$("club-modal").addEventListener("input", event => {
    if (!clubDraft) return;

    if (event.target.id === "ce-text") {
        const text = event.target.value.replace(/[^\p{L}\p{N} ]/gu, "").slice(0, 12);
        const spec = {...draftCrestSpec()};

        if (text.trim()) spec.text = text.trim(); else delete spec.text;

        event.target.value = text;
        clubDraft.spec = spec;
        clubDraft.auto = false;
        renderClubEditor();
        return;
    }

    if (event.target.id === "ce-year") {
        const year = parseInt(event.target.value, 10);

        if (year >= G.crest_options.year_min && year <= G.crest_options.year_max) {
            clubDraft.spec = {...draftCrestSpec(), year: year};
            clubDraft.auto = false;
            renderClubEditor();
        }

        return;
    }

    const fields = {
        "ce-name": "name", "ce-short": "short", "ce-nickname": "nickname",
        "ce-stadium": "stadium", "ce-country": "country"
    };
    const key = fields[event.target.id];
    if (!key) return;

    clubDraft[key] = event.target.value;
    renderClubEditor();
});

$("club-modal").addEventListener("toggle", event => {
    if (clubDraft && event.target.dataset && event.target.dataset.sec) {
        clubDraft.open[event.target.dataset.sec] = event.target.open;
    }
}, true);

$("club-cancel").addEventListener("click", closeClubEditor);

$("club-save").addEventListener("click", saveClubEditor);

$("match-btn").addEventListener("click", () => playMatch("api/match"));

$("skip-reveal").addEventListener("click", skipReveal);

$("cup-btn").addEventListener("click", () => playMatch("api/cup"));

$("confines-btn").addEventListener("click", () => playMatch("api/confines"));

for (const kind of TOURNAMENT_KINDS) {
    $("tour-" + kind + "-btn").addEventListener("click", () => playMatch("api/tournament", {kind: kind}));
}

$("halftime-check").addEventListener("change", event => {
    setHalftimeSetting(event.target.checked);
});

for (const host of [$("pending-panel"), $("vw-pause")]) {
    host.addEventListener("click", pauseClick);
    host.addEventListener("change", pauseChange);
}

$("match-mode").addEventListener("click", event => {
    const button = event.target.closest("[data-mode]");
    if (button) setMatchMode(button.dataset.mode);
});

$("viewer-modal").addEventListener("click", event => {
    const button = event.target.closest("[data-vw]");
    if (!button) return;

    if (button.dataset.vw === "speed") setViewerSpeed(parseInt(button.dataset.speed, 10));
    else if (button.dataset.vw === "skip") viewerSkip();
    else if (button.dataset.vw === "replay") viewerReplayStart();
    else if (button.dataset.vw === "close") closeViewer(true);
});

document.addEventListener("keydown", event => {
    if (event.key !== "Escape" || !viewer) return;

    event.preventDefault();
    event.stopImmediatePropagation();

    if (viewer.ended) closeViewer(true); else if (viewer.stage === "play" || viewer.stage === "pens") viewerSkip();
}, true);

$("event-later").addEventListener("click", () => {
    if (!G || !G.event) return;
    eventDismissed = G.event.id;
    renderEvent();
});

$("event-chip").addEventListener("click", () => {
    eventDismissed = null;
    if (G) renderEvent();
});

$("refound-modal").addEventListener("click", event => {
    if (event.target === $("refound-modal") || event.target.closest("#refound-cancel")) {
        closeRefound();
        return;
    }

    if (event.target.closest("#refound-confirm")) {
        confirmRefound();
        return;
    }

    const pick = event.target.closest("[data-keep]");

    if (pick) {
        refoundKeep = pick.dataset.keep === "" ? null : parseInt(pick.dataset.keep, 10);

        document.querySelectorAll("#refound-modal .refound-pick").forEach(button => {
            button.classList.toggle("active", button === pick);
        });
    }
});

$("refound-modal").addEventListener("input", event => {
    if (event.target.id !== "refound-input" || !G) return;

    $("refound-confirm").disabled = event.target.value !== G.prestige.word;
});

document.querySelectorAll("#league-switch .lg-btn").forEach(button => {
    button.addEventListener("click", () => {
        leagueView = button.dataset.lview;
        storeSet("potrero-league-view", leagueView);
        renderLeagueView();
    });
});

document.querySelectorAll("#goals-switch .lg-btn").forEach(button => {
    button.addEventListener("click", () => {
        goalsView = button.dataset.gview;
        storeSet("potrero-goals-view", goalsView);
        if (G) renderGoalsView();
    });
});

$("offline-ok").addEventListener("click", () => post("api/offline-ok"));

$("restart-btn").addEventListener("click", newGameFlow);


// =========================================================
// MENÚ DE INICIO Y CUENTAS
// =========================================================

const HELP_TIPS = [
    "<b>Entrenar:</b> gastá monedas para darle XP extra a un jugador. Todos ganan XP solos, incluso con la página cerrada (hasta 8 horas).",
    "<b>Partidos y liga:</b> cada 1 segundo podés jugar una fecha. Los 2 primeros ascienden y los 2 últimos descienden.",
    "<b>Copas:</b> cada temporada hay una copa de eliminación directa. Ganarla suma un título y un trofeo a la vitrina.",
    "<b>Mercado:</b> comprá jugadores, mandá a buscar uno por posición y congelá las ofertas que te gusten. También te llegan ofertas por los tuyos.",
    "<b>Cantera y ojeadores:</b> mandá ojeadores a otras regiones. Pueden volver con 1 a 4 juveniles que crecen solos hasta que los subís al plantel.",
    "<b>Instalaciones:</b> estadio, gimnasio, cuerpo técnico y oficina de ojeadores mejoran tus ingresos, tu progreso y tus chances.",
    "<b>Metas:</b> objetivos y logros dan premios. Los premios individuales (Botín de oro, Guante de oro y Revelación) quedan en la vitrina.",
    "<b>Refundación:</b> en lo más alto podés refundar el club: empezás de cero con mejoras permanentes de Gloria."
];

let menuOpen = false;

let menuView = "main";

let authTab = "login";

let authError = "";

let shareCode = null;

let shareError = "";

function menuSeen() {
    try {
        return sessionStorage.getItem("potrero-menu-seen") === "1";
    } catch (error) {
        return false;
    }
}

function markMenuSeen() {
    try {
        sessionStorage.setItem("potrero-menu-seen", "1");
    } catch (error) {
        // sin sessionStorage el menú vuelve a salir al recargar
    }
}

function maybeShowMenu() {
    if (!menuOpen && !menuSeen()) {
        openMenu();
        return;
    }

    if (menuOpen && menuView === "main") renderMenu();
}

function openMenu() {
    menuOpen = true;
    menuView = "main";
    markMenuSeen();
    $("menu-modal").classList.remove("hidden");
    renderMenu();
}

function closeMenu() {
    menuOpen = false;
    $("menu-modal").classList.add("hidden");
}

function renderMenu() {
    if (!menuOpen) return;

    if (menuView === "help") {
        setHtml($("menu-box"),
            "<h2>Cómo jugar</h2>" +
            '<ul class="help-list">' + HELP_TIPS.map(tip => "<li>" + tip + "</li>").join("") + "</ul>" +
            '<button class="btn-main" data-menu="back">Volver</button>');
        return;
    }

    if (menuView === "share") {
        renderShareView();
        return;
    }

    if (menuView === "join") {
        renderJoinView();
        return;
    }

    const user = G && G.user;
    const joined = G && G.share && G.share.joined;

    setHtml($("menu-box"),
        '<div class="menu-logo">POTRERO ETERNO</div>' +
        (G
            ? '<div class="menu-club">' + crestSvg(G.club_name, 84, true, "menu") +
                "<b>" + esc(G.club_name) + "</b>" +
                "<span>" + esc(G.division_name) + " · Temporada " + G.season + "</span>" +
                '<small class="menu-who">' + (user ? "Jugás como " + esc(user) : "Jugás como Invitado") +
                    " · Espacio " + (G.slot || 1) + "</small></div>"
            : '<div class="menu-club"><b>Sin partida</b></div>') +
        '<div class="menu-actions">' +
            '<button class="btn-main" data-menu="continue">Continuar</button>' +
            '<button class="btn-ghost" data-menu="new">Nueva partida</button>' +
            '<button class="btn-ghost" data-menu="slots">Partidas guardadas</button>' +
            (joined
                ? '<button class="btn-ghost" data-menu="leave">Salir de la partida compartida</button>'
                : '<div class="menu-row">' +
                    '<button class="btn-ghost" data-menu="share">Compartir partida</button>' +
                    '<button class="btn-ghost" data-menu="join">Unirse a una partida</button></div>') +
            (user
                ? '<button class="btn-ghost" data-menu="logout">Cerrar sesión (' + esc(user) + ")</button>"
                : '<div class="menu-row">' +
                    '<button class="btn-ghost" data-menu="login">Iniciar sesión</button>' +
                    '<button class="btn-ghost" data-menu="register">Crear cuenta</button></div>') +
            '<button class="btn-ghost" data-menu="help">Cómo jugar</button>' +
        "</div>");
}

function renderShareView() {
    setHtml($("menu-box"),
        "<h2>Compartir partida</h2>" +
        '<div class="share-code" id="share-code">' + (shareCode ? esc(shareCode) : "…") + "</div>" +
        '<p class="modal-lead">Quien tenga este código juega en tu misma partida. ' +
            "Podés dejar de compartir cuando quieras.</p>" +
        '<p class="ce-error">' + esc(shareError) + "</p>" +
        '<div class="menu-actions">' +
            '<button class="btn-main" data-menu="share-copy"' + (shareCode ? "" : " disabled") + '>Copiar código</button>' +
            '<button class="btn-ghost danger" data-menu="share-stop"' + (shareCode ? "" : " disabled") + '>Dejar de compartir</button>' +
            '<button class="btn-ghost" data-menu="back">Volver</button>' +
        "</div>");
}

function renderJoinView() {
    setHtml($("menu-box"),
        "<h2>Unirse a una partida</h2>" +
        '<p class="modal-lead">Pedile el código a quien comparte su partida.</p>' +
        '<form class="auth-form" id="join-form" autocomplete="off">' +
            '<label class="ce-field">Código' +
                '<input id="join-code" maxlength="12" autocapitalize="characters"' +
                ' spellcheck="false" placeholder="Ej: K7M2QX"></label>' +
            '<p class="ce-error" id="join-error">' + esc(shareError) + "</p>" +
            '<div class="menu-actions">' +
                '<button type="submit" class="btn-main">Unirse</button>' +
                '<button type="button" class="btn-ghost" data-menu="back">Volver</button>' +
            "</div>" +
        "</form>");

    const input = $("join-code");
    if (input) input.focus();
}

async function sharePost(action, body) {
    try {
        const response = await fetch("api/share/" + action, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(body || {})
        });

        return await response.json();
    } catch (error) {
        console.error(error);
        return {success: false, message: "No se pudo conectar con el servidor."};
    }
}

async function openShareView() {
    shareCode = null;
    shareError = "";
    menuView = "share";
    renderMenu();

    const data = await sharePost("create");

    if (data.success) shareCode = data.code;
    else shareError = data.message || "No se pudo compartir.";

    if (menuOpen && menuView === "share") renderMenu();
}

function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
        return navigator.clipboard.writeText(text).then(() => true, () => false);
    }

    return Promise.resolve(fallbackCopy(text));
}

function fallbackCopy(text) {
    const area = document.createElement("textarea");

    area.value = text;
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();

    let ok = false;
    try {
        ok = document.execCommand("copy");
    } catch (error) {
        ok = false;
    }

    area.remove();
    return ok;
}

async function stopSharing() {
    const data = await sharePost("revoke");

    if (!data.success) {
        shareError = data.message || "No se pudo dejar de compartir.";
        renderMenu();
        return;
    }

    shareCode = null;
    menuView = "main";
    toast("Dejaste de compartir tu partida.", "ok");
    if (G && G.share) G.share.code = null;
    renderMenu();
}

async function submitJoin() {
    const code = $("join-code").value.trim();

    if (!code) {
        shareError = "Escribí el código.";
        $("join-error").textContent = shareError;
        return;
    }

    const data = await sharePost("join", {code});

    if (!data.success) {
        shareError = data.message || "No se pudo unir.";
        $("join-error").textContent = shareError;
        return;
    }

    shareError = "";
    resetClientState();
    awardFilter = null;
    closeMenu();
    toast("Te uniste a la partida compartida.", "ok");
    await loadGame();
}

async function leaveShared() {
    const data = await sharePost("leave");

    if (!data.success) {
        toast(data.message || "No se pudo salir.", "error");
        return;
    }

    resetClientState();
    awardFilter = null;
    if (menuOpen) closeMenu();
    toast("Volviste a tu partida.", "ok");
    await loadGame();
}

function renderUser() {
    const chip = $("share-chip");
    const joined = G && G.share && G.share.joined;

    chip.classList.toggle("hidden", !joined);

    if (joined) {
        setHtml(chip,
            "🤝 Partida compartida (" + esc(joined) + ") <b>Salir</b>");
        chip.title = "Partida de " + (G.share.owner_label || "otro jugador") + " (tocá para salir)";
    }

    const button = $("user-btn");
    const user = G && G.user;

    button.textContent = user ? "👤 " + user : "Iniciar sesión";
    button.title = user
        ? "Cuenta de " + user + " (tocá para cerrar sesión)"
        : "Iniciar sesión o crear una cuenta";
}

function newGameFlow() {
    if (!confirm("¿Seguro que querés reiniciar? Se pierde todo el progreso de la partida.")) return;

    const name = prompt(
        "Nombre del nuevo club (se pierde el progreso actual):",
        "Club Atlético Potrero"
    );
    if (name === null) return;

    resetClientState();

    post("api/restart", {club_name: name});
}

async function authPost(action, body) {
    try {
        const response = await fetch("api/auth/" + action, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(body || {})
        });

        return await response.json();
    } catch (error) {
        console.error(error);
        return {success: false, message: "No se pudo conectar con el servidor."};
    }
}

async function logoutFlow() {
    const data = await authPost("logout");

    if (data.success) {
        resetClientState();
        awardFilter = null;
        toast("Sesión cerrada. Ahora jugás como Invitado.", "ok");
        await loadGame();
    }
}

function openAuth(tab) {
    authTab = tab;
    authError = "";
    $("auth-modal").classList.remove("hidden");
    renderAuth();

    const input = $("auth-user");
    if (input) input.focus();
}

function closeAuth() {
    $("auth-modal").classList.add("hidden");
}

function renderAuth() {
    const register = authTab === "register";

    $("auth-box").innerHTML =
        "<h2>" + (register ? "Crear cuenta" : "Ingresar") + "</h2>" +
        '<div class="auth-tabs">' +
            '<button class="lg-btn' + (register ? "" : " active") + '" data-auth-tab="login">Ingresar</button>' +
            '<button class="lg-btn' + (register ? " active" : "") + '" data-auth-tab="register">Crear cuenta</button>' +
        "</div>" +
        '<form class="auth-form" id="auth-form" autocomplete="on">' +
            '<label class="ce-field">Usuario' +
                '<input id="auth-user" name="username" maxlength="20" autocomplete="username"' +
                ' autocapitalize="off" spellcheck="false" placeholder="3 a 20: letras, números o _"></label>' +
            '<label class="ce-field">Contraseña' +
                '<input id="auth-pass" name="password" type="password" maxlength="64"' +
                ' autocomplete="' + (register ? "new-password" : "current-password") + '" placeholder="Mínimo 4"></label>' +
            (register && G && !G.user
                ? '<label class="auth-check"><input type="checkbox" id="auth-keep" checked> Llevarme mi partida actual</label>'
                : "") +
            '<p class="ce-error" id="auth-error">' + esc(authError) + "</p>" +
            '<div class="ce-footer">' +
                '<button type="button" class="btn-ghost" data-auth="cancel">Cancelar</button>' +
                '<button type="submit" class="btn-main" id="auth-submit">' +
                    (register ? "Crear cuenta" : "Ingresar") + "</button>" +
            "</div>" +
        "</form>";
}

async function submitAuth() {
    const username = $("auth-user").value.trim();
    const password = $("auth-pass").value;
    const keep = $("auth-keep");

    if (!username || !password) {
        authError = "Completá usuario y contraseña.";
        $("auth-error").textContent = authError;
        return;
    }

    const body = {username, password};
    if (authTab === "register") body.keep_guest = keep ? keep.checked : false;

    const data = await authPost(authTab, body);

    if (!data.success) {
        authError = data.message || "No se pudo completar.";
        $("auth-error").textContent = authError;
        return;
    }

    closeAuth();
    resetClientState();
    awardFilter = null;
    toast(data.message, "ok");
    await loadGame();
}

$("menu-btn").addEventListener("click", openMenu);

$("user-btn").addEventListener("click", () => {
    if (G && G.user) {
        if (confirm("¿Cerrar la sesión de " + G.user + "?")) logoutFlow();
    } else {
        openAuth("login");
    }
});

$("menu-box").addEventListener("click", event => {
    const button = event.target.closest("[data-menu]");
    if (!button) return;

    const action = button.dataset.menu;

    if (action === "continue") closeMenu();
    else if (action === "help") { menuView = "help"; renderMenu(); }
    else if (action === "back") { menuView = "main"; renderMenu(); }
    else if (action === "new") { closeMenu(); newGameFlow(); }
    else if (action === "slots") openSlots();
    else if (action === "login") openAuth("login");
    else if (action === "register") openAuth("register");
    else if (action === "logout") logoutFlow();
    else if (action === "share") openShareView();
    else if (action === "join") { shareError = ""; menuView = "join"; renderMenu(); }
    else if (action === "leave") leaveShared();
    else if (action === "share-stop") stopSharing();
    else if (action === "share-copy") {
        copyText(shareCode || "").then(ok =>
            toast(ok ? "Código copiado." : "No se pudo copiar: seleccionalo a mano.", ok ? "ok" : "error"));
    }
});

$("menu-box").addEventListener("submit", event => {
    event.preventDefault();
    if (event.target.id === "join-form") submitJoin();
});

$("share-chip").addEventListener("click", () => {
    if (confirm("¿Salir de la partida compartida y volver a la tuya?")) leaveShared();
});

$("auth-box").addEventListener("click", event => {
    const tab = event.target.closest("[data-auth-tab]");

    if (tab) {
        authTab = tab.dataset.authTab;
        authError = "";
        renderAuth();
        return;
    }

    if (event.target.closest('[data-auth="cancel"]')) closeAuth();
});

$("auth-box").addEventListener("submit", event => {
    event.preventDefault();
    submitAuth();
});

document.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;

    if (!$("auth-modal").classList.contains("hidden")) closeAuth();
    else if (!$("slots-modal").classList.contains("hidden")) closeSlots();
    else if (menuOpen) closeMenu();
});


// =========================================================
// PARTIDAS GUARDADAS (ESPACIOS)
// =========================================================

const DEFAULT_CLUB_NAME = "Club Atlético Potrero";

let slotsData = null;
let slotsCopyFrom = null;

async function slotsPost(action, body) {
    try {
        const response = await fetch("api/slots/" + action, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(body || {})
        });

        return await response.json();
    } catch (error) {
        console.error(error);
        return {success: false, message: "No se pudo conectar con el servidor."};
    }
}

async function openSlots() {
    slotsCopyFrom = null;
    $("slots-modal").classList.remove("hidden");
    await refreshSlots();
}

function closeSlots() {
    $("slots-modal").classList.add("hidden");
}

async function refreshSlots() {
    try {
        const response = await fetch("api/slots");
        slotsData = await response.json();
    } catch (error) {
        console.error(error);
        slotsData = null;
    }

    renderSlots();
}

function slotWhen(epoch) {
    if (typeof epoch !== "number") return "";

    const date = new Date(epoch * 1000);
    const minutes = Math.max(0, Math.floor((Date.now() - date.getTime()) / 60000));

    if (minutes < 1) return "Guardada hace un momento";
    if (minutes < 60) return "Guardada hace " + minutes + " min";

    const two = n => String(n).padStart(2, "0");

    return "Guardada el " + two(date.getDate()) + "/" + two(date.getMonth() + 1) +
        " " + two(date.getHours()) + ":" + two(date.getMinutes());
}

function slotCardHtml(slot, active) {
    const n = slot.slot;
    const isActive = n === active;
    const head = '<div class="slot-num">Espacio ' + n + "</div>";

    if (slot.empty) {
        return '<div class="slot-card empty">' + head +
            '<div class="slot-body"><b>Vacío</b><span>Sin partida guardada</span></div>' +
            '<div class="slot-actions"><button class="btn-main" data-slot-act="new" data-slot="' + n +
            '">Nueva partida</button></div></div>';
    }

    if (slot.corrupt) {
        return '<div class="slot-card corrupt">' + head +
            '<div class="slot-body"><b>Archivo dañado</b><span>No se pudo leer esta partida</span></div>' +
            '<div class="slot-actions">' +
            '<button class="btn-ghost danger" data-slot-act="delete" data-slot="' + n + '">Borrar</button>' +
            "</div></div>";
    }

    let actions = "";

    if (slotsCopyFrom === n) {
        const targets = [1, 2, 3].filter(other => other !== n);

        actions = '<span class="slot-copy-label">Copiar a:</span>' +
            targets.map(t =>
                '<button class="btn-ghost" data-slot-act="copy-to" data-slot="' + n +
                '" data-to="' + t + '">Espacio ' + t + "</button>").join("") +
            '<button class="btn-ghost" data-slot-act="copy-cancel">Cancelar</button>';
    } else {
        actions =
            (isActive ? "" :
                '<button class="btn-main" data-slot-act="play" data-slot="' + n + '">Jugar</button>') +
            '<button class="btn-ghost" data-slot-act="copy" data-slot="' + n + '">Copiar a…</button>' +
            (isActive ? "" :
                '<button class="btn-ghost danger" data-slot-act="delete" data-slot="' + n + '">Borrar</button>');
    }

    return '<div class="slot-card' + (isActive ? " active" : "") + '">' + head +
        (isActive ? '<span class="slot-badge">Jugando</span>' : "") +
        '<div class="slot-main">' +
            '<div class="slot-crest">' + crestFromIdentity(slot.club_name, slot.club, 48, "slot" + n) + "</div>" +
            '<div class="slot-body"><b>' + esc(slot.club_name) + "</b>" +
                "<span>" + esc(slot.division_name) + " · Temporada " + slot.season + "</span>" +
                "<span>🏆 " + slot.titles + (slot.titles === 1 ? " título" : " títulos") + "</span>" +
                "<small>" + esc(slotWhen(slot.saved_at)) + "</small></div>" +
        "</div>" +
        '<div class="slot-actions">' + actions + "</div></div>";
}

function renderSlots() {
    if ($("slots-modal").classList.contains("hidden")) return;

    const cards = slotsData && slotsData.slots
        ? slotsData.slots.map(slot => slotCardHtml(slot, slotsData.active)).join("")
        : '<p class="modal-lead">No se pudieron leer las partidas.</p>';

    setHtml($("slots-box"),
        "<h2>Partidas guardadas</h2>" +
        '<div class="slot-list">' + cards + "</div>" +
        '<button class="btn-ghost" data-slot-act="close">Cerrar</button>');
}

async function slotSwitched(data) {
    if (!data.success) {
        toast(data.message || "No se pudo completar.", "error");
        await refreshSlots();
        return;
    }

    closeSlots();
    if (menuOpen) closeMenu();
    toast(data.message || "Partida cargada.", "ok");
    await loadGame();
}

async function slotAction(button) {
    const act = button.dataset.slotAct;
    const n = parseInt(button.dataset.slot, 10);

    if (act === "close") {
        closeSlots();
    } else if (act === "copy") {
        slotsCopyFrom = n;
        renderSlots();
    } else if (act === "copy-cancel") {
        slotsCopyFrom = null;
        renderSlots();
    } else if (act === "copy-to") {
        const to = parseInt(button.dataset.to, 10);
        const target = slotsData.slots.find(slot => slot.slot === to);

        if (target && !target.empty && !confirm(
            "El espacio " + to + " ya tiene una partida. ¿Sobrescribirla?"
        )) return;

        const data = await slotsPost("copy", {from: n, to: to});

        slotsCopyFrom = null;
        toast(data.success ? "Partida copiada al espacio " + to + "." : data.message,
            data.success ? "ok" : "error");

        if (data.success && to === slotsData.active) {
            resetClientState();
            await loadGame();
        }

        await refreshSlots();
    } else if (act === "delete") {
        if (!confirm("¿Borrar la partida del espacio " + n + "? No se puede deshacer.")) return;

        const data = await slotsPost("delete", {slot: n});

        toast(data.success ? "Partida borrada." : data.message, data.success ? "ok" : "error");
        await refreshSlots();
    } else if (act === "play") {
        resetClientState();
        awardFilter = null;
        await slotSwitched(await slotsPost("select", {slot: n}));
    } else if (act === "new") {
        const name = prompt("Nombre del nuevo club:", DEFAULT_CLUB_NAME);
        if (name === null) return;

        resetClientState();
        awardFilter = null;
        await slotSwitched(await slotsPost("new", {slot: n, club_name: name}));
    }
}

$("slots-box").addEventListener("click", event => {
    const button = event.target.closest("[data-slot-act]");
    if (button) slotAction(button);
});


// =========================================================
// BUCLES
// =========================================================

setInterval(() => {
    if (!document.hidden) loadGame();
}, 2000);

setInterval(() => {
    if (!document.hidden && G) renderXp();
}, 250);

document.addEventListener("visibilitychange", () => {
    if (!document.hidden) loadGame();
});

setMatchMode(storeGet("potrero-match-mode", "watch"));

view = storeGet("potrero-view", "pitch") === "list" ? "list" : "pitch";

leagueView = storeGet("potrero-league-view", "table");
if (!["table", "scorers", "cup", "trophies", "hall", "history"].includes(leagueView)) leagueView = "table";

goalsView = storeGet("potrero-goals-view", "objectives");
if (!["objectives", "achievements", "glory"].includes(goalsView)) goalsView = "objectives";

regionPick = storeGet("potrero-region", "sudamerica");
if (!REGION_POINTS[regionPick]) regionPick = "sudamerica";

youthSeenMax = storeGet("potrero-youth-seen", "") === ""
    ? null : parseInt(storeGet("potrero-youth-seen", "0"), 10) || 0;

if (window.matchMedia("(min-width: 720px)").matches) {
    $("log").open = true;
}

loadGame();

// =========================================================
// V14: DETALLE DE EQUIPOS Y FICHAJES A RIVALES
// =========================================================

let teamDetail = null;
let teamPick = null;

const TEAM_LINES = [
    ["ARQ", "Arqueros"], ["DEF", "Defensores"],
    ["MED", "Mediocampistas"], ["DEL", "Delanteros"]
];

function teamIdByName(name) {
    const row = G.league.standings.find(r => r.name === name);
    return row ? row.id : null;
}

function teamAttrs(id) {
    if (id === null || id === undefined) return "";
    return ' data-team="' + id + '" tabindex="0" role="button" title="Ver equipo"';
}

function teamOpen() {
    return !$("team-modal").classList.contains("hidden");
}

async function openTeam(id) {
    try {
        const response = await fetch("api/team/" + id);
        const data = await response.json();

        if (!data.success) {
            toast(data.message || "No se pudo abrir el equipo.", "error");
            return;
        }

        teamDetail = data.team;
        teamPick = null;
        paintTeam();
        $("team-modal").classList.remove("hidden");
        $("team-box").scrollTop = 0;
    } catch (error) {
        console.error(error);
        toast("No se pudo conectar con el servidor.", "error");
    }
}

function closeTeam() {
    $("team-modal").classList.add("hidden");
    teamDetail = null;
    teamPick = null;
}

function teamBarsHtml(team) {
    const rows = [
        ["Ataque", team.mine.offense, team.offense],
        ["Defensa", team.mine.defense, team.defense],
        ["Fuerza", team.mine.strength, team.strength]
    ];

    let html = '<div class="tm-bars">';

    for (const [label, mine, rival] of rows) {
        const share = mine + rival > 0 ? (mine / (mine + rival)) * 100 : 50;

        html +=
            '<div class="tm-bar-row"><b class="mono">' + mine + "</b>" +
            '<div class="tm-bar"><i style="width:' + share + '%"></i><span>' + label + "</span></div>" +
            '<b class="mono rival">' + rival + "</b></div>";
    }

    return html + "</div>";
}

function teamH2hHtml(team) {
    const h2h = team.h2h;
    let html = "";

    for (const match of h2h.played) {
        html +=
            '<li><span class="form-pip ' + match.result.toLowerCase() + '"><b>' + match.result + "</b></span>" +
            "<span>Fecha " + match.round + " · " + (match.home ? "Local" : "Visitante") + "</span>" +
            '<b class="mono">' + match.gf + " - " + match.gc + "</b></li>";
    }

    if (h2h.next) {
        html +=
            '<li class="next"><span>Próximo</span>' +
            "<span>Fecha " + h2h.next.round + " · " + (h2h.next.home ? "Local" : "Visitante") + "</span></li>";
    }

    if (!html) html = '<li class="empty">Sin partidos entre ustedes.</li>';

    return '<ul class="tm-list">' + html + "</ul>";
}

function teamColors(team) {
    return team.crest ? crestColors(team.crest) : clubColors(team.name);
}

function teamScorersHtml(team) {
    if (!team.scorers.length) return '<p class="tm-empty">Todavía no hizo goles.</p>';

    let html = '<ul class="tm-list">';

    for (const scorer of team.scorers) {
        html += "<li><span>" + faceHtml({name: scorer.name}, 24, teamColors(team), "inline-face") +
            esc(scorer.name) + '</span><b class="mono">' + scorer.goals + "</b></li>";
    }

    return html + "</ul>";
}

function teamSquadHtml(team) {
    let html = "";

    for (const [line, label] of TEAM_LINES) {
        const players = team.squad.filter(p => p.position === line);
        if (!players.length) continue;

        html += '<div class="tm-line"><h4>' + label + "</h4>";

        for (const player of players) {
            html +=
                '<button class="tm-player rarity-' + player.rarity + (player.starter ? "" : " sub") +
                (teamPick === player.id ? " picked" : "") + '"' +
                ' data-team-player="' + esc(String(player.id)) + '">' +
                '<span class="tm-pos">' + player.position + "</span>" +
                faceHtml(player, 28, teamColors(team), "tm-face") +
                '<span class="tm-name">' + (player.figure ? '<i class="tm-star">★</i> ' : "") +
                    playerFlagHtml(player.country) + esc(player.name) + "</span>" +
                '<span class="tm-age">' + (player.age || "") + "</span>" +
                '<b class="tm-ovr">' + Math.round(player.overall) + "</b>" +
                (player.status === "rejected" ? '<small class="tm-lock">No</small>' : "") +
                "</button>";
        }

        html += "</div>";
    }

    return html;
}

function teamOfferHtml(team, player) {
    let note = "";
    let blocked = false;

    if (player.status === "rejected") {
        note = "Rechazó tu oferta"; blocked = true;
    } else if (player.status === "locked_classic") {
        note = "El clásico no le vende a vos."; blocked = true;
    } else if (team.buys_left <= 0) {
        note = "Ya fichaste " + team.buys_max + " jugadores de rivales esta temporada."; blocked = true;
    } else if (team.bench_full) {
        note = "Liberá un lugar en el banco."; blocked = true;
    }

    let html = '<div class="tm-offers"><h4>Hacer oferta' +
        (player.figure ? " <small>(figura: +50%)</small>" : "") + "</h4>";

    for (const offer of player.offers) {
        const poor = G.coins < offer.price;
        const off = busy || blocked || poor;
        const reason = note || (poor ? "Te faltan $" + (offer.price - G.coins) : "");

        html +=
            '<button class="btn-secondary tm-offer" data-team-bid="' + offer.tier + '"' +
            (off ? " disabled" : "") + (reason ? ' title="' + esc(reason) + '"' : "") + ">" +
            "<span>" + offer.name + "</span><b>$" + offer.price + "</b><small>" + offer.chance + "%</small></button>";
    }

    html += "</div>";

    if (note) html += '<p class="tm-note">' + esc(note) + "</p>";
    else html += '<p class="tm-note">Pagás solo si aceptan. Fichajes: ' +
        (team.buys_max - team.buys_left) + "/" + team.buys_max + " esta temporada.</p>";

    return html;
}

function teamPlayerCardHtml(team, player) {
    return (
        '<article class="offer tm-card rarity-' + player.rarity + '">' +
            '<div class="offer-head">' +
                faceHtml(player, 52, teamColors(team), "offer-face") +
                '<div class="offer-ovr">' + Math.round(player.overall) + "</div>" +
                '<div class="offer-info">' +
                    '<h4 class="offer-name">' + (player.figure ? "★ " : "") + playerFlagHtml(player.country, 16, 11) + esc(player.name) + "</h4>" +
                    '<div class="offer-level">' + (player.age || "?") + ' años · Nv ' + player.level +
                        ' · techo ' + player.level_cap +
                        ' <span class="card-pos">' + player.position + "</span></div>" +
                    '<span class="rarity-tag">' + esc(player.rarity_name) + "</span>" +
                    (player.trait ? " " + traitChip(player) : "") +
                "</div>" +
            "</div>" +
            '<div class="stat-chips">' +
                '<span class="stat-chip"><i>ATA</i><b>' + player.ataque + "</b></span>" +
                '<span class="stat-chip"><i>DEF</i><b>' + player.defensa + "</b></span>" +
                '<span class="stat-chip"><i>FIS</i><b>' + player.fisico + "</b></span>" +
            "</div>" +
            pipsHtml(player.talent) +
            (player.offers ? teamOfferHtml(team, player) : "") +
        "</article>"
    );
}

function paintTeam() {
    const team = teamDetail;
    if (!team) return;

    const picked = team.squad.find(p => p.id === teamPick);

    let form = "";
    for (const letter of team.form) {
        form += '<i class="form-pip ' + letter.toLowerCase() + '"><b>' + letter + "</b></i>";
    }

    $("team-box").innerHTML =
        '<button class="tm-close" data-team-close aria-label="Cerrar">×</button>' +
        '<div class="tm-head">' +
            (team.crest
                ? crestFromSpec(team.crest, crestInitials(team.name), 56, false, "tm")
                : crestSvg(team.name, 56, team.is_player, "tm")) +
            '<div class="tm-title"><h2>' + esc(team.name) +
                (team.country ? ' <span class="tm-country" title="País: ' + esc(team.country_name || "") + '">' +
                    flagSvg((G.countries.find(c => c.code === team.country) || G.club).flag, 24, 16) +
                    "<small>" + esc(team.country_name || "") + "</small></span>" : "") + "</h2>" +
                '<div class="tm-sub">' + esc(team.league) + " · Puesto " + team.pos + " · " + team.pts + " pts" +
                    (team.is_classic ? ' <b class="classic-badge">CLÁSICO</b>' : "") + "</div>" +
                '<div class="tm-sub">PJ ' + team.pj + " · " + team.g + "G " + team.e + "E " + team.p +
                    "P · GF " + team.gf + " · GC " + team.gc + ' <span class="form">' + form + "</span></div>" +
            "</div>" +
        "</div>" +
        (team.is_player
            ? ""
            : '<h3 class="tm-h">Fuerza</h3><div class="tm-legend"><span>Vos</span><span>' + esc(team.name) + "</span></div>" +
              teamBarsHtml(team) +
              '<h3 class="tm-h">Contra vos</h3>' + teamH2hHtml(team)) +
        '<h3 class="tm-h">Goleadores</h3>' + teamScorersHtml(team) +
        '<h3 class="tm-h">Plantel' + (team.is_player ? " (el tuyo)" : "") + "</h3>" +
        (picked ? teamPlayerCardHtml(team, picked) : "") +
        teamSquadHtml(team) +
        '<div class="tm-footer"><button class="btn-ghost" data-team-close>Cerrar</button></div>';
}

async function doTeamBid(tier) {
    if (!teamDetail || teamPick === null) return;

    const data = await post("api/team/bid", {
        team_id: teamDetail.id, player_id: teamPick, tier: tier
    });

    if (data && data.team) {
        teamDetail = data.team;

        if (!teamDetail.squad.some(p => p.id === teamPick)) teamPick = null;

        if (teamOpen()) paintTeam();
    }
}

document.addEventListener("click", event => {
    const close = event.target.closest("[data-team-close]");

    if (close || event.target === $("team-modal")) {
        closeTeam();
        return;
    }

    const bid = event.target.closest("[data-team-bid]");

    if (bid) {
        doTeamBid(bid.dataset.teamBid);
        return;
    }

    const pick = event.target.closest("[data-team-player]");

    if (pick && teamDetail) {
        const id = pick.dataset.teamPlayer;
        const found = teamDetail.squad.find(p => String(p.id) === id);
        teamPick = found && teamPick !== found.id ? found.id : null;
        paintTeam();
        return;
    }

    if (event.target.closest("#team-modal")) return;

    const row = event.target.closest("[data-team]");

    if (row) openTeam(parseInt(row.dataset.team, 10));
});

document.addEventListener("keydown", event => {
    if (event.key === "Escape" && teamOpen()) {
        closeTeam();
        return;
    }

    if ((event.key === "Enter" || event.key === " ") && !teamOpen()) {
        const row = event.target.closest && event.target.closest("[data-team]");

        if (row) {
            event.preventDefault();
            openTeam(parseInt(row.dataset.team, 10));
        }
    }
});
