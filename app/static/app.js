// Shared helpers: language, page shell, charts, tables, states.
// No framework, no external request: everything is served by this application.
"use strict";

/* ---------- language (FR / EN) ---------- */
const STR = { fr: {}, en: {} };
function addStrings(s) { for (const l of ["fr", "en"]) Object.assign(STR[l], s[l] || {}); }

const LANG = (() => {
  const q = new URLSearchParams(location.search).get("lang");
  let l = q === "fr" || q === "en" ? q : null;
  try {
    if (l) localStorage.setItem("lang", l);
    else l = localStorage.getItem("lang");
  } catch (_) { /* private mode: keep going */ }
  if (l !== "fr" && l !== "en") l = (navigator.language || "fr").toLowerCase().startsWith("fr") ? "fr" : "en";
  return l;
})();
document.documentElement.lang = LANG;
const LOCALE = LANG === "fr" ? "fr-FR" : "en-GB";

function t(key, ...args) {
  let s = STR[LANG][key] ?? STR.fr[key] ?? key;
  args.forEach((a, i) => { s = s.replaceAll("{" + i + "}", a); });
  return s;
}
function setLang(l) {
  try { localStorage.setItem("lang", l); } catch (_) { /* ignore */ }
  const u = new URL(location.href);
  u.searchParams.delete("lang");
  location.replace(u);
}

addStrings({
  fr: {
    "skip": "Aller au contenu", "brand": "sports-data-pipeline",
    "nav.home": "Accueil", "nav.explore": "Explorer", "nav.compare": "Comparer", "nav.analyses": "Analyses",
    "nav.how": "Comment c'est construit", "tab.how": "Pipeline",
    "lang.label": "Langue",
    "foot.title": "Sources, licences et attributions",
    "foot.intro": "Vitrine non commerciale. Ce site ne montre que des agrégats calculés par le pipeline, jamais les fichiers sources. Chaque source doit être créditée comme ci-dessous.",
    "foot.licence": "Licence", "foot.fail": "La liste des sources n'a pas pu être chargée.",
    "foot.notice": "Le détail des licences est dans NOTICE.md et docs/SOURCES_PHASE2.md du dépôt.",
    "retry": "Réessayer", "loading": "Chargement",
    "err.busy.t": "L'entrepôt est occupé", "err.busy.p": "Trop de demandes en même temps, ou une requête a dépassé son temps limite. Rien n'est cassé : réessayez dans quelques secondes.",
    "err.unbuilt.t": "Cette table n'est pas encore construite", "err.unbuilt.p": "Le pipeline n'a pas encore produit ces données. Il faut lancer la construction (dbt build), puis recharger cette page.",
    "err.down.t": "L'entrepôt ne répond pas", "err.down.p": "La base de données est injoignable pour le moment. Les données sont lues en lecture seule : rien n'a été modifié.",
    "err.net.t": "Connexion perdue", "err.net.p": "L'application ne répond pas. Vérifiez la connexion, puis réessayez.",
    "err.other.t": "Cette demande n'a pas abouti", "err.other.p": "L'application a refusé la demande. Détail technique ci-dessous.",
    "empty.t": "Aucune donnée pour ce choix", "empty.p": "Essayez d'enlever un filtre ou de choisir une autre saison.",
    "reset": "Tout effacer", "rows": "lignes", "of": "sur",
    "load.more": "Voir 50 lignes de plus", "end": "Fin de la liste.", "end.cap": "Affichage limité à {0} lignes. Filtrez pour voir la suite.",
    "ago.lt1": "il y a moins d'une heure", "ago.h": "il y a {0} h", "ago.d": "il y a {0} jours", "ago.never": "jamais",
    "no.data": "Pas de données.",
    "attr": "Données",
    "home.seasons": "Saisons {0} à {1}", "home.loaded": "Chargé {0}",
    "vol.matchs": "matchs", "vol.résultats de course": "résultats de course",
  },
  en: {
    "skip": "Skip to content", "brand": "sports-data-pipeline",
    "nav.home": "Home", "nav.explore": "Explore", "nav.compare": "Compare", "nav.analyses": "Analyses",
    "nav.how": "How it's built", "tab.how": "Pipeline",
    "lang.label": "Language",
    "foot.title": "Sources, licences and attributions",
    "foot.intro": "Non-commercial showcase. This site only shows aggregates computed by the pipeline, never the source files. Each source must be credited as below.",
    "foot.licence": "Licence", "foot.fail": "The list of sources could not be loaded.",
    "foot.notice": "Licence details are in NOTICE.md and docs/SOURCES_PHASE2.md in the repository.",
    "retry": "Try again", "loading": "Loading",
    "err.busy.t": "The warehouse is busy", "err.busy.p": "Too many requests at once, or a query ran past its time limit. Nothing is broken: try again in a few seconds.",
    "err.unbuilt.t": "This table is not built yet", "err.unbuilt.p": "The pipeline has not produced this data yet. Run the build (dbt build), then reload this page.",
    "err.down.t": "The warehouse does not answer", "err.down.p": "The database cannot be reached right now. Data is read-only here: nothing was changed.",
    "err.net.t": "Connection lost", "err.net.p": "The application does not answer. Check your connection, then try again.",
    "err.other.t": "This request did not go through", "err.other.p": "The application refused the request. Technical detail below.",
    "empty.t": "No data for this choice", "empty.p": "Try removing a filter or picking another season.",
    "reset": "Clear all", "rows": "rows", "of": "of",
    "load.more": "Show 50 more rows", "end": "End of the list.", "end.cap": "Display limited to {0} rows. Filter to see more.",
    "ago.lt1": "less than an hour ago", "ago.h": "{0} h ago", "ago.d": "{0} days ago", "ago.never": "never",
    "no.data": "No data.",
    "attr": "Data",
    "home.seasons": "Seasons {0} to {1}", "home.loaded": "Loaded {0}",
    "vol.matchs": "matches", "vol.résultats de course": "race results",
  },
});

