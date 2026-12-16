// The middle housing reform (2–6 homes per lot): screens over the bundle written by scripts/build_middle_bundle.py.
// The browser only selects, sums and formats bundle values.
import { ALL_HOUSING_BASELINE_2027_2031, num, rangeCardHTML, sideLinesHTML, type Range90, type SideLine } from "../../range";
import { esc } from "../../format";
import { loadWiHomes, renderSummary, type SummaryInput, type WiHomes } from "../../summary";
import { inOutCardHTML } from "../../inout";
import { howSureChartsHTML, type InputRow, type OtherRow } from "../../tornado";
import { twoTestsHTML, type Check } from "../../checks";
import type { MountedReform, ReformEntry, ReformModule, Route, ShellEnv } from "../types";
import { assumptionLine, yearLabel } from "../../years";
import { renderMiddleBrief } from "./brief";
import { leaveMiddleWhere, renderMiddleWhere, type WhereData } from "./where";

/** The modeled law, shown on Why and in the Summary's policy box. */
/** "The policy" on the middle housing Summary: the owner's text (2026-11-11 20:23), with the setback wording the owner set
 *  for the Brief on 2026-12-16 ("as long as they do not preclude the extra homes"). */
export const MIDDLE_POLICY_TEXT = "Allowing 2–6 homes, up to three stories, on parcels now limited to one single-family home. Local setback and lot coverage rules still apply, as long as they do not preclude the extra homes.";
export const MIDDLE_LAW_TEXT = "From 1 January of Year 1 (illustrative), any lot now limited to one home could have 2–6 homes, up to 3 stories, without special approval. Local setback and lot coverage rules still apply, as long as they do not preclude the extra homes.";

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
export interface MiddleBundle { manifest: Manifest; statewide: Statewide; areas: Area[]; howsure: HowSure; why: Why; where: WhereData; homes: WiHomes }

