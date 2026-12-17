import { details, type Ctx } from "../app";
import { dec, esc, int, pct } from "../format";
import { num } from "../range";
import { howSureChartsHTML, type InputRow, type OtherRow } from "../tornado";
import { aduDetailsHTML } from "./compare";
import { twoTestsHTML } from "../checks";

/** How sure's two what-if charts (docs/shared/HOWSURE_TORNADO_CLASSIFICATION.md). Inputs: what-ifs that change one
 *  input of the main model; several what-ifs that are settings of the same input share a row. Everything else in the
 *  former chart (the "addition" cases) is an other way to estimate it. Any case not listed below falls to "Other ways". */
export const ADU_INPUT_GROUPS: { label: string; ids: string[]; names: Record<string, string> }[] = [
  { label: "Places whose local rules we have not coded", ids: ["places-with-uncoded-rules-behave-like-pr", "unknown:like_benchmark"],
    names: { "places-with-uncoded-rules-behave-like-pr": "like places that prohibit ADUs", "unknown:like_benchmark": "like places with Madison-type rules" } },
  { label: "Madison's current-law rate", ids: ["madison-s-current-law-rate---its-2026-pa", "madison-s-current-law-rate-from-2024-202", "madison-s-current-law-rate-without-the-t"],
    names: { "madison-s-current-law-rate---its-2026-pa": "its 2026 pace so far", "madison-s-current-law-rate-from-2024-202": "2024–2025 only", "madison-s-current-law-rate-without-the-t": "without the builder programme" } },
  { label: "Don't scale up states' counts for towns that didn't report", ids: ["do-not-scale-up-states--counts-for-towns", "scale-up-for-non-reporting-towns-in-main"],
    names: { "do-not-scale-up-states--counts-for-towns": "no scaling up", "scale-up-for-non-reporting-towns-in-main": "Maine, Massachusetts, Rhode Island only" } },
];
const ADU_INPUT_SINGLE = [
  "madison-on-the-path-of-similar-cities-in", "leave-california-out-of-the-typical-leve", "a-stricter-correction-for-california-s-a",
  "count-washington-s-law-years-from-enactm", "lower-scenario-at-the-10th-percentile-of", "every-comparison-year-read-against-2020-",
  "law-years-coded-as-before-aq-065--vermon", "maine-s-reporting-share-as-a-homes-share",
  "states-and-cities--the-5-city-series-bac", "vacant-lot-share-removed--state-counts-r",
  "no-slow-start--full-effect-from-2027", "ramp-learned-without-california--oregon-", "rural-places-and-small-communities-held-", "let-small-high-value-villages-keep-their",
  "no-ramp-for-recently-liberalized-places-", "one-rate-for-every-place", "milwaukee-rises-to-madison-s-rate-after-", "wisconsin-s-baseline-rises-like-no-law-p",
];
/** Plain labels for the inputs (owner 2026-12-16: name the real assumption; no project stages, codes or dates). */
export const ADU_PLAIN_LABEL: Record<string, string> = {
  "comparison-state-counts-and-coding-as-at": "Undo two data choices together",
  "states-and-cities--the-5-city-series-bac": "Add 5 big-city series to the 7 states",
  "vacant-lot-share-removed--state-counts-r": "Leave out ADUs built with a new house on an empty lot",
  "every-comparison-year-read-against-2020-": "Use one fixed count of homes for every year",
  "law-years-coded-as-before-aq-065--vermon": "Use the earlier coding of when each law began",
  "madison-on-the-path-of-similar-cities-in": "Put Madison on the path of similar cities in Washington and Oregon",
  "maine-s-reporting-share-as-a-homes-share": "Count Maine's reporting share by homes, not people",
  "lower-scenario-at-the-10th-percentile-of": "Set the lower scenario at the 10th percentile of the state spread",
  "no-slow-start--full-effect-from-2027": "No slow start: full effect from Year 1",
  "a-stricter-correction-for-california-s-a": "Use a stricter correction for California's ADUs on apartment properties",
  "minus-today-s-adus--wisconsin-permit-dat": "Minus today's ADUs, using Wisconsin permit data and coded local rules",
  "one-rate-for-every-place": "One rate for every place (no place facts)",
};
/** What each input changes, in plain words (shown on hover or focus, and in the table). */
export const ADU_EXPLAIN: Record<string, string> = {
  "comparison-state-counts-and-coding-as-at": "Undoes two data choices at once. First, Maine, Massachusetts, Rhode Island and Utah report ADU permits only for the towns that answered, and here those counts are not scaled up for the towns that did not answer. Second, Washington's law years count from its 2023 law, not from mid-2025, when its cities had to comply. Massachusetts' 2025 count covers a full year here, as in the main model. Each choice is also tested on its own below.",
  "do-not-scale-up-states--counts-for-towns": "Maine, Massachusetts, Rhode Island and Utah report ADU permits only for the towns that answered. The main model scales their counts up to cover the towns that did not answer. The low end does not scale them up at all. Towns that did not answer are probably smaller and quieter, so the true figure likely lies between the two.",
  "count-washington-s-law-years-from-enactm": "Washington's cities had to adopt rules that meet the state law only from mid-2025. This case counts Washington's law years from the 2023 law instead, so two years under the old local rules count as law years.",
  "states-and-cities--the-5-city-series-bac": "Seattle, Portland, Austin, Denver and Minneapolis are added to the 7 law states as extra data points. Seattle and Portland are taken out of the Washington and Oregon counts, so nothing is counted twice. The main model uses the 7 states only.",
  "leave-california-out-of-the-typical-leve": "The typical level across the law states is set without California. California is the state that stretches the range upward, so the number falls. This choice predicted the hidden states less well.",
  "a-stricter-correction-for-california-s-a": "California's counts include ADUs on apartment buildings, which the modelled law does not allow. This case removes more of them, using Los Angeles County property records.",
  "vacant-lot-share-removed--state-counts-r": "The state counts include ADUs built at the same time as a new house on an empty lot. The main model keeps them all. This case removes 4.9% of each state's count, the typical share in 18 cities where demolition records let us split them out.",
  "every-comparison-year-read-against-2020-": "Each state's ADU rate divides its permits by its single-family homes. The main model matches the count of homes to each year. This case uses the 2020–2024 count of homes for every year, so early years read a little low and recent years a little high.",
  "law-years-coded-as-before-aq-065--vermon": "The main model counts a year as a law year only where the state law changed a place's rules. This case uses the earlier coding, which counted Oregon's law years from 2019 and Seattle's 2024 as a law year.",
  "madison-on-the-path-of-similar-cities-in": "Madison follows the path that similar cities in Washington and Oregon took after their state laws, instead of the statewide model that every other place follows. This changes Madison's number only, and through it the state total.",
  "maine-s-reporting-share-as-a-homes-share": "Maine's report covers towns holding 73% of its people. Those towns are mostly the larger ones, and they hold about 62% of Maine's single-family homes. This case scales Maine's 2025 count up by the homes share (0.62) instead of the people share (0.73).",
  "predict-wisconsin-from-california-s-citi": "This fits a model on California's cities alone and applies it to Wisconsin. It predicts far fewer ADUs than our range. The main reason is home values. In California, ADUs are concentrated in high-value cities, and lower-value cities build few. The typical Wisconsin home is worth about $261,000, against about $729,000 in California, so this model predicts few ADUs almost everywhere in Wisconsin. Models that use California's home-value pattern predicted Maine, the market closest to Wisconsin, about 3 times too low. Our main model learns from 7 states, including Washington, Oregon and Maine, where home values are closer to Wisconsin's. It also compares each place with its own state's average home value, not with California's. That is why we do not use this model for the main range. It is related to the home-value cap: both deal with places outside California's experience. The cap stops 8 small, high-value Wisconsin villages and towns from being pushed too high. Their values sit further above Wisconsin's average than any California place sits above California's.",
  "no-slow-start--full-effect-from-2027": "In the main model the law builds up over its first years, as it did in other states. Here it is at full strength from Year 1.",
  "one-rate-for-every-place": "The main model sets each place's rate from its median home value, median household income and number of single-family homes. Here every place gets the same rate.",
};
const ADU_INPUT_LABEL: Record<string, string> = ADU_PLAIN_LABEL;
const ADU_INPUT_SETTING: Record<string, string> = { "comparison-state-counts-and-coding-as-at": "earlier choices" };
const ADU_INPUT_NOTE: Record<string, string> = {
  "comparison-state-counts-and-coding-as-at": "no scale-up for non-reporting towns, and Washington from enactment",
  "lower-scenario-at-the-10th-percentile-of": "changes only the OR & RI scenario (11,152 → 9,050)",
  "ramp-learned-without-california--oregon-": "post hoc; the slow start from Oregon and Utah only",
};
/** Other ways: notes. */
const ADU_OTHER_NOTE: Record<string, string> = {
  "minus-today-s-adus--wisconsin-permit-dat": "uses the Wisconsin permit data and coded rules removed from the main",
};
/** How-sure-only side lines that are other ways to estimate it. whatif_791 and whatif_2255 are already the
 *  "multiplies" and "California's cities" cases, so they are not repeated. */
