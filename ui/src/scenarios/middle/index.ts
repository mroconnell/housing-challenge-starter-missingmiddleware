// The middle housing reform (2–6 homes per lot): screens over the bundle written by scripts/build_middle_bundle.py.
// The browser only selects, sums and formats bundle values.
import { ALL_HOUSING_BASELINE_2027_2031, num, rangeCardHTML, sideLinesHTML, type Range90, type SideLine } from "../../range";
import { esc, int } from "../../format";
import { loadWiHomes, renderSummary, type SummaryInput, type WiHomes } from "../../summary";
import { inOutCardHTML } from "../../inout";
import { howSureChartsHTML, type InputRow, type OtherRow } from "../../tornado";
import { twoTestsHTML, type Check } from "../../checks";
import type { MountedReform, ReformEntry, ReformModule, Route, ShellEnv } from "../types";
import { assumptionLine, yearLabel } from "../../years";
import { renderMiddleBrief } from "./brief";

/** The modeled law, shown on Why and in the Summary's policy box. */
/** "The policy" on the middle housing Summary: the owner's text, word for word (2026-11-11 20:23). */
export const MIDDLE_POLICY_TEXT = "Allowing 2–6 homes, up to three stories, on parcels now limited to one single-family home. Setbacks and lot coverage are assumed not to block them.";
export const MIDDLE_LAW_TEXT = "From 1 January of Year 1 (illustrative), any lot now limited to one home could have 2–6 homes, up to 3 stories, without special approval. Setbacks and lot coverage are assumed not to block them.";

// ---- bundle types --------------------------------------------------------------------------
interface Range { lower: number; central: number; upper: number }
interface YearRange extends Range { year: number }
interface Side extends Range { id: string; label: string; caveat: string; by_year: YearRange[] }
interface Extra extends Range { id: string; label: string; info: string; share_band_central?: { low: number; high: number; portland_check: number } }
interface Statewide {
  headline: string;
  core: Range & { label: string; by_year: YearRange[]; split: Record<"2_unit" | "3_4_unit", Range>; rate_per_1000_sf_homes: Range };
  timing: { label: string; toggle_off_label: string; flat: Range; note: string };
  side_measures: Side[]; extra_lines: Extra[];
  range90: Range90; range90_flat: Range90; side_lines: SideLine[]; baseline_by_year: { central: number[]; low: number[]; high: number[] };
  /** Current law for this reform's own unit: homes in 2–4 unit buildings (2-unit plus 3–4 unit), shared baseline v4. */
  baseline_2_4_by_year: { central: number[]; low: number[]; high: number[] };
  evidence_scope: Scope;
  baseline: { version: string; total: number; low_total: number; high_total: number };
}
interface Scope { in: { name: string; kind: string; area: string; role: string; note?: string }[]; out: { name: string; kind: string; reason: string }[]; source: string }
interface Area extends Range { area_id: string; name: string; sf_homes: number }
interface HowSure { bars: { id: string; label: string; chart?: string; central?: number; low?: number; high?: number; note?: string }[]; notes: string[]; checks?: Check[] }
interface Why { evidence: { label: string; url: string }[]; cannot_tell: string[] }
interface Manifest { run_id: string; outcome: { short: string; rate_units: string }; dates: { last_observed_year: number }; repo_url: string }
export interface MiddleBundle { manifest: Manifest; statewide: Statewide; areas: Area[]; howsure: HowSure; why: Why; homes: WiHomes }

