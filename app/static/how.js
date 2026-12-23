"use strict";
addStrings({
  fr: {
    "how.title": "Comment c'est construit", "how.h1": "Comment c'est construit",
    "how.lead": "Les sources ouvertes sont téléchargées à l'exécution, chargées telles quelles dans des tables brutes, puis typées, nettoyées et testées par dbt. Airflow ordonnance chaque étape. Cette page lit l'état réel de l'entrepôt.",
    "how.pipe": "Le pipeline, étape par étape",
    "how.s1.t": "Sources ouvertes", "how.s1.p": "Sept sports, huit sources. Licence lue et attribution notée avant tout chargement.",
    "how.s2.t": "Tables brutes", "how.s2.p": "Tout est chargé en texte, sans transformation. Relancer le chargement ne crée pas de doublon.",
    "how.s3.t": "Staging", "how.s3.p": "Types, noms et nettoyage. Premiers tests : clés uniques, valeurs attendues.",
    "how.s4.t": "Intermédiaire et marts", "how.s4.p": "Un grain commun pour tous les sports : c'est ce qui rend les comparaisons possibles.",
    "how.s5.t": "Analyses et application", "how.s5.p": "Douze modèles SQL, puis cette application, qui ne lit que des agrégats.",
    "how.orch": "Airflow relance une étape en échec jusqu'à 3 fois (4 essais au total), avec un délai qui s'allonge. dbt build exécute les tests après chaque modèle.",
    "how.q": "Qualité : les tests dbt", "how.q.p": "Chaque test vérifie une promesse sur les données : clé unique, valeur jamais vide, relation entre tables. Les résultats ci-dessous sont lus dans l'entrepôt.",
    "how.pass": "réussis", "how.warn": "avertissement", "how.warns": "avertissements", "how.fail": "échecs", "how.last": "Dernière exécution",
    "how.warn.p": "Avertissement conservé visible : {0}.",
    "how.models": "Tests par modèle", "how.models.p": "{0} modèles. Ceux qui ont un avertissement ou un échec passent en premier.",
    "how.showall": "Voir les {0} modèles", "how.showless": "Réduire la liste",
    "how.find": "Chercher un modèle", "how.tests": "tests",
    "how.test": "test", "how.status": "statut", "how.failures": "échecs", "how.secs": "secondes",
    "how.lin": "Lignage : d'où vient chaque table", "how.lin.p": "Touchez une table pour voir ce dont elle dépend et ce qui en dépend.",
    "how.lin.search": "Chercher une table",
    "how.lin.up": "dépend de", "how.lin.down": "alimente", "how.lin.sel": "sélection",
    "how.lin.info": "Couche {0}. En amont : {1} tables ({2} directes). En aval : {3} ({4} directes).",
    "how.lin.clear": "Effacer la sélection",
    "layer.source": "sources", "layer.staging": "staging", "layer.intermediate": "intermédiaire", "layer.marts": "marts", "layer.analyses": "analyses",
    "how.guard": "Garde-fous de l'application",
    "how.gd1.t": "Rôle limité", "how.gd1.p": "Le compte de base de données n'a que le droit de lire les marts, les analyses et les métadonnées. Il ne voit ni les tables brutes ni le staging.",
    "how.gd2.t": "Transaction en lecture seule", "how.gd2.p": "Chaque connexion est ouverte en lecture seule : même un bug ne pourrait rien modifier.",
    "how.gd3.t": "Requêtes listées et bornées", "how.gd3.p": "Seules les requêtes déclarées dans le catalogue sont possibles, valeurs liées en paramètres, 8 secondes au plus. Exploration et analyses : 500 lignes au plus par réponse ; comparaison : 5 000 points au plus ; lignage : le graphe entier, de taille fixe.",
  },
  en: {
    "how.title": "How it's built", "how.h1": "How it's built",
    "how.lead": "Open sources are downloaded at run time, loaded as is into raw tables, then typed, cleaned and tested by dbt. Airflow schedules each step. This page reads the real state of the warehouse.",
    "how.pipe": "The pipeline, step by step",
    "how.s1.t": "Open sources", "how.s1.p": "Seven sports, eight sources. Licence read and attribution noted before anything is loaded.",
    "how.s2.t": "Raw tables", "how.s2.p": "Everything is loaded as text, untransformed. Running the load again creates no duplicates.",
    "how.s3.t": "Staging", "how.s3.p": "Types, names and cleaning. First tests: unique keys, expected values.",
    "how.s4.t": "Intermediate and marts", "how.s4.p": "One common grain for all sports: this is what makes comparisons possible.",
    "how.s5.t": "Analyses and application", "how.s5.p": "Twelve SQL models, then this application, which only reads aggregates.",
    "how.orch": "Airflow retries a failed step up to 3 times (4 attempts in all), with a growing delay. dbt build runs the tests after every model.",
    "how.q": "Quality: the dbt tests", "how.q.p": "Each test checks a promise about the data: unique key, never empty, relation between tables. The results below are read from the warehouse.",
    "how.pass": "passed", "how.warn": "warning", "how.warns": "warnings", "how.fail": "failures", "how.last": "Last run",
    "how.warn.p": "Warning kept visible: {0}.",
    "how.models": "Tests by model", "how.models.p": "{0} models. Those with a warning or a failure come first.",
    "how.showall": "Show all {0} models", "how.showless": "Shorten the list",
    "how.find": "Find a model", "how.tests": "tests",
    "how.test": "test", "how.status": "status", "how.failures": "failures", "how.secs": "seconds",
    "how.lin": "Lineage: where each table comes from", "how.lin.p": "Tap a table to see what it depends on and what depends on it.",
    "how.lin.search": "Find a table",
    "how.lin.up": "depends on", "how.lin.down": "feeds", "how.lin.sel": "selected",
    "how.lin.info": "Layer {0}. Upstream: {1} tables ({2} direct). Downstream: {3} ({4} direct).",
    "how.lin.clear": "Clear selection",
    "layer.source": "sources", "layer.staging": "staging", "layer.intermediate": "intermediate", "layer.marts": "marts", "layer.analyses": "analyses",
    "how.guard": "Application safeguards",
    "how.gd1.t": "Limited role", "how.gd1.p": "The database account can only read the marts, the analyses and the metadata. It sees neither the raw tables nor staging.",
    "how.gd2.t": "Read-only transaction", "how.gd2.p": "Every connection is opened read only: even a bug could not change anything.",
    "how.gd3.t": "Listed and bounded queries", "how.gd3.p": "Only queries declared in the catalogue are possible, values bound as parameters, 8 seconds at most. Exploration and analyses: at most 500 rows per response; comparison: at most 5,000 points; lineage: the whole graph, whose size is fixed.",
  },
});

