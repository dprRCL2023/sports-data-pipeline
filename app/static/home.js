"use strict";
addStrings({
  fr: {
    "home.title": "Accueil",
    "home.kicker": "entrepôt de données ouvert, en lecture seule",
    "home.h1": "Sept sports. Un entrepôt. Chaque chiffre est traçable.",
    "home.lead": "Des données ouvertes de tennis, football américain, baseball, basket, hockey, Formule 1 et cricket, chargées par un pipeline reproductible, testées à chaque construction. Ce site montre le résultat, et surtout la façon dont il est fabriqué.",
    "home.cta1": "Explorer un sport", "home.cta2": "Comment c'est construit",
    "home.stat.rows": "lignes chargées", "home.stat.sports": "sports, {0} sources", "home.stat.tests": "tests de qualité réussis sur {0}", "home.stat.load": "dernier chargement",
    "home.sports": "Les sept sports", "home.sports.p": "Choisissez un sport pour parcourir ses tables et ses courbes.",
    "home.explore": "Explorer", "home.seasons": "Saisons {0} à {1}", "home.loaded": "Chargé {0}",
    "home.gap": "Données incomplètes", "home.gap.p": "Voir la note sur la page du sport.", "home.src": "Note sur la source",
    "home.why": "Ce que cette vitrine montre",
    "home.g1.t": "Reproductible", "home.g1.p": "Chaque source est téléchargée à l'exécution et chargée telle quelle, en texte. Relancer le chargement redonne le même résultat.",
    "home.g2.t": "Testé", "home.g2.p": "dbt exécute les tests de qualité après chaque modèle. Un avertissement reste affiché, il n'est pas caché.",
    "home.g3.t": "Lecture seule", "home.g3.p": "Cette application ne peut rien écrire : rôle en lecture seule, transaction en lecture seule, limite de 8 secondes par requête.",
    "home.g.link": "Voir les tests et le lignage",
    "home.an.t": "Douze analyses croisées", "home.an.p": "Chaque conclusion est une phrase calculée par une requête SQL sur les données chargées. Si les données changent, la phrase change.",
    "home.an.cta": "Lire les analyses", "home.cmp.cta": "Comparer les sports",
    "home.trace.h": "Suivre un chiffre, de la source à l'écran",
    "home.trace.p": "L'avantage à domicile au baseball : la part des matchs gagnés par l'équipe qui reçoit. Chaque ligne, de l'analyse jusqu'à la source, est une table de l'entrepôt, construite et testée par dbt.",
    "home.trace.cap": "de victoires à domicile, sur {0} matchs de saison régulière.", "home.trace.link": "Voir le lignage complet",
    "layer.source": "source", "layer.staging": "staging", "layer.intermediate": "intermédiaire", "layer.analyses": "analyse",
    "vol.matchs": "matchs", "vol.résultats de course": "résultats de course",
  },
  en: {
    "home.title": "Home",
    "home.kicker": "open data warehouse, read only",
    "home.h1": "Seven sports. One warehouse. Every figure is traceable.",
    "home.lead": "Open data from tennis, American football, baseball, basketball, hockey, Formula 1 and cricket, loaded by a reproducible pipeline and tested on every build. This site shows the result, and above all how it is made.",
    "home.cta1": "Explore a sport", "home.cta2": "How it's built",
    "home.stat.rows": "rows loaded", "home.stat.sports": "sports, {0} sources", "home.stat.tests": "quality tests passed out of {0}", "home.stat.load": "latest load",
    "home.sports": "The seven sports", "home.sports.p": "Pick a sport to browse its tables and curves.",
    "home.explore": "Explore", "home.seasons": "Seasons {0} to {1}", "home.loaded": "Loaded {0}",
    "home.gap": "Incomplete data", "home.gap.p": "See the note on the sport page.", "home.src": "Note on the source",
    "home.why": "What this showcase shows",
    "home.g1.t": "Reproducible", "home.g1.p": "Each source is downloaded at run time and loaded as is, as text. Running the load again gives the same result.",
    "home.g2.t": "Tested", "home.g2.p": "dbt runs the quality tests after every model. A warning stays visible, it is not hidden.",
    "home.g3.t": "Read only", "home.g3.p": "This application cannot write anything: read-only role, read-only transaction, 8 second limit per query.",
    "home.g.link": "See the tests and the lineage",
    "home.an.t": "Twelve cross-sport analyses", "home.an.p": "Each conclusion is a sentence computed by an SQL query on the loaded data. If the data changes, the sentence changes.",
    "home.an.cta": "Read the analyses", "home.cmp.cta": "Compare the sports",
    "home.trace.h": "Follow one figure, from source to screen",
    "home.trace.p": "Home advantage in baseball: the share of games won by the home team. Each line, from the analysis down to the source, is a warehouse table, built and tested by dbt.",
    "home.trace.cap": "home wins, over {0} regular-season games.", "home.trace.link": "See the full lineage",
    "layer.source": "source", "layer.staging": "staging", "layer.intermediate": "intermediate", "layer.analyses": "analysis",
    "vol.matchs": "matches", "vol.résultats de course": "race results",
  },
});