/* ---------- sports: names and colours ---------- */
const SPORT_NAMES = {
  fr: { tennis: "Tennis", nfl: "Football américain (NFL)", baseball: "Baseball (MLB)", basketball: "Basket (NBA, 1946 à 2015)", hockey: "Hockey sur glace (NHL, 2010 et après)", f1: "Formule 1", cricket: "Cricket" },
  en: { tennis: "Tennis", nfl: "American football (NFL)", baseball: "Baseball (MLB)", basketball: "Basketball (NBA, 1946 to 2015)", hockey: "Ice hockey (NHL, 2010 onward)", f1: "Formula 1", cricket: "Cricket" },
};
const SPORT_SHORT = {
  fr: { tennis: "Tennis", nfl: "Football US", baseball: "Baseball", basketball: "Basket", hockey: "Hockey", f1: "Formule 1", cricket: "Cricket" },
  en: { tennis: "Tennis", nfl: "US football", baseball: "Baseball", basketball: "Basketball", hockey: "Hockey", f1: "Formula 1", cricket: "Cricket" },
};
const SPORT_KEYS = ["tennis", "nfl", "baseball", "basketball", "hockey", "f1", "cricket"];
function sportKey(name) {
  const n = String(name || "");
  return SPORT_KEYS.find((k) => n === k || n.startsWith(k + "_")) || null;
}
const sportName = (id, fallback) => SPORT_NAMES[LANG][id] || fallback || id;
const sportShort = (id) => SPORT_SHORT[LANG][sportKey(id)] || (id === "cricket_t20" ? "Cricket T20" : id);
const sportColor = (id) => { const k = sportKey(id); return k ? `var(--c-${k})` : null; };
const SPORT_NOTES = {
  baseball: {
    fr: "Trou de données : les matchs Retrosheet de 1966 à 2022 manquent (source injoignable au chargement). Lahman (statistiques annuelles) est complet.",
    en: "Data gap: Retrosheet games from 1966 to 2022 are missing (source unreachable at load time). Lahman (yearly statistics) is complete.",
  },
  hockey: {
    fr: "Source amont NHL : conditions propres, à valider. Seuls le calendrier et les scores finaux sont chargés.",
    en: "Upstream NHL source: its own terms apply and need checking. Only the schedule and final scores are loaded.",
  },
};
const TABLE_NAMES = {
  "tennis.saisons": { en: "Seasons (ATP, WTA, Challenger)" }, "tennis.joueurs": { en: "Players" },
  "nfl.saisons": { en: "Seasons" }, "nfl.equipes": { en: "Results by team" },
  "baseball.saisons": { en: "Seasons" }, "baseball.equipes": { en: "Results by team" }, "baseball.joueurs": { en: "Batters (100 plate appearances or more)" },
  "basketball.saisons": { en: "Seasons" }, "basketball.equipes": { en: "Results by franchise" },
  "hockey.saisons": { en: "Seasons" }, "hockey.equipes": { en: "Results by team" },
  "f1.saisons": { en: "Seasons" }, "f1.pilotes": { en: "Drivers by season" },
  "cricket.saisons": { en: "Years by format" }, "cricket.equipes": { en: "National teams" },
};
const tableName = (sport, table, apiLabel) => (LANG === "en" && TABLE_NAMES[sport + "." + table]?.en) || apiLabel;

