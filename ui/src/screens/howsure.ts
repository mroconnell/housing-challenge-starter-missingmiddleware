import { details, type Ctx } from "../app";
import { dec, esc, int, pct } from "../format";
import { num } from "../range";
import { howSureChartsHTML, type InputRow, type OtherRow } from "../tornado";
import { aduDetailsHTML } from "./compare";
import { twoTestsHTML } from "../checks";

/** How sure's two what-if charts (docs/shared/HOWSURE_TORNADO_CLASSIFICATION.md). Inputs: what-ifs that change one
 *  input of the main model; several what-ifs that are settings of the same input share a row. Everything else in the
 *  former chart (the "addition" cases) is an other way to estimate it. Any case not listed below falls to "Other ways". */
const ADU_INPUT_GROUPS: { label: string; ids: string[]; names: Record<string, string> }[] = [
  { label: "Places whose local rules we have not coded", ids: ["places-with-uncoded-rules-behave-like-pr", "unknown:like_benchmark"],
    names: { "places-with-uncoded-rules-behave-like-pr": "like places that prohibit ADUs", "unknown:like_benchmark": "like places with Madison-type rules" } },
  { label: "Madison's current-law rate", ids: ["madison-s-current-law-rate---its-2026-pa", "madison-s-current-law-rate-from-2024-202", "madison-s-current-law-rate-without-the-t"],
    names: { "madison-s-current-law-rate---its-2026-pa": "its 2026 pace so far", "madison-s-current-law-rate-from-2024-202": "2024–2025 only", "madison-s-current-law-rate-without-the-t": "without the builder programme" } },
  { label: "Scaling up states' counts for towns that did not report", ids: ["do-not-scale-up-states--counts-for-towns", "scale-up-for-non-reporting-towns-in-main"],
    names: { "do-not-scale-up-states--counts-for-towns": "no scaling up", "scale-up-for-non-reporting-towns-in-main": "Maine, Massachusetts, Rhode Island only" } },
];
const ADU_INPUT_SINGLE = [
  "madison-on-the-path-of-similar-cities-in", "leave-california-out-of-the-typical-leve", "a-stricter-correction-for-california-s-a",
  "count-washington-s-law-years-from-enactm", "comparison-state-counts-and-coding-as-at", "lower-scenario-at-the-10th-percentile-of", "every-comparison-year-read-against-2020-",
  "law-years-coded-as-before-aq-065--vermon", "maine-s-reporting-share-as-a-homes-share",
  "states-and-cities--the-5-city-series-bac", "vacant-lot-share-removed--state-counts-r",
  "no-slow-start--full-effect-from-2027", "rural-places-and-small-communities-held-", "let-small-high-value-villages-keep-their",
  "no-ramp-for-recently-liberalized-places-", "milwaukee-rises-to-madison-s-rate-after-", "wisconsin-s-baseline-rises-like-no-law-p",
];
/** Input rows that need their own label, setting name or note (ADU thread review, 2026-11-11). */
const ADU_INPUT_LABEL: Record<string, string> = { "comparison-state-counts-and-coding-as-at": "Three data settings at once (as at Gate 4)" };
const ADU_INPUT_SETTING: Record<string, string> = { "comparison-state-counts-and-coding-as-at": "as at Gate 4" };
const ADU_INPUT_NOTE: Record<string, string> = {
  "comparison-state-counts-and-coding-as-at": "no scale-up for non-reporting towns, Washington from enactment, Massachusetts at 11/12",
  "lower-scenario-at-the-10th-percentile-of": "changes only the OR & RI scenario (11,152 → 9,050)",
};
/** Other ways: notes. */
const ADU_OTHER_NOTE: Record<string, string> = {
  "minus-today-s-adus--wisconsin-permit-dat": "uses the Wisconsin permit data and coded rules removed from the main",
};
/** How-sure-only side lines that are other ways to estimate it. whatif_791 and whatif_2255 are already the
 *  "multiplies" and "California's cities" cases, so they are not repeated. */
