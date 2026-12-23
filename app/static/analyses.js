"use strict";
addStrings({
  fr: {
    "an.title": "Analyses", "an.h1": "Douze analyses croisées",
    "an.lead": "Chaque analyse est un modèle SQL documenté (dbt/models/analyses). La phrase de conclusion est calculée par une requête sur les données chargées : si les données changent, la phrase change.",
    "an.q": "Question", "an.concl": "Conclusion calculée", "an.none": "Conclusion indisponible : le modèle n'est pas construit.",
    "an.lang": "Phrase produite par la base de données, en français.",
    "an.data": "Voir les données", "an.model": "modèle", "an.fig": "Graphique",
    "an.jump": "Aller à l'analyse",
    "m.1": "janv.", "m.2": "févr.", "m.3": "mars", "m.4": "avr.", "m.5": "mai", "m.6": "juin", "m.7": "juil.", "m.8": "août", "m.9": "sept.", "m.10": "oct.", "m.11": "nov.", "m.12": "déc.",
  },
  en: {
    "an.title": "Analyses", "an.h1": "Twelve cross-sport analyses",
    "an.lead": "Each analysis is a documented SQL model (dbt/models/analyses). The conclusion sentence is computed by a query on the loaded data: if the data changes, the sentence changes.",
    "an.q": "Question", "an.concl": "Computed conclusion", "an.none": "Conclusion unavailable: the model is not built.",
    "an.lang": "Sentence produced by the database, in French.",
    "an.data": "See the data", "an.model": "model", "an.fig": "Chart",
    "an.jump": "Go to analysis",
    "m.1": "Jan", "m.2": "Feb", "m.3": "Mar", "m.4": "Apr", "m.5": "May", "m.6": "Jun", "m.7": "Jul", "m.8": "Aug", "m.9": "Sep", "m.10": "Oct", "m.11": "Nov", "m.12": "Dec",
  },
});

const AN = {
  an_01_avantage_domicile: { en: "Home advantage", q: ["À quel point jouer à domicile augmente-t-il les chances de gagner, et est-ce que cela a changé ?", "How much does playing at home raise the chance of winning, and has it changed?"] },
  an_02_evolution_scoring: { en: "Scoring trend", q: ["Les rencontres sont-elles devenues plus ou moins prolifiques au fil des saisons ?", "Have games become higher or lower scoring over the seasons?"] },
  an_03_saisonnalite: { en: "Calendar seasonality", q: ["À quels mois se jouent les matchs de chaque sport ?", "In which months does each sport play its games?"] },
  an_04_equilibre_competitif: { en: "Competitive balance", q: ["Certains sports sont-ils plus inégaux que d'autres ?", "Are some sports more unequal than others?"] },
  an_05_regularite_champions: { en: "Champion consistency", q: ["Un titre est-il souvent gagné par les mêmes ? Combien de saisons de suite au maximum ?", "Is a title often won by the same names? How many seasons in a row at most?"] },
  an_06_age_pic: { en: "Peak age", q: ["À quel âge un joueur est-il à son meilleur niveau, selon le sport ?", "At what age is a player at their best, depending on the sport?"] },
  an_07_favoris: { en: "Does the favourite win?", q: ["Quelle est la prévisibilité des résultats selon le sport ?", "How predictable are results, depending on the sport?"] },
  an_08_marges_serrees: { en: "Close games", q: ["Quelle part des matchs se joue « à un coup près » selon le sport ?", "What share of games is decided by a close margin, depending on the sport?"] },
  an_09_tennis_service: { en: "Tennis: the weight of the serve", q: ["Le taux d'aces a-t-il changé selon la surface et la décennie ?", "Has the ace rate changed with the surface and the decade?"] },
  an_10_f1_pole_et_fiabilite: { en: "Formula 1: pole and reliability", q: ["La pole position mène-t-elle toujours à la victoire, et les voitures vont-elles plus souvent au bout ?", "Does pole position always lead to a win, and do cars finish more often?"] },
  an_11_cricket_toss_et_batting_first: { en: "Cricket: toss and batting order", q: ["Gagner le toss aide-t-il, et vaut-il mieux frapper en premier ?", "Does winning the toss help, and is it better to bat first?"] },
  an_12_longevite_carrieres: { en: "Career length", q: ["Combien de saisons dure une carrière selon le sport ?", "How many seasons does a career last, depending on the sport?"] },
};
const COMP = { f1_drivers: ["Formule 1, pilotes", "Formula 1, drivers"], mlb_world_series: ["Baseball, World Series", "Baseball, World Series"], nba_finals: ["Basket, finale NBA", "Basketball, NBA Finals"],
  nfl_super_bowl: ["Football US, Super Bowl", "US football, Super Bowl"], nhl_stanley_cup: ["Hockey, Coupe Stanley", "Hockey, Stanley Cup"], wimbledon_men: ["Tennis, Wimbledon hommes", "Tennis, Wimbledon men"] };
