import { bindUnknownPicker, details, unknownPicker, unknownVariant, type Ctx } from "../app";
import { stackHTML } from "../charts";
import { dec, esc, int, pct, pill, YEARS } from "../format";
import { yearLabel } from "../years";
import { num } from "../range";
import { howSureChartsHTML, type InputRow, type OtherRow } from "../tornado";
import { aduDetailsHTML } from "./compare";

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
  "no-slow-start--full-effect-from-2027", "rural-places-and-small-communities-held-", "let-small-high-value-villages-keep-their",
  "no-ramp-for-recently-liberalized-places-", "milwaukee-rises-to-madison-s-rate-after-", "wisconsin-s-baseline-rises-like-no-law-p",
];
/** Input rows that need their own label, setting name or note (ADU thread review, 2026-11-11). */
const ADU_INPUT_LABEL: Record<string, string> = { "comparison-state-counts-and-coding-as-at": "Three data settings at once (as at Gate 4)" };
const ADU_INPUT_SETTING: Record<string, string> = { "comparison-state-counts-and-coding-as-at": "as at Gate 4" };
const ADU_INPUT_NOTE: Record<string, string> = {
  "comparison-state-counts-and-coding-as-at": "no scale-up for non-reporting towns, Washington from enactment, Massachusetts at 11/12",
  "lower-scenario-at-the-10th-percentile-of": "changes only the OR & RI scenario (6,330 → 5,193)",
};
/** Other ways: notes. */
const ADU_OTHER_NOTE: Record<string, string> = {
  "count-per-eligible-property--not-per-sin": "a separate model with its own baseline (636)",
};
/** How-sure-only side lines that are other ways to estimate it. whatif_791 and whatif_2255 are already the
 *  "multiplies" and "California's cities" cases, so they are not repeated. */
const ADU_SIDE_OTHERS = ["drift_main", "drift_heat_only", "drift_equal_weight", "ca_high", "bias_corrected"];

export function aduWhatIfs(ctx: Ctx): { inputs: InputRow[]; others: OtherRow[]; pivot: number } {
  const u = ctx.b.uncertainty;
  const pivot = ctx.scen("central").additional_total;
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
  const others: OtherRow[] = u.sensitivity_cases.filter((c) => c.id !== "adopted-model--the-scenarios" && !used.has(c.id) && (c.group === "addition" || c.group === "local"))
    .map((c): OtherRow => ({ id: c.id, label: c.label, value: c.central, note: ADU_OTHER_NOTE[c.id] }))
    .concat(ADU_SIDE_OTHERS.map((id) => ctx.b.state.side_lines.find((x) => x.id === id)).filter((x) => x !== undefined)
      .map((x) => ({ id: `side:${x.id}`, label: x.label, value: x.value, low: x.low, high: x.high, note: /post hoc/i.test(x.label) ? "post hoc" : undefined })))
    .sort((a, b) => (b.value ?? b.high!) - (a.value ?? a.high!));
  return { inputs, others, pivot };
}

