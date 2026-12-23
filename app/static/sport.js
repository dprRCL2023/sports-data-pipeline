"use strict";
addStrings({
  fr: {
    "sp.title": "Explorer un sport", "sp.h1": "Explorer un sport",
    "sp.pick": "Choisissez un sport pour voir ses tables.", "sp.sports": "Sport", "sp.table": "Table",
    "sp.filters": "Filtres", "sp.season": "Saison", "sp.season.search": "Taper une année, par exemple 1998",
    "sp.season.none": "Aucune saison ne correspond.", "sp.all": "toutes",
    "sp.values.hint": "Valeurs vues dans les premières lignes", "sp.find": "Chercher une valeur",
    "sp.contains": "contient...", "sp.exact": "Valeur exacte",
    "sp.chart": "Courbe", "sp.chart.partial": "Courbe calculée sur les 500 premières lignes de la table. Filtrez pour affiner.",
    "sp.showing": "{0} lignes affichées", "sp.sources": "Sources",
    "sp.f.season": "Saison", "sp.f.tour": "Circuit (ATP, WTA...)", "sp.f.circuit": "Circuit ou niveau", "sp.f.format_group": "Format", "sp.f.gender": "Genre",
    "sp.f.team_code": "Code équipe", "sp.f.team": "Équipe", "sp.f.franchise": "Franchise", "sp.f.player_name": "Joueur ou joueuse", "sp.f.driver_name": "Pilote",
    "sp.note": "Données incomplètes", "sp.note.src": "Note sur la source",
  },
  en: {
    "sp.title": "Explore a sport", "sp.h1": "Explore a sport",
    "sp.pick": "Pick a sport to see its tables.", "sp.sports": "Sport", "sp.table": "Table",
    "sp.filters": "Filters", "sp.season": "Season", "sp.season.search": "Type a year, for example 1998",
    "sp.season.none": "No season matches.", "sp.all": "all",
    "sp.values.hint": "Values seen in the first rows", "sp.find": "Find a value",
    "sp.contains": "contains...", "sp.exact": "Exact value",
    "sp.chart": "Curve", "sp.chart.partial": "Curve computed on the first 500 rows of the table. Filter to narrow it down.",
    "sp.showing": "{0} rows shown", "sp.sources": "Sources",
    "sp.f.season": "Season", "sp.f.tour": "Tour (ATP, WTA...)", "sp.f.circuit": "Circuit or level", "sp.f.format_group": "Format", "sp.f.gender": "Gender",
    "sp.f.team_code": "Team code", "sp.f.team": "Team", "sp.f.franchise": "Franchise", "sp.f.player_name": "Player", "sp.f.driver_name": "Driver",
    "sp.note": "Incomplete data", "sp.note.src": "Note on the source",
  },
});

const PAGE = 50, LIMIT_ROWS = 2000;
const S = { seenValues: {}, overview: [], sport: null, table: null, filters: {}, rows: [], columns: [], seen: 0, token: 0, tableMeta: null, chartY: null, chartData: null };

function url() {
  const p = new URLSearchParams();
  if (S.sport) p.set("sport", S.sport);
  if (S.table) p.set("table", S.table);
  for (const [k, v] of Object.entries(S.filters)) if (v) p.set(k, v);
  history.replaceState(null, "", "?" + p);
}
const sportObj = () => S.overview.find((s) => s.id === S.sport);

function sportPicker(compact) {
  const items = S.overview.map((s) => {
    const on = s.id === S.sport;
    if (compact) return chip(sportShort(s.id), on, () => pick(s.id), { dot: sportColor(s.id) });
    return el("button", { type: "button", class: "card sport", "aria-pressed": String(on), style: `--dot:${sportColor(s.id)}`, onclick: () => pick(s.id) },
      el("div", { class: "sport-name" }, sportName(s.id, s.label)),
      el("div", { class: "big" }, nf(s.rows), el("small", {}, t("vol." + s.volume_label))),
      el("div", { class: "meta" }, t("home.seasons", s.first_season, s.last_season)));
  });
  return compact ? el("div", { class: "scroll-x", role: "group", "aria-label": t("sp.sports") }, items)
    : el("div", { class: "cards sports", role: "group", "aria-label": t("sp.sports") }, items);
}