/** The ADU fake place tests we tried, and why neither meets the bar (owner 2026-12-16: "put any version of the fake
 *  place we tried to run and why it failed to meet our standards"). Sources: docs/adu/PLACEBO_RESULTS.md (2026-10-27)
 *  and docs/adu/FAKE_LAW_RANGE_PLAN.md (2026-12-07, feasibility checked before any count; audit confirmed). */
function aduFakeTriedHTML(): string {
  return `<section class="card" aria-labelledby="adu-fake-tried-h" data-testid="adu-fake-tried">
    <h2 id="adu-fake-tried-h">The fake place tests we tried for ADUs</h2>
    <p>We tried two versions. Neither met the standard we use for the other reforms, so neither sets or checks the projected range.</p>
    <ol>
      <li><strong>Fake law years (October 2026).</strong> We took cities with yearly ADU counts in years when their state had no ADU law, such as Austin, Denver and Minneapolis, and gave them fake law years. Places with a real strong state law rose more: +0.75 ADU permits per 1,000 single-family homes per year, against +0.25 for the median fake. That points the right way. But only 2 real series were in each group, and 16% of fake groups of the same size rose as much. So it shows direction only. It is not strong enough to be a test of the range.</li>
      <li><strong>A range from fake law states, like middle housing's (December 2026).</strong> Before counting anything, we set a rule: at least 24 places with no new state law, each with at least 2 years of data before a fake law year and 3 after. Only 18 places in 5 states qualified, and most were Washington counties. California's county counts from 2012 to 2016, before its 2017 law, gave none, because 5 years cannot hold 2 years before, the law year and 3 years after. So the test was not run.</li>
    </ol>
    <p class="small muted">Why this is hard for ADUs: the Census permit survey does not count ADUs, so states without a law have no ADU numbers to compare. Details: docs/adu/PLACEBO_RESULTS.md and docs/adu/FAKE_LAW_RANGE_PLAN.md.</p>
  </section>`;
}

