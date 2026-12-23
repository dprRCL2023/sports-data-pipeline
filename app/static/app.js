// Shared helpers. No framework, no external request: everything is served by this application.
"use strict";

const NAV = [["/", "Accueil"], ["/sport", "Explorer"], ["/compare", "Comparer"], ["/analyses", "Analyses"], ["/how", "Comment c'est construit"]];
const COLORS = ["#4aa3ff", "#f0883e", "#3fb950", "#d2a8ff", "#ff7b72", "#e3b341", "#56d4dd", "#a5d6ff"];

function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === "class") node.className = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v);
  }
  for (const c of children.flat()) node.append(c instanceof Node ? c : document.createTextNode(c ?? ""));
  return node;
}

async function api(path) {
  const resp = await fetch(path);
  const body = await resp.json().catch(() => ({}));
  if (!resp.ok) throw new Error(body.error || ("HTTP " + resp.status));
  return body;
}

function fmt(v) {
  if (v === null || v === undefined) return "";
  if (typeof v === "number") {
    if (Number.isInteger(v)) return String(v);
    return Math.abs(v) < 1 ? v.toFixed(4) : v.toFixed(2);
  }
  return String(v);
}

function table(columns, rows) {
  const head = el("tr", {}, columns.map((c) => el("th", {}, c)));
  const body = rows.map((r) => el("tr", {}, r.map((v) => el("td", { class: typeof v === "number" ? "num" : "" }, fmt(v)))));
  return el("div", { class: "scroll" }, el("table", {}, el("thead", {}, head), el("tbody", {}, body)));
}

// Dependency-free SVG line chart. series: {name: [[x, y], ...]}
function lineChart(container, series, opts) {
  opts = opts || {};
  container.replaceChildren();
  const names = Object.keys(series);
  const pts = names.flatMap((n) => series[n]).filter((p) => p[1] !== null && p[0] !== null);
  if (!pts.length) { container.append(el("p", { class: "muted" }, "Pas de données.")); return; }
  const W = 900, H = 300, L = 55, R = 12, T = 12, B = 28;
  const xs = pts.map((p) => Number(p[0])), ys = pts.map((p) => Number(p[1]));
  const x0 = Math.min(...xs), x1 = Math.max(...xs);
  let y0 = Math.min(...ys), y1 = Math.max(...ys);
  if (y0 === y1) { y0 -= 1; y1 += 1; }
  const pad = (y1 - y0) * 0.06; y0 -= pad; y1 += pad;
  const sx = (x) => L + ((x - x0) / (x1 - x0 || 1)) * (W - L - R);
  const sy = (y) => H - B - ((y - y0) / (y1 - y0)) * (H - T - B);
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const add = (tag, attrs, text) => {
    const n = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    if (text !== undefined) n.textContent = text;
    svg.append(n); return n;
  };
  for (let i = 0; i <= 4; i++) {
    const y = y0 + ((y1 - y0) * i) / 4;
    add("line", { x1: L, x2: W - R, y1: sy(y), y2: sy(y), stroke: "#2a3441" });
    add("text", { x: L - 6, y: sy(y) + 4, "text-anchor": "end", fill: "#8b98a8", "font-size": 11 }, fmt(Number(y.toPrecision(3))));
  }
  for (let i = 0; i <= 5; i++) {
    const x = x0 + ((x1 - x0) * i) / 5;
    add("text", { x: sx(x), y: H - 8, "text-anchor": "middle", fill: "#8b98a8", "font-size": 11 }, String(Math.round(x)));
  }
  names.forEach((n, i) => {
    const color = COLORS[i % COLORS.length];
    const d = series[n].filter((p) => p[1] !== null).map((p, j) => `${j ? "L" : "M"}${sx(Number(p[0])).toFixed(1)},${sy(Number(p[1])).toFixed(1)}`).join(" ");
    add("path", { d, fill: "none", stroke: color, "stroke-width": 1.8 });
  });
  const legend = el("div", { class: "legend" }, names.map((n, i) => el("span", {}, el("i", { style: `background:${COLORS[i % COLORS.length]}` }), n)));
  container.append(svg, legend);
}

async function chrome(active) {
  const header = el("header", {}, el("b", {}, "sports-data-pipeline"),
    el("nav", {}, NAV.map(([href, label]) => el("a", { href, class: href === active ? "on" : "" }, label))));
  document.body.prepend(header);
  const foot = el("footer", {}, el("div", {}, "Vitrine non commerciale. Aucune donnée brute n'est redistribuée : seulement des agrégats. Sources et licences :"));
  document.body.append(foot);
  try {
    const { sources } = await api("/api/sources");
    foot.append(el("ul", {}, sources.map((s) => el("li", {}, el("a", { href: s.url }, s.name), " (" + s.licence + "). " + s.attribution))));
  } catch (e) {
    foot.append(el("p", { class: "error" }, "Sources indisponibles : " + e.message));
  }
}

function ago(iso) {
  if (!iso) return "jamais";
  const h = (Date.now() - new Date(iso).getTime()) / 3600000;
  if (h < 1) return "il y a moins d'une heure";
  if (h < 48) return "il y a " + Math.round(h) + " h";
  return "il y a " + Math.round(h / 24) + " jours";
}

function showError(container, e) {
  container.replaceChildren(el("p", { class: "error" }, "Erreur : " + e.message));
}