async function load(entry: ReformEntry): Promise<MiddleBundle> {
  const root = `${import.meta.env.BASE_URL}${entry.bundle_root}`;
  const get = async (p: string) => { const r = await fetch(p); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
  const { run_id } = await get(`${root}latest.json`);
  const dir = `${root}${run_id}/`;
  const [[manifest, statewide, areas, howsure, why, where], homes] = await Promise.all([Promise.all(
    ["manifest", "statewide", "areas", "howsure", "why", "where"].map((f) => get(`${dir}${f}.json`))), loadWiHomes()]);
  return { manifest, statewide, areas, howsure, why, where, homes };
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

/** Where: the ADU-style map and table (Ryan, 2026-12-16); see ./where.ts. Lines are the projected range by year
 *  (measured slow start) and the four-state result. */
function where(b: MiddleBundle, main: HTMLElement): void {
  const R = b.statewide.range90;
  renderMiddleWhere(b.where, { low: R.years.map((y) => y.low), high: R.years.map((y) => y.high), central: b.statewide.core.by_year.map((y) => y.central) }, main);
}

/** Middle housing's what-ifs split for How sure's two charts (docs/shared/HOWSURE_TORNADO_CLASSIFICATION.md). The
 *  range is built on the four-state result (core central), so that is the pivot. Inputs: the timing (measured slow
 *  start or the same effect every year), every bar the bundle marks `"chart": "Inputs"` (comparison matching, Oregon's
 *  before years, filled-in counts, leave one state out, Year 1 share), and the Years 4–5 fade, summed from the bundle's
 *  yearly central values. A bar with its own low and high gives both settings. The rest change what is counted
 *  (townhouses, 5–6 unit buildings) or how the result is converted; they are other ways.
 *  Labels are what-ifs in plain words, each with a box on hover or focus (owner 2026-12-16, as on ADU). */
const isMidInput = (x: { id: string; chart?: string }) => x.id === "flat_timing" || x.chart === "Inputs";
/** Plain what-if labels (no project words, codes or calendar years); the bundle label is the fallback. */
export const MID_PLAIN_LABEL: Record<string, string> = {
  flat_timing: "No slow start: full effect from Year 1",
  first_year_share: "Use a different Year 1 dip: Oregon's alone, or none",
  leave_one_state: "Leave one law state out",
  census_filled: "Use the Census's filled-in counts for places that did not report",
  oregon_before: "Use 2015–2018, not 2015–2019, as Oregon's years before its law",
  match_nationally: "Keep places with no nearby match, matched with places nationwide",
  fade_4_5: "Let the effect fade in Years 4 and 5",
  townhouses: "Count townhouses, split-lot homes and 5–6 unit buildings too",
  five_six: "Count 5–6 unit buildings too",
  m2_ratio: "Apply the percent rise to Wisconsin's 2–4 unit homes, not the rate per single-family home",
};
/** Names of each setting, for rows with two settings. */
const MID_SETTING: Record<string, [string, string]> = {
  leave_one_state: ["Oregon left out", "California left out"],
  first_year_share: ["Oregon's Year 1 alone", "no Year 1 dip"],
};
/** What each what-if changes, in plain words (shown on hover or focus, and in the table). `y1` is the measured Year 1
 *  share in percent, from the bundle's yearly central values. */
function midExplain(id: string, y1: string): string | undefined {
  const E: Record<string, string> = {
    flat_timing: `In the main model, Year 1 is slow. In the law states, permits dipped in the first year after the law, to about ${y1} of the full effect on average. Years 2–5 get the full effect. Here the full effect starts in Year 1.`,
    first_year_share: `The main model sets Year 1 at about ${y1} of the full effect: the average of Oregon, California and Vermont in their first law year. The low end uses Oregon's first year alone, the deepest dip. The high end uses no dip at all.`,
    leave_one_state: "The main result averages 4 law states. This drops one state at a time and averages the other 3. Leaving Oregon out gives the lowest result, and leaving California out gives the highest. Oregon gained the most, so the result depends a lot on which states are in.",
    census_filled: "Some places do not send the Census a permit report every month, and the Census fills in an estimate for them. The main model uses only the counts that places reported. This case uses the filled-in counts. It failed the fake-years check: it showed a rise before any law passed, so part of it is a trend, not the law.",
    oregon_before: "Oregon passed its law in 2019. The main model uses 2015–2019 as Oregon's years before the law. This case drops 2019, in case builders reacted to the law in the year it passed.",
    match_nationally: "Each law place is compared with places of half to twice its population in the same region, in states with no such law. Some of California's largest cities have no such match, so the main model leaves them out. This case keeps them, matched with places of their size nearby first, then nationwide.",
    fade_4_5: "The main model holds Years 2–5 at the after-law rate seen so far. No law state has a Year 5 yet: Oregon and California have Years 1–4, Vermont Years 1–3 and Maine Years 1–2. This what-if lets the effect fall in Years 4 and 5, to half the full effect or to none. It is a possibility, not a measured result.",
    townhouses: "The Census counts townhouses and homes on split lots as 1-unit homes, and puts 5- and 6-unit buildings in its 5+ group, so the main count leaves them out. Where local records count townhouses, they show 1.5 to 3 times as many middle homes as the Census 2–4 unit count. This row scales the result up for them and adds 5–6 unit buildings. It is an estimate, not measured.",
    five_six: "The law allows up to 6 homes per lot, but the Census puts 5- and 6-unit buildings in its 5+ group, so the main count leaves them out. This row adds our estimate for them. It assumes new small buildings would split between 2–4 and 5–6 units the way past building did in Oregon, California, Maine and Vermont. The line shows the lowest and highest past split. None of the four laws allowed 5–6 homes by right, so this is a possibility, not measured.",
    m2_ratio: "The main model measures the gain as extra homes per 1,000 single-family homes, and multiplies by Wisconsin's single-family homes. This row instead takes the law states' percent rise, about a third, and applies it to the 2–4 unit homes Wisconsin would permit anyway. It also has no slow Year 1, so it is not like-for-like with the main result. We use the rate because the fake law test, which sets the range, measures the rate.",
  };
  return E[id];
}
/** Rows left off the page: the ratio conversion was built on an old baseline and has no slow Year 1, so it is not
 *  like-for-like (owner 2026-12-16: drop it). The 2026-12-16 snapshot in docs/paper/ keeps its value. */
const MID_OFF_CHARTS = new Set(["m2_ratio"]);
export function middleWhatIfs(b: MiddleBundle): { inputs: InputRow[]; others: OtherRow[]; pivot: number } {
  const pivot = b.statewide.core.central;
  const yc = b.statewide.core.by_year.map((y) => y.central);
  const y1 = Math.round((yc[0] / yc[1]) * 100);
  const lab = (x: { id: string; label: string }) => MID_PLAIN_LABEL[x.id] ?? x.label;
  const ex = (id: string) => midExplain(id, `${y1 < 0 ? "−" : ""}${Math.abs(y1)}%`);
  const inputs: InputRow[] = b.howsure.bars.filter(isMidInput)
    .map((x) => ({ ids: [x.id], label: lab(x), note: ex(x.id) ? undefined : x.note, explain: ex(x.id),
      settings: x.central !== undefined
        ? [{ name: x.id === "flat_timing" ? "full effect from Year 1" : "with this change", value: x.central }]
        : [{ name: MID_SETTING[x.id]?.[0] ?? "lowest reading", value: x.low! }, { name: MID_SETTING[x.id]?.[1] ?? "highest reading", value: x.high! }] }));
  // Years 4–5 fade (paper 6.3; owner 2026-12-16): Years 1–3 as used, Years 4–5 at half or none, from the yearly values.
  if (yc.length === 5) {
    const first3 = yc[0] + yc[1] + yc[2], last2 = yc[3] + yc[4];
    inputs.push({ ids: ["fade_4_5"], label: MID_PLAIN_LABEL.fade_4_5, explain: ex("fade_4_5"),
      settings: [{ name: "no effect in Years 4–5", value: first3 }, { name: "half the effect in Years 4–5", value: first3 + last2 / 2 }] });
  }
  // The 5–6 unit row is one row: its central with the "stronger" share band as its own line (the two were the same
  // estimate shown twice; owner 2026-12-16).
  const band = b.howsure.bars.find((x) => x.id === "stronger");
  const others: OtherRow[] = b.howsure.bars.filter((x) => !isMidInput(x) && x.id !== "stronger" && !MID_OFF_CHARTS.has(x.id))
    .map((x) => ({ id: x.id, label: lab(x), value: x.central, low: x.low, high: x.high, explain: ex(x.id), note: ex(x.id) ? undefined : x.note,
      spread: x.id === "five_six" && band?.low !== undefined && band.high !== undefined ? [band.low, band.high] as [number, number] : undefined }))
    .sort((a, z) => (z.value ?? z.high!) - (a.value ?? a.high!));
  return { inputs, others, pivot };
}

/** Bundle text, cleaned for this page: no project codes and the tool-wide name for the range. */
const plain = (t: string) => t.replace(/\s*\(shared rule \d+\)/g, "").replace(/predicted range/g, "projected range").replace(/the lower line's/g, "the low end's");

/** The top of How sure (owner 2026-12-16, as on ADU): how the range was built, framed as a 90% range from fake law
 *  states. Every number is read from the bundle. */
export function middleMethodHTML(b: MiddleBundle): string {
  const s = b.statewide, R = s.range90, c = s.core, rate = c.rate_per_1000_sf_homes;
  const states = s.evidence_scope.in.filter((x) => x.kind === "state" && x.role !== "test only");
  const names = states.map((x) => x.name);
  const list = names.length > 1 ? `${names.slice(0, -1).join(", ")} and ${names[names.length - 1]}` : names.join("");
  const places = states.reduce((a, x) => a + (Number(/^([\d,]+) of/.exec(x.area)?.[1].replace(/,/g, "")) || 0), 0);
  const sf = b.areas.reduce((a, x) => a + x.sf_homes, 0);
  const yc = c.by_year.map((y) => y.central), y1 = Math.round((yc[0] / yc[1]) * 100), y1t = `${y1 < 0 ? "−" : ""}${Math.abs(y1)}%`;
  const fake = b.howsure.checks?.find((x) => x.id === "fake_law");
  const ho = b.howsure.checks?.find((x) => x.id === "holdout") as (Check & { rms_miss?: number }) | undefined;
  const r2 = (v: number) => (v < 0 ? "−" : "+") + Math.abs(v).toFixed(2);
  const rows: [string, string][] = [
    ["Places studied", `We studied the ${states.length} states with statewide middle housing laws that we can measure: ${list}. We measured ${num(places)} of their cities, villages and towns. Each is compared with similar places, of half to twice its population, in the same region in states with no such law.`],
    ["Data", "The Census counts the homes permitted in 2–4 unit buildings in every place, every year. The Census American Community Survey gives each place's number of single-family homes. Our scripts download both."],
    ["Modeling", `For each place, we divide its permits by its number of single-family homes. That gives homes in 2–4 unit buildings per 1,000 single-family homes per year. We compare how that rate changed after each law with how it changed in the comparison places over the same years. Across the ${states.length} states, the law places gained ${r2(rate.central)} homes per 1,000 single-family homes per year more than their comparison places.`],
    ["Testing", `${fake ? `${fake.text} ` : ""}The projected range is set from the spread of those fakes: ${r2(rate.lower)} to ${r2(rate.upper)} homes per 1,000 single-family homes per year.${ho?.inside ? ` We also hid each law state and predicted it from the other ${Number(ho.inside.total) - 1}. ${ho.inside.count} of ${ho.inside.total} landed inside their range, but each range is wide, so this is a weak check.` : ""}`],
    ["Apply to Wisconsin", `We multiply that rate, and its range, by Wisconsin's ${num(sf)} single-family homes. Year 1 is slow: in the law states, permits dipped in the first year after the law, to about ${y1t} of the full effect. Years 2–5 get the full effect. The four-state result gives ${num(c.central)} extra homes. The range runs from ${num(R.low)} to ${num(R.high)}.`],
  ];
  return `<section class="card range-card" aria-labelledby="h-mid-method" data-testid="mid-method">
    <h2 id="h-mid-method">The projected range (90%): <span data-testid="method-range">${num(R.low)} to ${num(R.high)}</span> extra homes in 2–4 unit buildings, Years 1–5</h2>
    <p data-testid="mid-method-intro">We studied ${states.length} states that passed statewide laws allowing up to 4 homes on lots once limited to one home. We counted the homes permitted in 2–4 unit buildings in their towns and cities, before and after each law, and compared them with similar places in states with no such law. Then we used the change to predict how many extra homes Wisconsin could expect if it behaves like them.</p>
    <div class="table-wrap"><table class="data" data-testid="mid-method-table"><caption>How we got the middle housing range</caption>
      <thead><tr><th scope="col">Step</th><th scope="col">What we did</th></tr></thead>
      <tbody>${rows.map(([k, v]) => `<tr><th scope="row">${esc(k)}</th><td>${esc(v)}</td></tr>`).join("")}</tbody></table></div>
    <p><strong>How sure we are.</strong> ${R.low < 0 && R.high > 0 ? "The range includes zero, so the evidence can't tell yet whether the law changes the number of these homes. Most of the range is above zero." : R.low >= 0 ? "The whole range is above zero, so the evidence points to more of these homes." : "The whole range is below zero."} The rest of this page shows what moves the number, other ways to estimate it, and the details of the Hold Out Prediction test and the Fake law test.</p>
  </section>`;
}

function howSure(b: MiddleBundle, main: HTMLElement): void {
  const s = b.statewide, R = { ...s.range90, coverage: plain(s.range90.coverage ?? "") };
  const w = middleWhatIfs(b);
  main.innerHTML = `
  <h1>How we got this range and how sure we are</h1>
  ${middleMethodHTML(b)}
  <p class="muted">Terms used below: a <strong>what-if</strong> changes one input or one choice and reruns the model. Point to a label, or tab to it, to see what it changes.</p>
  ${howSureChartsHTML({ prefix: "mid", unit: "Extra homes in 2–4 unit buildings, Years 1–5", range: R,
    pivot: w.pivot, pivotName: "as used (measured slow start)", pivotLabel: `The number the projected range is built on: ${num(w.pivot)} (the four-state result)`,
    inputs: w.inputs, others: w.others, othersNote: "The 5–6 unit row's dark line runs from the lowest to the highest share of 5–6 unit buildings seen in past building." })}
  ${twoTestsHTML("mid", b.howsure.checks, [{ id: "fake_law", text: "We ran the same comparison on sets of states that passed no law. The projected range is built from the spread of those fakes.", range: { low: R.low, high: R.high, unit: "extra homes in 2–4 unit buildings, Years 1–5" } }])}
  <section class="card" aria-labelledby="h-mid-ch"><h2 id="h-mid-ch">The strongest challenges to these numbers</h2><ul class="plain">${b.howsure.notes.map((n) => `<li>${esc(plain(n))}</li>`).join("")}<li data-testid="building-count-note">${esc(BUILDING_COUNT_NOTE)}</li></ul></section>
  ${details({ ...b, statewide: { ...s, range90: R, timing: { ...s.timing, note: plain(s.timing.note) }, side_lines: s.side_lines.map((l) => ({ ...l, note: l.note && plain(l.note) })) } })}`;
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
    leave: () => leaveMiddleWhere(),
    render(path: string, params: URLSearchParams, main: HTMLElement) {
      if (!path.startsWith("/where")) leaveMiddleWhere();
      if (path.startsWith("/where")) where(b, main);
      else if (path.startsWith("/how-sure")) howSure(b, main);
      else if (path.startsWith("/why")) why(b, main);
      else if (path.startsWith("/brief")) brief(b, main);
      else renderSummary(main, summaryInput(b, env), env, params);
    },
  };
}

export const middleReform: ReformModule = { load, mount };