const LAYERS = ["source", "staging", "intermediate", "marts", "analyses"];
const H = { selected: null, nodes: [], parents: {}, children: {}, query: "" };

async function quality() {
  const box = $("quality");
  loading(box);
  let q;
  try { q = await api("/api/quality"); } catch (e) { errorState(box, e, quality); return; }
  const total = Object.values(q.totals).reduce((a, b) => a + b, 0);
  const fail = (q.totals.fail || 0) + (q.totals.error || 0);
  const seg = (n, color) => n ? el("b", { style: `width:${(n / total) * 100}%;background:${color}` }) : null;
  const warnModels = q.models.filter((m) => m.warned > 0);
  let warnNames = [];
  for (const m of warnModels.slice(0, 3)) {
    try {
      const d = await api("/api/quality/" + encodeURIComponent(m.model));
      const ti = d.columns.indexOf("test_name"), si = d.columns.indexOf("status");
      warnNames.push(...d.rows.filter((r) => r[si] === "warn").map((r) => r[ti]));
    } catch (_) { /* optional detail */ }
  }
  const sorted = q.models.slice().sort((a, b) => (b.failed - a.failed) || (b.warned - a.warned) || (b.tests - a.tests) || a.model.localeCompare(b.model));
  let showAll = false, query = "";
  const list = el("ul", { class: "modlist" });
  const moreBtn = el("button", { class: "btn ghost small", type: "button", onclick: () => { showAll = !showAll; draw(); } });
  const draw = () => {
    const filtered = sorted.filter((m) => !query || m.model.toLowerCase().includes(query.toLowerCase()));
    const shown = showAll || query ? filtered : filtered.slice(0, 8);
    list.put(...shown.map((m) => modelRow(m)));
    moreBtn.textContent = showAll ? t("how.showless") : t("how.showall", sorted.length);
    moreBtn.style.display = query || sorted.length <= 8 ? "none" : "";
  };
  box.put(
    el("div", { class: "stats", style: "grid-template-columns:repeat(3,1fr)" },
      el("div", { class: "stat" }, el("b", { style: "color:var(--ok)" }, nf(q.totals.pass || 0)), el("span", {}, t("how.pass"))),
      el("div", { class: "stat" }, el("b", { style: "color:var(--warn)" }, nf(q.totals.warn || 0)), el("span", {}, (q.totals.warn || 0) === 1 ? t("how.warn") : t("how.warns"))),
      el("div", { class: "stat" }, el("b", { style: fail ? "color:var(--bad)" : "" }, nf(fail)), el("span", {}, t("how.fail")))),
    el("div", { class: "testbar", role: "img", "aria-label": `${q.totals.pass || 0} / ${q.totals.warn || 0} / ${fail}` },
      seg(q.totals.pass || 0, "var(--ok)"), seg(q.totals.warn || 0, "var(--warn)"), seg(fail, "var(--bad)")),
    el("p", { class: "muted small" }, t("how.last") + " : " + dateLabel(q.last_run)),
    warnNames.length ? el("div", { class: "note" }, t("how.warn.p", warnNames.join(", "))) : null,
    el("h3", { style: "margin-top:1.2rem" }, t("how.models")), el("p", { class: "muted small" }, t("how.models.p", q.models.length)),
    el("input", { type: "search", placeholder: t("how.find"), "aria-label": t("how.find"), oninput: (e) => { query = e.target.value.trim(); draw(); } }),
    list, moreBtn);
  draw();
}