/** Hover boxes for side lines in "Other ways to estimate it" (owner 2026-12-16). Numbers from the bundle's side line. */
function aduSideExplain(id: string, x: { low?: number | null; high?: number | null }): string | undefined {
  if (id !== "bias_corrected" || x.low == null || x.high == null) return undefined;
  return `When we hid each of the 6 test states and predicted it from the others, the model guessed too high on average, by about 16%. This row moves the projected range down by that average miss, to ${int(x.low)} to ${int(x.high)}. We do not use it as our main range for two reasons. We set our method before seeing these results. And the same 6 states would both measure the miss and judge the fix, so no state is left to show that the fix helps. Next step: a nested calibration test. Each state is hidden in turn, and its correction is measured only on the other 5 states. We would adopt the correction only if it predicts better in at least 5 of the 6 states. The plan is written and locked, and the test has not been run yet.`;
}
const ADU_SIDE_OTHERS = ["drift_main", "drift_heat_only", "drift_equal_weight", "ca_high", "bias_corrected", "minus_overlap"];
/** Sensitivity rows shown instead as a side line with its note (the overlap with the all-housing baseline, 2026-12-15). */
export const ADU_OTHER_AS_RANGE = new Set(["minus-adus-already-in-census-permit-coun"]);
/** Cases left off both charts: the two-settings-at-once case repeats two inputs that have their own bars (owner
 *  2026-12-16: "thematically unrelated and duplicative"). It stays in the sensitivity table below. */