/* ---------- DOM and formatting ---------- */
function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === false || v === null || v === undefined) continue;
    if (k === "class") node.className = v;
    else if (k === "style") node.style.cssText = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children.flat(3)) {
    if (c === null || c === undefined || c === false) continue;
    node.append(c instanceof Node ? c : document.createTextNode(c));
  }
  return node;
}
const $ = (id) => document.getElementById(id);
// replaceChildren that ignores null / false (replaceChildren(null) would print "null").
Element.prototype.put = function put(...kids) { this.replaceChildren(...kids.flat(3).filter((k) => k !== null && k !== undefined && k !== false)); return this; };
const nf = (n) => Number(n).toLocaleString(LOCALE);
// One decimal, half up, the way the SQL conclusions round (toFixed would turn 56.15 into 56.1).
const round1 = (v) => (Math.round(v * 10 + 1e-7) / 10).toFixed(1);
const pct1 = (v) => round1(v).replace(".", LANG === "fr" ? "," : ".") + " %";
function fmt(v) {
  if (v === null || v === undefined) return "";
  if (typeof v === "number") {
    if (Number.isInteger(v)) return String(v);
    return Math.abs(v) < 1 ? v.toFixed(3) : v.toFixed(2);
  }
  return String(v);
}
function ago(iso) {
  if (!iso) return t("ago.never");
  const h = (Date.now() - new Date(iso).getTime()) / 3600000;
  if (h < 1) return t("ago.lt1");
  if (h < 48) return t("ago.h", Math.round(h));
  return t("ago.d", Math.round(h / 24));
}
function dateLabel(iso) {
  if (!iso) return "";
  return new Date(iso).toLocaleString(LOCALE, { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", timeZone: "UTC" }) + " UTC";
}
const humanize = (c) => String(c).replaceAll("_", " ");

/* ---------- API and error states ---------- */
class ApiError extends Error {
  constructor(status, detail) { super(detail); this.status = status; this.detail = detail; }
}
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
async function api(path) {
  let last;
  for (let attempt = 0; attempt < 3; attempt++) {
    let resp;
    try { resp = await fetch(path); } catch (e) { last = new ApiError(0, "network"); await wait(600); continue; }
    const body = await resp.json().catch(() => ({}));
    if (resp.ok) return body;
    last = new ApiError(resp.status, body.error || "HTTP " + resp.status);
    // 503 = database busy: retry quietly, except when the table simply is not built.
    if (resp.status === 503 && !/not built/.test(last.detail)) { await wait(900 * (attempt + 1)); continue; }
    break;
  }
  throw last;
}
function errorState(container, e, retry) {
  const status = e.status ?? 0, detail = e.detail || e.message || "";
  let kind = "other";
  if (status === 0) kind = "net";
  else if (status === 503) kind = /not built/.test(detail) ? "unbuilt" : /unreachable/.test(detail) ? "down" : "busy";
  container.replaceChildren(el("div", { class: "state " + (kind === "busy" ? "busy" : "err"), role: "alert" },
    el("h3", {}, t(`err.${kind}.t`)), el("p", {}, t(`err.${kind}.p`)),
    kind === "other" || status ? el("p", { class: "mono small" }, `HTTP ${status || "-"}: ${detail}`) : null,
    retry ? el("button", { class: "btn small", type: "button", onclick: retry }, t("retry")) : null));
}
function emptyState(container, onReset) {
  container.replaceChildren(el("div", { class: "state" }, el("h3", {}, t("empty.t")), el("p", {}, t("empty.p")),
    onReset ? el("button", { class: "btn small ghost", type: "button", onclick: onReset }, t("reset")) : null));
}
function loading(container, n = 1) {
  container.replaceChildren(...Array.from({ length: n }, () => el("div", { class: "skeleton", "aria-hidden": "true" })),
    el("span", { class: "sr", role: "status", style: "position:absolute;left:-999px" }, t("loading")));
}

/* ---------- table ---------- */
function table(columns, rows, caption) {
  const numeric = columns.map((_, i) => rows.some((r) => typeof r[i] === "number"));
  const head = el("tr", {}, columns.map((c, i) => el("th", { scope: "col", class: numeric[i] ? "num" : "" }, humanize(c))));
  const body = rows.map((r) => el("tr", {}, r.map((v, i) => el("td", { class: numeric[i] ? "num" : "" }, fmt(v)))));
  return el("div", { class: "table-wrap", tabindex: "0", role: "region", "aria-label": caption || "table" },
    el("table", {}, el("thead", {}, head), el("tbody", {}, body)));
}

/* ---------- charts (dependency free SVG) ---------- */
const FALLBACK = ["#0066a8", "#c24e00", "#007a5a", "#5b4a9e", "#b0407f", "#b87400", "#2a86c2", "#55606a"];
const DASH = ["", "7 4", "2 3", "10 3 2 3", "4 4"];
const NS = "http://www.w3.org/2000/svg";
function svgEl(tag, attrs, text) {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs || {})) n.setAttribute(k, v);
  if (text !== undefined) n.textContent = text;
  return n;
}
function niceNum(x) { return Number(x.toPrecision(3)); }

