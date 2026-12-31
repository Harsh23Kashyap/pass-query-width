import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Bin = "narrow" | "medium" | "wide";
interface Case { i: number; lo: number; hi: number; truth: number; ST: number[]; PASS: number[]; exact_share: number[] }
interface Site extends StudyData {
  rows: number; strata: number; seeds: number[];
  bins: Record<Bin, { pairs: number; R: number; ci95: [number, number]; median_ST: number; median_PASS: number; median_exact_share: number }>;
  cases: Record<Bin, Case[]>;
}

const PREFS_KEY = "pass-width-prefs";
const BIN_LABEL: Record<Bin, string> = { narrow: "Narrow, 0.1 to 0.5 leaves", medium: "Medium, 1 to 4 leaves", wide: "Wide, endpoints uniform over rows" };
const BIN_CLAIMS: Record<Bin, string[]> = { narrow: ["C1", "C2", "C3", "C11"], medium: ["C5", "C6", "C11"], wide: ["C4", "C6", "C11"] };
const SVG = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const pct = (x: number) => `${(x * 100).toFixed(2)}%`;
const share = (x: number) => x.toFixed(3);
const rowsFmt = (n: number) => n.toLocaleString("en-US");

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text = ""): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text) e.textContent = text;
  return e;
}
function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
}