const li = (pair) => pair[LANG === "fr" ? 0 : 1];
const col = (d, c) => d.columns.indexOf(c);
const decade = (p) => { const n = parseInt(p, 10); return Number.isFinite(n) && /^\d{4}s$/.test(String(p)) ? n : null; };
const pct = pct1;

// Each figure: (data, holder) -> draws into holder.
const FIG = {
  an_01_avantage_domicile: (d, h) => {
    const rows = d.rows.filter((r) => r[col(d, "period")] === "toutes").sort((a, b) => b[col(d, "home_win_rate")] - a[col(d, "home_win_rate")]);
    h.append(barList(rows.map((r) => ({ label: sportShort(r[0]), value: r[col(d, "home_win_rate")] * 100, color: sportColor(r[0]) })), { max: 100, fmt: pct }));
  },
  an_02_evolution_scoring: (d, h) => line(d, h, "sport", "season", "scoring_index", { yFmt: (y) => fmt(Math.round(y)) }),
  an_03_saisonnalite: (d, h) => line(d, h, "sport", "month_no", "share", { mul: 100, xFmt: (x) => t("m." + Math.round(x)), yFmt: (y) => Math.round(y) + " %" }),
  an_04_equilibre_competitif: (d, h) => line(d, h, "sport", "season", "balance_ratio", {}),
  an_05_regularite_champions: (d, h) => {
    const rows = d.rows.slice().sort((a, b) => b[col(d, "top_share")] - a[col(d, "top_share")]);
    h.append(el("p", { class: "fig-title" }, LANG === "fr" ? "Part des titres du recordman" : "Share of titles held by the record holder"),
      barList(rows.map((r) => ({ label: li(COMP[r[0]] || [r[0], r[0]]), value: r[col(d, "top_share")] * 100, color: "var(--accent)" })), { max: 50, fmt: pct }));
  },
  an_06_age_pic: (d, h) => line(d, h, "population", "age", "avg_relative_level", {}),
  an_07_favoris: (d, h) => line(d, h, "sport", "period", "favorite_win_rate", { mul: 100, decade: true, yFmt: (y) => Math.round(y) + " %" }),
  an_08_marges_serrees: (d, h) => line(d, h, "sport", "period", "close_game_share", { mul: 100, decade: true, yFmt: (y) => Math.round(y) + " %" }),
  an_09_tennis_service: (d, h) => line(d, h, ["tour", "surface"], "decade", "ace_rate", { mul: 100, yFmt: pct1, xFmt: (x) => Math.round(x) + "s" }),
  an_10_f1_pole_et_fiabilite: (d, h) => {
    const s = {};
    const name = { pole_win_rate: LANG === "fr" ? "Pole qui gagne" : "Pole converts to win", finish_rate: LANG === "fr" ? "Voitures à l'arrivée" : "Cars finishing" };
    for (const c of ["pole_win_rate", "finish_rate"]) s[name[c]] = d.rows.map((r) => [r[col(d, "decade")], r[col(d, c)] * 100]);
    const holder = el("div", { class: "chart" }); h.append(holder);
    lineChart(holder, s, { xFmt: (x) => Math.round(x) + "s", yFmt: (y) => Math.round(y) + " %", legend: true, label: "F1" });
  },
  an_11_cricket_toss_et_batting_first: (d, h) => {
    const lab = (r) => String(r[col(d, "format_group")]).toUpperCase() + " · " + (r[col(d, "gender")] === "male" ? (LANG === "fr" ? "hommes" : "men") : (LANG === "fr" ? "femmes" : "women"));
    for (const [c, fr, en] of [["toss_winner_win_rate", "Le vainqueur du toss gagne", "Toss winner wins"], ["bat_first_win_rate", "Celui qui frappe en premier gagne", "Team batting first wins"]]) {
      h.append(el("p", { class: "fig-title" }, LANG === "fr" ? fr : en), barList(d.rows.map((r) => ({ label: lab(r), value: r[col(d, c)] * 100, color: "var(--c-cricket)" })), { max: 100, fmt: pct }));
    }
  },
  an_12_longevite_carrieres: (d, h) => {
    h.append(el("p", { class: "fig-title" }, LANG === "fr" ? "Saisons jouées, médiane" : "Seasons played, median"),
      barList(d.rows.map((r) => ({ label: sportShort(r[0]) + (LANG === "fr" ? " · 90 % : " : " · 90th pct: ") + r[col(d, "p90_seasons")], value: r[col(d, "median_seasons")], color: sportColor(r[0]) })), { fmt: (v) => fmt(v) }));
  },
};