async function load(entry: ReformEntry): Promise<MiddleBundle> {
  const root = `${import.meta.env.BASE_URL}${entry.bundle_root}`;
  const get = async (p: string) => { const r = await fetch(p); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
  const { run_id } = await get(`${root}latest.json`);
  const dir = `${root}${run_id}/`;
  const [[manifest, statewide, areas, howsure, why], homes] = await Promise.all([Promise.all(
    ["manifest", "statewide", "areas", "howsure", "why"].map((f) => get(`${dir}${f}.json`))), loadWiHomes()]);
  return { manifest, statewide, areas, howsure, why, homes };
}

// ---- helpers ----------------------------------------------------------------------------------

// The same tabs, in the same order, for every reform (owner, 2026-11-11); middle housing has no pilots yet. Its Brief
// holds the estimate card (owner, 2026-11-12), moved there from the Introduction's ranges table.
const ROUTES: Route[] = [
  { path: "/summary", label: "Summary", n: 1 },
  { path: "/where", label: "Where", n: 2 },
  { path: "/how-sure", label: "How sure", n: 3 },
  { path: "/why", label: "Why", n: 4 },
  { path: "/brief", label: "Brief", n: 5 },
];

// ---- screens --------------------------------------------------------------------------------
/** The anchor of the in/out card on Why; the Summary's "What we modeled" card links here (?section=middle-in-out). */
export // owner 2026-11-11 23:33: shown on How sure (Census counting), not under the Summary chart key
const BUILDING_COUNT_NOTE = "Counts homes by building, as the Census does. A duplex plus a 4-plex on one lot counts as 6 homes here. A single 5- or 6-unit building falls in the Census's 5+ group, so it shows only in the 'Adding 5 and 6 unit buildings' line.";
const MIDDLE_IN_OUT_ID = "middle-in-out";

/** Words after each side line's value in the Summary's chart key (owner, 2026-11-11 20:41). */
const SIDE_NOTES: Record<string, string> = {
  "1_4": "(adds 1-unit homes such as split-lot homes and townhouses. Too noisy to include in projected range because Census mixes them with ordinary single-family homes.)",
  "1_6": "(the 1–4 unit figure plus our estimate for 5 and 6 unit buildings. Too noisy to include in projected range because Census mixes 5 and 6 unit projects with all 5+ unit projects.)",
};

/** The Summary: the shared component. Current law is homes in 2–4 unit buildings, the same unit as the range (owner,
 *  2026-11-11 20:41). The all-building-sizes line is left off the Summary; it stays on How sure. */
function summaryInput(b: MiddleBundle, env: ShellEnv): SummaryInput {
  const s = b.statewide;
  return {
    id: "middle", title: "Missing middle housing", law: "allows 2–6 homes on every lot now limited to one home", modeled: [MIDDLE_LAW_TEXT],
    // owner, 2026-11-11 20:23: the ADU Summary pattern (policy beside the estimate; modeled + benchmark under the chart)
    policy: MIDDLE_POLICY_TEXT, sentence: false, policyBeside: true, unit: "homes in 2–4 unit buildings", chartName: "Homes in 2–4 unit buildings",
    range: s.range90, rangeFlat: s.range90_flat, sideLines: s.side_lines.filter((l) => l.where === "chart" && l.id !== "all"), sideNotes: SIDE_NOTES,
    scopeLink: { href: env.link(`/why?section=${MIDDLE_IN_OUT_ID}`), label: "Why → In and out of the model", text: "For the full list of states and places included in or excluded from the model, see" },
    base: s.baseline_2_4_by_year, baseName: "homes in 2–4 unit buildings without the reform", homes: b.homes,
  };
}

/** "In and out of the model" on Why: the bundle's evidence_scope (reference/middle_in_out.csv), laid out as ADU's. */
function inOutHTML(sc: Scope): string {
  const item = (x: Scope["in"][number]) => ({ name: x.name, text: `${x.area}; ${x.role}`, note: x.note });
  const test = sc.in.filter((x) => x.role === "test only");
  const states = sc.in.filter((x) => x.role !== "test only" && x.kind === "state");
  const comp = sc.in.filter((x) => x.role !== "test only" && x.kind !== "state");
  return inOutCardHTML({
    id: MIDDLE_IN_OUT_ID,
    intro: `Where the measured effect comes from (${sc.in.length} entries), and the places we looked at but left out (${sc.out.length}).`,
    groups: [{ heading: `In the model: ${states.length} law states`, testid: "in-states", items: states.map(item) },
      { heading: `In the model: ${comp.length} comparison groups`, testid: "in-comparison", items: comp.map(item) },
      { heading: `Used only to test the result: ${test.length}`, testid: "in-test", items: test.map(item) }],
    outHeading: `Left out: ${sc.out.length}`, out: sc.out.map((x) => ({ name: x.name, text: x.reason })),
    source: sc.source,
  });
}

/** The former Statewide comparison, now How sure's Details: the range card, both timings, the yearly table and the side lines. */
function details(b: MiddleBundle): string {
  const s = b.statewide, R = s.range90, F = s.range90_flat;
  const chartLines = s.side_lines.filter((l) => l.where === "chart");
  const row = (y: { year: number; low: number; high: number }) => `<td class="num">${num(Math.min(y.low, y.high))}</td><td class="num">${num(Math.max(y.low, y.high))}</td>`;
  return `
  <h2 class="section-h" id="h-details" data-testid="details">Details</h2>
  <p data-testid="mid-headline">${esc(s.headline)}</p>
  ${rangeCardHTML({ title: "Homes in 2–4 unit buildings, Years 1–5", range: R, baselineTotal: ALL_HOUSING_BASELINE_2027_2031, testid: "range-card", headingLevel: 3 })}
  <section class="card" aria-labelledby="h-mid-timing"><h3 id="h-mid-timing">Timing</h3>
    <p>${esc(s.timing.label)}: ${num(R.low)} to ${num(R.high)}. ${esc(s.timing.toggle_off_label)}: <span data-testid="flat-range">${num(F.low)} to ${num(F.high)}</span> extra homes in 2–4 unit buildings over Years 1–5 (projected range).</p>
    <p class="small muted">${esc(s.timing.note)}</p></section>
  <section class="card" aria-labelledby="h-mid-years"><h3 id="h-mid-years">Extra 2–4 unit homes each year</h3>
    <div class="table-wrap"><table class="data" data-testid="compare-table"><caption>Extra homes in 2–4 unit buildings by year, projected range, with each timing</caption>
      <thead><tr><th scope="col">Year</th><th scope="col" class="num">${esc(s.timing.label)}: low end</th><th scope="col" class="num">${esc(s.timing.label)}: high end</th><th scope="col" class="num">${esc(s.timing.toggle_off_label)}: low end</th><th scope="col" class="num">${esc(s.timing.toggle_off_label)}: high end</th></tr></thead>
      <tbody>${R.years.map((y, i) => `<tr><th scope="row">${yearLabel(y.year)}</th>${row(y)}${row(F.years[i])}</tr>`).join("")}
      <tr><th scope="row">Years 1–5</th><td class="num" data-testid="table-range-low">${num(R.low)}</td><td class="num" data-testid="table-range-high">${num(R.high)}</td><td class="num">${num(F.low)}</td><td class="num">${num(F.high)}</td></tr></tbody></table></div>
    <p class="small muted">${esc(R.years_method ?? "")} Yearly rows may not add exactly to the totals because of rounding.</p></section>
  <section class="card" aria-labelledby="h-mid-side"><h3 id="h-mid-side">Comparison scenarios</h3>${sideLinesHTML(chartLines, "extra homes, Years 1–5", "side-lines", "All but the last are drawn on the Summary chart; the all-building-sizes scenario is far above its scale. None changes the projected range.")}</section>`;
}

function where(b: MiddleBundle, main: HTMLElement): void {
  const top = [...b.areas].sort((a, c) => c.sf_homes - a.sf_homes).slice(0, 25);
  main.innerHTML = `
  <h1>Where the extra homes would be</h1>
  <p class="lede">Every place gets the same measured rate per single-family home, so each place's range is the statewide projected range times its share of Wisconsin's single-family homes. Nothing here is measured place by place.</p>
  <section class="card"><h2>25 places with the most single-family homes</h2><div class="table-wrap"><table class="data">
    <caption class="sr-only">Extra 2–4 unit homes, Years 1–5, projected range, by place</caption>
    <thead><tr><th scope="col">Place</th><th scope="col" class="num">Single-family homes</th><th scope="col" class="num">Low end</th><th scope="col" class="num">High end</th></tr></thead>
    <tbody>${top.map((a) => `<tr><th scope="row">${esc(a.name)}</th><td class="num">${int(a.sf_homes)}</td><td class="num">${num(a.lower)}</td><td class="num">${num(a.upper)}</td></tr>`).join("")}</tbody></table></div>
    <p class="small muted">${b.areas.length.toLocaleString("en-US")} places in all. Single-family homes from ACS 2020–2024 (detached and attached).</p></section>`;
}

/** Middle housing's what-ifs split for How sure's two charts (docs/shared/HOWSURE_TORNADO_CLASSIFICATION.md). The
 *  range is built on the four-state result (core central), so that is the pivot. Inputs: the timing (measured slow
 *  start or the same effect every year) and every bar the bundle marks `"chart": "Inputs"` (comparison matching,
 *  Oregon's before years, filled-in counts, leave one state out, 2027 share); a bar with its own low and high gives
 *  both settings. The rest change what is counted (add-ons, 5–6 unit buildings, a stronger law) or how the result is
 *  converted; they are other ways, the first three flagged as ambiguous. */
const isMidInput = (x: { id: string; chart?: string }) => x.id === "flat_timing" || x.chart === "Inputs";
const MID_FLAG: Record<string, string> = {
  townhouses: "Counts more kinds of homes than the range does.",
  five_six: "Counts 5–6 unit buildings, which the range leaves out.",
  stronger: "A stronger law than the one measured; counts 5–6 unit buildings.",
};
export function middleWhatIfs(b: MiddleBundle): { inputs: InputRow[]; others: OtherRow[]; pivot: number } {
  const pivot = b.statewide.core.central;
  const inputs: InputRow[] = b.howsure.bars.filter(isMidInput)
    .map((x) => ({ ids: [x.id], label: x.id === "flat_timing" ? "Timing: measured slow start, or the same effect every year" : x.label, note: x.note,
      settings: x.central !== undefined
        ? [{ name: x.id === "flat_timing" ? "same effect every year" : "with this change", value: x.central }]
        : [{ name: "lowest reading", value: x.low! }, { name: "highest reading", value: x.high! }] }));
  const others: OtherRow[] = b.howsure.bars.filter((x) => !isMidInput(x))
    .map((x) => ({ id: x.id, label: x.label, value: x.central, low: x.low, high: x.high, note: [MID_FLAG[x.id], x.note].filter(Boolean).join(" ") || undefined }))
    .sort((a, z) => (z.value ?? z.high!) - (a.value ?? a.high!));
  return { inputs, others, pivot };
}

function howSure(b: MiddleBundle, main: HTMLElement): void {
  const s = b.statewide, R = s.range90;
  const hs = s.side_lines.filter((l) => l.where === "howsure");
  const w = middleWhatIfs(b);
  main.innerHTML = `
  <h1>How sure we are</h1>
  <p class="lede">Projected range (90%) for 2–4 unit homes: ${num(R.low)} to ${num(R.high)} extra homes over Years 1–5. ${esc(R.coverage)}</p>
  ${howSureChartsHTML({ prefix: "mid", unit: "Extra homes in 2–4 unit buildings, Years 1–5", range: R,
    pivot: w.pivot, pivotName: "as used (measured slow start)", pivotLabel: `The number the projected range is built on: ${num(w.pivot)} (the four-state result)`,
    inputs: w.inputs, others: w.others })}
  ${twoTestsHTML("mid", b.howsure.checks, [{ id: "fake_law", text: "We ran the same comparison on sets of states that passed no law. The projected range is built from the spread of those fakes.", range: { low: R.low, high: R.high, unit: "extra homes in 2–4 unit buildings, Years 1–5" } }])}
  <section class="card"><h2>Possibilities beyond what was measured</h2>${sideLinesHTML(hs, "extra homes, Years 1–5", "howsure-lines")}</section>
  <section class="card"><h2>Notes</h2><ul class="plain"><li data-testid="building-count-note">${esc(BUILDING_COUNT_NOTE)}</li>${b.howsure.notes.map((n) => `<li>${esc(n)}</li>`).join("")}</ul></section>
  ${details(b)}`;
}

function why(b: MiddleBundle, main: HTMLElement): void {
  main.innerHTML = `
  <h1>Why these numbers</h1>
  <p class="law" data-testid="law-text"><strong>The law.</strong> ${esc(MIDDLE_LAW_TEXT)}</p>
  <section class="card"><h2>How it works</h2><p>Four states (Oregon, California, Maine and Vermont) passed laws allowing 2–4 homes on single-family lots. We compared their permits for 2–4 unit buildings, per 1,000 single-family homes, with similar places in the same regions, before and after each law. That gap is applied to Wisconsin.</p></section>
  ${inOutHTML(b.statewide.evidence_scope)}
  <section class="card"><h2>What it cannot tell you</h2><ul class="plain">${b.why.cannot_tell.map((c) => `<li>${esc(c)}</li>`).join("")}</ul></section>
  <section class="card"><h2>Evidence</h2><ul class="plain">${b.why.evidence.map((d) => `<li><a href="${esc(d.url)}" target="_blank" rel="noopener">${esc(d.label)}<span class="sr-only"> (opens GitHub in a new tab)</span> ↗</a></li>`).join("")}</ul></section>`;
}

/** The Brief (Ryan, 2026-12-16): one printed page laid out as the ADU Brief; see ./brief.ts. */
function brief(b: MiddleBundle, main: HTMLElement): void {
  const s = b.statewide, ho = b.howsure.checks?.find((c) => c.id === "holdout") as { inside?: { count: number; total: number } } | undefined;
  renderMiddleBrief({ policy: MIDDLE_POLICY_TEXT, runId: b.manifest.run_id, repoUrl: b.manifest.repo_url,
    range: { low: s.range90.low, high: s.range90.high }, central: s.core.central,
    sfHomes: b.areas.reduce((t, a) => t + a.sf_homes, 0),
    base24Total: s.baseline_2_4_by_year.central.reduce((t, v) => t + v, 0), holdout: ho?.inside }, main);
}

// ---- module -----------------------------------------------------------------------------------
function mount(env: ShellEnv, data: unknown): MountedReform {
  const b = data as MiddleBundle;
  const m = b.manifest;
  return {
    routes: ROUTES,
    defaultPath: "/summary",
    titleSuffix: "Wisconsin middle housing law",
    statusStrip: `<span>Run <code data-testid="run-id">${esc(m.run_id)}</code></span><span>Last observed year ${m.dates.last_observed_year}</span><span>Forecast Years 1–5</span><span data-testid="assumption-line">${esc(assumptionLine())}</span>`,
    footer: `<p><strong>Outcome:</strong> ${esc(m.outcome.short)}</p>
      <p class="pill-key"><span class="pill pill-observed">Observed</span> counted in a published source. <span class="pill pill-calculated">Calculated</span> computed from observed inputs and stated rules. <span class="pill pill-assumed">Assumed</span> a judgment where no data decide it.</p>
      <p class="muted">Run <code>${esc(m.run_id)}</code> · <a href="${esc(m.repo_url)}" target="_blank" rel="noopener">Source code and documentation<span class="sr-only"> (opens GitHub in a new tab)</span> ↗</a> · Apache-2.0</p>`,
    extra: "",
    bind() { /* nothing to bind */ },
    render(path: string, params: URLSearchParams, main: HTMLElement) {
      if (path.startsWith("/where")) where(b, main);
      else if (path.startsWith("/how-sure")) howSure(b, main);
      else if (path.startsWith("/why")) why(b, main);
      else if (path.startsWith("/brief")) brief(b, main);
      else renderSummary(main, summaryInput(b, env), env, params);
    },
  };
}

export const middleReform: ReformModule = { load, mount };
