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

let econOpen = false;

let leagueView = "table";

let prevTitles = null;

let titleQueue = [];

let revealing = false;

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

const COOLDOWN_SECONDS = 10;

const PEN_MS = 450;

const CUP_STAGES = ["Cuartos de final", "Semifinal", "Final"];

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
    "#22408c", "#7a4fd0", "#d04f9a", "#7b3f1d", "#f4f1e6", "#161d27"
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
        paid += Math.floor(cycles) * player.income_payout;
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
    modern: "M9 2 H31 Q37 2 37 8 V22 C37 33 28 40 20 44 C12 40 3 33 3 22 V8 Q3 2 9 2 Z"
};

function crestPattern(kind, color) {
    const fill = 'fill="' + color + '"';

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

    return "";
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

    return "";
}

function crestAutoSpec(name) {
    const h = crestHash(name);
    const first = h % 12;
    let second = (h >>> 8) % 12;

    if (second === first) {
        second = first === CREST_CREAM ? CREST_BLACK : CREST_CREAM;
    }

    return {
        shape: "classic",
        pattern: (h >>> 16) % 5,
        primary: first,
        secondary: second,
        emblem: "initials"
    };
}

function crestFromSpec(spec, initials, size, isMine, ctx) {
    const id = "cr" + crestHash(JSON.stringify(spec)) + "-" + (ctx || size);
    const border = isMine ? "#b6f04a" : "#0b1118";
    const shape = CREST_SHAPE_PATHS[spec.shape] || CREST_SHAPE_PATHS.classic;

    return (
        '<svg class="crest' + (isMine ? " mine" : "") + '" viewBox="0 0 40 46" width="' + size +
        '" height="' + Math.round(size * 1.15) + '" aria-hidden="true">' +
            '<defs><clipPath id="' + id + '"><path d="' + shape + '"/></clipPath></defs>' +
            '<g clip-path="url(#' + id + ')">' +
                '<rect width="40" height="46" fill="' + CREST_COLORS[spec.primary] + '"/>' +
                crestPattern(spec.pattern, CREST_COLORS[spec.secondary]) +
            "</g>" +
            '<path d="' + shape + '" fill="none" stroke="' + border + '" stroke-width="2"/>' +
            crestEmblem(spec.emblem, initials, size) +
        "</svg>"
    );
}

function crestSvg(name, size, isMine, ctx) {
    const club = G && name === G.club_name ? G.club : null;
    const spec = club && club.crest ? club.crest : crestAutoSpec(name);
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

function sideHtml(name, size, ctx) {
    return crestSvg(name, size, name === G.club_name, ctx) +
        '<span class="side-name">' + esc(name) + "</span>";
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
    return '<span class="rarity-tag">' + esc(player.rarity_name) + "</span>";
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
        '<button class="token rarity-' + player.rarity + selected + '"' +
        ' style="left:' + left + "%;top:" + top + '%"' +
        ' data-action="select" data-id="' + player.id + '"' +
        ' data-float="' + player.id + '">' +
            tokenFlags(player) +
            '<span class="token-ring" data-pay-ring="' + player.id + '">' +
                '<span class="token-core"><b class="token-ovr">' +
                    Math.round(player.overall) + "</b></span>" +
            "</span>" +
            '<span class="token-name">' + esc(lastName(player.name)) + "</span>" +
            traitChip(player, true) +
            '<span class="token-lvl' + (player.capped ? " capped" : "") + '" data-xp-lvl="' + player.id + '">Nv ' +
                player.level + "/" + player.level_cap + "</span>" +
            effectChips(player.id) +
        "</button>"
    );
}

function trainLabel(player) {
    if (player.max_level) return "Nivel máximo";
    if (player.capped) return "En su techo";
    return "Entrenar ($" + player.train_cost * multiplier + ")";
}

function trainDisabled(player) {
    return busy || player.max_level || player.capped || G.coins < player.train_cost;
}

