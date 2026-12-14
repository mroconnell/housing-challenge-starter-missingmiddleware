// How sure's two tests, side by side, for every reform (owner, 2026-12-14; wording in
// docs/shared/HOWSURE_TWO_TESTS_WORDING.md). Each bundle carries them as `checks` (shape from middle housing's
// howsure.json): one hold-out check ("holdout") and one fake-places check ("fake_law", "fake_stops" or "fake_place").
// A bundle built before `checks` existed passes a fallback made from its own range instead (middle housing until PR 40).
import { esc, int } from "./format";
import { num } from "./range";

/** A number from a bundle, or a placeholder string such as "{{TOD_HOLDOUT_RMS_MISS}}" while it is being computed. */
type Val = number | string;
/** low and high: a 90% range around the held-out prediction; inside: whether the actual lands in it. */
export interface CheckRow { state?: string; place?: string; actual: Val; predicted: Val; miss: Val; low?: Val; high?: Val; inside?: boolean | string }
export interface Check {
  id: string;
  title?: string;
  text?: string;
  /** ADU's wording for an unavailable test; read as the text */
  reason?: string;
  /** false: the test cannot be run for this reform (text says why). */
  available?: boolean;
  /** true: the numbers are placeholders still being computed. */
  pending?: boolean;
  range?: { low: Val; high: Val; unit: string };
  rms_miss?: Val;
  /** how many held-out places land inside their 90% range, of how many */
  inside?: { count: Val; total: Val };
  /** unit of actual, predicted, the miss and rms_miss (Wisconsin terms) */
  unit?: string;
  rows?: CheckRow[];
  source?: string;
}

/** One name per test across reforms; per-reform names for the fake-places test. */
const HOLDOUT = "Hold Out Prediction";
const FAKE = "Fake places";
const FAKE_TITLE: Record<string, string> = { fake_law: "Fake laws", fake_stops: "Fake stops", fake_place: "Fake places" };
const WHAT: Record<"holdout" | "fake", string> = {
  holdout: "What it checks: we hide one place that had the law, predict its result from the others, and compare. A pass means the misses are small next to the projected range.",
  fake: "What it checks: we run the same comparison on places that got no reform, as if they had. A pass means the real result stands out from the fakes, so it is unlikely to be chance.",
};

/** One sign across reforms: actual minus predicted, whatever sign a bundle stores (ADU's draft stores the reverse). */
const missOf = (r: CheckRow): Val => (typeof r.miss === "number" && typeof r.actual === "number" && typeof r.predicted === "number"
  && Math.sign(r.miss) === -Math.sign(r.actual - r.predicted) ? -r.miss : r.miss);
const isFake = (c: Check) => c.id.startsWith("fake_");
const fmt = (v: Val, signed = false) => (typeof v === "string" ? esc(v) : signed && v > 0 ? `+${int(v)}` : num(v));

/** A Wisconsin-terms note, unless the unit already names Wisconsin. */
const wi = (unit: string) => (/Wisconsin/.test(unit) ? "" : ", in Wisconsin terms");