function pick(id) {
  S.sport = id; S.table = null; S.filters = {};
  drawPage();
}

async function drawPage() {
  const page = $("page");
  const sp = sportObj();
  if (!sp) {
    page.put(el("h1", {}, t("sp.h1")), el("p", { class: "lead" }, t("sp.pick")), sportPicker(false));
    url();
    return;
  }
  if (!S.table || !sp.tables.some((x) => x.id === S.table)) S.table = sp.tables[0].id;
  const note = SPORT_NOTES[sp.id]?.[LANG] || (sp.note && LANG === "fr" ? sp.note : null);
  page.put(
    el("h1", {}, t("sp.h1")),
    sportPicker(true),
    el("h2", { style: "margin-top:0.6rem" }, sportName(sp.id, sp.label)),
    el("p", { class: "meta" }, el("span", {}, t("home.seasons", sp.first_season, sp.last_season)), el("span", {}, nf(sp.rows) + " " + t("vol." + sp.volume_label)),
      sp.sources.map((s) => el("span", { class: "pill" }, s.licence))),
    note ? el("div", { class: "note" + (hasGap(sp) ? "" : " info"), role: "note" }, el("b", {}, (hasGap(sp) ? t("sp.note") : t("sp.note.src")) + " : "), note) : null,
    el("div", { role: "group", "aria-label": t("sp.table") }, el("div", { class: "chips" }, sp.tables.map((x) =>
      chip(tableName(sp.id, x.id, x.label), x.id === S.table, () => { S.table = x.id; S.filters = {}; drawPage(); })))),
    el("div", { id: "filters" }), el("div", { id: "chartbox" }), el("div", { id: "result" }),
    el("p", { class: "muted small", id: "attr" }));
  url();
  await loadTable();
}

async function loadTable() {
  const my = ++S.token;
  const result = $("result"), chartbox = $("chartbox");
  loading(result, 2);
  chartbox.put();
  S.rows = [];
  try {
    const first = await fetchRows(0, PAGE);
    if (my !== S.token) return;
    S.columns = first.columns; S.rows = first.rows; S.tableMeta = first;
    $("attr").textContent = t("attr") + " : " + first.sources.map((s) => s.attribution).join(" ");
    renderFilters(first.filters);
    renderResult();
    sampleValues(my, first.filters);
    if (first.chart) loadChart(my, first.chart);
  } catch (e) { if (my === S.token) errorState(result, e, loadTable); }
}

function qs(offset, limit) {
  const p = new URLSearchParams({ limit: String(limit), offset: String(offset) });
  for (const [k, v] of Object.entries(S.filters)) if (v) p.set(k, v);
  return p;
}
const fetchRows = (offset, limit) => api(`/api/explore/${S.sport}/${S.table}?` + qs(offset, limit));

// One unfiltered sample of 500 rows per table, to offer the values of the "text" filters as chips.
async function sampleValues(my, filters) {
  const texts = Object.keys(filters).filter((n) => filters[n] === "text");
  const key = `${S.sport}.${S.table}`;
  if (!texts.length || S.seenValues[key + ".done"]) return;
  S.seenValues[key + ".done"] = {};
  try {
    const d = await api(`/api/explore/${S.sport}/${S.table}?limit=500`);
    for (const n of texts) {
      const i = d.columns.indexOf(n), counts = (S.seenValues[`${key}.${n}`] = S.seenValues[`${key}.${n}`] || {});
      for (const r of d.rows) if (r[i] !== null) counts[r[i]] = (counts[r[i]] || 0) + 1;
    }
    if (my === S.token) renderFilters(filters);
  } catch (_) { delete S.seenValues[key + ".done"]; }
}

