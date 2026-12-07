import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Network {
  network_seed: number;
  factual_test_accuracy: number;
  das_chosen_rotation_seed: number;
  das_test_iia: number;
  partition_v1: number[];
  partition_v2: number[];
  partition_test_iia: number;
  difference: number;
  das_only_correct: number;
  partition_only_correct: number;
  mcnemar_p: number;
  concentration_v1: number;
  das_top_v1_overlap_with_partition_v1: number;
  localist_algorithm1_test_iia: number;
  brute_force_test_iia: number;
  das_correct: string;
  partition_correct: string;
  evidence: string;
}
interface Summary { mean_difference: number; ci90: [number, number]; margin: number }
interface Claim { id: string; text: string; label: string; evidence: string[]; display_values: string[] }
type BenchData = StudyData & { networks: Network[]; summary: Summary; claims: Claim[] };
interface Prefs { network: number; compare: number }

const PREFS_KEY = "das-bench-prefs";
const EXPORT_CLAIMS = ["C3", "C7", "C15", "C19"];
const UNITS = 16;
const SAVED_EXAMPLE = 1;
const DEFAULT_COMPARE = 8;

const $ = <T extends Element = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const status = $("#status");
const errorBox = $("#error");
const app = $("#app");

const fmt = {
  iia: (x: number) => x.toFixed(3),
  acc: (x: number) => x.toFixed(4),
  d: (x: number) => x.toFixed(4),
  count: (x: number) => x.toLocaleString("en-US"),
  p: (x: number) => (x < 0.001 ? x.toExponential(1) : x.toFixed(2)),
};

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, ...kids: (Node | string)[]): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  node.append(...kids);
  return node;
}

const SVG_NS = "http://www.w3.org/2000/svg";
function svg(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function recount(n: Network) {
  let das = 0, part = 0, dasOnly = 0, partOnly = 0;
  for (let i = 0; i < n.das_correct.length; i++) {
    const a = n.das_correct.charCodeAt(i) === 49;
    const b = n.partition_correct.charCodeAt(i) === 49;
    if (a) das++;
    if (b) part++;
    if (a && !b) dasOnly++;
    else if (b && !a) partOnly++;
  }
  return { network_seed: n.network_seed, examples: n.das_correct.length, das_correct_total: das, partition_correct_total: part, das_only_correct: dasOnly, partition_only_correct: partOnly };
}

const overlapOf = (n: Network) => Math.round(n.das_top_v1_overlap_with_partition_v1 * 8);

function strip(n: Network): HTMLElement {
  const v1 = new Set(n.partition_v1);
  const list = el("ol", { class: "strip", "aria-label": `Network ${n.network_seed}: the variable the partition gives each hidden unit` });
  for (let u = 0; u < UNITS; u++) {
    const isV1 = v1.has(u);
    list.append(el("li", { class: isV1 ? "cell v1" : "cell v2" }, el("span", { class: "unit" }, el("span", { class: "sr" }, "unit "), String(u)), el("span", { class: "var" }, isV1 ? "V1" : "V2")));
  }
  return list;
}

function cord(n: Network): HTMLElement {
  const fill = el("span", { class: "gauge-fill" });
  fill.style.width = `${(n.concentration_v1 * 100).toFixed(1)}%`;
  return el("div", { class: "cord" },
    el("p", { class: "cord-label" }, `DAS concentration ${fmt.iia(n.concentration_v1)}, where 1.0 is neuron-aligned; ${overlapOf(n)} of its top 8 units are in the partition's V1.`),
    el("div", { class: "gauge", "aria-hidden": "true" }, fill));
}

function savedExample(n: Network): HTMLElement {
  return el("div", {}, strip(n), cord(n),
    el("p", { class: "figures" }, `DAS ${fmt.iia(n.das_test_iia)}, partition ${fmt.iia(n.partition_test_iia)}, d ${fmt.d(n.difference)} (test IIA)`),
    el("p", { class: "quiet legend-note" }, "Solid cells: the partition's V1 units. Hatched: its V2 units. Bar: DAS concentration from 0 to 1."));
}

function pairStrip(n: Network): HTMLElement {
  return el("div", { class: "pair-strip" }, el("p", { class: "strip-name" }, `Network ${n.network_seed}`), strip(n), cord(n));
}

function evidenceTable(a: Network, b: Network): (Node | string)[] {
  const ra = recount(a), rb = recount(b);
  const same = (n: Network, r: ReturnType<typeof recount>) => (r.das_only_correct === n.das_only_correct && r.partition_only_correct === n.partition_only_correct ? "same as stored" : "differs from stored");
  const rows: [string, string | Node, string | Node][] = [
    ["d, DAS minus partition", fmt.d(a.difference), fmt.d(b.difference)],
    ["DAS test IIA", `${fmt.iia(a.das_test_iia)}, rotation seed ${a.das_chosen_rotation_seed}`, `${fmt.iia(b.das_test_iia)}, rotation seed ${b.das_chosen_rotation_seed}`],
    ["Partition test IIA", fmt.iia(a.partition_test_iia), fmt.iia(b.partition_test_iia)],
    ["Examples only DAS gets right", fmt.count(a.das_only_correct), fmt.count(b.das_only_correct)],
    ["Examples only the partition gets right", fmt.count(a.partition_only_correct), fmt.count(b.partition_only_correct)],
    ["Recount from the 0/1 strings", `${fmt.count(ra.das_only_correct)} and ${fmt.count(ra.partition_only_correct)} of ${fmt.count(ra.examples)}, ${same(a, ra)}`, `${fmt.count(rb.das_only_correct)} and ${fmt.count(rb.partition_only_correct)} of ${fmt.count(rb.examples)}, ${same(b, rb)}`],
    ["Exact McNemar p, descriptive", fmt.p(a.mcnemar_p), fmt.p(b.mcnemar_p)],
    ["Localist baselines: Algorithm 1, brute force", `${fmt.iia(a.localist_algorithm1_test_iia)}, ${fmt.iia(a.brute_force_test_iia)}`, `${fmt.iia(b.localist_algorithm1_test_iia)}, ${fmt.iia(b.brute_force_test_iia)}`],
    ["Factual test accuracy", fmt.acc(a.factual_test_accuracy), fmt.acc(b.factual_test_accuracy)],
    ["Evidence", el("code", {}, a.evidence), el("code", {}, b.evidence)],
  ];
  const head = el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "Stored figure"), el("th", { scope: "col" }, `Network ${a.network_seed}`), el("th", { scope: "col" }, `Network ${b.network_seed}`)));
  const body = el("tbody", {}, ...rows.map(([k, x, y]) => el("tr", {}, el("th", { scope: "row" }, k), el("td", {}, x), el("td", {}, y))));
  return [el("caption", { class: "sr" }, `Stored figures for networks ${a.network_seed} and ${b.network_seed}`), head, body];
}

