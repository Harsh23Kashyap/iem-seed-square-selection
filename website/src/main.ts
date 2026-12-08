import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Side = "44" | "78" | "92";
interface Square { err: number; iou: number; dice: number; acc: number }
interface Case { id: number; pick: Side; best: Side; squares: Record<Side, Square> }
type Filter = "all" | "fixed" | "selection" | "matched";

const SIDES: Side[] = ["44", "78", "92"];
const PREFS_KEY = "iem-seed-squares-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const pct = (v: number) => (v * 100).toFixed(2);

function claim(data: StudyData, id: string) {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return c as { id: string; text: string; label: string; display_values: string[] };
}

function claimP(data: StudyData, id: string): string {
  const c = claim(data, id);
  return `<p class="claim">${esc(c.text)} <span class="tag">${esc(c.id)}, ${esc(c.label)}</span></p>`;
}

function plate(c: Case, title: string): string {
  const frame = 128;
  const parts = SIDES.map((s) => {
    const n = Number(s);
    const o = (frame - n) / 2;
    const cls = [s === c.pick ? "sq-pick" : "", s === "78" ? "sq-fixed" : "", "sq"].join(" ").trim();
    const tab = s === c.best ? `<rect class="sq-best" x="${o}" y="${o - 3}" width="9" height="3"></rect>` : "";
    return `<rect class="${cls}" x="${o}" y="${o}" width="${n}" height="${n}"></rect>${tab}<text class="sq-label" x="${o + n - 9}" y="${o + 6}">${s}</text>`;
  }).join("");
  const grid = Array.from({ length: 7 }, (_, i) => (i + 1) * 16).map((v) => `<line x1="${v}" y1="0" x2="${v}" y2="${frame}"></line><line x1="0" y1="${v}" x2="${frame}" y2="${v}"></line>`).join("");
  return `<svg class="plate" viewBox="-2 -6 132 136" role="img" aria-labelledby="${title}"><title id="${title}">Image ${c.id}: the three starting squares drawn to scale. The error rule picked the ${c.pick} square, the IoU-best was the ${c.best} square.</title><g class="grid">${grid}</g><rect class="frame" x="0" y="0" width="${frame}" height="${frame}"></rect>${parts}</svg>`;
}

function squareTable(c: Case): string {
  const rows = SIDES.map((s) => {
    const q = c.squares[s];
    const marks = [s === c.pick ? "rule's pick" : "", s === "78" ? "fixed arm" : "", s === c.best ? "IoU-best" : ""].filter(Boolean).join(", ");
    return `<tr><th scope="row">${s}</th><td>${q.err.toFixed(3)}</td><td>${pct(q.iou)}</td><td>${pct(q.dice)}</td><td>${pct(q.acc)}</td><td>${marks || "none"}</td></tr>`;
  }).join("");
  return `<div class="scroll-region" role="region" aria-label="Saved values for image ${c.id}" tabindex="0"><table><caption>Saved values for image ${c.id}, one run per starting square</caption><thead><tr><th scope="col">Square side</th><th scope="col">Inpainting error</th><th scope="col">IoU</th><th scope="col">DICE</th><th scope="col">Accuracy</th><th scope="col">Marks</th></tr></thead><tbody>${rows}</tbody></table></div>`;
}

function compareText(c: Case): string {
  const sel = c.squares[c.pick].iou, fix = c.squares["78"].iou;
  const d = (sel - fix) * 100;
  if (c.pick === "78" || Math.abs(d) < 1e-9) return `Image ${c.id}: the rule picked the ${c.pick} square and both arms score IoU ${pct(fix)}, so this image is not a discordant pair.`;
  const who = d > 0 ? "selection is better" : "the fixed 78 square is better";
  return `Image ${c.id}: selection picked the ${c.pick} square (IoU ${pct(sel)}); the fixed 78 square scored ${pct(fix)}. Difference ${d > 0 ? "+" : "minus "}${Math.abs(d).toFixed(2)} points: ${who}.`;
}