function modelRow(m) {
  const detail = el("div", { class: "detail", hidden: true });
  const btn = el("button", { type: "button", "aria-expanded": "false", onclick: async () => {
    const open = btn.getAttribute("aria-expanded") === "true";
    btn.setAttribute("aria-expanded", String(!open));
    detail.hidden = open;
    if (!open && !detail.dataset.done) {
      loading(detail);
      try {
        const d = await api("/api/quality/" + encodeURIComponent(m.model));
        detail.put(table(d.columns.map((c) => ({ test_name: t("how.test"), status: t("how.status"), failures: t("how.failures"), execution_seconds: t("how.secs") }[c] || c)), d.rows, m.model));
        detail.dataset.done = "1";
      } catch (e) { errorState(detail, e, () => { btn.click(); btn.click(); }); }
    }
  } },
  el("span", { class: "mn" }, m.model),
  el("span", {}, m.failed ? el("span", { class: "pill fail" }, m.failed + " " + t("how.fail")) : null, " ", m.warned ? el("span", { class: "pill warn" }, m.warned + " " + t("how.warn")) : null, " ",
    el("span", { class: "pill pass" }, m.passed + "/" + m.tests)));
  return el("li", {}, btn, detail);
}

function related(name, map) {
  const out = new Set();
  const walk = (n) => (map[n] || []).forEach((m) => { if (!out.has(m)) { out.add(m); walk(m); } });
  walk(name);
  return out;
}