export const ADU_OFF_CHARTS = new Set(["comparison-state-counts-and-coding-as-at"]);

/** Out-year what-ifs (owner 2026-12-16): the engine's yearly additions are the full level times each year's ramp share,
 *  so holding Years 4–5 at the Year 3 level, or letting Year 5 rise 6% above Year 4 as California's rate did, is
 *  arithmetic on the central path's own yearly numbers. Ids are prefixed "outyear:" (not bundle cases). */
export const ADU_OUTYEAR_EXPLAIN = {
  hold: "In the main model the law reaches full strength in Year 4 and holds it. Here uptake stops rising after Year 3, so Years 4 and 5 stay at the Year 3 level.",
  rise: "California's rate kept rising after Year 4. Here Year 5 is 6% above Year 4.",
};
export function aduOutYears(ctx: Ctx): { hold: number; rise: number } | null {
  const y = ctx.scen("central").additional_by_year;
  if (!y || y.length !== 5) return null;
  return { hold: y[0] + y[1] + 3 * y[2], rise: y[0] + y[1] + y[2] + y[3] + y[3] * 1.06 };
}
function aduOutYearRow(ctx: Ctx): InputRow[] {
  const o = aduOutYears(ctx);
  if (!o) return [];
  return [{ ids: ["outyear:y3-hold", "outyear:y5-rise"], label: "How uptake moves after Year 3",
    settings: [{ name: "Years 4 and 5 stay at the Year 3 level", value: o.hold }, { name: "Year 5 rises 6% above Year 4, as in California", value: o.rise }],
    explain: `${ADU_OUTYEAR_EXPLAIN.hold} ${ADU_OUTYEAR_EXPLAIN.rise}` }];
}

/** Cases dropped from the tool entirely (owner 2026-12-16): the two-settings-at-once case repeats two inputs. */
const ADU_DROPPED = new Set(["comparison-state-counts-and-coding-as-at"]);

export function aduWhatIfs(ctx: Ctx): { inputs: InputRow[]; others: OtherRow[]; pivot: number } {
  const u = ctx.b.uncertainty;
  const pivot = ctx.scen("central").additional_total;
  // Each single-number row also gets its own range: the same spread as the projected range (owner 2026-12-16)
  const R = ctx.b.state.range90, LO = R.low / pivot, HI = R.high / pivot;
  const spread = (v: number): [number, number] => [v * LO, v * HI];
  const val: Record<string, number> = Object.fromEntries(u.sensitivity_cases.map((c) => [c.id, c.central]));
  const lab: Record<string, string> = Object.fromEntries(u.sensitivity_cases.map((c) => [c.id, c.label]));
  for (const v of ctx.b.unknown.variants) val[`unknown:${v.id}`] = v.additional_total.central;
  const inputs: InputRow[] = [
    ...aduOutYearRow(ctx),
    ...ADU_INPUT_GROUPS.filter((g) => g.ids.every((id) => id in val)).map((g) => ({ ids: g.ids, label: g.label, settings: g.ids.map((id) => ({ name: g.names[id], value: val[id] })), explain: ADU_EXPLAIN[g.ids[0]] })),
    ...ADU_INPUT_SINGLE.filter((id) => id in val).map((id) => ({ ids: [id], label: ADU_INPUT_LABEL[id] ?? lab[id],
      settings: [{ name: ADU_INPUT_SETTING[id] ?? "with this change", value: val[id] }], note: ADU_INPUT_NOTE[id], explain: ADU_EXPLAIN[id] })),
  ];
  const used = new Set(inputs.flatMap((r) => r.ids));
  // Every remaining case of the former chart (the addition group, adopted model aside) is an other way.
  const others: OtherRow[] = u.sensitivity_cases.filter((c) => c.id !== "adopted-model--the-scenarios" && !used.has(c.id) && !ADU_OTHER_AS_RANGE.has(c.id) && !ADU_OFF_CHARTS.has(c.id) && (c.group === "addition" || c.group === "local"))
    .map((c): OtherRow => ({ id: c.id, label: ADU_PLAIN_LABEL[c.id] ?? c.label, value: c.central, spread: spread(c.central), note: ADU_OTHER_NOTE[c.id], explain: ADU_EXPLAIN[c.id] }))
    .concat(ADU_SIDE_OTHERS.map((id) => ctx.b.state.side_lines.find((x) => x.id === id)).filter((x) => x !== undefined)
      .map((x) => ({ id: `side:${x.id}`, label: x.label, value: x.value, low: x.low, high: x.high, spread: x.value !== undefined && x.value !== null ? spread(x.value) : undefined, note: /post hoc/i.test(x.label) ? "post hoc" : undefined, explain: aduSideExplain(x.id, x) })))
    .sort((a, b) => (b.value ?? b.high!) - (a.value ?? a.high!));
  return { inputs, others, pivot };
}