function chart(data: StudyData): string {
  const c3 = claim(data, "C3").display_values, c4 = claim(data, "C4").display_values;
  const arms: [string, string][] = [
    [`Square ${c4[0]} alone`, c4[1]], [`Square ${c4[4]} alone`, c4[5]], ["Random pick of three", c3[3]],
    ["Selection by error", c3[2]], [`Fixed ${c3[0]} square`, c3[1]], ["Oracle best of three (uses labels)", c3[4]],
  ];
  const lo = 60, hi = 80, w = 100;
  const x = (v: number) => ((v - lo) / (hi - lo)) * w;
  const rows = arms.map(([name, v], i) => {
    const cls = name.startsWith("Selection") ? "dot-pick" : name.startsWith("Fixed") ? "dot-fixed" : "dot";
    return `<li><span class="arm">${esc(name)}</span><span class="track" aria-hidden="true"><span class="${cls}" style="left:${x(Number(v)).toFixed(2)}%"></span></span><span class="val">${v}</span></li>`.replace("<li>", `<li data-i="${i}">`);
  }).join("");
  return `<figure class="chart"><figcaption>Mean IoU over the same 360 test images, by arm. Track spans IoU 60 to 80.</figcaption><ol class="dots">${rows}</ol></figure>`;
}

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const byId = new Map(cases.map((c) => [c.id, c]));
  const prefs = readPrefs<{ filter: Filter; caseId: number }>(PREFS_KEY, { filter: "all", caseId: cases[0].id });
  let filter: Filter = (["all", "fixed", "selection", "matched"] as Filter[]).includes(prefs.filter) ? prefs.filter : "all";
  let current: Case = byId.get(Number(prefs.caseId)) ?? cases[0];
  const example = cases.find((c) => c.pick !== "78" && c.squares[c.pick].iou !== c.squares["78"].iou) ?? cases[0];
  const tests: Record<Filter, (c: Case) => boolean> = {
    all: () => true,
    fixed: (c) => c.squares[c.pick].iou < c.squares["78"].iou,
    selection: (c) => c.squares[c.pick].iou > c.squares["78"].iou,
    matched: (c) => c.pick === c.best,
  };
  const c1 = claim(data, "C1").display_values;

  app.innerHTML = `
  <section class="split" aria-labelledby="q">
    <div class="lead">
      <h1 id="q">Does the starting square matter when IEM cuts a flower from its background?</h1>
      <p>IEM, from CVPR 2021, segments an object with no labels. It looks for the mask whose inside is hardest to fill in (inpaint) from the outside, and the outside hardest to fill in from the inside. Each run starts from a centred square. The paper tries three squares and keeps the run with the highest inpainting error; the released code uses one square, side 78.</p>
      <h2 class="h-small">Flowers: the paper on ${c1[1]} test images, our check on 100 validation images</h2>
      ${claimP(data, "C7")}
      <p><a class="action" href="#inspect">Inspect a saved image</a></p>
    </div>
    <figure class="lead-plate">
      ${plate(example, "lead-plate-title")}
      <figcaption>A saved example, image ${example.id}: the three starting squares at true scale on the 128 frame. Solid outline: the square the error rule picked. Dashed: the fixed 78. Small tab: the IoU-best square. Inpainting error ${example.squares[example.pick].err.toFixed(3)} for the pick; IoU ${pct(example.squares[example.pick].iou)} against ${pct(example.squares["78"].iou)} for the fixed square.</figcaption>
    </figure>
  </section>

  <section aria-labelledby="paper">
    <h2 id="paper">The paper: what IEM set out to do</h2>
    <p>The question in the paper: can a model find the object in an image without any masks to learn from? IEM's answer is a criterion. A good foreground is one that the background cannot predict, so the method grows a mask to maximise the inpainting error between the two regions. It needs no training for this first phase; the paper later trains a segmentation network on these masks, which we did not run.</p>
    <ol class="steps">
      <li>Start from a centred square mask.</li>
      <li>Blur-based inpainting fills the foreground from the background and the background from the foreground.</li>
      <li>Move pixels between the two regions in the direction that raises the error, with a smoothness term.</li>
      <li>The paper runs this from three starting squares and keeps the run with the highest final error.</li>
    </ol>
    <h3>How close our reimplementation came: fixed 78 square, 100 validation images</h3>
    <p>Claim C7, on the first screen, gives the three numbers side by side. Accuracy, IoU and DICE all fell inside the tolerances we set before the run. The validation images are a different split from the paper's test images, so this is a fidelity check, not a reproduction of the full table.</p>
  </section>

  <section aria-labelledby="study">
    <h2 id="study">Our study: three squares against the single 78 square, ${c1[0]} test images</h2>
    <p>The paper describes the three-square choice; the code it released uses one square. The paper does not report a comparison between the two. We sealed a protocol, then ran both arms on the first ${c1[0]} of the ${c1[1]} test images. Our setup differs from the paper's: a fresh reimplementation at 128 by 128, on part of the test split, on CPU.</p>
    <h3>Primary result: selection minus the fixed 78 square, ${c1[0]} test images</h3>
    ${claimP(data, "C1")}
    ${claimP(data, "C2")}
    <h3>Paired images: where the two arms differ, ${c1[0]} test images</h3>
    ${claimP(data, "C5")}
    <h3>Why: which square the rule picked, ${c1[0]} test images</h3>
    ${claimP(data, "C6")}
    <h3>Mean IoU by arm, ${c1[0]} test images</h3>
    ${chart(data)}
    ${claimP(data, "C3")}
    ${claimP(data, "C4")}
  </section>

  <section id="inspect" aria-labelledby="inspect-h" tabindex="-1">
    <h2 id="inspect-h">Inspect one image from the ${c1[0]} test images</h2>
    <p>Pick a saved image, see the inpainting error and IoU for each starting square, compare the rule's pick with the fixed square, and export a case card. The values come from the saved per-image record that the validator checked.</p>
    <div class="controls">
      <div class="filters" role="group" aria-label="Show images">
        <button type="button" data-filter="all">All</button>
        <button type="button" data-filter="fixed">Fixed 78 better</button>
        <button type="button" data-filter="selection">Selection better</button>
        <button type="button" data-filter="matched">Rule found the IoU-best</button>
      </div>
      <p id="case-count" aria-live="polite"></p>
      <label for="case">Image id</label>
      <select id="case"></select>
    </div>
    <div class="workbench">
      <div id="case-plate"></div>
      <div>
        <p id="compare" class="compare"></p>
        <div id="case-table"></div>
        <div class="buttons">
          <button id="export" type="button">Export case card (JSON)</button>
          <button id="play" type="button">Walk through the first five shown</button>
          <button id="pause" type="button">Pause</button>
          <span id="playstate" aria-live="polite">paused</span>
        </div>
        <p class="note">The case card carries the data hash and claim ids; <code>website/tools/check_export.py</code> checks it against the saved record.</p>
      </div>
    </div>
  </section>

  <section aria-labelledby="more">
    <h2 id="more">Methods, limits and sources</h2>
    <details><summary>What was checked, and how</summary>
      <h3>Independent validation, ${c1[0]} test images</h3>${claimP(data, "C8")}
      <h3>Clean rerun, first 100 of ${c1[0]} test images</h3>${claimP(data, "C9")}
    </details>
    <details><summary>Limits and what was not run</summary>
      ${claimP(data, "C10")}
      <p>No masks were saved, so the validator works from per-image records, not pixels. The site shows no flower photographs: the Flowers dataset page states no license.</p>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Paper: Savarese, Kim, Maire, Shakhnarovich, McAllester, "Information-Theoretic Segmentation by Inpainting Error Maximization," CVPR 2021, <a href="https://arxiv.org/abs/2012.07287v3">arXiv 2012.07287v3</a>.</li>
        <li>Released code, read only and not copied (no license file): <a href="https://github.com/lolemacs/iem-code">github.com/lolemacs/iem-code</a>.</li>
        <li>Data: <a href="https://www.robots.ox.ac.uk/~vgg/data/flowers/102/">Oxford 102 Category Flower Dataset</a>, Nilsback and Zisserman; no license stated, so no images are shown here.</li>
        <li>Design review checklist: Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;

  const select = app.querySelector<HTMLSelectElement>("#case")!;
  const count = app.querySelector<HTMLElement>("#case-count")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  let shown: Case[] = [];

  const showCase = (c: Case) => {
    current = c;
    select.value = String(c.id);
    app.querySelector("#case-plate")!.innerHTML = plate(c, "case-plate-title");
    app.querySelector("#case-table")!.innerHTML = squareTable(c);
    app.querySelector("#compare")!.textContent = compareText(c);
    writePrefs(PREFS_KEY, { filter, caseId: c.id });
  };
  const applyFilter = () => {
    shown = cases.filter(tests[filter]);
    app.querySelectorAll<HTMLButtonElement>("[data-filter]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.filter === filter)));
    select.innerHTML = shown.map((c) => `<option value="${c.id}">${c.id}</option>`).join("");
    count.textContent = `${shown.length} of ${cases.length} images shown`;
    showCase(shown.includes(current) ? current : shown[0]);
  };
  app.querySelectorAll<HTMLButtonElement>("[data-filter]").forEach((b) => b.addEventListener("click", () => { filter = b.dataset.filter as Filter; applyFilter(); }));
  select.addEventListener("change", () => { const c = byId.get(Number(select.value)); if (c) showCase(c); });

  const playback = new Playback(5, 1600, (i) => { if (shown[i]) showCase(shown[i]); }, (s) => { playState.textContent = s; });
  if (reducedMotion.matches) { playBtn.hidden = true; pauseBtn.hidden = true; playState.textContent = "Walk-through off: reduced motion is on. Use the image list."; }
  playBtn.addEventListener("click", () => playback.play());
  pauseBtn.addEventListener("click", () => playback.pause());

  app.querySelector("#export")!.addEventListener("click", () => {
    const c = current;
    downloadJson(`iem-seed-case-${c.id}.json`, {
      kind: "iem seed-square case card", case_id: c.id, source: data.cases_source, source_sha256: data.cases_source_sha256,
      squares: c.squares, rule_pick: c.pick, iou_best: c.best, fixed_side: "78",
      selection_minus_fixed_iou: c.squares[c.pick].iou - c.squares["78"].iou,
    }, data, ["C1", "C5", "C6"]);
  });
  applyFilter();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases) || data.cases.length === 0) throw new Error("no cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