/** One test's panel, and its per-place table (drawn full width under the two panels). */
function panel(prefix: string, c: Check, kind: "holdout" | "fake"): { html: string; table: string } {
  // a bundle's own (approved) title wins; otherwise the shared name
  const title = c.title ?? (kind === "holdout" ? HOLDOUT : FAKE_TITLE[c.id] ?? FAKE);
  const off = c.available === false;
  const head = `<p class="two-test-kind">${kind === "holdout" ? "Test 1 of 2" : `Test 2 of 2: ${FAKE.toLowerCase()}`}</p>
    <h3 id="${prefix}-check-${kind}-h">${esc(title)}${off ? ` <span class="two-test-flag">Not possible</span>` : ""}${c.pending ? ` <span class="two-test-flag">Numbers pending</span>` : ""}</h3>`;
  if (off) return { table: "", html: `<section class="two-test two-test-off" data-testid="${prefix}-check-${kind}" data-check="${esc(c.id)}" aria-labelledby="${prefix}-check-${kind}-h">${head}
    <p class="small">${esc(WHAT[kind])}</p><p data-testid="${prefix}-check-${kind}-text">${esc(c.text ?? c.reason ?? "")}</p></section>` };
  const rangeLine = c.range ? `<p class="two-test-num" data-testid="${prefix}-check-${kind}-range"><strong>${fmt(c.range.low)} to ${fmt(c.range.high)}</strong> ${esc(c.range.unit)} (projected range from this test)</p>` : "";
  const rmsLine = c.rms_miss !== undefined ? `<p class="two-test-num" data-testid="${prefix}-check-${kind}-rms">Typical miss (root mean square): <strong>${fmt(c.rms_miss)}</strong> ${esc(c.unit ?? "")}${wi(c.unit ?? "")}</p>` : "";
  const insideLine = c.inside ? `<p class="two-test-num" data-testid="${prefix}-check-${kind}-inside"><strong>${fmt(c.inside.count)} of ${fmt(c.inside.total)}</strong> real places land inside their 90% range</p>` : "";
  const rows = c.rows ?? [];
  const hasRange = rows.some((r) => r.low !== undefined && r.high !== undefined);
  const yesNo = (v: boolean | string | undefined) => (typeof v === "string" ? esc(v) : v === undefined ? "—" : v ? "Yes" : "No");
  const val = (v: Val) => fmt(v);
  const table = rows.length ? `<div class="table-wrap"><table class="data" data-testid="${prefix}-check-${kind}-table"><caption>${esc(title)}, each place held out: ${esc(c.unit ?? "")}${wi(c.unit ?? "")}</caption>
      <thead><tr><th scope="col">Held out</th><th scope="col" class="num">Actual</th><th scope="col" class="num">Predicted from the others</th>${hasRange ? `<th scope="col" class="num">90% range around the prediction</th><th scope="col">Actual inside?</th>` : ""}<th scope="col" class="num">Miss (actual minus predicted)</th></tr></thead>
      <tbody>${rows.map((r) => `<tr><th scope="row">${esc(r.state ?? r.place ?? "")}</th><td class="num">${val(r.actual)}</td><td class="num">${val(r.predicted)}</td>${hasRange ? `<td class="num">${r.low === undefined || r.high === undefined ? "—" : `${val(r.low)} to ${val(r.high)}`}</td><td>${yesNo(r.inside)}</td>` : ""}<td class="num">${fmt(missOf(r), true)}</td></tr>`).join("")}</tbody></table></div>`
    : "";
  return { table, html: `<section class="two-test" data-testid="${prefix}-check-${kind}" data-check="${esc(c.id)}" aria-labelledby="${prefix}-check-${kind}-h">${head}
    <p class="small">${esc(WHAT[kind])}</p>
    <p data-testid="${prefix}-check-${kind}-text">${esc(c.text ?? c.reason ?? "")}</p>${rangeLine}${rmsLine}${insideLine}${c.source ? `<p class="small muted">Source: ${esc(c.source)}</p>` : ""}${table ? `<p class="small">Each place's result is in the table below.</p>` : ""}</section>` };
}

/** The two-tests card. `checks` is the bundle's list; `fallback` is used for any test the bundle does not carry yet. */
export function twoTestsHTML(prefix: string, checks: Check[] | undefined, fallback: Check[]): string {
  const pick = (f: (c: Check) => boolean) => (checks ?? []).find(f) ?? fallback.find(f);
  const ho = pick((c) => c.id === "holdout"), fk = pick(isFake);
  const missing = (kind: "holdout" | "fake"): Check => ({ id: kind === "holdout" ? "holdout" : "fake_place", text: "Not in this bundle yet.", pending: true });
  const a = panel(prefix, ho ?? missing("holdout"), "holdout"), b = panel(prefix, fk ?? missing("fake"), "fake");
  return `<section class="card" data-testid="${prefix}-two-tests" aria-labelledby="${prefix}-two-tests-h">
    <h2 id="${prefix}-two-tests-h">Two tests of the model</h2>
    <p class="muted">Two ways to test the model against real places. Each hides something the model knows and checks whether it still gets it right.</p>
    <div class="two-tests">${a.html}${b.html}</div>${a.table}${b.table}</section>`;
}

