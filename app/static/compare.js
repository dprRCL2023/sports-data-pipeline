"use strict";
addStrings({
  fr: {
    "cmp.title": "Comparer les sports", "cmp.h1": "Comparer les sports",
    "cmp.lead": "Un même indicateur, plusieurs sports. Les valeurs viennent des tables d'analyse de l'entrepôt. Chaque sport est mesuré avec ses propres règles : lisez les limites sur la page Analyses.",
    "cmp.metric": "Indicateur", "cmp.sports": "Sports", "cmp.all": "Tous", "cmp.none": "Aucun",
    "cmp.m.scoring_index.t": "Évolution du scoring", "cmp.m.scoring_index.p": "100 = le score moyen du sport sur toute la période.",
    "cmp.m.balance_ratio.t": "Équilibre compétitif", "cmp.m.balance_ratio.p": "1 = parité parfaite, plus haut = plus inégal.",
    "cmp.m.matches_per_entity.t": "Matchs par équipe ou joueur", "cmp.m.matches_per_entity.p": "Nombre de matchs joués par saison et par entité.",
    "cmp.m.matches.t": "Matchs par saison", "cmp.m.matches.p": "Nombre de matchs dans la base, saison par saison.",
    "cmp.pick": "Choisissez au moins un sport pour tracer la courbe.",
    "cmp.home": "Avantage à domicile, par sport", "cmp.home.p": "Part des matchs gagnés par l'équipe qui reçoit, saison régulière, hors sites neutres et nuls. 50 % veut dire aucun avantage.",
    "cmp.home.games": "{0} matchs",
  },
  en: {
    "cmp.title": "Compare sports", "cmp.h1": "Compare sports",
    "cmp.lead": "One indicator, several sports. Values come from the analysis tables of the warehouse. Each sport is measured with its own rules: read the limits on the Analyses page.",
    "cmp.metric": "Indicator", "cmp.sports": "Sports", "cmp.all": "All", "cmp.none": "None",
    "cmp.m.scoring_index.t": "Scoring trend", "cmp.m.scoring_index.p": "100 = the sport's average score over the whole period.",
    "cmp.m.balance_ratio.t": "Competitive balance", "cmp.m.balance_ratio.p": "1 = perfect parity, higher = more unequal.",
    "cmp.m.matches_per_entity.t": "Games per team or player", "cmp.m.matches_per_entity.p": "Games played per season and per team or player.",
    "cmp.m.matches.t": "Games per season", "cmp.m.matches.p": "Number of games in the warehouse, season by season.",
    "cmp.pick": "Pick at least one sport to draw the curve.",
    "cmp.home": "Home advantage, by sport", "cmp.home.p": "Share of games won by the home team, regular season, neutral sites and ties excluded. 50% means no advantage.",
    "cmp.home.games": "{0} games",
  },
});

const C = { metrics: [], sports: [], metric: null, on: new Set(), token: 0 };

function sync() {
  const p = new URLSearchParams();
  p.set("metric", C.metric);
  p.set("sports", [...C.on].join(","));
  history.replaceState(null, "", "?" + p);
}

async function draw() {
  const box = $("chart");
  const my = ++C.token;
  sync();
  if (!C.on.size) { box.put(el("div", { class: "state" }, el("p", {}, t("cmp.pick")))); return; }
  loading(box);
  try {
    // The scoring analysis stores cricket as "cricket_t20": ask for both ids.
    const ids = [...C.on].flatMap((s) => (s === "cricket" ? ["cricket", "cricket_t20"] : [s]));
    const d = await api(`/api/compare?metric=${C.metric}&sports=${ids.join(",")}`);
    if (my !== C.token) return;
    if (!Object.keys(d.series).length) { emptyState(box); return; }
    const holder = el("div", { class: "chart" });
    box.put(holder);
    lineChart(holder, d.series, { label: t(`cmp.m.${C.metric}.t`), legend: true });
  } catch (e) { if (my === C.token) errorState(box, e, draw); }
}