// series: {name: [[x, y], ...]}. opts: {xFmt, yFmt, label, desc}
function lineChart(container, series, opts) {
  opts = opts || {};
  container.replaceChildren();
  const names = Object.keys(series).filter((n) => series[n].some((p) => p[1] !== null));
  const pts = names.flatMap((n) => series[n]).filter((p) => p[1] !== null && p[0] !== null);
  if (!pts.length) { container.append(el("p", { class: "muted", style: "padding:0.6rem" }, t("no.data"))); return; }
  // Drawn at the real pixel width so the text keeps a readable size on a phone.
  const W = Math.max(280, Math.round(container.clientWidth - 16) || 340), H = W < 520 ? 250 : 320, L = 42, R = 12, T = 14, B = 26;
  if (!container._ro && "ResizeObserver" in window) {
    let last = W;
    container._ro = new ResizeObserver(() => {
      const w = Math.round(container.clientWidth - 16);
      if (Math.abs(w - last) > 24 && container.isConnected) { last = w; lineChart(container, series, opts); }
    });
    container._ro.observe(container);
  }
  const xs = pts.map((p) => Number(p[0])), ys = pts.map((p) => Number(p[1]));
  const x0 = Math.min(...xs), x1 = Math.max(...xs);
  let y0 = Math.min(...ys), y1 = Math.max(...ys);
  if (y0 === y1) { y0 -= 1; y1 += 1; }
  const pad = (y1 - y0) * 0.06; y0 -= pad; y1 += pad;
  const sx = (x) => L + ((x - x0) / (x1 - x0 || 1)) * (W - L - R);
  const sy = (y) => H - B - ((y - y0) / (y1 - y0)) * (H - T - B);
  const xFmt = opts.xFmt || ((x) => String(Math.round(x)));
  const yFmt = opts.yFmt || ((y) => fmt(niceNum(y)));  // tooltip values
  const color = (n, i) => sportColor(n) || FALLBACK[i % FALLBACK.length];
  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": opts.label || "chart" });
  const raw = (y1 - y0) / 4, mag = 10 ** Math.floor(Math.log10(raw)), norm = raw / mag;
  const step = (norm < 1.5 ? 1 : norm < 3 ? 2 : norm < 7 ? 5 : 10) * mag;
  const decimals = Math.max(0, -Math.floor(Math.log10(step)));
  const autoFmt = (y) => y.toLocaleString(LOCALE, { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
  for (let y = Math.ceil(y0 / step) * step; y <= y1 + 1e-9; y += step) {
    svg.append(svgEl("line", { class: "grid", x1: L, x2: W - R, y1: sy(y), y2: sy(y) }),
      svgEl("text", { x: L - 6, y: sy(y) + 4, "text-anchor": "end" }, (opts.yFmt || autoFmt)(y)));
  }
  // Round tick values (1990, 2000, ...) and never more of them than the width can hold.
  const xr = (x1 - x0) / (W < 420 ? 4 : 6), xm = 10 ** Math.floor(Math.log10(xr || 1)), xn = xr / xm;
  const xstep = Math.max(1, (xn < 1.5 ? 1 : xn < 3 ? 2 : xn < 7 ? 5 : 10) * xm);
  for (let x = Math.ceil(x0 / xstep) * xstep; x <= x1 + 1e-9; x += xstep) {
    const px = sx(x);
    svg.append(svgEl("text", { x: Math.min(W - 14, Math.max(L, px)), y: H - 8, "text-anchor": "middle" }, xFmt(x)));
  }
  names.forEach((n, i) => {
    const data = series[n].filter((p) => p[1] !== null && p[0] !== null).map((p) => [Number(p[0]), Number(p[1])]).sort((a, b) => a[0] - b[0]);
    if (data.length === 1) {
      svg.append(svgEl("circle", { cx: sx(data[0][0]), cy: sy(data[0][1]), r: 4, style: `fill:${color(n, i)}` }));
      return;
    }
    // Lift the pen across a hole in the data (e.g. baseball 1966 to 2022): never draw a line over missing years.
    const gaps = data.slice(1).map((p, j) => p[0] - data[j][0]).sort((a, b) => a - b);
    const limit = Math.max(3 * (gaps[Math.floor(gaps.length / 2)] || 1), 3);
    const d = data.map((p, j) => `${j && p[0] - data[j - 1][0] <= limit ? "L" : "M"}${sx(p[0]).toFixed(1)},${sy(p[1]).toFixed(1)}`).join(" ");
    svg.append(svgEl("path", { d, fill: "none", "stroke-width": 2.2, "stroke-linejoin": "round", "stroke-dasharray": DASH[i % DASH.length], style: `stroke:${color(n, i)}` }));
  });
  const guide = svgEl("line", { y1: T, y2: H - B, style: "stroke:var(--ink);stroke-width:1;opacity:0;" });
  svg.append(guide);
  const tip = el("div", { class: "chart-tip", "aria-hidden": "true" });
  const lookup = names.map((n) => series[n].filter((p) => p[1] !== null && p[0] !== null).map((p) => [Number(p[0]), Number(p[1])]));
  function move(ev) {
    const r = svg.getBoundingClientRect();
    const px = ((ev.clientX - r.left) / r.width) * W;
    const xv = x0 + ((px - L) / (W - L - R)) * (x1 - x0);
    let best = null;
    for (const s of lookup) for (const p of s) if (best === null || Math.abs(p[0] - xv) < Math.abs(best - xv)) best = p[0];
    if (best === null) return;
    guide.setAttribute("x1", sx(best)); guide.setAttribute("x2", sx(best)); guide.style.opacity = 0.5;
    const lines = names.map((n, i) => {
      const p = lookup[i].find((q) => q[0] === best);
      return p ? el("div", {}, el("b", {}, sportShort(n) + ": "), yFmt(p[1])) : null;
    });
    tip.replaceChildren(el("div", {}, el("b", {}, xFmt(best))), ...lines);
    tip.style.display = "block";
    tip.style.left = (px > W / 2 ? "0.6rem" : "auto");
    tip.style.right = (px > W / 2 ? "auto" : "0.6rem");
  }
  svg.addEventListener("pointermove", move);
  svg.addEventListener("pointerdown", move);
  svg.addEventListener("pointerleave", () => { tip.style.display = "none"; guide.style.opacity = 0; });
  const legend = el("div", { class: "legend" }, names.map((n, i) => {
    const sv = svgEl("svg", { viewBox: "0 0 24 8", "aria-hidden": "true" });
    sv.append(svgEl("line", { x1: 0, x2: 24, y1: 4, y2: 4, "stroke-width": 2.5, "stroke-dasharray": DASH[i % DASH.length], style: `stroke:${color(n, i)}` }));
    return el("span", {}, sv, sportShort(n));
  }));
  container.append(svg, tip, names.length > 1 || opts.legend ? legend : "");
  if (opts.desc) container.append(el("p", { class: "sr", style: "position:absolute;left:-999px" }, opts.desc));
}

// items: [{label, value, color}]; max defaults to the largest value.
function barList(items, opts) {
  opts = opts || {};
  const max = opts.max ?? Math.max(...items.map((i) => i.value), 0.0001);
  const f = opts.fmt || ((v) => fmt(v));
  return el("ul", { class: "bars" }, items.map((i) => el("li", {},
    el("span", { class: "lab" }, i.label),
    el("span", { class: "track" },
      el("span", { class: "fill", style: `width:${Math.max(1, (i.value / max) * 100)}%;${i.color ? "--bar:" + i.color : ""}` }),
      el("span", { class: "val" }, f(i.value))))));
}

/* ---------- selectable chips ---------- */
// Keeps the same buttons across redraws (only their state changes), so keyboard focus is never lost.
// items: [{k, label, pressed, onclick, small, dot}]
function syncChips(box, items) {
  const have = new Map([...box.children].filter((c) => c.dataset.k !== undefined).map((c) => [c.dataset.k, c]));
  const want = items.map((it) => {
    let b = have.get(it.k);
    if (!b) {
      b = chip(it.label, it.pressed, (ev) => b._on(ev), { small: it.small, dot: it.dot });
      b.dataset.k = it.k;
    }
    b._on = it.onclick;
    b.setAttribute("aria-pressed", it.pressed ? "true" : "false");
    const text = b.lastChild;
    if (text && text.nodeType === 3 && text.data !== it.label) text.data = it.label;
    return b;
  });
  let ref = box.firstChild;
  for (const b of want) { if (b === ref) ref = ref.nextSibling; else box.insertBefore(b, ref); }
  while (ref) { const n = ref.nextSibling; ref.remove(); ref = n; }
}
// A sport is "incomplete" only when the API says so (data_gap) or, until it does, for baseball (missing Retrosheet games).
const hasGap = (s) => s.data_gap === true || (s.data_gap === undefined && s.id === "baseball");
function chip(label, pressed, onclick, extra) {
  const b = el("button", { type: "button", class: "chip" + (extra?.small ? " sm" : ""), "aria-pressed": pressed ? "true" : "false", onclick, style: extra?.dot ? `--dot:${extra.dot}` : false },
    extra?.dot ? el("i", { "aria-hidden": "true" }) : null, label);
  return b;
}

/* ---------- page shell ---------- */
const NAV = [
  ["/", "nav.home", "Accueil", "M3 11l9-8 9 8v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z"],
  ["/sport", "nav.explore", "Explorer", "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zm9 16l-4-4"],
  ["/compare", "nav.compare", "Comparer", "M4 20V10m6 10V4m6 16v-7m6 7H2"],
  ["/analyses", "nav.analyses", "Analyses", "M3 17l5-6 4 4 8-10"],
  ["/how", "tab.how", "Pipeline", "M4 6h6v4H4zM14 14h6v4h-6zM10 8h2a2 2 0 0 1 2 2v4"],
];
function langSwitch() {
  return el("div", { class: "lang", role: "group", "aria-label": t("lang.label") },
    ["fr", "en"].map((l) => el("button", { type: "button", lang: l, "aria-pressed": String(LANG === l), onclick: () => l !== LANG && setLang(l) }, l.toUpperCase())));
}
function shell(active, titleKey) {
  document.title = t(titleKey) + " · " + t("brand");
  const top = el("header", { class: "top" }, el("div", { class: "top-in" },
    el("a", { class: "brand", href: "/" }, "sports", el("b", {}, "·"), "data", el("b", {}, "·"), "pipeline"),
    el("nav", { class: "nav", "aria-label": "main" }, NAV.map(([href, key]) => el("a", { href, "aria-current": href === active ? "page" : false }, key === "tab.how" ? t("nav.how") : t(key)))),
    langSwitch()));
  const tabs = el("nav", { class: "tabs", "aria-label": "tabs" }, NAV.map(([href, key, , path]) => {
    const sv = svgEl("svg", { viewBox: "0 0 24 24", "aria-hidden": "true" });
    sv.append(svgEl("path", { d: path }));
    return el("a", { href, "aria-current": href === active ? "page" : false }, sv, t(key === "nav.how" ? "tab.how" : key));
  }));
  document.body.prepend(el("a", { class: "skip", href: "#main" }, t("skip")), top);
  document.body.append(tabs);
  const main = document.querySelector("main");
  main.id = "main";
  const foot = el("footer", { class: "foot", id: "sources" }, el("h2", {}, t("foot.title")), el("p", { class: "muted" }, t("foot.intro")));
  main.append(foot);
  const list = el("div", {});
  foot.append(list);
  const fill = async () => {
    try {
      const { sources } = await api("/api/sources");
      list.replaceChildren(el("ul", { class: "src-list" }, sources.map((s) => el("li", {},
        el("a", { href: s.url, rel: "noopener" }, s.name), " · ", el("b", {}, s.licence),
        el("p", {}, s.attribution)))),
        el("p", { class: "muted" }, t("foot.notice")));
    } catch (e) {
      list.replaceChildren(el("p", {}, t("foot.fail"), " ", el("button", { class: "btn small ghost", type: "button", onclick: fill }, t("retry"))));
    }
  };
  fill();
}