function strip(data: Site, c: Case, seedIdx: number): SVGElement {
  const W = 640, H = 92, cell = W / data.strata;
  const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", class: "strip",
    "aria-label": `Query covers rows ${rowsFmt(c.lo)} to ${rowsFmt(c.hi)} of ${rowsFmt(data.rows)}; exact share ${share(c.exact_share[seedIdx])}` });
  const defs = svg("defs", {});
  const pat = svg("pattern", { id: "hatch", width: 6, height: 6, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" });
  pat.appendChild(svg("rect", { width: 6, height: 6, class: "hatch-bg" }));
  pat.appendChild(svg("line", { x1: 0, y1: 0, x2: 0, y2: 6, class: "hatch-line" }));
  defs.appendChild(pat);
  s.appendChild(defs);
  const x0 = (c.lo / data.rows) * W, x1 = Math.max((c.hi / data.rows) * W, x0 + 1.5);
  for (let k = 0; k < data.strata; k++) {
    const a = k * cell, b = a + cell;
    const touched = b > x0 && a < x1;
    s.appendChild(svg("rect", { x: a + 0.5, y: 28, width: cell - 1, height: 18, class: touched ? "cell touched" : "cell" }));
  }
  s.appendChild(svg("path", { d: `M${x0} 22 V16 H${x1} V22`, class: "bracket" }));
  const ex = c.exact_share[seedIdx];
  s.appendChild(svg("rect", { x: 0, y: 62, width: W, height: 16, class: "split-sampled" }));
  s.appendChild(svg("rect", { x: 0, y: 62, width: W * ex, height: 16, class: "split-exact" }));
  return s;
}

function renderPanel(data: Site, root: HTMLElement): void {
  const prefs = readPrefs(PREFS_KEY, { bin: "narrow" as Bin, query: 1 });
  let bin: Bin = (["narrow", "medium", "wide"] as Bin[]).includes(prefs.bin) ? prefs.bin : "narrow";
  let query = Number.isInteger(prefs.query) && prefs.query >= 1 && prefs.query <= data.cases[bin].length ? prefs.query : 1;
  let seedIdx = 0;

  const controls = el("div", { class: "controls" });
  const binWrap = el("label", { for: "bin" }, "Query width");
  const binSel = el("select", { id: "bin" });
  for (const b of Object.keys(BIN_LABEL) as Bin[]) { const o = el("option", { value: b }, BIN_LABEL[b]); binSel.appendChild(o); }
  const qWrap = el("label", { for: "query" }, "Query number");
  const qIn = el("input", { id: "query", type: "number", min: "1", step: "1", inputmode: "numeric" });
  const prev = el("button", { type: "button", id: "prev" }, "Previous query");
  const next = el("button", { type: "button", id: "next" }, "Next query");
  controls.append(el("div", { class: "field" }), el("div", { class: "field" }), el("div", { class: "buttons" }));
  controls.children[0].append(binWrap, binSel);
  controls.children[1].append(qWrap, qIn);
  controls.children[2].append(prev, next);

  const view = el("div", { class: "view" });
  const heading = el("h3", { id: "case-title" });
  const figure = el("div", { class: "strip-wrap" });
  const legend = el("p", { class: "legend muted" });
  legend.innerHTML = '<span class="key key-touched"></span>strata the query touches <span class="key key-exact"></span>answer read from exact totals <span class="key key-sampled"></span>answer estimated from the sample';
  const facts = el("dl", { class: "pair-list", id: "facts" });
  const tableWrap = el("div", { class: "scroll-region", role: "region", "aria-label": "Errors for each synopsis seed", tabindex: "0" });
  const table = el("table", { id: "seeds" });
  tableWrap.appendChild(table);
  const result = el("p", { id: "result", "aria-live": "polite" });
  const actions = el("div", { class: "buttons" });
  const play = el("button", { type: "button", id: "play" }, "Step through the three seeds");
  const playState = el("span", { id: "playstate", class: "muted" }, "paused");
  const exportBtn = el("button", { type: "button", id: "export" }, "Export query card");
  actions.append(play, playState, exportBtn);
  view.append(heading, figure, legend, facts, tableWrap, result, actions);
  root.replaceChildren(controls, view);

  const current = () => data.cases[bin][query - 1];
  const draw = () => {
    const c = current();
    binSel.value = bin;
    qIn.max = String(data.cases[bin].length);
    qIn.value = String(query);
    heading.textContent = `${BIN_LABEL[bin]}: query ${query} of ${data.cases[bin].length}`;
    figure.replaceChildren(strip(data, c, seedIdx));
    facts.replaceChildren();
    const add = (k: string, v: string) => { facts.append(el("dt", {}, k), el("dd", {}, v)); };
    add("Rows in pickup order", `${rowsFmt(c.lo)} to ${rowsFmt(c.hi)} (${rowsFmt(c.hi - c.lo)} trips)`);
    add("True SUM of trip distance", c.truth.toLocaleString("en-US", { maximumFractionDigits: 2 }));
    add("Shown seed", `${data.seeds[seedIdx]}; exact share ${share(c.exact_share[seedIdx])}`);
    table.replaceChildren();
    const cap = el("caption", {}, "Relative error for each synopsis seed");
    const head = el("tr"); ["Seed", "ST error", "PASS error", "Exact share", "Lower error"].forEach((h) => head.append(el("th", { scope: "col" }, h)));
    const thead = el("thead"); thead.append(head);
    const tbody = el("tbody");
    data.seeds.forEach((sd, j) => {
      const tr = el("tr", j === seedIdx ? { class: "current" } : {});
      tr.append(el("th", { scope: "row" }, String(sd)), el("td", {}, pct(c.ST[j])), el("td", {}, pct(c.PASS[j])), el("td", {}, share(c.exact_share[j])),
        el("td", {}, c.PASS[j] < c.ST[j] ? "PASS" : c.ST[j] < c.PASS[j] ? "ST" : "tie"));
      tbody.append(tr);
    });
    table.append(cap, thead, tbody);
    const wins = c.PASS.filter((p, j) => p < c.ST[j]).length;
    result.textContent = `PASS had the lower error on ${wins} of ${data.seeds.length} synopses for this query. Bin median over ${data.bins[bin].pairs} pairs: ST ${pct(data.bins[bin].median_ST)}, PASS ${pct(data.bins[bin].median_PASS)}.`;
    writePrefs(PREFS_KEY, { bin, query });
  };

  const pb = new Playback(data.seeds.length, 1200, (i) => { seedIdx = i; draw(); }, (s) => { playState.textContent = s; play.textContent = s === "playing" ? "Pause" : "Step through the three seeds"; });
  const togglePlay = () => { if (play.textContent === "Pause") pb.pause(); else { if (seedIdx === data.seeds.length - 1) pb.jump(0); pb.play(); } };
  play.addEventListener("click", togglePlay);
  const syncMotion = () => { play.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();

  binSel.addEventListener("change", () => { pb.pause(); bin = binSel.value as Bin; query = Math.min(query, data.cases[bin].length); seedIdx = 0; draw(); });
  qIn.addEventListener("change", () => { const v = Math.round(Number(qIn.value)); if (v >= 1 && v <= data.cases[bin].length) { query = v; seedIdx = 0; pb.pause(); } draw(); });
  prev.addEventListener("click", () => { query = query > 1 ? query - 1 : data.cases[bin].length; seedIdx = 0; pb.pause(); draw(); });
  next.addEventListener("click", () => { query = query < data.cases[bin].length ? query + 1 : 1; seedIdx = 0; pb.pause(); draw(); });
  exportBtn.addEventListener("click", () => {
    const c = current();
    downloadJson(`pass-width-${bin}-query-${query}.json`, { case: { bin, query, lo: c.lo, hi: c.hi, truth: c.truth, seeds: data.seeds, ST: c.ST, PASS: c.PASS, exact_share: c.exact_share },
      bin_summary: data.bins[bin] }, data, BIN_CLAIMS[bin]);
  });
  draw();
}

function renderChart(data: Site, fig: HTMLElement): void {
  const W = 560, H = 300, L = 64, R = 24, T = 16, B = 48;
  const yMin = Math.log(0.8), yMax = Math.log(5);
  const x = (v: number) => L + v * (W - L - R);
  const y = (v: number) => T + (1 - (Math.log(v) - yMin) / (yMax - yMin)) * (H - T - B);
  const bins: Bin[] = ["narrow", "medium", "wide"];
  const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": "chart-title chart-desc" });
  const title = svg("title", { id: "chart-title" }); title.textContent = "Ratio of ST to PASS median error by query width";
  const desc = svg("desc", { id: "chart-desc" });
  desc.textContent = bins.map((b) => `${b}: ratio ${data.bins[b].R.toFixed(3)}, interval ${data.bins[b].ci95[0].toFixed(3)} to ${data.bins[b].ci95[1].toFixed(3)}, exact share ${share(data.bins[b].median_exact_share)}`).join("; ");
  s.append(title, desc);
  for (const t of [1, 2, 4]) {
    s.appendChild(svg("line", { x1: L, x2: W - R, y1: y(t), y2: y(t), class: t === 1 ? "ref" : "grid" }));
    const lab = svg("text", { x: L - 8, y: y(t) + 4, "text-anchor": "end", class: "tick" }); lab.textContent = `${t}`; s.appendChild(lab);
  }
  for (const t of [0, 0.5, 1]) {
    const lab = svg("text", { x: x(t), y: H - B + 20, "text-anchor": "middle", class: "tick" }); lab.textContent = `${t}`; s.appendChild(lab);
  }
  const xl = svg("text", { x: (L + W - R) / 2, y: H - 6, "text-anchor": "middle", class: "axis" }); xl.textContent = "median share of the answer read from exact totals"; s.appendChild(xl);
  const yl = svg("text", { x: 14, y: (T + H - B) / 2, "text-anchor": "middle", class: "axis", transform: `rotate(-90 14 ${(T + H - B) / 2})` }); yl.textContent = "ST error / PASS error"; s.appendChild(yl);
  const eq = svg("text", { x: W - R, y: y(1) - 6, "text-anchor": "end", class: "tick" }); eq.textContent = "equal error"; s.appendChild(eq);
  for (const b of bins) {
    const d = data.bins[b], cx = x(d.median_exact_share);
    s.appendChild(svg("line", { x1: cx, x2: cx, y1: y(d.ci95[0]), y2: y(d.ci95[1]), class: "whisker" }));
    s.appendChild(svg("circle", { cx, cy: y(d.R), r: 5, class: "point" }));
    const lab = svg("text", { x: cx + (b === "wide" ? -10 : 10), y: y(d.R) + 4, "text-anchor": b === "wide" ? "end" : "start", class: "label" });
    lab.textContent = `${b} ${d.R.toFixed(3)}`; s.appendChild(lab);
  }
  const wrap = el("div", { class: "scroll-region", role: "region", "aria-label": "Ratio chart", tabindex: "0" });
  wrap.appendChild(s);
  const cap = el("figcaption", { class: "muted" }, "Log scale. Whiskers are 95% bootstrap intervals over 1200 query and synopsis pairs per width.");
  fig.replaceChildren(wrap, cap);
}

function render(data: StudyData): void {
  const d = data as Site;
  if (!d.bins || !d.cases || !d.cases.narrow?.length) throw new Error("unexpected data shape");
  const c = d.cases.narrow[0];
  document.querySelector("#lead-example")!.textContent =
    `Saved example, narrow query 1: rows ${rowsFmt(c.lo)} to ${rowsFmt(c.hi)}, exact share ${share(c.exact_share[0])}; ST error ${pct(c.ST[0])}, PASS error ${pct(c.PASS[0])} on seed ${d.seeds[0]}.`;
  renderPanel(d, document.querySelector<HTMLElement>("#panel")!);
  renderChart(d, document.querySelector<HTMLElement>("#chart")!);
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  app.removeAttribute("data-ready");
  try {
    const data = await loadData();
    render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = `Saved results loaded: ${(data as Site).cases.narrow.length} queries per width, ${(data as Site).seeds.length} synopses each`;
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
