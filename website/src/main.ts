import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Case { id: string; row: string; arm: "t1" | "t2"; payload: string; predicted: boolean; detected: boolean; exception: string | null; rerun_same: boolean }
interface BaselineCase { case: string; expected_detected: boolean; detected: boolean; exception: string | null; rerun_same: boolean }
interface Data extends StudyData { cases: Case[]; baseline: BaselineCase[]; cells: Record<string, { detected: number; n: number; predicted: boolean }> }
interface Prefs { row: string; payload: string; arm: "t1" | "t2" }

const ROWS: [string, string][] = [
  ["row1_under_threshold", "Row 1: fewer keys than the threshold"],
  ["row2_fake_check", "Row 2: fake-check"],
  ["row3_unintended_retention", "Row 3: unintended retention"],
  ["row4_product_modification", "Row 4: product modification"],
  ["row5_layout_key", "Row 5: compromised layout key"],
];
const PAYLOADS: [string, string][] = [["byte", "one operator changed"], ["append", "one extra line"], ["empty", "zero-byte file"]];
const BASELINE_NAMES: Record<string, string> = {
  clean: "Clean chain", interposition: "Interposition", counterfeit: "Counterfeit product",
  missing_step: "Missing step", reordered: "Reordered steps", unauthorized_signer: "Unlisted signer",
};
const PREFS_KEY = "study057-bench";
const SAVED: Prefs = { row: "row4_product_modification", payload: "byte", arm: "t2" };
const CLAIMS_FOR_EXPORT = ["C1", "C2", "C3", "C5", "C6", "C7"];
const WALK = [
  { step: "layout", text: "Layout: the verifier checks the owner's signature on the layout." },
  { step: "links", text: "Links: it loads, for each step, the links signed by keys the layout lists. A missing link raises LinkNotFoundError." },
  { step: "threshold", text: "Threshold: at threshold 2 the build links must agree on materials and products. Disagreement raises ThresholdVerificationError." },
  { step: "rules", text: "Rules and inspection: artifact rules run across the steps and the client inspection. A broken rule raises RuleVerificationError." },
  { step: "verdict", text: "Verdict: any exception means the case is detected; none means the chain was accepted." },
];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const rowName = (r: string) => ROWS.find(([k]) => k === r)?.[1] ?? r;
const payloadName = (p: string) => PAYLOADS.find(([k]) => k === p)?.[1] ?? p;
const armName = (a: string) => (a === "t1" ? "threshold 1" : "threshold 2");

let data: Data;
let prefs: Prefs = SAVED;
let walkStep = -1;
let playback: Playback | undefined;

function findCase(p: Prefs, arm = p.arm): Case {
  return data.cases.find((c) => c.row === p.row && c.payload === p.payload && c.arm === arm)!;
}

function stub(x: number, y: number, label: string, attacker: boolean): string {
  return `<g class="stub${attacker ? " attacker" : ""}"><rect x="${x}" y="${y}" width="128" height="30" rx="3"/><text x="${x + 64}" y="${y + 20}" text-anchor="middle">${esc(label)}</text></g>`;
}