function chart(nets: Network[], s: Summary, selected: number): SVGElement {
  const W = 640, rowH = 30, top = 44, left = 96, right = 24;
  const H = top + nets.length * rowH + 40;
  const lo = -0.03, hi = 0.18;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const pick = nets.find((n) => n.network_seed === selected)!;
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": `Nine networks on one axis of d. The 90% interval around the mean runs from 0.043 to 0.116 and lies right of the 0.02 margin. Network ${selected} is highlighted at d ${fmt.d(pick.difference)}.` });
  const bottom = top + nets.length * rowH;
  root.append(svg("rect", { class: "band", x: x(s.ci90[0]), y: top - 8, width: x(s.ci90[1]) - x(s.ci90[0]), height: bottom - top + 8 }));
  root.append(svg("line", { class: "axis", x1: x(0), x2: x(0), y1: top - 8, y2: bottom }));
  root.append(svg("line", { class: "margin", x1: x(s.margin), x2: x(s.margin), y1: top - 8, y2: bottom }));
  root.append(svg("line", { class: "mean", x1: x(s.mean_difference), x2: x(s.mean_difference), y1: top - 8, y2: bottom }));
  root.append(svg("text", { class: "tick", x: x(0) - 4, y: top - 16, "text-anchor": "end" }, "0"));
  root.append(svg("text", { class: "tick", x: x(s.margin) + 4, y: top - 16 }, "margin 0.02"));
  root.append(svg("text", { class: "tick", x: x(s.mean_difference) + 4, y: top - 30 }, "mean 0.079"));
  root.append(svg("text", { class: "tick", x: (x(s.ci90[0]) + x(s.ci90[1])) / 2, y: bottom + 26, "text-anchor": "middle" }, "90% interval 0.043 to 0.116"));
  nets.forEach((n, i) => {
    const y = top + i * rowH + rowH / 2;
    const sel = n.network_seed === selected;
    root.append(svg("line", { class: "guide", x1: left, x2: W - right, y1: y, y2: y }));
    root.append(svg("text", { class: sel ? "row sel" : "row", x: left - 10, y: y + 4, "text-anchor": "end" }, `Network ${n.network_seed}`));
    root.append(svg("circle", { class: sel ? "dot sel" : "dot", cx: x(n.difference), cy: y, r: sel ? 8 : 5.5 }));
  });
  return root;
}