/** The top of How sure (owner 2026-12-16): how the range was built, framed as a 90% hold-out range, in the words of
 *  the slides and the scenario write-up (deck slide 12; deck/scenario_writeups_2026-12-15.md). */
export function aduMethodHTML(ctx: Ctx): string {
  const R = ctx.b.state.range90;
  const typ = ctx.scen("central").additional_total;
  const ho = ctx.b.howsure.checks.find((c) => c.id === "holdout");
  const ins = ho?.inside;
  const logMiss = (ho as { rms_log_miss?: number } | undefined)?.rms_log_miss;
  const pctMiss = logMiss !== undefined ? Math.round(logMiss * 100) : null;
  const rows: [string, string][] = [
    ["Places studied", "We studied 7 states with statewide ADU laws: California, Washington, Oregon, Massachusetts, Maine, Rhode Island and Utah. Their laws took effect between 2017 (California) and 2025 (Massachusetts)."],
    ["Data", "Each state publishes ADU permit counts, in a dashboard or a report, for at least some of its towns and cities. Our scripts download every count."],
    ["Modeling", "We train one pooled model. It predicts each place's ADU rate once the law is in force, in ADU permits per 1,000 single-family homes per year. It uses three facts about each place to predict that rate: its median home value, its median household income, and how many single-family homes it has. We separately measure how fast permits ramp up in the first years after a law."],
    ["Testing", `We hide one state, fit the model on the rest, and predict the hidden state. We do this for ${ins?.total ?? 6} states, one at a time.${pctMiss !== null ? ` On average, the predictions were within about ${pctMiss}% of the real count.` : ""}${ins ? ` ${ins.count} of the ${ins.total} states fell inside the range.` : ""} A fake place test was not possible, because states without a law publish no ADU counts.`],
    ["Apply to Wisconsin", `We look up each Wisconsin place's median home value, median household income and number of single-family homes. That gives each place its own rate. We apply each rate to its single-family homes, ${int(ctx.b.state.homes.value)} in all, and add them up. The typical result is ${int(typ)} ADU permits. The range runs from that number × ${dec(R.low / typ, 3)} (${num(R.low)}) to × ${dec(R.high / typ, 3)} (${num(R.high)}). We set it so it should catch the right answer 9 times out of 10.`],
  ];
  return `<section class="card range-card" aria-labelledby="h-adu-method" data-testid="adu-method">
    <h2 id="h-adu-method">The projected range (90%): <span data-testid="method-range">${num(R.low)} to ${num(R.high)}</span> ADU permits, Years 1–5</h2>
    <p data-testid="adu-method-intro">We studied 7 states that passed statewide ADU laws. The laws took effect between 2017 and 2025. We counted the ADU permits each state issued after its law. We built one model that learns from those states. Then we used it to predict how many ADU permits Wisconsin could expect if it behaves like them.</p>
    <div class="table-wrap"><table class="data" data-testid="adu-method-table"><caption>How we got the ADU range</caption>
      <thead><tr><th scope="col">Step</th><th scope="col">What we did</th></tr></thead>
      <tbody>${rows.map(([k, v]) => `<tr><th scope="row">${esc(k)}</th><td>${esc(v)}</td></tr>`).join("")}</tbody></table></div>
    <p><strong>How sure we are.</strong> The whole range is above zero, so the evidence points to more ADU permits. The rest of this page shows what moves the number, other ways to estimate it, and the details of the Hold Out Prediction test and the Fake place test.</p>
  </section>`;
}