function chainSvg(c: Case, idPrefix: string): string {
  const attacked = c.row === "row2_fake_check" ? "test" : "build";
  const steps = c.row === "row2_fake_check" ? ["tag", "build", "test", "package", "inspection"] : ["tag", "build", "package", "inspection"];
  const w = 150, gap = 18, x0 = 10, y0 = 70, width = x0 * 2 + steps.length * w + (steps.length - 1) * gap;
  const lit = walkStep >= 0 ? WALK[walkStep].step : "";
  const layoutLabel = c.row === "row5_layout_key" ? "layout re-signed by the attacker's copy of the owner key" : "layout signed by the owner key";
  let body = `<g class="layout${lit === "layout" ? " lit" : ""}"><rect x="${x0}" y="10" width="${width - x0 * 2}" height="34" rx="3"/><text x="${width / 2}" y="32" text-anchor="middle">${esc(layoutLabel)}</text></g>`;
  body += `<line class="spine" x1="${x0 + w / 2}" y1="${y0 + 22}" x2="${width - x0 - w / 2}" y2="${y0 + 22}"/>`;
  steps.forEach((s, i) => {
    const x = x0 + i * (w + gap);
    const isAttacked = s === attacked;
    const litStep = (lit === "links") || (lit === "threshold" && isAttacked) || (lit === "rules" && s === "inspection");
    body += `<g class="step${isAttacked ? " attacked" : ""}${litStep ? " lit" : ""}"><rect x="${x}" y="${y0}" width="${w}" height="44" rx="3"/><text x="${x + w / 2}" y="${y0 + 28}" text-anchor="middle">${s}</text></g>`;
    if (isAttacked) {
      const sx = x + (w - 128) / 2;
      if (c.arm === "t2") {
        body += stub(sx, y0 + 56, "honest link", false);
        body += stub(sx, y0 + 92, "attacker link", true);
      } else {
        body += stub(sx, y0 + 56, c.row === "row1_under_threshold" ? "attacker, unlisted key" : "attacker link", true);
      }
    }
  });
  const verdict = c.detected ? "rejected" : "accepted";
  const detail = c.detected ? c.exception ?? "" : "attack missed";
  const sy = 196;
  body += `<g class="stamp${c.detected ? "" : " missed"}${lit === "verdict" ? " lit" : ""}" transform="rotate(-3 ${width - 150} ${sy + 22})"><rect x="${width - 290}" y="${sy}" width="280" height="50" rx="2"/><text x="${width - 150}" y="${sy + 21}" text-anchor="middle" class="stamp-word">${verdict}</text><text x="${width - 150}" y="${sy + 40}" text-anchor="middle" class="stamp-detail">${esc(detail)}</text></g>`;
  const title = `${rowName(c.row)}, payload ${payloadName(c.payload)}, ${armName(c.arm)}: ${c.detected ? `rejected with ${c.exception}` : "accepted, attack missed"}`;
  return `<div class="scroll-region chain-region" role="region" aria-label="${idPrefix === "saved" ? "Saved case chain drawing" : "Bench chain drawing"}" tabindex="0"><svg class="chain" viewBox="0 0 ${width} 260" role="img" aria-labelledby="${idPrefix}-t"><title id="${idPrefix}-t">${esc(title)}</title>${body}</svg></div>`;
}

function verdictText(c: Case): string {
  return c.detected ? `Detected: ${c.exception}` : "Missed: verification passed";
}