function line(d, h, seriesCol, xCol, yCol, o) {
  const s = {};
  const sc = Array.isArray(seriesCol) ? seriesCol : [seriesCol];
  for (const r of d.rows) {
    const x = o.decade ? decade(r[col(d, xCol)]) : r[col(d, xCol)];
    if (x === null || r[col(d, yCol)] === null) continue;
    const name = sc.map((c) => r[col(d, c)]).join(" ");
    (s[name] = s[name] || []).push([x, r[col(d, yCol)] * (o.mul || 1)]);
  }
  const holder = el("div", { class: "chart" }); h.append(holder);
  lineChart(holder, s, { xFmt: o.xFmt || (o.decade ? (x) => Math.round(x) + "s" : undefined), yFmt: o.yFmt, legend: true, label: t("an.fig") });
}

async function openAnalysis(id, holder) {
  loading(holder);
  try {
    const d = await api(`/api/analyses/${id}?limit=500`);
    holder.put();
    if (FIG[id]) FIG[id](d, holder);
    holder.append(el("details", {}, el("summary", {}, t("an.data") + " (" + d.rows.length + " " + t("rows") + ")"), table(d.columns, d.rows, id)));
  } catch (e) { errorState(holder, e, () => openAnalysis(id, holder)); }
}

(async function init() {
  shell("/analyses", "an.title");
  const page = $("page");
  page.put(el("h1", {}, t("an.h1")), el("p", { class: "lead" }, t("an.lead")), el("div", { id: "list" }));
  const box = $("list");
  loading(box, 3);
  let analyses;
  try { ({ analyses } = await api("/api/analyses")); } catch (e) { errorState(box, e, () => location.reload()); return; }
  const io = "IntersectionObserver" in window ? new IntersectionObserver((entries) => {
    for (const en of entries) if (en.isIntersecting) { io.unobserve(en.target); openAnalysis(en.target.dataset.id, en.target); }
  }, { rootMargin: "300px" }) : null;
  box.put(...analyses.map((a, n) => {
    const meta = AN[a.id] || {};
    const fig = el("div", { "data-id": a.id });
    if (io) io.observe(fig); else openAnalysis(a.id, fig);
    return el("article", { class: "an", id: a.id },
      el("span", { class: "an-n" }, String(n + 1).padStart(2, "0")),
      el("h3", {}, LANG === "en" && meta.en ? meta.en : a.title),
      meta.q ? el("p", { class: "q" }, li(meta.q)) : null,
      el("div", { class: "concl" }, el("b", {}, t("an.concl") + " : "), a.conclusion ? el("span", { lang: "fr" }, a.conclusion) : t("an.none"),
        LANG === "en" && a.conclusion ? el("span", { class: "small muted" }, t("an.lang")) : null),
      fig,
      el("p", { class: "muted small mono" }, t("an.model") + " : " + a.id));
  }));
  if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
})();