export function renderHowSure(ctx: Ctx, main: HTMLElement): void {
  const u = ctx.b.uncertainty;
  const cen = ctx.scen("central");
  // Uniform display (docs/UNIFORM_DISPLAY_SPEC.md): no centre line. Every addition is shown as a 90% range: the
  // figure at typical adoption (the former central) times the statewide range's low and high multipliers.
  const R = ctx.b.state.range90, LO = R.low / cen.additional_total, HI = R.high / cen.additional_total;
  const rng = (typ: number) => `${int(typ * LO)} to ${int(typ * HI)}`;
  const G = u.sensitivity_groups;
  const sign = (v: number) => (v > 0 ? "+" : v < 0 ? "−" : "") + int(Math.abs(v));
  const shown = u.sensitivity_cases.filter((c) => !ADU_DROPPED.has(c.id));
  const cases = shown.filter((c) => c.id !== "adopted" && c.group === "addition");
  const oy = aduOutYears(ctx);
  const sorted = [...cases].sort((a, b) => Math.abs(b.difference_central) - Math.abs(a.difference_central));
  main.innerHTML = `
  <h1>How we got this range and how sure we are</h1>
  ${aduMethodHTML(ctx)}
  <p class="muted">Terms used below: a <strong>sensitivity case</strong> changes one assumption and reruns the model; a <strong>robustness check</strong> tests a method by predicting states the model did not see. Each single number below is shown with its own range: that number × ${LO.toFixed(3)} to × ${HI.toFixed(3)}, the same spread as the projected range.</p>


  ${(() => { const w = aduWhatIfs(ctx); return howSureChartsHTML({ prefix: "adu", unit: "Added ADU permits, Years 1–5", range: R,
    pivot: w.pivot, pivotName: "as used", pivotLabel: `The number the projected range is built on: ${int(w.pivot)} (typical adoption)`, inputs: w.inputs, others: w.others,
    inputsNote: "Each figure is at typical adoption.", othersNote: `The dark line on each row is that row's own range: its number × ${LO.toFixed(3)} to × ${HI.toFixed(3)}, the same spread as the projected range. "Outside" means the row's number falls outside the projected range.` }); })()}

  ${twoTestsHTML("adu", ctx.b.howsure.checks.map((c) => (c.id === "holdout" && !c.range ? { ...c, range: { low: R.low, high: R.high, unit: c.unit ?? R.unit } } : c)), [])}
  ${aduFakeTriedHTML()}

  <section class="card" aria-labelledby="h-sens">
    <h2 id="h-sens">Sensitivity analysis: what moves the projected range</h2>
    <p class="summary">Each case changes one assumption and reruns the model. The cases are grouped by which number they move: what the law adds statewide, or only where permits land. The law adds <strong data-testid="sens-range">${num(R.low)} to ${num(R.high)}</strong> permits over Years 1–5 (projected range). This counts all ADUs the law produces: no Wisconsin permit data or coded local rules are used, so nothing is subtracted for today's ADUs. Each case below is its own figure at typical adoption (the former central, ${int(cen.additional_total)}). The two charts at the top of this page draw them: inputs as a tornado, other methods against the range.</p>

    <h3 data-testid="sens-group-addition">(a) ${esc(G.addition.title)}</h3>
    <p class="muted">${esc(G.addition.intro)} The largest move: ${esc(sorted[0].label.toLowerCase())} (${sign(sorted[0].difference_central)} at typical adoption).</p>
    <div class="table-wrap"><table class="data" data-testid="sens-table"><caption>Cases that change the addition: added permits over Years 1–5, at typical adoption (the former central) and as a projected range</caption>
      <thead><tr><th scope="col">Case</th><th scope="col">What it means</th><th scope="col" class="num">At typical adoption</th><th scope="col" class="num">Its projected range</th><th scope="col" class="num">Change at typical adoption</th></tr></thead>
      <tbody>${shown.filter((c) => c.group === "addition").map((c) => `<tr class="${c.id === "adopted" ? "hl-row" : ""}"><th scope="row">${esc(ADU_PLAIN_LABEL[c.id] ?? c.label)}</th><td class="small">${esc(ADU_EXPLAIN[c.id] ?? c.what)}</td><td class="num">${int(c.central)}</td><td class="num">${rng(c.central)}</td><td class="num">${c.difference_central === 0 ? "—" : sign(c.difference_central)}</td></tr>`).join("")}${oy ? ([["Years 4 and 5 stay at the Year 3 level", ADU_OUTYEAR_EXPLAIN.hold, oy.hold], ["Year 5 rises 6% above Year 4, as in California", ADU_OUTYEAR_EXPLAIN.rise, oy.rise]] as [string, string, number][]).map(([l, w, v]) => `<tr data-testid="sens-outyear"><th scope="row">${esc(l)}</th><td class="small">${esc(w)}</td><td class="num">${int(v)}</td><td class="num">${rng(v)}</td><td class="num">${sign(v - cen.additional_total)}</td></tr>`).join("") : ""}</tbody></table></div>

    <h3 data-testid="sens-group-local">(b) ${esc(G.local.title)}</h3>
    <p>${esc(G.local.intro)}</p>
    ${shown.filter((c) => c.group === "local").map((c) => `<p class="small" data-testid="sens-local-case"><strong>${esc(c.label)}.</strong> ${esc(c.what)} At typical adoption ${int(c.central)} added permits (${c.difference_central === 0 ? "no change" : sign(c.difference_central)}).</p>`).join("")}
    ${details("Technical names of the cases", `<ul class="small">${shown.map((c) => `<li><strong>${esc(c.label)}</strong>: ${esc(c.change_as_recorded)} (${esc(c.source)})</li>`).join("")}</ul>`)}
  </section>

  <section class="card" aria-labelledby="h-rob">
    <h2 id="h-rob">Robustness checks: predicting states the model did not see</h2>
    <p class="muted">Each of the ${u.robustness.n_states} non-California statewide-law states was left out in turn and predicted from the rest. The number is the ${esc(u.robustness.units)}. Column A keeps California in the eight states' typical level (adopted); B takes it out.</p>
    <div class="table-wrap"><table class="data" data-testid="robust-table"><caption>Robustness checks</caption>
      <thead><tr><th scope="col">Alternative</th><th scope="col" class="num">Error, California in (A)</th><th scope="col" class="num">Error, California out (B)</th><th scope="col">Result</th></tr></thead>
      <tbody>${u.robustness.rows.map((r) => `<tr class="${r.adopted ? "hl-row" : ""}"><th scope="row">${esc(r.label)}</th><td class="num">${dec(r.a, 3)}</td><td class="num">${dec(r.b, 3)}</td><td>${esc(r.result)}</td></tr>`).join("")}</tbody></table></div>
    <p class="muted small">Keeping California in (A) gave the lower error in ${pct(u.robustness.a_win_share)} of 5,000 resamples of the 7 states: better, but within noise. Source: ${esc(u.robustness.source)}.</p>
  </section>

  <section class="card" aria-labelledby="h-ch">
    <h2 id="h-ch">The strongest challenges to these numbers</h2>
    <ol class="plain-ol">${u.challenges.map((c) => `<li><strong>${esc(c.title)}.</strong> ${esc(c.text)}</li>`).join("")}</ol>
    <p><a href="${ctx.link("/why")}">See the evidence and the assumptions you can challenge →</a></p>
  </section>
  ${aduDetailsHTML(ctx)}`;
}