function sportCard(s, href) {
  const note = hasGap(s) ? el("div", { class: "meta" }, el("span", { class: "pill warn" }, t("home.gap")))
    : s.note ? el("div", { class: "meta" }, el("span", { class: "pill note-src" }, t("home.src"))) : null;
  return el("a", { class: "card sport", href, style: `--dot:${sportColor(s.id)}` },
    el("div", { class: "sport-name" }, el("span", {}, sportName(s.id, s.label))),
    el("div", { class: "big" }, nf(s.rows), el("small", {}, t("vol." + s.volume_label))),
    el("div", { class: "meta" }, el("span", {}, t("home.seasons", s.first_season, s.last_season)), el("span", {}, t("home.loaded", ago(s.loaded_at)))),
    el("div", { class: "meta" }, s.sources.map((x) => el("span", { class: "pill" }, x.licence))),
    note);
}

async function render() {
  const page = $("page");
  shell("/", "home.title");
  loading(page, 3);
  let sports, quality = null;
  try {
    [{ sports }, quality] = await Promise.all([api("/api/overview"), api("/api/quality").catch(() => null)]);
  } catch (e) { errorState(page, e, render); return; }

  const total = sports.reduce((a, s) => a + s.rows, 0);
  const sources = new Set(sports.flatMap((s) => s.sources.map((x) => x.name))).size;
  const latest = sports.map((s) => s.loaded_at).filter(Boolean).sort().pop();
  const tests = quality ? Object.values(quality.totals).reduce((a, b) => a + b, 0) : null;
  const passed = quality ? (quality.totals.pass || 0) : null;
  const stat = (v, label) => el("div", { class: "stat" }, el("b", {}, v), el("span", {}, label));

  page.put(
    el("section", { class: "hero" },
      el("p", { class: "kicker" }, t("home.kicker")),
      el("h1", {}, t("home.h1")),
      el("p", { class: "lead" }, t("home.lead")),
      el("div", { class: "actions" },
        el("a", { class: "btn", href: "/sport" }, t("home.cta1")),
        el("a", { class: "btn ghost", href: "/how" }, t("home.cta2"))),
      el("div", { class: "stats" },
        stat(nf(total), t("home.stat.rows")),
        stat(String(sports.length), t("home.stat.sports", sources)),
        stat(quality ? nf(passed) : "n/a", quality ? t("home.stat.tests", nf(tests)) : t("home.stat.tests", "?")),
        stat(latest ? new Date(latest).toLocaleDateString(LOCALE, { day: "numeric", month: "short" }) : "n/a", t("home.stat.load") + (latest ? " · " + ago(latest) : "")))),
    el("section", { id: "trace" }),
    el("section", {},
      el("h2", {}, t("home.sports")), el("p", { class: "muted" }, t("home.sports.p")),
      el("div", { class: "cards sports" }, sports.map((s) => sportCard(s, "/sport?sport=" + s.id)))),
    el("section", {},
      el("h2", {}, t("home.why")),
      el("div", { class: "guards" }, [1, 2, 3].map((n) => el("div", { class: "guard" }, el("h3", {}, t(`home.g${n}.t`)), el("p", {}, t(`home.g${n}.p`))))),
      el("p", {}, el("a", { href: "/how" }, t("home.g.link") + " →"))),
    el("section", {},
      el("h2", {}, t("home.an.t")), el("p", { class: "lead" }, t("home.an.p")),
      el("div", { class: "actions" },
        el("a", { class: "btn", href: "/analyses" }, t("home.an.cta")),
        el("a", { class: "btn ghost", href: "/compare" }, t("home.cmp.cta")))));
}
// One real figure followed from the source file to the analysis: values and table names are read from the API.
async function trace() {
  const box = $("trace");
  if (!box) return;
  try {
    const [lin, an] = await Promise.all([api("/api/lineage"), api("/api/analyses/an_01_avantage_domicile")]);
    const c = an.columns, row = an.rows.find((r) => r[c.indexOf("sport")] === "baseball" && r[c.indexOf("period")] === "toutes");
    if (!row) return;
    const rate = row[c.indexOf("home_win_rate")] * 100, games = row[c.indexOf("games")];
    const parents = {};
    for (const e of lin.edges) (parents[e.child] = parents[e.child] || []).push(e.parent);
    const up = new Set(), walk = (n) => (parents[n] || []).forEach((p) => { if (!up.has(p)) { up.add(p); walk(p); } });
    const start = "an_01_avantage_domicile";
    walk(start);
    const layerOf = Object.fromEntries(lin.nodes.map((n) => [n.node, n.layer]));
    const pick = (layer) => [...up].filter((n) => layerOf[n] === layer && (layer === "intermediate" || n.includes("baseball"))).sort();
    const steps = [["analyses", [start]], ["intermediate", pick("intermediate").filter((n) => n === "int_matchs_equipes")], ["staging", pick("staging")], ["source", pick("source")]]
      .filter(([, names]) => names.length);
    box.put(
      el("h2", {}, t("home.trace.h")),
      el("div", { class: "split" },
        el("div", {},
          el("p", { class: "lead" }, t("home.trace.p")),
          el("div", { class: "big", style: "font-size:3.4rem" }, pct1(rate)),
          el("p", { class: "muted" }, t("home.trace.cap", nf(games))),
          el("p", {}, el("a", { href: "/how#lineage" }, t("home.trace.link") + " →"))),
        el("ol", { class: "trace", "aria-label": t("home.trace.h") }, steps.map(([layer, names]) =>
          el("li", {}, el("span", { class: "tl" }, t("layer." + layer)), el("span", { class: "tn" }, names.map((n) => el("code", {}, n))))))));
  } catch (_) { /* optional section: the page stays complete without it */ }
}
render().then(trace);