function paintLineage() {
  const sel = H.selected;
  const up = sel ? related(sel, H.parents) : new Set();
  const down = sel ? related(sel, H.children) : new Set();
  const q = H.query.toLowerCase();
  document.querySelectorAll("#lineage-graph .node").forEach((n) => {
    const name = n.dataset.node;
    n.className = "node" + (name === sel ? " sel" : up.has(name) ? " up" : down.has(name) ? " down" : (sel || q) && !(q && name.toLowerCase().includes(q)) ? " dim" : "");
    n.setAttribute("aria-pressed", String(name === sel));
  });
  const info = $("lininfo");
  if (!sel) { info.hidden = true; return; }
  const node = H.nodes.find((n) => n.node === sel);
  info.hidden = false;
  info.put(el("div", { style: "display:flex;justify-content:space-between;gap:0.6rem;align-items:flex-start" },
      el("b", { class: "mono", style: "overflow-wrap:anywhere" }, sel),
      el("button", { class: "btn small ghost", type: "button", "aria-label": t("how.lin.clear"), onclick: () => { H.selected = null; paintLineage(); } }, "×")),
    el("div", { class: "muted small" }, t("how.lin.info", t("layer." + node.layer), up.size, (H.parents[sel] || []).length, down.size, (H.children[sel] || []).length)),
    node.description ? el("div", { class: "small", style: "display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden" }, node.description) : null);
}

async function lineage() {
  const box = $("lineage-wrap");
  loading(box);
  let d;
  try { d = await api("/api/lineage"); } catch (e) { errorState(box, e, lineage); return; }
  H.nodes = d.nodes;
  for (const e of d.edges) {
    (H.parents[e.child] = H.parents[e.child] || []).push(e.parent);
    (H.children[e.parent] = H.children[e.parent] || []).push(e.child);
  }
  box.put(
    el("input", { type: "search", placeholder: t("how.lin.search"), "aria-label": t("how.lin.search"), oninput: (e) => { H.query = e.target.value.trim(); paintLineage(); } }),
    el("div", { class: "key" }, el("span", {}, el("i", { style: "border-color:var(--c-baseball)" }), t("how.lin.up")), el("span", {}, el("i", { style: "border-color:var(--c-nfl)" }), t("how.lin.down")), el("span", {}, el("i", { style: "border-color:var(--ink)" }), t("how.lin.sel"))),
    el("div", { class: "layers", id: "lineage-graph" },
      LAYERS.filter((l) => d.nodes.some((n) => n.layer === l)).map((layer) => el("div", { class: "layer" },
        el("h3", {}, t("layer." + layer) + " (" + d.nodes.filter((n) => n.layer === layer).length + ")"),
        el("div", { class: "nodes" }, d.nodes.filter((n) => n.layer === layer).map((n) =>
          el("button", { type: "button", class: "node", "data-node": n.node, "aria-pressed": "false", title: n.description || "", onclick: () => { H.selected = H.selected === n.node ? null : n.node; paintLineage(); } }, n.node)))))),
    el("div", { class: "lin-info", id: "lininfo", hidden: true, role: "status" }));
}

(function init() {
  shell("/how", "how.title");
  $("page").put(
    el("h1", {}, t("how.h1")), el("p", { class: "lead" }, t("how.lead")),
    el("h2", {}, t("how.pipe")),
    el("ol", { class: "flow" }, [1, 2, 3, 4, 5].map((n) => el("li", {}, el("h3", {}, t(`how.s${n}.t`)), el("p", {}, t(`how.s${n}.p`))))),
    el("p", { class: "muted" }, t("how.orch")),
    el("h2", {}, t("how.q")), el("p", { class: "lead" }, t("how.q.p")), el("div", { id: "quality" }),
    el("h2", { id: "lineage" }, t("how.lin")), el("p", { class: "lead" }, t("how.lin.p")), el("div", { id: "lineage-wrap" }),
    el("h2", {}, t("how.guard")),
    el("div", { class: "guards" }, [1, 2, 3].map((n) => el("div", { class: "guard" }, el("h3", {}, t(`how.gd${n}.t`)), el("p", {}, t(`how.gd${n}.p`))))));
  quality();
  lineage();
})();