const ADU_SIDE_OTHERS = ["drift_main", "drift_heat_only", "drift_equal_weight", "ca_high", "bias_corrected", "minus_overlap"];
/** Sensitivity rows shown instead as a side line with its note (the overlap with the all-housing baseline, 2026-12-15). */
const ADU_OTHER_AS_RANGE = new Set(["minus-adus-already-in-census-permit-coun"]);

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
    ...ADU_INPUT_GROUPS.filter((g) => g.ids.every((id) => id in val)).map((g) => ({ ids: g.ids, label: g.label, settings: g.ids.map((id) => ({ name: g.names[id], value: val[id] })) })),
    ...ADU_INPUT_SINGLE.filter((id) => id in val).map((id) => ({ ids: [id], label: ADU_INPUT_LABEL[id] ?? lab[id],
      settings: [{ name: ADU_INPUT_SETTING[id] ?? "with this change", value: val[id] }], note: ADU_INPUT_NOTE[id] })),
  ];
  const used = new Set(inputs.flatMap((r) => r.ids));
  // Every remaining case of the former chart (the addition group, adopted model aside) is an other way.
  const others: OtherRow[] = u.sensitivity_cases.filter((c) => c.id !== "adopted-model--the-scenarios" && !used.has(c.id) && !ADU_OTHER_AS_RANGE.has(c.id) && (c.group === "addition" || c.group === "local"))
    .map((c): OtherRow => ({ id: c.id, label: c.label, value: c.central, spread: spread(c.central), note: ADU_OTHER_NOTE[c.id] }))
    .concat(ADU_SIDE_OTHERS.map((id) => ctx.b.state.side_lines.find((x) => x.id === id)).filter((x) => x !== undefined)
      .map((x) => ({ id: `side:${x.id}`, label: x.label, value: x.value, low: x.low, high: x.high, spread: x.value !== undefined && x.value !== null ? spread(x.value) : undefined, note: /post hoc/i.test(x.label) ? "post hoc" : undefined })))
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
  const out = (ho?.rows ?? []).filter((r) => !r.inside).map((r) => r.state);
  const logMiss = (ho as { rms_log_miss?: number } | undefined)?.rms_log_miss;
  const pctMiss = logMiss !== undefined ? Math.round(logMiss * 100) : null;
  const rows: [string, string][] = [
    ["Places studied", "7 states with statewide ADU laws: California, Washington, Oregon, Massachusetts, Maine, Rhode Island and Utah."],
    ["Data", "ADU permit counts come from the reports these 7 states publish. Every count is fetched by script."],
    ["Modeling", "One pooled model predicts each place's ADU rate once the law is in force, in ADU permits per 1,000 single-family homes per year. It uses home value, household income and the number of homes. Each Wisconsin place gets its own rate. The law builds up over its first three years."],
    ["Testing", `We hid each of the ${ins?.total ?? 6} test states in turn and predicted it from the others.${pctMiss !== null ? ` The typical miss was about ${pctMiss}%.` : ""} ${ins ? `${ins.count} of ${ins.total} states fell inside the range` : ""}${out.length ? `; ${out.join(" and ")} fell outside` : ""}. California stays in the fit but is not a test state. A 98-variable test failed to predict better than the simple model. A fake place test is not possible, because states without a law publish no ADU counts.`],
    ["Apply to Wisconsin", `We apply each place's rate to its single-family homes, ${int(ctx.b.state.homes.value)} in all, and add up to the state. The typical result is ${int(typ)} ADU permits. The range runs from that number × ${dec(R.low / typ, 3)} to × ${dec(R.high / typ, 3)}.`],
  ];
  return `<section class="card range-card" aria-labelledby="h-adu-method" data-testid="adu-method">
    <h2 id="h-adu-method">The projected range (90%): <span data-testid="method-range">${num(R.low)} to ${num(R.high)}</span> ADU permits, Years 1–5</h2>
    <p>We aim for a range that holds the real answer 9 times in 10. For ADUs it is a <strong>90% hold-out range</strong>: it is set from how far the model missed states it had not seen.</p>
    <div class="table-wrap"><table class="data" data-testid="adu-method-table"><caption>How we got the ADU range</caption>
      <thead><tr><th scope="col">Step</th><th scope="col">What we did</th></tr></thead>
      <tbody>${rows.map(([k, v]) => `<tr><th scope="row">${esc(k)}</th><td>${esc(v)}</td></tr>`).join("")}</tbody></table></div>
    <p><strong>How sure we are.</strong> The whole range is above zero, so the evidence points to more ADU permits. The rest of this page shows what moves the number, other ways to estimate it, and the two tests.</p>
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
  const cases = u.sensitivity_cases.filter((c) => c.id !== "adopted" && c.group === "addition");
  const sorted = [...cases].sort((a, b) => Math.abs(b.difference_central) - Math.abs(a.difference_central));
  main.innerHTML = `
  <h1>How we got this range and how sure we are</h1>
  ${aduMethodHTML(ctx)}
  <p class="muted">Terms used below: a <strong>sensitivity case</strong> changes one assumption and reruns the model; a <strong>robustness check</strong> tests a method by predicting states the model did not see. Each single number below is shown with its own range: that number × ${LO.toFixed(3)} to × ${HI.toFixed(3)}, the same spread as the projected range.</p>


  ${(() => { const w = aduWhatIfs(ctx); return howSureChartsHTML({ prefix: "adu", unit: "Added ADU permits, Years 1–5", range: R,
    pivot: w.pivot, pivotName: "as used", pivotLabel: `The number the projected range is built on: ${int(w.pivot)} (typical adoption)`, inputs: w.inputs, others: w.others,
    inputsNote: "Each figure is at typical adoption.", othersNote: `The dark line on each row is that row's own range: its number × ${LO.toFixed(3)} to × ${HI.toFixed(3)}, the same spread as the projected range. "Outside" means the row's number falls outside the projected range.` }); })()}

  ${twoTestsHTML("adu", ctx.b.howsure.checks.map((c) => (c.id === "holdout" && !c.range ? { ...c, range: { low: R.low, high: R.high, unit: c.unit ?? R.unit } } : c)), [])}

  <section class="card" aria-labelledby="h-sens">
    <h2 id="h-sens">Sensitivity analysis: what moves the projected range</h2>
    <p class="summary">Each case changes one assumption and reruns the model. The cases are grouped by which number they move: what the law adds statewide, or only where permits land. The law adds <strong data-testid="sens-range">${num(R.low)} to ${num(R.high)}</strong> permits over Years 1–5 (projected range). This counts all ADUs the law produces: no Wisconsin permit data or coded local rules are used, so nothing is subtracted for today's ADUs. Each case below is its own figure at typical adoption (the former central, ${int(cen.additional_total)}). The two charts at the top of this page draw them: inputs as a tornado, other methods against the range.</p>

    <h3 data-testid="sens-group-addition">(a) ${esc(G.addition.title)}</h3>
    <p class="muted">${esc(G.addition.intro)} The largest move: ${esc(sorted[0].label.toLowerCase())} (${sign(sorted[0].difference_central)} at typical adoption).</p>
    <div class="table-wrap"><table class="data" data-testid="sens-table"><caption>Cases that change the addition: added permits over Years 1–5, at typical adoption (the former central) and as a projected range</caption>
      <thead><tr><th scope="col">Case</th><th scope="col">What it means</th><th scope="col" class="num">At typical adoption</th><th scope="col" class="num">Its projected range</th><th scope="col" class="num">Change at typical adoption</th></tr></thead>
      <tbody>${u.sensitivity_cases.filter((c) => c.group === "addition").map((c) => `<tr class="${c.id === "adopted" ? "hl-row" : ""}"><th scope="row">${esc(c.label)}</th><td class="small">${esc(c.what)}</td><td class="num">${int(c.central)}</td><td class="num">${rng(c.central)}</td><td class="num">${c.difference_central === 0 ? "—" : sign(c.difference_central)}</td></tr>`).join("")}</tbody></table></div>

    <h3 data-testid="sens-group-local">(b) ${esc(G.local.title)}</h3>
    <p>${esc(G.local.intro)}</p>
    ${u.sensitivity_cases.filter((c) => c.group === "local").map((c) => `<p class="small" data-testid="sens-local-case"><strong>${esc(c.label)}.</strong> ${esc(c.what)} At typical adoption ${int(c.central)} added permits (${c.difference_central === 0 ? "no change" : sign(c.difference_central)}).</p>`).join("")}
    ${details("Technical names of the cases", `<ul class="small">${u.sensitivity_cases.map((c) => `<li><strong>${esc(c.label)}</strong>: ${esc(c.change_as_recorded)} (${esc(c.source)})</li>`).join("")}</ul>`)}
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