async function loadChart(my, chart) {
  const box = $("chartbox");
  try {
    const d = await fetchRows(0, 500);
    if (my !== S.token) return;
    S.chartData = d;
    if (!S.chartY || !chart.y.includes(S.chartY)) S.chartY = chart.y[0];
    drawChart(chart, d);
  } catch (e) { if (my === S.token) box.put(); }
}
function drawChart(chart, d) {
  const box = $("chartbox");
  if (!d.rows.length) { box.put(); return; }
  const xi = d.columns.indexOf(chart.x), yi = d.columns.indexOf(S.chartY);
  const groupCols = d.columns.filter((c) => ["tour", "circuit", "format_group", "gender"].includes(c));
  const groups = {};
  for (const r of d.rows) {
    const key = groupCols.map((c) => r[d.columns.indexOf(c)]).join(" / ") || humanize(S.chartY);
    (groups[key] = groups[key] || []).push([r[xi], r[yi]]);
  }
  const holder = el("div", { class: "chart" });
  box.put(
    el("div", { class: "panel" },
      el("h3", {}, t("sp.chart")),
      el("div", { class: "chips", role: "group", "aria-label": t("sp.chart") }, chart.y.map((y) =>
        chip(humanize(y), y === S.chartY, () => { S.chartY = y; drawChart(chart, d); }))),
      holder,
      d.rows.length >= 500 ? el("p", { class: "muted small" }, t("sp.chart.partial")) : null));
  lineChart(holder, groups, { label: humanize(S.chartY) });
}

function renderResult() {
  const result = $("result");
  const sp = sportObj();
  if (!S.rows.length) { emptyState(result, Object.values(S.filters).some(Boolean) ? () => { S.filters = {}; loadTable(); url(); } : null); return; }
  const more = S.rows.length % PAGE === 0 && S.rows.length < LIMIT_ROWS;
  const btn = el("button", { class: "btn ghost", type: "button", onclick: async (ev) => {
    ev.target.disabled = true;
    try {
      const d = await fetchRows(S.rows.length, PAGE);
      S.rows = S.rows.concat(d.rows);
      renderResult();
    } catch (e) { errorState(result, e, renderResult); }
  } }, t("load.more"));
  result.put(
    el("div", { class: "result-head" }, el("h2", {}, tableName(sp.id, S.table, S.tableMeta.label)), el("span", { class: "muted small" }, t("sp.showing", nf(S.rows.length)))),
    table(S.columns, S.rows, tableName(sp.id, S.table, S.tableMeta.label)),
    el("div", { class: "actions" }, more ? btn : el("span", { class: "muted small" }, S.rows.length >= LIMIT_ROWS ? t("end.cap", nf(LIMIT_ROWS)) : t("end"))));
}

function setFilter(name, value) {
  if (value) S.filters[name] = String(value); else delete S.filters[name];
  url();
  loadTable();
}

// Filter panels are built once per table and then only updated: the search field and the chips
// keep the same DOM nodes, so keyboard focus and the caret survive every reload of the rows.
const F = { key: null, root: null, panels: [], active: null, reset: null, details: null, summary: null };

function seasonPanel(sp) {
  const years = [];
  for (let y = sp.last_season; y >= sp.first_season; y--) years.push(y);
  let q = "";
  const title = el("h3", {});
  const box = el("div", { class: "seasons chips", role: "group", "aria-label": t("sp.season") });
  const none = el("p", { class: "muted small", hidden: true, style: "padding:0.4rem" }, t("sp.season.none"));
  const input = el("input", { type: "search", inputmode: "numeric", placeholder: t("sp.season.search"), "aria-label": t("sp.season"), oninput: (e) => { q = e.target.value.trim(); update(); } });
  if (years.length <= 12) input.hidden = true;
  const update = () => {
    const list = years.filter((y) => !q || String(y).includes(q));
    title.textContent = t("sp.f.season") + (S.filters.season ? " : " + S.filters.season : "");
    syncChips(box, list.map((y) => ({ k: String(y), label: String(y), small: true, pressed: String(y) === S.filters.season,
      onclick: () => setFilter("season", String(y) === S.filters.season ? "" : y) })));
    none.hidden = list.length > 0;
  };
  return { node: el("div", { class: "panel" }, title, input, box, none), update };
}