function payRowHtml(player, short) {
    const text = short
        ? "$" + player.income_payout + " / " + seconds(player.income_interval)
        : "Cobra $" + player.income_payout + " cada " + seconds(player.income_interval);

    return (
        '<div class="pay-row' + (short ? " short" : "") + '">' + text + "</div>" +
        '<div class="bar thin"><div class="bar-fill pay" data-pay-fill="' + player.id + '"></div></div>'
    );
}

function ageLine(player) {
    return player.age ? '<span class="age-tag">' + player.age + " años</span>" : "";
}

function listCardHtml(player) {
    return (
        '<div class="card rarity-' + player.rarity + '" data-float="' + player.id + '">' +
            '<div class="card-top">' +
                '<span class="card-name">' + esc(player.name) + "</span>" +
                '<span class="card-pos">' + player.position + "</span>" +
            "</div>" +
            '<div class="card-level">Nv <b>' + player.level + " / " + player.level_cap + "</b> · OVR <b>" +
                Math.round(player.overall) + "</b> · " + rarityTag(player) + "</div>" +
            '<div class="card-tags">' + ageLine(player) + traitChip(player) + retireChip(player) + ageChip(player) + "</div>" +
            '<div class="card-stats">ATA <b>' + player.ataque + "</b> DEF <b>" +
                player.defensa + "</b> FIS <b>" + player.fisico + "</b></div>" +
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
    renderRetireHint();

    const capHint = $("cap-hint");
    capHint.classList.toggle("hidden", !G.capped_starters);
    capHint.textContent = G.capped_starters === 1
        ? "1 titular llegó a su techo: buscá reemplazos en el mercado o la cantera."
        : G.capped_starters + " titulares llegaron a su techo: buscá reemplazos en el mercado o la cantera.";

    let list = "";

    for (const [position, label] of POSITION_LINES) {
        list += '<div class="line"><h3 class="line-title">' + label + '</h3><div class="cards">';
        for (const player of startersOf(position)) list += listCardHtml(player);
        list += "</div></div>";
    }

    setHtml($("squad-list"), list);

    $("pitch-wrap").classList.toggle("hidden", view !== "pitch");
    $("squad-list").classList.toggle("hidden", view !== "list");

    document.querySelectorAll(".switch-btn").forEach(button => {
        button.classList.toggle("active", button.dataset.view === view);
    });

    renderDetail();
    applyLevelUps();
    paintPlayers();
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

    setHtml($("tactics"),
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

function recordHtml(player) {
    let chips = "";

    for (const award of player.awards || []) {
        chips += '<span class="award-chip" title="Temporada ' + award.season + '">' +
            esc(award.title) + " · T" + award.season + "</span>";
    }

    return (
        '<div class="detail-record">PJ <b>' + player.matches + "</b> · Goles <b>" + player.goals +
        "</b> (esta temporada: " + player.season_goals + ")</div>" +
        (chips ? '<div class="award-chips">' + chips + "</div>" : "")
    );
}

function careerHtml(player) {
    let html = '<div class="detail-career">';

    html += '<span class="age-tag">' + player.age + " años</span>";
    html += traitChip(player);
    html += retireChip(player);
    html += ageChip(player);
    html += "</div>";

    if (player.trait) {
        html += '<div class="detail-trait"><b>' + esc(player.trait_name) + ":</b> " +
            esc(player.trait_desc) + "</div>";
    }

    if (player.retires_in !== null && player.retires_in > 2) {
        html += '<div class="detail-sub">Se retira a los ' + player.retire_age +
            " (en " + player.retires_in + " temporadas)</div>";
    }

    if (player.declining) {
        html += '<div class="detail-sub decline">' + declineText(player) + "</div>";
    }

    return html;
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
        const options = G.bench.filter(b => b.position === player.position);

        swap = '<button class="btn-secondary" data-action="swap-toggle">Cambiar por suplente</button>';

        if (swapOpen) {
            if (!options.length) {
                swap += '<p class="note">No tenés suplentes de esa posición.</p>';
            } else {
                swap += '<div class="choices">';
                for (const option of options) {
                    swap +=
                        '<button class="choice rarity-' + option.rarity + '" data-action="swap"' +
                        ' data-starter="' + player.id + '" data-bench="' + option.id + '">' +
                        esc(option.name) + " · OVR " + Math.round(option.overall) + "</button>";
                }
                swap += "</div>";
            }
        }
    }

    setHtml($("detail-body"),
        '<div class="detail-card rarity-' + player.rarity + '" data-float="' + player.id + '">' +
            '<div class="detail-head">' +
                "<h3>" + esc(player.name) + "</h3>" +
                '<span class="card-pos">' + player.position + "</span>" +
            "</div>" +
            '<div class="detail-sub">' + rarityTag(player) +
                " · Nv " + player.level + " / " + player.level_cap +
                " · OVR " + Math.round(player.overall) +
                " · Potencial " + pct(player.talent) +
                (player.capped ? ' <span class="cap-tag">En su techo</span>' : "") + "</div>" +
            (player.region
                ? '<div class="detail-sub youth-origin">Canterano · ' + esc(player.region_name) +
                  " · " + player.age + " años</div>"
                : "") +
            careerHtml(player) +
            statBar("ATA", player.ataque) +
            statBar("DEF", player.defensa) +
            statBar("FIS", player.fisico) +
            '<div class="bar"><div class="bar-fill" data-xp-fill="' + player.id + '"></div></div>' +
            '<div class="xp-text" data-xp-text="' + player.id + '"></div>' +
            payRowHtml(player, false) +
            recordHtml(player) +
            '<button class="btn-train" data-action="train" data-id="' + player.id + '"' +
                (trainDisabled(player) ? " disabled" : "") + ">" +
                trainLabel(player) + "</button>" +
            '<p class="detail-value">Valor de mercado: <b>$' + player.value + "</b></p>" +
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
    floatText(player.id, "+$" + player.income_payout, "gold");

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

    return (
        '<div class="econ">' +
            '<div class="econ-total">' + perSecond(total) + "<span>en total</span></div>" +
            list +
            '<div class="econ-bar">' + bar + "</div>" +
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
    const same = startersOf(player.position);

    let picker = "";

    if (benchPick === player.id) {
        picker = '<div class="choices">';
        for (const starter of same) {
            picker +=
                '<button class="choice rarity-' + starter.rarity + '" data-action="promote"' +
                ' data-bench="' + player.id + '" data-starter="' + starter.id + '">' +
                esc(lastName(starter.name)) + " · " + Math.round(starter.overall) + "</button>";
        }
        picker += "</div>";
    }

    return (
        '<div class="mini rarity-' + player.rarity + '" data-float="' + player.id + '">' +
            '<div class="mini-top">' +
                '<b class="mini-ovr">' + Math.round(player.overall) + "</b>" +
                '<span class="card-pos">' + player.position + "</span>" +
            "</div>" +
            '<div class="mini-name">' + esc(player.name) + "</div>" +
            '<div class="mini-sub">Nv ' + player.level + " / " + player.level_cap + " · " + esc(player.rarity_name) + "</div>" +
            '<div class="card-tags">' + ageLine(player) + traitChip(player) + retireChip(player) + ageChip(player) + "</div>" +
            payRowHtml(player, true) +
            '<div class="mini-actions">' +
                '<button class="btn-ghost" data-action="promote-toggle" data-id="' + player.id + '"' +
                    (busy ? " disabled" : "") + ">Poner de titular</button>" +
                picker +
                '<button class="btn-ghost" data-action="train" data-id="' + player.id + '"' +
                    (trainDisabled(player) ? " disabled" : "") + ">" + trainLabel(player) + "</button>" +
                '<button class="btn-ghost danger' + (armed ? " armed" : "") + '"' +
                    ' data-action="sell" data-id="' + player.id + '"' +
                    (busy ? " disabled" : "") + ">" +
                    (armed ? "¿Seguro?" : "Vender $" + player.sell_value) + "</button>" +
            "</div>" +
        "</div>"
    );
}

function benchHtml() {
    let html = "";

    for (let i = 0; i < G.bench_size; i++) {
        const player = G.bench[i];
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

    return {text: "Jugar copa · " + cup.stage_name, state: "ready", note: note};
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
            "Jugar fecha", 0, "ready");
    }

    button.disabled = busy || G.league.finished || remaining > 0;

    renderConfinesButton(remaining);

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
        '<div class="fx-side">' +
            crestSvg(name, 64, name === G.club_name, "fx") +
            '<span class="fx-name">' + esc(name) + "</span>" +
            '<span class="fx-chip">' + (isHome ? "Local" : "Visitante") + "</span>" +
        "</div>"
    );
}

function renderMatch() {
    const next = G.league.next_match;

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
            '<li><span class="rr-side">' + crestSvg(result.home, 18, result.home === G.club_name, ctx) +
            "<em>" + esc(result.home) + "</em></span>" +
            '<b class="mono">' + result.home_goals + " - " +
            result.away_goals + "</b>" +
            '<span class="rr-side away"><em>' + esc(result.away) + "</em>" +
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
            '<div class="mt-row' + (row.is_player ? " me" : "") + '">' +
            "<span>" + row.pos + "</span>" +
            crestSvg(row.name, 22, row.is_player, "mt") +
            "<em>" + esc(row.name) + "</em>" +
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

function appendCommentary(event) {
    const item = document.createElement("li");
    item.textContent = event.text;
    item.className = "enter ev-" + (event.kind || (event.taker !== undefined ? "penalty" : "goal")) +
        (event.is_player && (isGoalEvent(event) || event.taker !== undefined) ? " mine" : "");
    $("commentary").prepend(item);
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

    // Primera carga y fechas del cuerpo técnico: se muestra completo, sin animación
    if (firstLoad || match.auto) {
        showFinishedMatch(match);
        if (!firstLoad) toast(autoToastText(match), "info");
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

function cupSummaryText(match) {
    let head;

    if (match.advanced && match.stage >= CUP_STAGES.length - 1) {
        head = "¡CAMPEONES DE LA " + match.cup_name.toUpperCase() + "!";
    } else if (match.advanced) {
        head = "¡Pasaste a " + (match.stage === 0 ? "la semifinal" : "la final") + "!";
    } else {
        head = "Quedaste eliminado en " + match.stage_name.toLowerCase() + ".";
    }

    return match.cup_name + ", " + match.stage_name + ": " + head;
}

function showMatchSummary(match) {
    const words = {win: "¡Ganaste!", draw: "Empate.", loss: "Perdiste."};
    const item = document.createElement("li");
    item.className = "summary enter " + match.result;
    let detail = "";
    if (match.goal_bonus > 0) {
        detail = " ($" + match.base_reward + " por el resultado + $" +
            match.goal_bonus + " por los goles)";
    }

    const classic = match.classic ? "¡Clásico! " : "";

    if (match.competition !== "league") {
        const crowned = match.advanced && match.stage >= CUP_STAGES.length - 1;
        item.className += " cup" + (crowned ? " champion" : "");
        item.textContent = classic + cupSummaryText(match) + " Premio $" + match.reward + detail + ".";
    } else {
        item.textContent = classic + "Final: " + words[match.result] +
            " Premio $" + match.reward + detail + ".";
    }

    $("commentary").prepend(item);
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

function renderLeague() {
    const league = G.league;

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
            '<tr class="' + classes.join(" ") + '">' +
            "<td>" + (row.pos === 1 ? trophyMark() : "") + row.pos + "</td>" +
            '<td class="left"><span class="team-cell">' +
                crestSvg(row.name, 22, row.is_player, "lg") +
                "<span>" + esc(row.name) + "</span>" +
                (row.classic
                    ? '<span class="classic-mark" title="Tu clásico: ' + classicPays().toLowerCase() + '">' + CLASSIC_FLAME + "</span>"
                    : "") +
                (row.is_player ? flagSvg(G.club.flag, 16, 11) : "") + "</span></td>" +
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
            '<span class="sc-who"><em>' + esc(row.name) + "</em><small>" + esc(row.club) + "</small></span>" +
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

function renderHall() {
    if (!G.hall_of_fame.length) {
        setHtml($("lg-hall"), '<p class="empty">' + HALL_EMPTY_TEXT + "</p>");
        return;
    }

    let html = '<div class="hall-grid">';

    for (const entry of G.hall_of_fame) {
        html +=
            '<article class="hall-card rarity-' + entry.rarity + '">' +
                '<div class="hall-head">' +
                    '<h4 class="hall-name">' + esc(entry.name) + "</h4>" +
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
            "</article>";
    }

    html += "</div>";

    setHtml($("lg-hall"), html);
}

function renderLeagueView() {
    renderHall();

    for (const name of ["table", "scorers", "cup", "trophies", "hall"]) {
        $("lg-" + name).classList.toggle("hidden", name !== leagueView);
    }

    document.querySelectorAll("#league-switch .lg-btn").forEach(button => {
        button.classList.toggle("active", button.dataset.lview === leagueView);
    });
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
                ? "<b>" + esc(award.player) + "</b>" + (award.club ? " <em>" + esc(award.club) + "</em>" : "")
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
        awards +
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
            "<em>" + esc(name) + "</em>" +
            pen +
            "<b>" + (goals === null ? "" : goals) + "</b>" +
        "</div>"
    );
}

function bracketTieHtml(tie, col, index) {
    const rowStart = col === 0 ? 2 + index : (col === 1 ? 2 + index * 2 : 2);
    const rowEnd = col === 0 ? rowStart + 1 : (col === 1 ? rowStart + 2 : 6);
    const played = tie.winner !== null;
    const pens = tie.penalties;

    return (
        '<div class="br-tie c' + col + (index % 2 === 0 ? " odd" : " even") +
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
    let html = '<div class="bracket">';

    cup.rounds.forEach((ties, col) => {
        html +=
            '<h4 class="br-title' + (cup.status === "alive" && cup.stage === col ? " now" : "") + '"' +
            ' style="--col:' + (col + 1) + '">' + CUP_STAGES[col] + "</h4>";

        ties.forEach((tie, index) => {
            html += bracketTieHtml(tie, col, index);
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
                    crestSvg(rival, 18, false, "cn") + " <b>" + esc(rival) + "</b>" +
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
        setHtml(box, '<p class="empty">No hay copa en juego.</p>' + confinesHtml());
        return;
    }

    setHtml(box,
        '<div class="cup-head status-' + cup.status + '">' +
            '<h3 class="cup-name">' + esc(cup.name) + "</h3>" +
            '<span class="cup-status">' + cupStatusText(cup) + "</span>" +
        "</div>" +
        cupInfoHtml(cup) +
        bracketHtml(cup) +
        confinesHtml());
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
            "<span><b>" + esc(entry.player) + "</b> · " + esc(entry.title) +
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
            verb + " ($" + facility.cost + ")</button>";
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

function renderFacilities() {
    let html = "";
    for (const facility of G.facilities) html += facilityHtml(facility);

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
        '<article class="offer rarity-' + offer.rarity + (frozen ? " frozen" : "") + '">' +
            '<button class="freeze-btn' + (frozen ? " on" : "") + '" data-action="freeze"' +
                ' data-offer="' + offer.id + '" data-frozen="' + (frozen ? "1" : "0") + '"' +
                ' title="' + freezeTitle + '" aria-label="' + (frozen ? "Descongelar" : "Congelar") + '"' +
                (busy || noSlot ? " disabled" : "") + ">" + snowSvg(15) +
                "<span>" + (frozen ? "Descongelar" : "Congelar") + "</span></button>" +
            '<div class="offer-head">' +
                '<div class="offer-ovr">' + Math.round(offer.overall) + "</div>" +
                '<div class="offer-id">' +
                    '<h4 class="offer-name">' + esc(offer.name) + "</h4>" +
                    '<div class="offer-level">Nivel ' + offer.level + " · Techo: nivel " + offer.level_cap +
                        ' <span class="card-pos">' + offer.position + "</span></div>" +
                    '<span class="rarity-tag">' + esc(offer.rarity_name) + "</span>" +
                    (offer.age ? ' <span class="age-tag" title="' + offerAgeTitle(offer) + '">' + offer.age + " años</span>" : "") +
                    (offer.trait ? " " + traitChip(offer) : "") +
                    (tag ? ' <span class="found-tag">' + esc(tag) + "</span>" : "") +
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
            '<div class="offer-pay">$' + offer.income_payout + " cada " + seconds(offer.income_interval) + "</div>" +
            '<div class="offer-foot">' +
                '<div class="offer-price">$' + offer.price + "</div>" +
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
                '<h4 class="offer-name">' + esc(player.name) +
                    ' <span class="card-pos">' + player.position + "</span></h4>" +
                '<div class="offer-level">Nv ' + player.level + " · " + esc(player.rarity_name) +
                    (player.age ? " · " + player.age + " años" : "") +
                    (player.is_starter ? " · titular" : " · suplente") + "</div>" +
                (player.trait ? traitChip(player) : "") +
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

    for (const offer of market.offers) html += offerHtml(offer);

    const holes = Math.max(0, market.size - market.offers.length);

    for (let i = 0; i < holes; i++) {
        html += '<article class="offer sold">Fichado</article>';
    }

    setHtml($("market-offers"), html);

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
            '<b class="mini-ovr">' + Math.round(youth.overall) + "</b>" +
            '<span class="slot-youth-name">' + esc(youth.name) + "</span>" +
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

function youthHtml(youth) {
    const full = benchFull();
    const poor = G.coins < youth.promote_cost;
    let reason = "";

    if (full) reason = "El banco está lleno";
    else if (poor) reason = "Te faltan $" + (youth.promote_cost - G.coins);

    const disabled = busy || full || poor;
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
                '<div class="offer-ovr">' + Math.round(youth.overall) + "</div>" +
                '<div class="offer-id">' +
                    '<h4 class="offer-name">' + esc(youth.name) + "</h4>" +
                    '<div class="offer-level">' + youth.age + " años · " + esc(youth.region_name) +
                        ' <span class="card-pos">' + youth.position + "</span></div>" +
                    '<span class="rarity-tag">' + esc(youth.rarity_name) + "</span>" +
                    (youth.trait ? " " + traitChip(youth) : "") +
                    (youth.capped ? ' <span class="ready-tag">Listo para subir</span>' : "") +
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
            '<div class="youth-actions">' +
                '<button class="btn-secondary" data-action="youth-promote" data-id="' + youth.id + '"' +
                    attrs + ">Al banco ($" + youth.promote_cost + ")</button>" +
                '<button class="btn-main" data-action="youth-starter" data-id="' + youth.id + '"' +
                    attrs + ">De titular</button>" +
                '<button class="btn-ghost danger' + (armed ? " armed" : "") + '"' +
                    ' data-action="youth-sell" data-id="' + youth.id + '"' +
                    (busy ? " disabled" : "") + ">" +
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
    classic: "Clásico", round: "Redondo", french: "Francés", modern: "Moderno"
};

const CREST_PATTERN_LABELS = [
    "Liso", "Bastones", "Franja", "Banda", "Mitad", "Cuartos", "Chevrón", "Aros"
];

const CREST_EMBLEM_LABELS = {
    initials: "Iniciales", star: "Estrella", ball: "Pelota",
    sun: "Sol", crown: "Corona", none: "Nada"
};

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

    let shapes = "";
    for (const shape of G.crest_options.shapes) {
        shapes += '<button type="button" class="ce-opt' + (spec.shape === shape ? " active" : "") +
            '" data-ce="shape" data-value="' + shape + '" title="' + CREST_SHAPE_LABELS[shape] + '">' +
            mini({shape: shape, emblem: "none"}, "ces-" + shape) + "</button>";
    }

    let patterns = "";
    for (let i = 0; i < G.crest_options.patterns; i++) {
        patterns += '<button type="button" class="ce-opt' + (spec.pattern === i ? " active" : "") +
            '" data-ce="pattern" data-value="' + i + '" title="' + CREST_PATTERN_LABELS[i] + '">' +
            mini({pattern: i, emblem: "none"}, "cep-" + i) + "</button>";
    }

    let emblems = "";
    for (const emblem of G.crest_options.emblems) {
        emblems += '<button type="button" class="ce-opt ce-emblem' + (spec.emblem === emblem ? " active" : "") +
            '" data-ce="emblem" data-value="' + emblem + '">' +
            (emblem === "none" ? '<span class="ce-none"></span>' : mini({emblem: emblem}, "cee-" + emblem)) +
            "<span>" + CREST_EMBLEM_LABELS[emblem] + "</span></button>";
    }

    setHtml($("ce-preview"), crestFromSpec(spec, initials, 96, true, "cev"));

    setHtml($("ce-crest"),
        '<button type="button" class="btn-ghost ce-auto' + (clubDraft.auto ? " active" : "") +
            '" data-ce="auto">Escudo automático</button>' +
        '<h4>Forma</h4><div class="ce-grid">' + shapes + "</div>" +
        "<h4>Diseño</h4><div class=\"ce-grid\">" + patterns + "</div>" +
        "<h4>Color principal</h4><div class=\"ce-swatches\">" + swatchesHtml("primary", spec.primary) + "</div>" +
        "<h4>Color secundario</h4><div class=\"ce-swatches\">" + swatchesHtml("secondary", spec.secondary) + "</div>" +
        "<h4>Emblema</h4><div class=\"ce-grid\">" + emblems + "</div>"
    );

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
    } else if (kind === "primary" || kind === "secondary") {
        const other = kind === "primary" ? "secondary" : "primary";
        const index = parseInt(value, 10);

        if (spec[other] === index) spec[other] = spec[kind];

        spec[kind] = index;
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
        crest: clubDraft.auto ? null : clubDraft.spec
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
    const prefix = item.key === "ahorro" ? "$" : "";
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

    return {text: "Jugar Confines · " + conf.stage_name, state: "ready", note: note};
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
                    crestSvg(rival, 18, false, "cn") + " <b>" + esc(rival) + "</b>" +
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
// ACCIONES
// =========================================================

async function doTrain(id) {
    const player = findPlayer(id);
    if (!player) return;

    const gained = player.train_xp * multiplier;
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
    } else if (action === "train") {
        doTrain(id);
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
        const options = startersOf(player.position);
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
    } else if (action === "freeze") {
        const offerId = parseInt(button.dataset.offer, 10);
        marketPick = null;
        post("api/market/freeze", {offer_id: offerId, frozen: button.dataset.frozen !== "1"});
    } else if (action === "search-clear") {
        marketPick = null;
        post("api/market/search/clear", {search_id: id});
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
        multiplier = parseInt(button.dataset.mult, 10);
        document.querySelectorAll(".mult-btn").forEach(b => b.classList.remove("active"));
        button.classList.add("active");
        if (G) renderButtons();
    });
});

document.querySelectorAll(".switch-btn").forEach(button => {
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
    if (button && clubDraft) clubEditorPick(button.dataset.ce, button.dataset.value);
});

$("club-modal").addEventListener("input", event => {
    if (!clubDraft) return;

    const fields = {
        "ce-name": "name", "ce-short": "short", "ce-nickname": "nickname",
        "ce-stadium": "stadium", "ce-country": "country"
    };
    const key = fields[event.target.id];
    if (!key) return;

    clubDraft[key] = event.target.value;
    renderClubEditor();
});

$("club-cancel").addEventListener("click", closeClubEditor);

$("club-save").addEventListener("click", saveClubEditor);

$("match-btn").addEventListener("click", () => post("api/match", {}, true));

$("skip-reveal").addEventListener("click", skipReveal);

$("cup-btn").addEventListener("click", () => post("api/cup", {}, true));

$("confines-btn").addEventListener("click", () => post("api/confines", {}, true));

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
    "<b>Partidos y liga:</b> cada 10 segundos podés jugar una fecha. Los 2 primeros ascienden y los 2 últimos descienden.",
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

view = storeGet("potrero-view", "pitch") === "list" ? "list" : "pitch";

leagueView = storeGet("potrero-league-view", "table");
if (!["table", "scorers", "cup", "trophies", "hall"].includes(leagueView)) leagueView = "table";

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