// Built once, then only updated: the buttons keep their DOM nodes, so keyboard focus stays where it was.
const CTL = { metricBtns: {}, chips: null };
function controls() {
  if (!CTL.chips) {
    const metrics = el("div", { class: "cards metrics", role: "group", "aria-label": t("cmp.metric") },
      C.metrics.map((m) => (CTL.metricBtns[m.id] = el("button", { type: "button", class: "card", "aria-pressed": "false",
        onclick: () => { C.metric = m.id; controls(); draw(); } },
        el("h3", {}, t(`cmp.m.${m.id}.t`)), el("span", { class: "muted small" }, t(`cmp.m.${m.id}.p`))))));
    CTL.chips = el("div", { class: "chips", role: "group", "aria-label": t("cmp.sports") });
    CTL.all = el("button", { class: "btn small ghost", type: "button", onclick: () => { C.on = new Set(C.sports.map((s) => s.id)); controls(); draw(); } }, t("cmp.all"));
    CTL.none = el("button", { class: "btn small ghost", type: "button", onclick: () => { C.on = new Set(); controls(); draw(); } }, t("cmp.none"));
    $("controls").put(el("h2", { style: "margin-top:1rem" }, t("cmp.metric")), metrics, el("h2", { style: "margin-top:1.4rem" }, t("cmp.sports")),
      CTL.chips, el("div", { class: "actions", style: "margin-top:0.4rem" }, CTL.all, CTL.none));
  }
  for (const m of C.metrics) CTL.metricBtns[m.id].setAttribute("aria-pressed", String(m.id === C.metric));
  syncChips(CTL.chips, C.sports.map((s) => ({ k: s.id, label: sportShort(s.id), pressed: C.on.has(s.id), dot: sportColor(s.id),
    onclick: () => { C.on.has(s.id) ? C.on.delete(s.id) : C.on.add(s.id); controls(); draw(); } })));
}

async function homeAdvantage() {
  const box = $("home");
  loading(box);
  try {
    const d = await api("/api/analyses/an_01_avantage_domicile");
    const ci = d.columns;
    const rows = d.rows.filter((r) => r[ci.indexOf("period")] === "toutes")
      .map((r) => ({ sport: r[ci.indexOf("sport")], rate: r[ci.indexOf("home_win_rate")], games: r[ci.indexOf("games")] }))
      .sort((a, b) => b.rate - a.rate);
    if (!rows.length) { emptyState(box); return; }
    box.put(barList(rows.map((r) => ({ label: sportShort(r.sport) + " · " + t("cmp.home.games", nf(r.games)), value: r.rate * 100, color: sportColor(r.sport) })),
      { max: 100, fmt: pct1 }));
  } catch (e) { errorState(box, e, homeAdvantage); }
}

(async function init() {
  shell("/compare", "cmp.title");
  const page = $("page");
  page.put(el("h1", {}, t("cmp.h1")), el("p", { class: "lead" }, t("cmp.lead")),
    el("div", { id: "controls" }), el("div", { id: "chart", style: "margin-top:1rem" }),
    el("h2", {}, t("cmp.home")), el("p", { class: "muted" }, t("cmp.home.p")), el("div", { id: "home" }));
  loading($("controls"));
  try {
    const meta = await api("/api/compare/metrics");
    C.metrics = meta.metrics; C.sports = meta.sports;
  } catch (e) { errorState($("controls"), e, () => location.reload()); return; }
  const q = new URLSearchParams(location.search);
  C.metric = C.metrics.some((m) => m.id === q.get("metric")) ? q.get("metric") : C.metrics[0].id;
  const wanted = (q.get("sports") ?? "").split(",").filter((s) => C.sports.some((x) => x.id === s));
  C.on = new Set(q.has("sports") ? wanted : C.sports.map((s) => s.id));
  controls();
  draw();
  homeAdvantage();
})();