export function renderHowSure(ctx: Ctx, main: HTMLElement): void {
  const u = ctx.b.uncertainty;
  const cen = ctx.scen("central");
  // Uniform display (docs/UNIFORM_DISPLAY_SPEC.md): no centre line. Every addition is shown as a 90% range: the
  // figure at typical adoption (the former central) times the statewide range's low and high multipliers.
  const R = ctx.b.state.range90, LO = R.low / cen.additional_total, HI = R.high / cen.additional_total;
  const rng = (typ: number) => `${int(typ * LO)} to ${int(typ * HI)}`;
  const homes = u.coverage_rates.reduce((a, c) => a + c.homes, 0);
  const add = u.coverage_rates.reduce((a, c) => a + c.additional_central, 0);
  const st = { observed: "observed", estimated: "calculated", assumed: "assumed" } as Record<string, string>;
  const G = u.sensitivity_groups;
  const sign = (v: number) => (v > 0 ? "+" : v < 0 ? "−" : "") + int(Math.abs(v));
  const cases = u.sensitivity_cases.filter((c) => c.id !== "adopted" && c.group === "addition");
  const sorted = [...cases].sort((a, b) => Math.abs(b.difference_central) - Math.abs(a.difference_central));
  const rights = u.coverage_rights;
  // Trace (places with homes, reference/gate5_trace.csv): the central addition by the basis of the current-law rate
  const tr = Object.fromEntries(u.trace.map((t) => [t.status, t]));
  const trAdd = u.trace.reduce((a, t) => a + t.additional_central, 0);
  const share = (k: string) => pct(tr[k].additional_central / trAdd, 1);
  // Unknown-rules switch: three precomputed runs; the adopted one equals every other number in the tool
  const U = ctx.b.unknown;
  const v = unknownVariant(ctx);
  const ad = U.variants.find((x) => x.adopted)!;
  const dSign = (x: number) => (Math.abs(x) < 0.5 ? "no change" : `${x > 0 ? "+" : "−"}${int(Math.abs(x))} vs adopted`);
  const CTX_LABEL: Record<string, string> = { urban: "Urban", suburban: "Suburban", small_community: "Small communities", rural: "Rural" };
  const sameFrom = (() => { // first year from which the three totals with the law are equal (to the permit)
    const t = U.variants.map((x) => x.with_law_by_year.central);
    for (let i = 0; i < 5; i++) if (t.every((s) => t.every((o) => o.slice(i).every((val, j) => Math.abs(val - s[i + j]) < 0.5)))) return YEARS[i];
    return null;
  })();

  main.innerHTML = `
  <h1>How sure are we?</h1>
  <p class="lede">How much of the projected range rests on observed facts, and how much it moves when one assumption changes. Three terms: the <strong>projected range</strong> (90%) comes from how far the model missed states it had not seen; a <strong>sensitivity case</strong> changes one assumption and reruns the model; a <strong>robustness check</strong> tests a method by predicting states the model did not see. Every addition below is a projected range: the figure at typical adoption (the former central) times the statewide range's ends.</p>


  ${(() => { const w = aduWhatIfs(ctx); return howSureChartsHTML({ prefix: "adu", unit: "Added ADU permits, Years 1–5", range: R,
    pivot: w.pivot, pivotName: "as used", pivotLabel: `The number the projected range is built on: ${int(w.pivot)} (typical adoption)`, inputs: w.inputs, others: w.others,
    inputsNote: "Each figure is at typical adoption." }); })()}

  ${(() => {
    // The two checks side by side (owner 2026-12-14), from howsure.json.
    const ck = ctx.b.howsure.checks, ho = ck.find((c) => c.id === "holdout"), fk = ck.find((c) => c.id === "fake_place");
    const tile = (c: typeof ho, body: string) => c ? `<section class="tile" data-testid="check-${esc(c.id)}"><h3 class="tile-label">${esc(c.title)}</h3>${body}</section>` : "";
    return `<section class="card" aria-labelledby="h-checks" data-testid="adu-checks">
    <h2 id="h-checks">Two tests of the method</h2>
    <div class="tiles tiles-2">
      ${tile(ho, ho ? `<p>${esc(ho.text ?? "")}</p><p><strong>Projected range: ${int(R.low)} to ${int(R.high)}</strong> ${esc(ho.unit ?? "")}.</p>
        ${details("Show each state", `<div class="table-wrap"><table class="data" data-testid="holdout-table"><caption>Hold Out Prediction in Wisconsin terms: ${esc(ho.unit ?? "")} if the model missed Wisconsin as it missed each hidden state</caption>
        <thead><tr><th scope="col">Hidden state</th><th scope="col">Actual</th><th scope="col">Predicted</th><th scope="col">Miss (predicted − actual)</th><th scope="col">Range from the other states</th><th scope="col">Inside?</th></tr></thead>
        <tbody>${(ho.rows ?? []).map((r) => `<tr><th scope="row">${esc(r.state)}</th><td>${int(r.actual)}</td><td>${int(r.predicted)}</td><td>${r.miss > 0 ? "+" : ""}${int(r.miss)}</td><td>${r.low != null ? `${int(r.low)} to ${int(r.high!)}` : ""}</td><td>${r.inside == null ? "" : r.inside ? "Yes" : "No"}</td></tr>`).join("")}</tbody></table></div>`)}` : "")}
      ${tile(fk, fk ? `<p><strong>${fk.available === false ? "Not possible for ADUs." : ""}</strong></p><p>${esc(fk.reason ?? fk.text ?? "")}</p>` : "")}
    </div></section>`; })()}

  <section class="card" aria-labelledby="h-trace">
    <h2 id="h-trace">What the law's addition rests on</h2>
    <p class="summary" data-testid="trace-summary">Of the <strong>${rng(trAdd)}</strong> permits the law adds over Years 1–5 (projected range), <strong>${share("observed")}</strong> (${rng(tr.observed.additional_central)} permits) are in places whose current rate comes from their <strong>own permit records</strong>, <strong>${share("estimated")}</strong> (${rng(tr.estimated.additional_central)}) in places whose rate is <strong>calculated</strong> from places with the same coded rules, and <strong>${share("assumed")}</strong> (${rng(tr.assumed.additional_central)}) in places whose local rules we have <strong>not coded</strong>, so their rate is assumed.</p>
    ${stackHTML(u.trace.map((t) => ({ label: `${st[t.status]}: ${pct(t.additional_central / trAdd, 1)} of the added permits`, value: t.additional_central, cls: `seg-${st[t.status]}` })), u.trace.map((t) => `${st[t.status]} ${pct(t.additional_central / trAdd, 1)} of the addition`).join(", "))}
    <p>Every place's rate <em>with</em> the law is transferred from other states: what similar places reached after their statewide ADU laws (Madison: what similar cities in Washington and Oregon reached). No Wisconsin place has a rate measured under such a law.</p>
    ${details("Show the numbers", `<div class="table-wrap"><table class="data" data-testid="trace-table"><caption>Added permits over Years 1–5 by the basis of each place's current-law rate (places with single-family homes)</caption>
      <thead><tr><th scope="col">Current-law rate</th><th scope="col" class="num">Places with homes</th><th scope="col" class="num">Single-family homes</th><th scope="col" class="num">Baseline</th><th scope="col" class="num">Added, projected range</th><th scope="col" class="num">Share of the addition</th></tr></thead>
      <tbody>${u.trace.map((t) => `<tr><th scope="row">${pill(t.status)}</th><td class="num">${int(t.areas)}</td><td class="num">${int(t.homes)}</td><td class="num">${int(t.baseline)}</td><td class="num">${rng(t.additional_central)}</td><td class="num">${pct(t.additional_central / trAdd, 1)}</td></tr>`).join("")}</tbody></table></div>
      <p class="small">Source: reference/gate5_trace.csv. Each row's range is its share of the statewide projected range; the shares are the same at every point in the range.</p>`)}
  </section>

  <section class="card" aria-labelledby="h-unk">
    <h2 id="h-unk">What if places with uncoded rules behave differently?</h2>
    <p class="summary"><strong>${int(U.uncoded_areas)}</strong> of Wisconsin's 1,925 cities, villages and towns, holding <strong>${pct(U.uncoded_homes / U.state_homes)}</strong> of its single-family homes (${int(U.uncoded_homes)} of ${int(U.state_homes)}), have local ADU rules we have not coded. The model treats them like places that allow ADUs with restrictions. Pick another assumption to see what changes.</p>
    ${unknownPicker(ctx, "unk-howsure")}
    <div class="tiles tiles-3" data-testid="unknown-tiles">
      <section class="tile"><h3 class="tile-label">Without statewide reform (baseline)</h3><p class="tile-num" data-testid="unk-baseline">${int(v.baseline_total)}</p><p class="tile-sub">permits over Years 1–5</p><p class="delta">${dSign(v.d_baseline)}</p></section>
      <section class="tile"><h3 class="tile-label">Added by the law (projected range)</h3><p class="tile-num" data-testid="unk-additional">${rng(v.additional_total.central)}</p><p class="tile-sub">permits over Years 1–5</p><p class="delta">${dSign(v.d_additional.central)} at typical adoption</p></section>
      <section class="tile"><h3 class="tile-label">Total with the law (projected range)</h3><p class="tile-num" data-testid="unk-total">${int(v.baseline_total + v.additional_total.central * LO)} to ${int(v.baseline_total + v.additional_total.central * HI)}</p><p class="tile-sub">permits over Years 1–5</p><p class="delta">${dSign(v.d_with_law.central)} at typical adoption</p></section>
    </div>
    <p><strong>What changes:</strong> the baseline moves a lot, the law's addition moves the other way, and the total with the law barely moves. A place's rate with the law comes from what similar places reached in other states, not from its current rules, so a lower current rate means a bigger addition and a higher one a smaller addition.${sameFrom ? ` From ${yearLabel(sameFrom)}, when the law is fully in effect, the three totals are the same.` : ""}</p>
    <div class="table-wrap"><table class="data" data-testid="unknown-table"><caption>The three assumptions for places with uncoded rules: permits over Years 1–5</caption>
      <thead><tr><th scope="col">Places with uncoded rules behave…</th><th scope="col" class="num">Their current rate (per 1,000 homes per year)</th><th scope="col" class="num">Baseline</th><th scope="col" class="num">Added, projected range</th><th scope="col" class="num">Total with the law, projected range</th></tr></thead>
      <tbody>${U.variants.map((x) => `<tr class="${x.id === v.id ? "hl-row" : ""}" data-variant="${x.id}"><th scope="row">${esc(x.label)}</th><td class="num">${dec(x.x_rate_uncoded, 3)}</td><td class="num">${int(x.baseline_total)}</td><td class="num">${rng(x.additional_total.central)}</td><td class="num">${int(x.baseline_total + x.additional_total.central * LO)} to ${int(x.baseline_total + x.additional_total.central * HI)}</td></tr>`).join("")}</tbody></table></div>
    ${details("By year and by type of place", `<div class="table-wrap"><table class="data"><caption>Total with the law by year, at typical adoption (the former central; permits)</caption>
      <thead><tr><th scope="col">Assumption</th>${YEARS.map((y) => `<th scope="col" class="num">${yearLabel(y)}</th>`).join("")}</tr></thead>
      <tbody>${U.variants.map((x) => `<tr><th scope="row">${esc(x.label)}</th>${x.with_law_by_year.central.map((t) => `<td class="num">${int(t)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
      <div class="table-wrap"><table class="data"><caption>${esc(v.label)}: by type of place, permits over Years 1–5 (added at typical adoption, the former central; change from the adopted assumption in brackets)</caption>
      <thead><tr><th scope="col">Type of place</th><th scope="col" class="num">Single-family homes (uncoded)</th><th scope="col" class="num">Baseline</th><th scope="col" class="num">Added, typical adoption</th></tr></thead>
      <tbody>${v.contexts.map((c) => { const a0 = ad.contexts.find((z) => z.id === c.id)!; const d = (x: number, y: number) => (v.adopted ? "" : ` (${Math.abs(x - y) < 0.5 ? "0" : `${x > y ? "+" : "−"}${int(Math.abs(x - y))}`})`); return `<tr><th scope="row">${esc(CTX_LABEL[c.id] ?? c.id)}</th><td class="num">${int(c.homes)} (${int(c.uncoded_homes)})</td><td class="num">${int(c.baseline)}${d(c.baseline, a0.baseline)}</td><td class="num">${int(c.additional_central)}${d(c.additional_central, a0.additional_central)}</td></tr>`; }).join("")}</tbody></table></div>
      <p class="small">Each assumption is a full rerun of the model that changes only the current rate of places with uncoded rules: like places that restrict ADUs (Madison 2014–2023 and Fitchburg; adopted), like places that prohibit them (Sun Prairie before reform and other measured places), or like places that already allow them as the bill would (Madison 2022–2025). The Where map uses the same switch for counties and municipalities; legislative districts are shown for the adopted assumption only. Run group ${esc(U.run_group_id)}; ${esc(U.source)}.</p>`)}
  </section>

  <section class="card" aria-labelledby="h-cov">
    <h2 id="h-cov">What each place's current-law rate rests on</h2>
    <p class="muted">Share of Wisconsin's ${int(homes)} single-family homes by the basis of their current ADU permit rate.</p>
    ${stackHTML(u.coverage_rates.map((c) => ({ label: `${c.status}: ${int(c.homes)} homes`, value: c.homes, cls: `seg-${st[c.status]}` })), u.coverage_rates.map((c) => `${st[c.status]} ${pct(c.homes / homes)} of homes`).join(", "))}
    <div class="table-wrap"><table class="data" data-testid="coverage-table"><caption>Areas, homes and permits by basis of the current-law rate (additional permits as a projected range)</caption>
      <thead><tr><th scope="col">Basis</th><th scope="col" class="num">Areas</th><th scope="col" class="num">Single-family homes</th><th scope="col" class="num">Share of homes</th><th scope="col" class="num">Baseline, Years 1–5</th><th scope="col" class="num">Additional, Years 1–5 (projected range)</th><th scope="col" class="num">Share of additional</th></tr></thead>
      <tbody>${u.coverage_rates.map((c) => `<tr><th scope="row">${pill(c.status)} <span class="small">${esc(c.label.split(": ")[1] ?? c.label)}</span></th><td class="num">${int(c.areas)}</td><td class="num">${int(c.homes)}</td><td class="num">${pct(c.homes / homes)}</td><td class="num">${int(c.baseline)}</td><td class="num">${rng(c.additional_central)}</td><td class="num">${pct(c.additional_central / add)}</td></tr>`).join("")}</tbody>
      <tfoot><tr><th scope="row">Wisconsin</th><td class="num">${int(u.coverage_rates.reduce((a, c) => a + c.areas, 0))}</td><td class="num">${int(homes)}</td><td class="num">100%</td><td class="num">${int(u.coverage_rates.reduce((a, c) => a + c.baseline, 0))}</td><td class="num">${rng(add)}</td><td class="num">100%</td></tr></tfoot>
    </table></div>
    <h3>Local ADU rules</h3>
    <div class="table-wrap"><table class="data"><caption>Areas by how their local ADU rules were established</caption>
      <thead><tr><th scope="col">Rules</th><th scope="col" class="num">Areas</th><th scope="col" class="num">Single-family homes</th><th scope="col" class="num">Share of homes</th><th scope="col" class="num">Additional, projected range</th></tr></thead>
      <tbody>${rights.map((r) => `<tr><th scope="row">${pill(r.status === "assumed" ? "assumed" : "observed")} ${esc(r.label)}</th><td class="num">${int(r.areas)}</td><td class="num">${int(r.homes)}</td><td class="num">${pct(r.homes / homes)}</td><td class="num">${rng(r.additional_central)}</td></tr>`).join("")}</tbody></table></div>
    <h3>By current local rules</h3>
    <div class="table-wrap"><table class="data"><caption>Additional permits over Years 1–5 by each place's current ADU rules</caption>
      <thead><tr><th scope="col">Current rules</th><th scope="col" class="num">Areas</th><th scope="col" class="num">Single-family homes</th><th scope="col" class="num">Baseline</th><th scope="col" class="num">Additional, projected range</th></tr></thead>
      <tbody>${u.classes.map((c) => `<tr><th scope="row">${esc(c.label)}</th><td class="num">${int(c.areas)}</td><td class="num">${int(c.homes)}</td><td class="num">${int(c.baseline)}</td><td class="num">${rng(c.additional_central)}</td></tr>`).join("")}</tbody></table></div>
    <p class="muted small">How much the baseline moves if these defaults are wrong is in the sensitivity analysis below, group (b).</p>
  </section>

  <section class="card" aria-labelledby="h-sens">
    <h2 id="h-sens">Sensitivity analysis: what moves the projected range</h2>
    <p class="summary">Each case changes one assumption and reruns the model. The cases are grouped by which number they move: what the law adds statewide, today's rates (the baseline), or only where permits land. The law adds <strong data-testid="sens-range">${num(R.low)} to ${num(R.high)}</strong> permits over Years 1–5 (projected range) on top of a baseline of ${int(ctx.b.state.baseline.total)}. Each case below is its own figure at typical adoption (the former central, ${int(cen.additional_total)}). The two charts at the top of this page draw them: inputs as a tornado, other methods against the range.</p>

    <h3 data-testid="sens-group-addition">(a) ${esc(G.addition.title)}</h3>
    <p class="muted">${esc(G.addition.intro)} The largest move: ${esc(sorted[0].label.toLowerCase())} (${sign(sorted[0].difference_central)} at typical adoption).</p>
    <div class="table-wrap"><table class="data" data-testid="sens-table"><caption>Cases that change the addition: added permits over Years 1–5, at typical adoption (the former central) and as a projected range</caption>
      <thead><tr><th scope="col">Case</th><th scope="col">What it means</th><th scope="col" class="num">At typical adoption</th><th scope="col" class="num">Its projected range</th><th scope="col" class="num">Change at typical adoption</th></tr></thead>
      <tbody>${u.sensitivity_cases.filter((c) => c.group === "addition").map((c) => `<tr class="${c.id === "adopted" ? "hl-row" : ""}"><th scope="row">${esc(c.label)}</th><td class="small">${esc(c.what)}</td><td class="num">${int(c.central)}</td><td class="num">${rng(c.central)}</td><td class="num">${c.difference_central === 0 ? "—" : sign(c.difference_central)}</td></tr>`).join("")}</tbody></table></div>

    <h3 data-testid="sens-group-baseline">(b) ${esc(G.baseline.title)}</h3>
    <p class="muted">${esc(G.baseline.intro)}</p>
    <div class="table-wrap"><table class="data" data-testid="baseline-only-table"><caption>Cases that change only the current-law baseline: permits over Years 1–5 (changes in the addition at typical adoption, the former central)</caption>
      <thead><tr><th scope="col">Case</th><th scope="col">What it means</th><th scope="col" class="num">Baseline</th><th scope="col" class="num">Change in baseline</th><th scope="col" class="num">Change in added</th><th scope="col" class="num">Change in total with the law</th></tr></thead>
      <tbody>${u.baseline_only.map((c) => `<tr><th scope="row">${esc(c.label)}</th><td class="small">${esc(c.what)}</td><td class="num">${int(c.baseline)}</td><td class="num"><strong>${sign(c.d_baseline)}</strong></td><td class="num">${sign(c.d_additional)}</td><td class="num">${sign(c.d_with_law)}</td></tr>`).join("")}</tbody></table></div>

    <h3 data-testid="sens-group-local">(c) ${esc(G.local.title)}</h3>
    <p>${esc(G.local.intro)} ${esc(u.local_effects.text)}</p>
    <p class="small">${esc(u.local_effects.example)} ${esc(u.local_effects.not_computed)}</p>
    ${u.sensitivity_cases.filter((c) => c.group === "local").map((c) => `<p class="small" data-testid="sens-local-case"><strong>${esc(c.label)}.</strong> ${esc(c.what)} At typical adoption ${int(c.central)} added permits (${c.difference_central === 0 ? "no change" : sign(c.difference_central)}).</p>`).join("")}
    ${details("Technical names of the cases", `<ul class="small">${u.sensitivity_cases.map((c) => `<li><strong>${esc(c.label)}</strong>: ${esc(c.change_as_recorded)} (${esc(c.source)})</li>`).join("")}<li>Baseline-only cases: reference/wi_baseline_sensitivities.csv (baseline) and reference/adu_model_baseline_only_effects.csv (effect on the addition, from the adopted engine with only the current-law rate changed).</li></ul>`)}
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
  bindUnknownPicker(ctx, main, "unk-howsure");
}