function renderBench(): void {
  const c = findCase(prefs);
  const other = findCase(prefs, prefs.arm === "t1" ? "t2" : "t1");
  $("#bench-chain").innerHTML = chainSvg(c, "bench");
  document.querySelectorAll<HTMLButtonElement>("[data-arm]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.arm === prefs.arm)));
  document.querySelectorAll<HTMLInputElement>("input[name=row]").forEach((i) => (i.checked = i.value === prefs.row));
  document.querySelectorAll<HTMLInputElement>("input[name=payload]").forEach((i) => (i.checked = i.value === prefs.payload));
  $("#evidence").innerHTML = [
    ["Case", `<code>${esc(c.id)}</code>`],
    ["Row", esc(rowName(c.row))],
    ["Payload", esc(payloadName(c.payload))],
    ["Build-step threshold", esc(armName(c.arm))],
    ["Sealed prediction", c.predicted ? "detected" : "missed"],
    ["Result", `<span id="result">${esc(verdictText(c))}</span>`],
    ["Clean rerun", c.rerun_same ? "same flag and exception class" : "differs"],
  ].map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("");
  const pair = [findCase(prefs, "t1"), findCase(prefs, "t2")];
  const changed = pair[0].detected !== pair[1].detected;
  $("#compare").innerHTML = pair.map((p) => `<div class="cmp${p.arm === prefs.arm ? " current" : ""}"><p class="cmp-arm">${armName(p.arm)}</p><p class="cmp-verdict">${esc(verdictText(p))}</p></div>`).join("")
    + `<p class="cmp-note" id="compare-note">${changed ? "The threshold changed the outcome for this case." : `The same outcome at both thresholds${other.detected ? "" : "; the threshold check does not see this attack"}.`}</p>`;
  writePrefs(PREFS_KEY, prefs);
}

function setWalk(i: number): void {
  walkStep = i;
  if (!reducedMotion.matches) $("#walk-caption").textContent = i >= 0 ? WALK[i].text : "";
  $("#bench-chain").innerHTML = chainSvg(findCase(prefs), "bench");
}

function renderStatic(): void {
  $("#saved-chain").innerHTML = chainSvg(findCase(SAVED), "saved");
  $("#row-list").innerHTML = ROWS.map(([k, v]) => `<label><input type="radio" name="row" value="${k}" data-row="${k}"> ${esc(v)}</label>`).join("");
  $("#payload-list").innerHTML = PAYLOADS.map(([k, v]) => `<label><input type="radio" name="payload" value="${k}" data-payload="${k}"> ${esc(v)}</label>`).join("");
  $("#baseline-table").innerHTML = `<div class="scroll-region" role="region" aria-label="Section 5.1 cases" tabindex="0"><table class="sheet-table"><caption>Section 5.1 cases, threshold 1, no key stolen</caption><thead><tr><th scope="col">Case</th><th scope="col">Paper expects</th><th scope="col">Result</th></tr></thead><tbody>`
    + data.baseline.map((b) => `<tr><th scope="row">${esc(BASELINE_NAMES[b.case] ?? b.case)}</th><td>${b.expected_detected ? "rejected" : "accepted"}</td><td>${b.detected ? `rejected, <code>${esc(b.exception ?? "")}</code>` : "accepted"}</td></tr>`).join("")
    + `</tbody></table></div>`;
  const cell = (row: string, arm: string) => {
    const v = data.cells[`${row}|${arm}`];
    const marks = data.cases.filter((c) => c.row === row && c.arm === arm).map((c) => `<span class="mark${c.detected ? " on" : ""}" aria-hidden="true"></span>`).join("");
    return `<td class="${arm}"><span class="marks">${marks}</span> <span class="count">${v.detected} of ${v.n}</span></td>`;
  };
  $("#cell-chart").innerHTML = `<caption>Detected out of 3 payloads, per row and threshold</caption><thead><tr><th scope="col">Table 1 row</th><th scope="col">Threshold 1</th><th scope="col">Threshold 2</th></tr></thead><tbody>`
    + ROWS.map(([k, v]) => `<tr><th scope="row">${esc(v)}</th>${cell(k, "t1")}${cell(k, "t2")}</tr>`).join("") + `</tbody>`;
  $("#claim-list").innerHTML = data.claims.map((c) => `<li><code>${esc(c.id)}</code> ${esc(c.text)}</li>`).join("");
}

function wire(): void {
  $("#row-list").addEventListener("change", (e) => { prefs = { ...prefs, row: (e.target as HTMLInputElement).value }; playback?.reset(); setWalk(-1); renderBench(); });
  $("#payload-list").addEventListener("change", (e) => { prefs = { ...prefs, payload: (e.target as HTMLInputElement).value }; playback?.reset(); setWalk(-1); renderBench(); });
  document.querySelectorAll<HTMLButtonElement>("[data-arm]").forEach((b) => b.addEventListener("click", () => { prefs = { ...prefs, arm: b.dataset.arm as "t1" | "t2" }; renderBench(); setWalk(walkStep); }));
  $("#open-saved").addEventListener("click", () => { prefs = { ...SAVED }; renderBench(); });
  const state = $("#playstate");
  playback = new Playback(WALK.length, 900, setWalk, (s) => { state.textContent = s; });
  $("#play").addEventListener("click", () => { if (walkStep >= WALK.length - 1) playback!.reset(); playback!.play(); });
  $("#pause").addEventListener("click", () => playback!.pause());
  const applyMotion = () => {
    const reduce = reducedMotion.matches;
    $("#play").hidden = reduce;
    $("#pause").hidden = reduce;
    state.hidden = reduce;
    $("#walk-caption").innerHTML = reduce ? `<ol class="walk-all">${WALK.map((w) => `<li>${esc(w.text)}</li>`).join("")}</ol>` : "";
  };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();
  $("#export").addEventListener("click", () => {
    const pair = [findCase(prefs, "t1"), findCase(prefs, "t2")].map(({ id, row, arm, payload, predicted, detected, exception }) => ({ id, row, arm, payload, predicted, detected, exception }));
    downloadJson(`in-toto-case-${prefs.row}-${prefs.payload}.json`, { cases: pair, source: "results/extension/progress.jsonl (actual local execution)" }, data, CLAIMS_FOR_EXPORT);
  });
}

let wired = false;
function render(d: StudyData): void {
  data = d as Data;
  if (!Array.isArray(data.cases) || data.cases.length === 0 || !data.cells) throw new Error("unexpected data shape");
  const saved = readPrefs<Prefs>(PREFS_KEY, SAVED);
  const valid = ROWS.some(([k]) => k === saved.row) && PAYLOADS.some(([k]) => k === saved.payload) && (saved.arm === "t1" || saved.arm === "t2");
  prefs = valid ? saved : { ...SAVED };
  renderStatic();
  if (!wired) { wire(); wired = true; }
  renderBench();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