let data: BenchData;
let current = SAVED_EXAMPLE;
let compareWith = DEFAULT_COMPARE;
const byId = (seed: number) => data.networks.find((n) => n.network_seed === seed)!;

function fillCompare(): void {
  const select = $<HTMLSelectElement>("#compare");
  select.replaceChildren(...data.networks.filter((n) => n.network_seed !== current).map((n) => el("option", { value: String(n.network_seed) }, `Network ${n.network_seed}`)));
  select.value = String(compareWith);
}

function show(): void {
  if (compareWith === current) compareWith = (current % data.networks.length) + 1;
  for (const input of document.querySelectorAll<HTMLInputElement>("input[name=network]")) input.checked = Number(input.value) === current;
  const a = byId(current), b = byId(compareWith);
  $("#pair-title").textContent = `Network ${current} against network ${compareWith}`;
  $("#pair-strips").replaceChildren(pairStrip(a), pairStrip(b));
  $("#evidence-table").replaceChildren(...evidenceTable(a, b));
  fillCompare();
  $("#chart").replaceChildren(chart(data.networks, data.summary, current));
  writePrefs(PREFS_KEY, { network: current, compare: compareWith });
}

function render(d: BenchData): void {
  data = d;
  const seeds = new Set(d.networks.map((n) => n.network_seed));
  const prefs = readPrefs<Prefs>(PREFS_KEY, { network: SAVED_EXAMPLE, compare: DEFAULT_COMPARE });
  current = seeds.has(prefs.network) ? prefs.network : SAVED_EXAMPLE;
  compareWith = seeds.has(prefs.compare) ? prefs.compare : DEFAULT_COMPARE;
  $("#saved-body").replaceChildren(savedExample(byId(SAVED_EXAMPLE)));
  $("#network-options").replaceChildren(...d.networks.map((n) => {
    const input = el("input", { type: "radio", name: "network", id: `net-${n.network_seed}`, value: String(n.network_seed) });
    input.addEventListener("change", () => { current = n.network_seed; show(); });
    return el("label", { class: "jack", for: `net-${n.network_seed}` }, input, String(n.network_seed));
  }));
  $<HTMLSelectElement>("#compare").onchange = (e) => { compareWith = Number((e.target as HTMLSelectElement).value); show(); };
  $("#evidence-list").replaceChildren(...d.claims.map((c) => el("li", {}, el("strong", {}, c.id), ` ${c.label}: `, ...c.evidence.flatMap((ev, i) => (i ? [", ", el("code", {}, ev)] : [el("code", {}, ev)])))));
  show();
}

const playstate = $("#playstate");
const playback = new Playback(9, 1200, (i) => { current = data.networks[i].network_seed; show(); }, (s) => { playstate.textContent = s; });
const playGroup = $("#playback");
const syncMotion = () => { playGroup.hidden = reducedMotion.matches; if (reducedMotion.matches) playback.pause(); };
reducedMotion.addEventListener("change", syncMotion);
syncMotion();
$("#play").addEventListener("click", () => playback.play());
$("#pause").addEventListener("click", () => playback.pause());
$("#reset").addEventListener("click", () => playback.reset());

$("#export").addEventListener("click", () => {
  const withoutStrings = (n: Network) => Object.fromEntries(Object.entries(n).filter(([k]) => k !== "das_correct" && k !== "partition_correct"));
  const a = byId(current), b = byId(compareWith);
  const filename = `das-networks-${a.network_seed}-${b.network_seed}.json`;
  downloadJson(filename, { kind: "network comparison", networks: [withoutStrings(a), withoutStrings(b)], recount: [recount(a), recount(b)] }, data, EXPORT_CLAIMS);
  $("#export-status").textContent = `Saved ${filename}`;
});

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = (await loadData()) as BenchData;
    if (!Array.isArray(d.networks) || !d.summary) throw new Error("unexpected data shape");
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
    $("#saved-body").replaceChildren(el("p", { class: "quiet" }, "The saved example could not be loaded. The bench below has a Retry button."));
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