function searchPanel(name) {
  const label = t("sp.f." + name);
  let timer;
  const title = el("h3", {}, label);
  const input = el("input", { type: "search", placeholder: t("sp.contains"), "aria-label": label,
    oninput: (e) => { clearTimeout(timer); const v = e.target.value; timer = setTimeout(() => setFilter(name, v.trim()), 450); } });
  const update = () => {
    // Never overwrite what the person is typing; only sync after a reset made elsewhere.
    if (document.activeElement !== input && input.value.trim() !== (S.filters[name] || "")) input.value = S.filters[name] || "";
  };
  return { node: el("div", { class: "panel" }, title, input), update };
}

function valuePanel(name) {
  const label = t("sp.f." + name);
  const title = el("h3", {});
  let q = "";
  const box = el("div", { class: "chips", role: "group", "aria-label": label });
  const find = el("input", { type: "search", placeholder: t("sp.find"), "aria-label": t("sp.find"), hidden: true, oninput: (e) => { q = e.target.value; update(); } });
  const update = () => {
    const cur = S.filters[name] || "";
    const i = S.columns.indexOf(name);
    // Values seen so far for this table are remembered, so they stay clickable after filtering.
    const counts = (S.seenValues[`${S.sport}.${S.table}.${name}`] = S.seenValues[`${S.sport}.${S.table}.${name}`] || {});
    for (const r of S.rows) if (i >= 0 && r[i] !== null) counts[r[i]] = (counts[r[i]] || 0) + 1;
    const vals = Object.keys(counts).sort((a, b) => counts[b] - counts[a] || String(a).localeCompare(b)).slice(0, 40);
    title.textContent = label + (cur ? " : " + cur : "");
    find.hidden = vals.length <= 12;
    syncChips(box, vals.filter((v) => !q || String(v).toLowerCase().includes(q.toLowerCase()))
      .map((v) => ({ k: String(v), label: String(v), small: true, pressed: String(v) === cur, onclick: () => setFilter(name, String(v) === cur ? "" : v) })));
  };
  return { node: el("div", { class: "panel" }, title, find, box, el("p", { class: "muted small" }, t("sp.values.hint"))), update };
}

function buildFilters(key, filters, sp, host) {
  const wasOpen = F.details?.isConnected ? F.details.open : undefined;
  F.key = key;
  F.panels = Object.keys(filters).map((n) => n === "season" ? seasonPanel(sp) : filters[n] === "search" ? searchPanel(n) : valuePanel(n));
  F.active = el("div", { class: "chips", role: "group", "aria-label": t("sp.filters") });
  F.reset = el("button", { class: "btn small ghost", type: "button", hidden: true, onclick: () => { S.filters = {}; url(); loadTable(); } }, t("reset"));
  F.summary = el("summary", {});
  F.details = el("details", { class: "filters", open: wasOpen ?? window.innerWidth >= 960 }, F.summary, F.panels.map((p) => p.node));
  F.root = el("div", { style: "margin-top:1rem" }, F.active, F.reset, F.details);
  host.put(F.root);
}

function renderFilters(filters) {
  const sp = sportObj();
  const host = $("filters");
  if (!Object.keys(filters).length) { F.key = null; host.put(); return; }
  const key = `${S.sport}.${S.table}`;
  if (F.key !== key || !host.contains(F.root)) buildFilters(key, filters, sp, host);
  const act = Object.entries(S.filters).filter(([, v]) => v);
  syncChips(F.active, act.map(([k, v]) => ({ k, label: `${t("sp.f." + k)} : ${v}  ×`, pressed: true, onclick: () => setFilter(k, "") })));
  F.reset.hidden = act.length < 2;
  F.summary.textContent = t("sp.filters") + (act.length ? ` (${act.length})` : "");
  F.panels.forEach((p) => p.update());
}

(async function init() {
  shell("/sport", "sp.title");
  const page = $("page");
  loading(page, 2);
  try {
    S.overview = (await api("/api/overview")).sports;
  } catch (e) { errorState(page, e, () => location.reload()); return; }
  const q = new URLSearchParams(location.search);
  const want = q.get("sport");
  if (want && sportObj.call(null) === undefined && S.overview.some((s) => s.id === want)) S.sport = want;
  S.table = q.get("table");
  for (const k of ["season", "tour", "circuit", "format_group", "gender", "team_code", "team", "franchise", "player_name", "driver_name"]) if (q.get(k)) S.filters[k] = q.get(k);
  drawPage();
})();
