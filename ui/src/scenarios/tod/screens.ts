// The seven TOD screens. Every number comes from the bundle (scripts/build_tod_bundle.py); the browser only selects,
// sorts and formats. Plain language first: each screen opens with what the reader is looking at.
import { dec, esc, int, pill, small } from "../../format";
import { estimateCardHTML } from "../../estimate";
import { briefSources, type BriefSource } from "../../screens/briefsources";
import { num, rangeCardHTML, sideLinesHTML } from "../../range";
import { howSureChartsHTML, type InputRow, type OtherRow } from "../../tornado";
import { twoTestsHTML } from "../../checks";
import { flatRange, type SummaryInput, type WiHomes } from "../../summary";
import type { ShellEnv } from "../types";
import { forecastYears, yearLabel, yearNumber } from "../../years";
import { mapKey, rapidMapKey, stationMap } from "./map";
import { SCEN_IDS, type AggRow, type DensityBands, type Muni, type Pilot, type ScenId, type TodBundle } from "./types";

/** The lines whose stations qualify in the modelled law (since 2026-12-14: rail, streetcar and commuter rail only). */
const RAPID_LINES = "Qualifying stations are The Hop and Kenosha streetcars and Metra's Kenosha station (commuter rail counted at the rail rate). Bus rapid transit (Madison's Rapid Route A and Milwaukee's CONNECT 1) does not qualify.";
/** The B sensitivity sentence (bus rapid transit at the rail rate; labelled, post hoc). */
const brtSentence = (s: TodBundle["statewide"]) => `Sensitivity (${s.brt_at_rail_rate.post_hoc}): with Route A and CONNECT 1 added at the stops their own buses serve, about ${int(Math.round(s.brt_at_rail_rate.central / 10) * 10)} extra homes over Years 1–5 (range ${int(Math.round(s.brt_at_rail_rate.range_low / 10) * 10)} to ${int(Math.round(s.brt_at_rail_rate.range_high / 10) * 10)}); ${s.brt_at_rail_rate.label}. Left out because ${s.brt_at_rail_rate.reason}.`;

/** A share: three significant figures from 1% (11.5%, 5.47%), two below (0.055%, 0.8%). */
export function sharePct(v: number): string {
  const p = v * 100;
  if (p === 0) return "0%";
  const a = Math.abs(p);
  return `${p < 0 ? "−" : ""}${Number(a.toPrecision(a >= 1 ? 3 : 2)).toLocaleString("en-US", { maximumFractionDigits: 3 })}%`;
}
const more = (summary: string, html: string) => `<details class="more"><summary>${esc(summary)}</summary>${html}</details>`;
const lcFirst = (s: string) => s.charAt(0).toLowerCase() + s.slice(1);
const scen = (b: TodBundle, id: ScenId) => b.statewide.scenarios.find((s) => s.id === id)!;
const signed = (v: number, d = 3) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${dec(Math.abs(v), d)}`;
/** The places the model gives extra homes (main estimate above zero), by name, for the map tint. */
const homePlaces = (b: TodBundle) => b.areas.munis.filter((m) => m.add.typical > 0).map((m) => m.name);
const placeName = (n: string) => n.replace(/ (city|village|town)$/, " ($1)");
const ext = (url: string, label: string) => `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(label)}<span class="sr-only"> (opens in a new tab)</span> ↗</a>`;

// ---- 1. Wisconsin today ------------------------------------------------------------------------
/** Order of the two density measures on the today screen (owner has not chosen which leads; swap to reorder). */
const TODAY_MEASURES: ("raw" | "ring")[] = ["raw", "ring"];
const TODAY_VIEWS: [string, string][] = [["milwaukee", "Milwaukee area"], ["madison", "Madison area"], ["kenosha", "Kenosha"]];
/** Homes per acre of land, one decimal. */
const hpa = (v: number) => dec(v, 1);
/** "Times as dense", one decimal with a times sign. */
const times = (v: number) => `${dec(v, 1)}×`;

/** The 2020 snapshot: existing homes per acre of land near Wisconsin's rail and rapid stops, beside five older non-industrial reform places. */
function densityToday(b: TodBundle, view: string): string {
  const t = b.today;
  const half = t.context.half, qtr = t.context.quarter;
  const n = t.reforms.length;
  const years = `${t.reform_years[0]}–${t.reform_years[1]}`;
  const reformName = (x: { place: string; area: string | null }) => x.area ? `${x.place} (${x.area})` : x.place;
  const cells = (x: DensityBands) => `<td class="num">${hpa(x.quarter.homes_per_acre)}</td><td class="num">${hpa(x.half.homes_per_acre)}</td>`;
  const sysByName = (nm: string) => t.systems.find((x) => x.name === nm)?.half.stops ?? 0;
  const together = `Five places together (${years})`;
  const allRows: [string, DensityBands][] = [["Wisconsin, all rail and rapid stops", t.state], ...t.systems.map((x) => [x.label, x] as [string, DensityBands]),
    [together, t.five_places], ...t.reforms.map((x) => [`${reformName(x)}, ${x.year}`, x] as [string, DensityBands])];
  const leftOut = t.left_out.map((x) => `${reformName(x)}, ${x.year}`).join("; ");
  const qtrLine = qtr.difference < 0
    ? `<li>Within ¼ mile: Wisconsin already denser (${hpa(qtr.wisconsin)} vs ${hpa(qtr.five_places)}).</li>`
    : `<li>Within ¼ mile: about ${int(qtr.extra_homes_rounded)} more homes (${hpa(qtr.wisconsin)} vs ${hpa(qtr.five_places)}).</li>`;
  // measure 1: raw homes per acre near the stops
  const rawBlock = `<div data-testid="density-raw">
  <div>
    <section class="card" aria-labelledby="h-density-wi"><h3 id="h-density-wi">Wisconsin, by transit system</h3>
      <div class="table-wrap"><table class="data tod-density" data-testid="density-wi-table"><caption>Existing homes per acre of land near rail and rapid stops, ${t.year} census</caption>
        <thead><tr><th scope="col">Transit system</th><th scope="col" class="num">Stops</th><th scope="col" class="num">Homes per acre, within ¼ mile</th><th scope="col" class="num">Homes per acre, within ½ mile</th></tr></thead>
        <tbody>${t.systems.map((x) => `<tr><th scope="row">${esc(x.label)}<br><span class="small muted">${esc(x.lines)}</span></th><td class="num">${int(x.half.stops)}</td>${cells(x)}</tr>`).join("")}
        <tr><th scope="row"><strong>Wisconsin, all</strong></th><td class="num"><strong>${int(t.state.half.stops)}</strong></td>${cells(t.state)}</tr></tbody></table></div>
      <p class="small muted">BRT is bus rapid transit.</p></section>
    <section class="card" aria-labelledby="h-density-five"><h3 id="h-density-five">Five places that upzoned near rail, ${years}</h3>
      <div class="table-wrap"><table class="data tod-density" data-testid="density-five-table"><caption>Existing homes per acre of land near each place's reform stops, ${t.year} census</caption>
        <thead><tr><th scope="col">Place, year upzoned</th><th scope="col" class="num">Stops</th><th scope="col" class="num">Homes per acre, within ¼ mile</th><th scope="col" class="num">Homes per acre, within ½ mile</th></tr></thead>
        <tbody>${t.reforms.map((x) => `<tr><th scope="row">${esc(reformName(x))}, ${x.year}</th><td class="num">${int(x.half.stops)}</td>${cells(x)}</tr>`).join("")}
        <tr><th scope="row"><strong>Five places together</strong></th><td class="num"><strong>${int(t.five_places.half.stops)}</strong></td>${cells(t.five_places)}</tr></tbody></table></div>
      <p class="small muted">Only the stops each reform upzoned.${t.stops_counted_twice > 0 ? ` Together counts each stop once (${int(t.five_places.half.stops)}, not ${int(t.five_places.half.stops + t.stops_counted_twice)}).` : ""}${leftOut ? ` Industrial rezones left out: ${esc(leftOut)}.` : ""}</p></section>
  </div>
  ${more("Show homes and acres of land", `<div class="table-wrap"><table class="data tod-density" data-testid="density-detail-table"><caption>Existing homes and acres of land near the stops and ½ to 1 mile away, ${t.year} census</caption>
    <thead><tr><th scope="col">Stops</th><th scope="col" class="num">Homes, within ¼ mile</th><th scope="col" class="num">Land acres, within ¼ mile</th><th scope="col" class="num">Homes, within ½ mile</th><th scope="col" class="num">Land acres, within ½ mile</th><th scope="col" class="num">Homes, ½ to 1 mile away</th><th scope="col" class="num">Land acres, ½ to 1 mile away</th></tr></thead>
    <tbody>${allRows.map(([nm, x]) => `<tr><th scope="row">${esc(nm)}</th><td class="num">${int(x.quarter.homes)}</td><td class="num">${int(x.quarter.acres)}</td><td class="num">${int(x.half.homes)}</td><td class="num">${int(x.half.acres)}</td><td class="num">${int(x.ring.homes)}</td><td class="num">${int(x.ring.acres)}</td></tr>`).join("")}</tbody></table></div>`)}
</div>`;
  // measure 2: near the stops compared with the ring ½–1 mile away (the same city's nearby neighborhoods)
  const ringRow = (nm: string, x: DensityBands, strong = false) => {
    const w = (v: string) => strong ? `<strong>${v}</strong>` : v;
    return `<tr><th scope="row">${w(esc(nm))}</th><td class="num">${w(hpa(x.ring.homes_per_acre))}</td><td class="num">${w(times(x.vs_ring.quarter))}</td><td class="num">${w(times(x.vs_ring.half))}</td></tr>`;
  };
  const ringBlock = `<section class="card" aria-labelledby="h-density-ring" data-testid="density-ring"><h3 id="h-density-ring">Near the stops compared with ½ to 1 mile away</h3>
    <ul class="tod-points">
      <li>${esc(t.ring_caveats[0])}</li>
      <li>Within ½ mile, Wisconsin: <strong data-testid="ring-half-wi">${times(t.state.vs_ring.half)}</strong> the ring.</li>
      <li>Five places together: <strong data-testid="ring-half-five">${times(t.five_places.vs_ring.half)}</strong> the ring.</li>
      ${t.ring_caveats.slice(1).map((c) => `<li>${esc(c)}</li>`).join("")}
    </ul>
    <div class="table-wrap"><table class="data tod-density" data-testid="density-ring-table"><caption>Homes per acre of land ½ to 1 mile from the stops, and how many times as dense the land near the stops is, ${t.year} census</caption>
      <thead><tr><th scope="col">Stops</th><th scope="col" class="num">Homes per acre, ½ to 1 mile away</th><th scope="col" class="num">Times as dense within ¼ mile</th><th scope="col" class="num">Times as dense within ½ mile</th></tr></thead>
      <tbody><tr><th scope="rowgroup" colspan="4" class="tod-group">Wisconsin</th></tr>${t.systems.map((x) => ringRow(x.label, x)).join("")}${ringRow("Wisconsin, all", t.state, true)}</tbody>
      <tbody><tr><th scope="rowgroup" colspan="4" class="tod-group">${n === 5 ? "Five" : int(n)} places that upzoned near rail, ${years}</th></tr>${t.reforms.map((x) => ringRow(`${reformName(x)}, ${x.year}`, x)).join("")}${ringRow("Five places together", t.five_places, true)}</tbody></table></div>
    <p class="small muted">Times as dense = homes per acre near the stops ÷ homes per acre ½ to 1 mile away. ${pill("calculated")}</p>
  </section>`;
  return `
  <h2 class="section-h" id="h-density">How built-up the land near rail and rapid stops is</h2>
  <ul class="tod-points">
    <li>One snapshot: the ${t.year} census.</li>
    <li>Existing homes per acre of land.</li>
    <li>Beside five places that upzoned long ago.</li>
    <li>Industrial rezones left out.</li>
  </ul>
  <div class="tiles tiles-3" data-testid="density-tiles">
    <section class="tile" aria-labelledby="t-rapid-stops"><h3 id="t-rapid-stops" class="tile-label">Rail and rapid transit stops</h3>
      <p class="tile-num" data-testid="rapid-stops">${int(t.stops_total)}</p>
      <p class="tile-sub">Milwaukee ${int(sysByName("Milwaukee"))} · Madison ${int(sysByName("Madison"))} · Kenosha ${int(sysByName("Kenosha"))} ${pill("observed")}</p>
      <p class="tile-note">Bus rapid transit, streetcar and commuter rail stops located in Wisconsin (Kenosha includes the Metra station). Each direction of a street counts once.</p></section>
    <section class="tile tile-accent" aria-labelledby="t-hpa-half"><h3 id="t-hpa-half" class="tile-label">Homes per acre within ½ mile</h3>
      <p class="tile-num" data-testid="hpa-half">${hpa(t.state.half.homes_per_acre)}</p>
      <p class="tile-sub">Five older reform places: <strong data-testid="hpa-half-five">${hpa(t.five_places.half.homes_per_acre)}</strong> ${pill("calculated")}</p>
      <p class="tile-note">Wisconsin: ${int(t.state.half.homes)} homes on ${int(t.state.half.acres)} acres of land.</p></section>
    <section class="tile" aria-labelledby="t-hpa-qtr"><h3 id="t-hpa-qtr" class="tile-label">Homes per acre within ¼ mile</h3>
      <p class="tile-num" data-testid="hpa-quarter">${hpa(t.state.quarter.homes_per_acre)}</p>
      <p class="tile-sub">Five older reform places: <strong data-testid="hpa-quarter-five">${hpa(t.five_places.quarter.homes_per_acre)}</strong> ${pill("calculated")}</p>
      <p class="tile-note">Wisconsin: ${int(t.state.quarter.homes)} homes on ${int(t.state.quarter.acres)} acres of land.</p></section>
  </div>
  <section class="card" aria-labelledby="h-density-map"><h3 id="h-density-map">Where the stops are</h3>
    <form id="tod-today-view"><fieldset class="seg"><legend>Map area</legend>${TODAY_VIEWS.map(([v, l]) => `<label><input type="radio" name="tod-today-view" value="${v}" ${view === v ? "checked" : ""}> ${l}</label>`).join("")}</fieldset></form>
    ${stationMap(b.map, { view, rapidOnly: true, labels: ["Milwaukee city", "Wauwatosa city", "Madison city", "Kenosha city"], title: `Rail, streetcar and commuter rail stations: ${TODAY_VIEWS.find(([v]) => v === view)![1]}`, desc: "Dots are rail, streetcar and commuter rail stations. The circle is land within ¼ mile." })}
    ${rapidMapKey()}
  </section>
${TODAY_MEASURES.map((m) => (m === "raw" ? rawBlock : ringBlock)).join("")}
  <div class="grid-2">
    <section class="card" aria-labelledby="h-density-gap" data-testid="density-context"><h3 id="h-density-gap">If Wisconsin matched the five places</h3>
      <ul class="tod-points">
        <li>Within ½ mile: ${hpa(half.wisconsin)} vs ${hpa(half.five_places)} homes per acre.</li>
        <li>At ${hpa(half.five_places)}: about <strong data-testid="density-extra">${int(half.extra_homes_rounded)}</strong> more homes (${half.extra_share >= 0 ? "+" : "−"}${Math.round(Math.abs(half.extra_share) * 100)}%).</li>
        ${qtrLine}
      </ul>
      <p class="small muted">${dec(half.difference, 3)} more homes per acre × ${int(half.acres)} acres of land within ½ mile ≈ ${int(half.extra_homes)} homes, beside ${int(half.homes)} there now. ${pill("calculated")} A what-if for scale, not a forecast.</p></section>
    <section class="card" aria-labelledby="h-density-care" data-testid="density-caveats"><h3 id="h-density-care">Read with care</h3>
      <ul class="tod-points">${t.caveats.map((c) => `<li>${esc(c)}</li>`).join("")}</ul>
      <p class="small muted">${esc(t.source)}</p></section>
  </div>
  <h2 class="section-h" id="h-law-counts">Which stops and homes the law counts</h2>`;
}

export function today(b: TodBundle, env: ShellEnv, params: URLSearchParams, main: HTMLElement): void {
  const s = b.statewide;
  const view = TODAY_VIEWS.some(([v]) => v === params.get("view")) ? params.get("view")! : "milwaukee";
  const max = Math.max(...s.ladder.map((l) => l.homes));
  main.innerHTML = `
  <h1>Homes near qualifying stations in Wisconsin today</h1>
  <p class="lede">The modelled law: ${esc(s.district.law)} ${esc(s.district.qualifying)} This page shows how many homes are near qualifying stations today, how many new homes are expected there without the law, and which transit lines count. Homes are housing units; new homes are counted when the building permit is issued.</p>
  <div class="tiles tiles-3">
    <section class="tile tile-accent"><h2 class="tile-label">Homes near qualifying stops</h2>
      <p class="tile-num" data-testid="stock-homes">${int(s.stock_homes)}</p>
      <p class="tile-sub">of ${int(s.state_homes)} homes in Wisconsin in the 2020 census (${sharePct(s.stock_homes / s.state_homes)}) ${pill("observed")}</p>
      <p class="tile-note">Within ¼ mile of a rail, streetcar or commuter rail station (the main case, since 14 December 2026; before, ½ mile of rail and rapid transit and ¼ mile of 15-minute buses). Counted from 2020 census blocks. To compare reforms, the tool uses Wisconsin's newer count of <span data-testid="acs-homes">${int(s.acs_homes)}</span> homes (ACS 2020–2024).</p></section>
    <section class="tile"><h2 class="tile-label">New homes expected near these stops under current law, Years 1–5</h2>
      <p class="tile-num" data-testid="baseline-total">${int(s.baseline.total)}</p>
      <p class="tile-sub">homes permitted over five years (range ${int(s.baseline.low_total)}–${int(s.baseline.high_total)}) ${pill("calculated")}</p>
      <p class="tile-note">That is ${sharePct(s.baseline.total / s.state_baseline_total)} of the ${int(s.state_baseline_total)} homes Wisconsin is expected to permit statewide over Years 1–5: each place's expected permits times its share of homes near stops.</p></section>
    <section class="tile"><h2 class="tile-label">Share in the cities of Milwaukee and Madison</h2>
      <p class="tile-num" data-testid="two-cities-share">${sharePct(s.homes_two_cities.share)}</p>
      <p class="tile-sub">${int(s.homes_two_cities.milwaukee)} homes in Milwaukee and ${int(s.homes_two_cities.madison)} in Madison, of the ${int(s.stock_homes)} ${pill("observed")}</p>
      <p class="tile-note">No bus route outside the Milwaukee and Madison areas runs every 15 minutes. The Kenosha streetcar is the one qualifying line elsewhere.</p></section>
  </div>
  ${densityToday(b, view)}
  <section class="card"><h2>How many homes count as "near a qualifying station"</h2>
    <p>It depends on the definition. From the narrowest to the widest, with the main case in bold:</p>
    <div class="tod-bars" role="img" aria-label="${esc(`Homes near stops by definition, 2020 census: ${s.ladder.map((l) => `${l.label}: ${int(l.homes)}`).join("; ")}. The table below has the same values.`)}">
      ${s.ladder.map((l) => `<div class="tod-bar-row${l.main ? " is-main" : ""}${l.context ? " is-context" : ""}" aria-hidden="true"><span>${esc(l.label)}</span><span class="tod-bar-track"><span class="tod-bar-fill" style="width:${(l.homes / max) * 100}%"></span></span><span class="tod-bar-val">${int(l.homes)}</span></div>`).join("")}
    </div>
    <div class="table-wrap"><table class="data" data-testid="ladder-table"><caption>Homes near stops by definition, narrowest to widest (2020 census)</caption>
      <thead><tr><th scope="col">Definition</th><th scope="col" class="num">Qualifying stops</th><th scope="col" class="num">Homes nearby</th><th scope="col" class="num">Share of Wisconsin's ${int(s.state_homes)} homes (2020 census)</th></tr></thead>
      <tbody>${s.ladder.map((l) => `<tr><th scope="row">${l.main ? `<strong>${esc(l.label)}</strong>` : esc(l.label)}</th><td class="num">${int(l.stops)}</td><td class="num">${int(l.homes)}</td><td class="num">${sharePct(l.share_of_state)}</td></tr>`).join("")}</tbody></table></div>
    <p class="small muted">Stops counted as boarding points (each direction of a street counts once). Rail and rapid transit means The Hop and Kenosha streetcars, Metra's Kenosha station, CONNECT 1 and Madison's Rapid Route A; only the rail, streetcar and commuter rail stations qualify for the law. Amtrak stations are left out because their service is too infrequent. ${pill("observed")}</p></section>
  <section class="card" data-testid="law-district"><h2>What the modelled law does</h2>
    <ul class="tod-points">
      <li>Who: every city with rail, streetcar or commuter rail stations.</li>
      <li>Where: within ${esc(s.district.radius)} of qualifying rail, streetcar and commuter rail stations.</li>
      <li>How much: over ${sharePct(s.district.share)} of the lot acres there.</li>
      <li>What: apartments by right, up to ${int(s.district.height_ft)} ft (${int(s.district.stories)} stories).</li>
      <li>Parking: ${esc(s.district.parking)}.</li>
      <li>Which land: the city picks.</li>
    </ul>
    <p class="small muted">${esc(s.district.text)} Land beyond ¼ mile counts zero. ${esc(RAPID_LINES)} The modelled law requires no affordable homes. ${esc(s.district.parking_method)} The 15% follows the ${int(s.district.places)} US places the numbers come from.</p></section>
  <section class="card"><h2>The transit lines that qualify</h2>
    <div class="table-wrap"><table class="data" data-testid="agencies-table"><caption>Qualifying stops by transit system (main case unless marked)</caption>
      <thead><tr><th scope="col">Transit system and lines</th><th scope="col" class="num">Rail or rapid stops</th><th scope="col" class="num">15-minute bus stops</th><th scope="col" class="num">20-minute bus stops (wider case only)</th></tr></thead>
      <tbody>${s.agencies.map((a) => `<tr><th scope="row"><strong>${esc(a.agency)}</strong><br><span class="small">${esc(a.lines)}</span></th><td class="num">${int(a.rapid)}</td><td class="num">${int(a.bus15)}</td><td class="num">${int(a.bus20_only)}</td></tr>`).join("")}</tbody></table></div>
    <p class="small muted">Green Bay has no current schedule file, so none of its routes could be tested and none counts. A map of the station areas is on <a href="${env.link("/where")}">Where</a>.</p></section>
  <p><a class="button" href="${env.link("/summary")}">What a statewide TOD law would add →</a></p>`;
  main.querySelectorAll<HTMLInputElement>('input[name="tod-today-view"]').forEach((i) => i.addEventListener("change", () => {
    const q = new URLSearchParams(params);
    q.set("view", i.value);
    env.replaceQuery(q); env.refresh(); env.announce(`Map: ${TODAY_VIEWS.find(([v]) => v === i.value)![1]}.`);
  }));
}

// ---- 2. Statewide comparison --------------------------------------------------------------------
const TOD_SCOPE_UNIT = "extra homes near qualifying stations over Years 1–5";
export function todRangeCard(b: TodBundle, headingLevel: 2 | 3 = 2, testid = "range-card"): string {
  return rangeCardHTML({ title: "Extra homes from the law: the projected range (90%)", range: b.statewide.range90, baselineTotal: b.statewide.state_baseline_total, testid, headingLevel });
}
/** The record-year warning, checked at the range's high end. */
const andList = (xs: string[]): string => (xs.length < 2 ? xs.join("") : `${xs.slice(0, -1).join(", ")} and ${xs[xs.length - 1]}`);
/** Forecast years in running text: "Year 3", "Years 1, 3 and 4". */
const yearsList = (ys: number[]): string => (ys.length < 2 ? ys.map((y) => yearLabel(y)).join("") : `Years ${andList(ys.map((y) => String(yearNumber(y))))}`);

function recordNote(b: TodBundle): string {
  const R = b.statewide.range90, rc = R.record_check_high ?? [];
  const over = rc.filter((x) => x.years_above_own_record.length);
  if (!over.length) return "";
  const top = rc.filter((x) => x.above_observed_max);
  return `<div class="note-box" role="note" data-testid="record-years"><p><strong>Above the metros' own records at the high end.</strong> At the range's high end (${num(R.high)} extra homes), apartment permitting (current law plus the law) would pass the metro's own record year in ${over.map((x) => `${esc(x.metro)} ${yearsList(x.years_above_own_record)}`).join("; ")}. ${top.length ? `In ${top.map((x) => `${esc(x.metro)} (${dec(x.peak_total_per_1000, 1)} apartment homes per 1,000 existing homes in ${yearLabel(x.peak_year)})`).join(" and ")} it would also pass the busiest year any of 79 comparable US metros has recorded (${dec(top[0].observed_max, 1)} per 1,000).` : "No metro would pass the busiest year any comparable US metro has recorded."} The scale check above has the details.</p></div>`;
}

/** The TOD Summary: the shared component fed from the TOD bundle. */
/** "The policy" on the TOD Summary: the owner's law text (2026-12-14), read from the bundle's district fields. */
export function todPolicyText(d: TodBundle["statewide"]["district"]): string {
  return `${d.law} ${d.qualifying}`;
}

export function todSummaryInput(b: TodBundle, homes: WiHomes, env: ShellEnv): SummaryInput {
  const s = b.statewide, y = s.baseline.years;
  return {
    id: "tod", title: "Transit-oriented development", law: `zones apartments by right, up to ${int(s.district.height_ft)} ft (${int(s.district.stories)} stories) with no parking minimums, on over ${sharePct(s.district.share)} of the lot acres within ${s.district.radius} of qualifying rail, streetcar and commuter rail stations`,
    modeled: [s.district.text, `A major transit stop here is a rail, streetcar or commuter rail station, and the proximity threshold is ${s.district.radius}: land beyond it counts zero. ${RAPID_LINES}`, brtSentence(s), s.district.parking_method],
    // owner, 2026-11-11 20:23: the ADU Summary pattern (policy beside the estimate; modeled + benchmark under the chart)
    policy: todPolicyText(s.district), sentence: false, policyBeside: true,
    scopeLink: { href: env.link(`/why?section=${TOD_IN_OUT_ID}`), label: "Why → In and out of the model", text: `For the ${b.why.in_out.places.length} places behind the range, and the places left out, see` },
    unit: "homes near qualifying stations", chartName: "Homes permitted near qualifying stations", range: s.range90, rangeFlat: flatRange(s.range90),
    sideLines: s.side_lines.filter((x) => x.where === "chart"),
    base: { central: y.map((r) => r.central), low: y.map((r) => r.low), high: y.map((r) => r.high) },
    baseName: "homes permitted near stops under current law", homes,
  };
}

/** The former Statewide comparison, now How sure's Details: timing, the range card, every side line, the record-year
 *  note, the yearly table and "How big is that?". The chart is on Summary. */
function todDetails(b: TodBundle): string {
  const s = b.statewide;
  const base = s.baseline;
  const R = s.range90;
  return `
  <h2 class="section-h" id="h-details" data-testid="details">Details</h2>
  <div class="note-box" role="note" data-testid="timing-caveat"><p><strong>About timing.</strong> ${esc(s.timing_caveat)}</p></div>
  ${todRangeCard(b, 3)}
  <section class="card" aria-labelledby="h-tod-side"><h3 id="h-tod-side">Comparison scenarios</h3>
    ${sideLinesHTML(s.side_lines.filter((x) => x.where === "chart"), TOD_SCOPE_UNIT, "side-lines", "Drawn on the Summary chart. Scenarios can sit outside the range; they do not change it.")}
    ${s.side_lines.some((x) => x.where !== "chart") ? sideLinesHTML(s.side_lines.filter((x) => x.where !== "chart"), TOD_SCOPE_UNIT, "howsure-side-lines", "Shown here only. None changes the projected range.") : ""}</section>
  ${recordNote(b)}
  <section class="card" aria-labelledby="h-tod-years"><h3 id="h-tod-years">Homes permitted near stops each year</h3>
    <div class="table-wrap"><table class="data" data-testid="compare-table"><caption>Homes permitted near qualifying stations: current law, and the law's extra homes as a projected range</caption>
      <thead><tr><th scope="col">Year</th><th scope="col" class="num">Current law</th><th scope="col" class="num">Current law: low</th><th scope="col" class="num">Current law: high</th><th scope="col" class="num">Extra with the law: low end</th><th scope="col" class="num">Extra with the law: high end</th></tr></thead>
      <tbody>${base.years.map((y, i) => `<tr><th scope="row">${yearLabel(y.year)}</th><td class="num">${int(y.central)}</td><td class="num">${int(y.low)}</td><td class="num">${int(y.high)}</td><td class="num">${int(R.years[i].low)}</td><td class="num">${int(R.years[i].high)}</td></tr>`).join("")}
      <tr><th scope="row">Years 1–5</th><td class="num">${int(base.total)}</td><td class="num">${int(base.low_total)}</td><td class="num">${int(base.high_total)}</td><td class="num" data-testid="table-range-low">${num(R.low)}</td><td class="num" data-testid="table-range-high">${num(R.high)}</td></tr></tbody></table></div>
    <p class="small" data-testid="median-note">${esc(s.median_line.note)}</p>
    <p class="small muted">Current law near stops is held at each place's 2023–2025 average, so it is flat; its range (${int(base.low_total)}–${int(base.high_total)} over five years) comes from Wisconsin's own five-year swings. ${esc(R.years_method ?? "")} The yearly ends are not added to current law's own range. The yearly split follows a smooth build-up fitted to the 11 places' yearly effects (chosen after the measured ramp was seen; the win depends on 3 of 10 places; timing only). The former New York timing is in the tables above. Yearly rows may not add exactly to the totals because of rounding.</p></section>
  <section class="card" aria-labelledby="h-tod-big"><h3 id="h-tod-big">How big is that?</h3>
    <p data-testid="compare-size">The law adds ${num(R.low)} to ${num(R.high)} homes (projected range) to the ${int(base.total)} expected near stops under current law over Years 1–5: ${sharePct(R.low / base.total)} to ${sharePct(R.high / base.total)} more. Against all new homes in Wisconsin, that is about ${int(R.low / 5)} to ${int(R.high / 5)} extra homes a year, ${sharePct(R.low / s.state_baseline_total)} to ${sharePct(R.high / s.state_baseline_total)} of the ${int(s.state_baseline_per_year)} homes a year Wisconsin is expected to permit under current law (all homes, all places), or ${sharePct(R.low / s.acs_homes)} to ${sharePct(R.high / s.acs_homes)} of Wisconsin's ${int(s.acs_homes)} homes (ACS 2020–2024).</p>
    <p class="small muted" data-testid="shared-unit">These are homes in issued building permits, not completed homes, compared with current law in the same places. The homes near stops are part of Wisconsin's all-homes count, and the reforms overlap (homes near stops can gain from other reforms too), so the extra homes of different reforms are never added together. Station-area shares use the 2020 census, because the station areas are built from census blocks.</p></section>`;
}

// ---- 3. Where ------------------------------------------------------------------------------------
type Level = "place" | "county" | "assembly" | "senate";
const LEVELS: [Level, string][] = [["place", "Cities, villages and towns"], ["county", "Counties"], ["assembly", "Assembly districts"], ["senate", "Senate districts"]];
const VIEWS: [string, string][] = [["milwaukee", "Milwaukee area"], ["madison", "Madison area"], ["kenosha", "Kenosha"]];

/** Where page scenario names (owner, 2026-11-13): numbered 1–3 in SCEN_IDS order (rezoned lots only, then the
 *  11-place average, then scaled to 15%); each toggle shows its statewide total from the bundle, and keeps the full
 *  scenario name as its accessible name. */
const WHERE_NAMES: Record<ScenId, string> = { little: "rezoned lots only", typical: "the 11-place average", strong: "scaled to 15%" };
// 2026-12-16: the same scenario names as the Summary chart (no "Scenario 1–3" numbers)
const WHERE_SHORT: Record<ScenId, string> = { little: "Edge test", typical: "Average district place", strong: "Average scaled to a 15% district" };
const whereNo = (id: ScenId): string => WHERE_SHORT[id];
function scenRadios(b: TodBundle, name: string, current: ScenId): string {
  return `<fieldset class="seg"><legend>Way to count</legend>${SCEN_IDS.map((id) => `<label><input type="radio" name="${name}" value="${id}" ${current === id ? "checked" : ""} aria-label="${esc(`${whereNo(id)}, ${WHERE_NAMES[id]}: ${int(scen(b, id).additional_total)} extra homes`)}"> ${esc(whereNo(id))} (${int(scen(b, id).additional_total)} extra homes)</label>`).join("")}</fieldset>`;
}

export function where(b: TodBundle, env: ShellEnv, params: URLSearchParams, main: HTMLElement): void {
  const sid = (SCEN_IDS.includes(params.get("s") as ScenId) ? params.get("s") : "typical") as ScenId;
  const level = (LEVELS.some(([l]) => l === params.get("level")) ? params.get("level") : "place") as Level;
  const view = VIEWS.some(([v]) => v === params.get("view")) ? params.get("view")! : "milwaukee";
  const sortKey = ["name", "homes", "baseline", "add"].includes(params.get("sort") ?? "") ? params.get("sort")! : "add";
  const dir = params.get("dir") === "asc" ? "asc" : "desc";
  const A = b.areas;
  const sc = scen(b, sid);
  const metroName = Object.fromEntries(A.metros.map((m) => [m.id, m.name]));
  type Row = { name: string; sub?: string; homes?: number; baseline: number; all: number; add: number; county?: string; metro?: string; qacres?: number };
  let rows: Row[];
  let others = 0;
  if (level === "place") rows = A.munis.filter((m: Muni) => m.quarter_acres > 0 || m.homes_near > 0 || SCEN_IDS.some((id) => m.add[id] > 0)).map((m: Muni) => ({ name: placeName(m.name), county: m.county, metro: metroName[m.metro], homes: m.homes_near, baseline: m.baseline, all: m.all_baseline, add: m.add[sid], qacres: m.quarter_acres }));
  else {
    const src = level === "county" ? A.counties : level === "assembly" ? A.assembly : A.senate;
    rows = src.rows.map((r: AggRow) => ({ name: r.name, baseline: r.baseline, all: r.all_baseline, add: r.add[sid] }));
    others = src.total_count - src.rows.length;
  }
  const val = (r: Row) => (sortKey === "name" ? r.name : sortKey === "homes" ? r.homes ?? 0 : sortKey === "baseline" ? r.baseline : r.add);
  rows.sort((a, z) => { const x = val(a), y = val(z); const c = typeof x === "string" ? x.localeCompare(y as string) : (x as number) - (y as number); return dir === "asc" ? c : -c; });
  const cols: [string, string, boolean][] = [["name", level === "place" ? "Place" : level === "county" ? "County" : "District", false]];
  if (level === "place") cols.push(["homes", "Homes near stops", true]);
  cols.push(["baseline", "Permitted near stops, current law", true], ["add", `Extra homes (${whereNo(sid)})`, true]);
  const head = cols.map(([k, label, num]) => {
    const on = sortKey === k;
    return `<th scope="col" class="${num ? "num" : ""}"${on ? ` aria-sort="${dir === "asc" ? "ascending" : "descending"}"` : ""}><button type="button" class="tod-sort-btn" id="sort-${k}" data-sort="${k}">${esc(label)}<span class="tod-sort-ind" aria-hidden="true">${on ? (dir === "asc" ? "▲" : "▼") : "↕"}</span></button></th>`;
  });
  if (level === "place") head.splice(1, 0, `<th scope="col">County and area</th>`, `<th scope="col" class="num">Land within ¼ mile of rail, streetcar or commuter rail stations (acres)</th>`);
  head.push(`<th scope="col" class="num">Extra homes, projected range</th>`, `<th scope="col" class="num">Extra a year, of all new homes a year there</th>`);
  const R = b.statewide.range90;
  const rangeCell = (r: Row) => { const sh = r.add / sc.additional_total; return `<td class="num">${small(sh * R.low)} to ${small(sh * R.high)}</td>`; };
  // AQ-054 shared unit by area: extra homes a year against the area's all-housing baseline; no percentage where
  // fewer than MIN_ALL homes a year are expected (a percentage of almost nothing would mislead)
  const MIN_ALL = 5;
  const sharedCell = (r: Row) => { const a = r.add / 5, all = r.all / 5; return `<td class="num">${small(a)} <span class="small muted">of ${small(all)}${all >= MIN_ALL ? ` (+${sharePct(a / all)})` : ""}</span></td>`; };
  const labels = A.munis.slice(0, 10).map((m) => m.name);
  // the intro's land shares: each place's lot acres within ¼ mile of rail and rapid stops, largest first
  const landPlaces = A.munis.filter((m: Muni) => m.quarter_acres > 0).sort((x: Muni, y: Muni) => y.quarter_acres - x.quarter_acres);
  const landTotal = landPlaces.reduce((a: number, m: Muni) => a + m.quarter_acres, 0);
  const landTop = landPlaces.slice(0, 4), landRest = landPlaces.length - landTop.length;
  const landTxt = (m: Muni) => `${esc(m.name.replace(/ (city|village|town)$/, ""))} (${Math.round((m.quarter_acres / landTotal) * 100)}%)`;
  const io = b.why.in_out;
  // places in a metro with land within ¼ mile of rail and rapid stops (where the law's district can go), from the bundle
  const lawPlaces = (metro: string) => A.munis.filter((x: Muni) => x.metro === metro && x.quarter_acres > 0).length;
  const shMin = Math.min(...io.places.map((p) => p.share)), shMax = Math.max(...io.places.map((p) => p.share));
  main.innerHTML = `
  <h1>Where we expect the extra homes</h1>
  <p class="lede" data-testid="where-intro">The law would require cities to zone an apartment district on over ${sharePct(b.statewide.district.share)} of the land within ¼ mile of rail, streetcar or commuter rail stations. Most of that land is in ${landTop.slice(0, 2).map(landTxt).join(" and ")}.${landTop.length > 2 ? ` The rest is in ${landTop.slice(2, 4).map(landTxt).join(", ")}${landRest ? ` and ${landRest} smaller ${landRest === 1 ? "place" : "places"}` : ""}.` : ""} Each place gets the same share of the extra homes as its share of that land (in lot acres). Totals are Years 1–5.</p>
  <section class="card"><h2>Station areas on a map</h2>
    <form id="tod-where-view"><fieldset class="seg"><legend>Map area</legend>${VIEWS.map(([v, l]) => `<label><input type="radio" name="tod-view" value="${v}" ${view === v ? "checked" : ""}> ${l}</label>`).join("")}</fieldset></form>
    ${stationMap(b.map, { view, labels, homes: homePlaces(b), title: `Station areas: ${VIEWS.find(([v]) => v === view)![1]}`, desc: `Shaded circles show land within ¼ mile of rail, streetcar or commuter rail stations. Bus rapid transit and 15-minute bus stops are pale dots: they do not qualify. Tinted places are those the model gives extra homes. The table below has the numbers by place.` })}
    ${mapKey()}
    ${view === "madison" ? `<p class="small" data-testid="madison-no-station">Madison has no qualifying station. Its bus rapid transit (Rapid Route A) does not qualify, so the law adds no homes in the Madison area.</p>` : ""}
    <p class="small muted">Stops from the federal National Transit Map. Place outlines are simplified. The map shows where the law would apply, not where homes will be built.</p></section>
  <section class="card"><h2>By place and district</h2>
    <form id="tod-where-level"><fieldset class="seg"><legend>Show by</legend>${LEVELS.map(([l, t]) => `<label><input type="radio" name="tod-level" value="${l}" ${level === l ? "checked" : ""}> ${t}</label>`).join("")}</fieldset></form>
    <div class="table-wrap"><table class="data" data-testid="where-table"><caption>Extra homes, ${esc(whereNo(sid))}, by ${esc(LEVELS.find(([l]) => l === level)![1].toLowerCase())}, Years 1–5 (statewide total ${int(sc.additional_total)}). Select a column heading to sort.</caption>
      <thead><tr>${head.join("")}</tr></thead>
      <tbody>${rows.map((r) => `<tr><th scope="row">${esc(r.name)}</th>${level === "place" ? `<td>${esc(r.county ?? "")}<br><span class="small muted">${esc(r.metro ?? "")}</span></td><td class="num">${int(r.qacres ?? 0)}</td><td class="num">${int(r.homes)}</td>` : ""}<td class="num">${small(r.baseline)}</td><td class="num">${small(r.add)}</td>${rangeCell(r)}${sharedCell(r)}</tr>`).join("")}</tbody></table></div>
    ${A.few_homes_places.length ? `<p class="small" data-testid="few-homes-note">Some places get extra homes though few or no homes are near their stops today (${esc(A.few_homes_places.map((n) => n.replace(/ (city|village|town)$/, " ($1)")).join(", "))}). Extra homes are placed in proportion to land within ¼ mile of rail and rapid stops, which includes vacant and commercial land, not in proportion to existing homes.</p>` : ""}
    ${A.low_permit_places.length ? `<p class="small" data-testid="low-permit-note">Current-law permits come from Census building-permit counts. ${A.low_permit_places.map((x) => `${esc(x.name.replace(/ (city|village|town)$/, ""))} reported ${x.units.map((u) => int(u)).join(", ")} new homes a year in ${x.years[0]}–${x.years[x.years.length - 1]}, ${x.units_5plus ? `${int(x.units_5plus)} of them apartments` : "none of them apartments"}`).join("; ")}. Those low figures make current law there very small next to the law's extra homes, and may be an under-count like the one found for Milwaukee's apartments.</p>` : ""}
    <p class="small muted">${others ? `The other ${others} ${level === "county" ? "counties" : "districts"} have no qualifying stops and are left out. ` : ""}Each place's share of the statewide extra homes is its share of Wisconsin's land (lot acres) within ¼ mile of rail, streetcar or commuter rail stations, because the model spreads the district at random over that land. District figures split each place's numbers as its detached homes are split, an approximation. The last column compares the extra homes a year with all the homes the area is expected to permit a year under current law (the statewide all-housing forecast, ${int(b.statewide.state_baseline_per_year)} a year); no percentage is shown where fewer than ${MIN_ALL} a year are expected. "under 1" means more than zero but less than half a home. Rows may not add exactly because of rounding.</p>
    <p class="small muted" data-testid="where-over-note">Where the extra homes a year are more than all new homes a year there, as in Milwaukee, the Census count of all new homes in that place is likely too low. Milwaukee's Census permit counts miss some of the homes the city permits, so read its percentage as a rough upper bound.</p>
    <p class="small muted" data-testid="where-range-note">Each area's projected range is the statewide projected range (${num(b.statewide.range90.low)} to ${num(b.statewide.range90.high)} extra homes, Years 1–5) times the area's share.</p></section>
  <section class="card" data-testid="where-scenarios"><h2>Three ways to count the extra homes</h2>
    <p>To build our projected range, we studied ${io.places.length} places that zoned a mapped apartment district within ¼ mile of their stops. Their districts covered about ${sharePct(io.mean_share)} of that land on average (from ${Math.round(shMin * 100)}% to ${Math.round(shMax * 100)}%). We also looked at ${io.out_broad.length} places that upzoned half or more of the land near their stops, but left them out, because the law zones a district, not most of the land.</p>
    <p>The tool's main estimate and projected range use the second way, the average district place. Pick a way to see the extra homes in each place:</p>
    <ul>
      <li><strong>${whereNo("little")}, rezoned lots only (${int(scen(b, "little").additional_total)} extra homes):</strong> only the gain on the rezoned lots themselves. We measured it just inside versus just outside district edges, in ${io.edge.places.length} places. A low-end check.</li>
      <li><strong>${whereNo("typical")}, ${io.places.length} places (${int(scen(b, "typical").additional_total)} extra homes):</strong> how the ${io.places.length} district places did on average, at their ${sharePct(io.mean_share)} of land. <strong>This is the main estimate.</strong> The projected range and every other page use it.</li>
      <li><strong>${whereNo("strong")} (${int(scen(b, "strong").additional_total)} extra homes):</strong> the same average, scaled up because the law covers ${sharePct(b.statewide.district.share)} of the land. A higher view, not the main estimate.</li>
    </ul>
    <p class="small muted">All figures are extra homes permitted over Years 1–5.</p>
  <form id="tod-where-scen">${scenRadios(b, "tod-scen", sid)}</form></section>
  <section class="card"><h2>Two metro areas and the rest of the state</h2>
    <div class="table-wrap"><table class="data metro-table" data-testid="metro-table"><caption>Homes near stops, current-law permits and extra homes by area, Years 1–5</caption>
      <thead><tr><th scope="col">Area</th><th scope="col" class="num">Homes near stops (2020 census)</th><th scope="col" class="num">Permitted near stops, current law</th>${SCEN_IDS.map((id) => `<th scope="col" class="num">${id === sid ? "<strong>" : ""}Extra: ${esc(whereNo(id))}${id === sid ? "</strong>" : ""}</th>`).join("")}</tr></thead>
      <tbody>${A.metros.map((m) => `<tr><th scope="row">${esc(m.name)}<br><span class="small muted">${esc(m.counties.join(", "))}; ${m.places} ${m.places === 1 ? "place" : "places"} with homes within ¼ mile of a rail, streetcar or commuter rail station; ${lawPlaces(m.id)} with lot land there, where the law applies</span></th><td class="num">${int(m.homes_near)}</td><td class="num">${small(m.baseline)}</td>${SCEN_IDS.map((id) => `<td class="num">${small(m.add[id])}</td>`).join("")}</tr>`).join("")}
      <tr><th scope="row">Wisconsin</th><td class="num">${int(A.metros.reduce((a, m) => a + m.homes_near, 0))}</td><td class="num">${int(b.statewide.baseline.total)}</td>${SCEN_IDS.map((id) => `<td class="num">${int(scen(b, id).additional_total)}</td>`).join("")}</tr></tbody></table></div>
    <p class="small muted">Metro areas as the federal government defines them (Milwaukee, Waukesha, Ozaukee and Washington counties; Dane, Columbia, Green and Iowa counties).</p></section>`;
  const setQ = (k: string, v: string, msg: string) => {
    const q = new URLSearchParams(params);
    q.set(k, v);
    if (k === "level") { q.delete("sort"); q.delete("dir"); }
    env.replaceQuery(q); env.refresh(); env.announce(msg);
  };
  main.querySelectorAll<HTMLInputElement>('input[name="tod-scen"]').forEach((i) => i.addEventListener("change", () => setQ("s", i.value, `${whereNo(i.value as ScenId)}, ${WHERE_NAMES[i.value as ScenId]}. Extra homes statewide ${int(scen(b, i.value as ScenId).additional_total)}.`)));
  main.querySelectorAll<HTMLInputElement>('input[name="tod-view"]').forEach((i) => i.addEventListener("change", () => setQ("view", i.value, `Map: ${VIEWS.find(([v]) => v === i.value)![1]}.`)));
  main.querySelectorAll<HTMLInputElement>('input[name="tod-level"]').forEach((i) => i.addEventListener("change", () => setQ("level", i.value, `Table: ${LEVELS.find(([l]) => l === i.value)![1]}.`)));
  main.querySelectorAll<HTMLButtonElement>("button[data-sort]").forEach((btn) => btn.addEventListener("click", () => {
    const k = btn.dataset.sort!;
    const nd = k === sortKey ? (dir === "asc" ? "desc" : "asc") : k === "name" ? "asc" : "desc";
    const q = new URLSearchParams(params);
    q.set("sort", k); q.set("dir", nd);
    env.replaceQuery(q); env.refresh();
    env.announce(`Table sorted by ${btn.textContent!.replace(/[▲▼↕]/g, "").trim()}, ${nd === "asc" ? "ascending" : "descending"}.`);
  }));
}

/** Plain what-if labels for How sure (owner 2026-12-16, as on ADU: say what we would change; no project stages, codes
 *  or dates). Keyed by the bundle row id; a tornado row id is "<id>:<line>", so its part before the colon is the key,
 *  except the main lines and the leave-one-out ends, which have their own keys. Any id not listed keeps its bundle label. */
export const TOD_PLAIN_LABEL: Record<string, string> = {
  "main:little": "Count only the rezoned lots' own gain (edge test)",
  "main:strong": "Scale the average up to a district on 15% of the lot acres",
  "typical_range:typical_low": "Leave out one study place: lowest result",
  "typical_range:typical_high": "Leave out one study place: highest result",
  "strong_range:strong_low": "Scale to 15%, leaving out one place: lowest result",
  "strong_range:strong_high": "Scale to 15%, leaving out one place: highest result",
  "little_range:little_low": "Edge test: low end of its own 90% range",
  "little_range:little_high": "Edge test: high end of its own 90% range",
  typical_range: "Leave out one study place at a time (main estimate)",
  strong_range: "Leave out one study place at a time (scaled to 15%)",
  little_range: "The edge test's own 90% range",
  district: "Make the district 10% or 25% of the lot acres, not 15%",
  district_10: "Make the district 10% of the lot acres, not 15%",
  district_25: "Make the district 25% of the lot acres, not 15%",
  line_age_matched: "Compare only with stations on lines of a similar age",
  upper_2x2: "Compare only stations on lines that were new at the time",
  upper_2x2_trend_adjusted: "Compare only new-line stations, minus growth already under way",
  brt_served_at_rail_rate: "Count bus rapid transit stations at the rail rate",
  optiond_lower: "Use a lot-by-lot model instead of the plain average",
  former_strong_auckland: "Use Auckland's citywide upzoning instead",
  la_toc_little: "Use Los Angeles's transit program instead",
  stacy_typical: "Use the average zoning loosening in US cities instead",
  ramp_new_york: "Use the New York rezonings' build-up for timing",
  ramp_year5_alt: "Use the New York build-up, with a smoother Year 5",
  no_suburbs: "Give all the homes to Milwaukee and Madison",
  rapid_only: "Count rail and bus rapid transit within ½ mile as near stops",
  high: "Count stops with a bus every 20 minutes as near stops",
  b_half: "Count every 15-minute bus stop out to ½ mile",
  baseline_low: "Use the low current-law path",
  baseline_high: "Use the high current-law path",
};
/** What each what-if changes, in plain words: the hover and focus box on the charts, and "What it means" in the tables. */
export const TOD_EXPLAIN: Record<string, string> = {
  "main:little": "Compares lots just inside the district boundary with lots just outside it, in the 5 places where the two sides were alike before the rezoning. It counts only the gain on the rezoned lots themselves, not on other lots near the station.",
  "main:strong": "The study districts covered about 12% of the lots near their stations. The law asks for over 15% of the lot acres, so this scales the average gain up to 15%. Among the 11 places, the gain per acre fell as the district grew, so this may overstate.",
  typical_range: "The 11 places' average recomputed 11 times, each time leaving one place out. It shows how much any one place drives the main estimate.",
  strong_range: "The average scaled to 15%, recomputed 11 times, each time leaving one place out.",
  little_range: "The edge test's own 90% range, from resampling stretches of district boundary.",
  district: "The law zones over 15% of the lot acres near each station. This asks what happens if the district were 10% or 25% instead. It was run only on the reading scaled to 15%, not on the main estimate. The places' gain per acre fell as their districts grew, so 25% may overstate.",
  district_10: "The scaled-to-15% method run at a district on 10% of the lot acres.",
  district_25: "The same at 25% of the lot acres. The places' gain per acre fell as their districts grew, so this may overstate.",
  line_age_matched: "Each rezoned station is compared only with stations on lines of a similar age, so growth from a new line is not counted as the rezoning's. Denver and Charlotte fall most. A few lines' opening years come from agency web pages, not a data file, so this is a check, not a scenario.",
  upper_2x2: "Near lines that were new when the rezoning came, rezoned stations against new-line stations that were not rezoned (7 and 9 places). Those cities chose to rezone around their new stations, and those stations were already gaining faster before the rezoning, so this reads high. A check, not a scenario.",
  upper_2x2_trend_adjusted: "The new-lines reading, with the faster growth those stations already had before any rezoning taken out. A check, not a scenario.",
  brt_served_at_rail_rate: "Adds Madison's Rapid Route A and Milwaukee's CONNECT 1, at the stops their own buses serve, using the gain measured at rail stations. It is left out of the range because no studied place had bus rapid transit. This rule was chosen after the numbers were seen.",
  optiond_lower: "An earlier method: a model of each lot's new homes, using traits of the lot and the place. No such model beat the plain average at predicting places it had not seen, so the tool uses the average.",
  former_strong_auckland: "Auckland, New Zealand, upzoned three-quarters of its residential land in 2016. This applies its measured gain per upzoned home to Wisconsin. A citywide upzoning is not the same as a district near stations.",
  la_toc_little: "Los Angeles's Transit Oriented Communities program (2017) added 0.04 percentage points to the city's housing growth over six years. It required affordable homes, which the modelled law does not.",
  stacy_typical: "A study of 1,136 US cities found about 0.8% more addresses after a zoning loosening (Stacy and others, 2023). Most of those reforms were about accessory dwellings and lot sizes, not transit.",
  ramp_new_york: "Spreads the homes over the years like the build-up measured after New York's rezonings: most homes in Year 4, few in Year 5. Only the timing changes. The five-year total stays the same.",
  ramp_year5_alt: "The New York build-up, with Year 5 set to the average of Years 3–5 instead of its measured drop. Only the timing changes. The five-year total stays the same.",
  no_suburbs: "Places outside the two cities, such as Kenosha, get none of the extra homes. Madison has no qualifying station, so Milwaukee gets them all. The statewide total stays the same.",
  rapid_only: "Changes which homes count as near stops: bus rapid transit stations too, out to ½ mile. That changes the current-law count near stops. The law's extra homes stay the same, because the district is still within ¼ mile of rail, streetcar and commuter rail stations.",
  high: "Adds bus routes that come every 20 minutes, within ¼ mile, to the area counted as near stops. That changes the current-law count. The law's extra homes stay the same.",
  b_half: "Bus stops with a bus every 15 minutes get the same ½ mile as stations, in the area counted as near stops. That changes the current-law count. The law's extra homes stay the same.",
  baseline_low: "Current law near stops at the low end of its own range, built from all states' past five-year swings. Only current law changes. The law's extra homes stay the same.",
  baseline_high: "Current law near stops at the high end of its own range. Only current law changes. The law's extra homes stay the same.",
};
const todLabel = (id: string, fallback: string) => TOD_PLAIN_LABEL[id] ?? TOD_PLAIN_LABEL[id.split(":")[0]] ?? fallback;
const todExplain = (id: string): string | undefined => TOD_EXPLAIN[id] ?? TOD_EXPLAIN[id.split(":")[0]];

/** TOD's what-ifs split for How sure's two charts. Inputs: the district share (10% or 25% of land instead of 15%) and
 *  the timing, stop-rule and current-law what-ifs, which leave the five-year total where it is. Every other row of
 *  the bundle's tornado (lines, their ranges, leave-one-out ends, the 2x2 readings, earlier methods) is an other way. */
const TOD_INPUT_IDS = ["district_10:strong", "district_25:strong"];
export function todWhatIfs(b: TodBundle): { inputs: InputRow[]; others: OtherRow[]; pivot: number } {
  const H = b.howsure, T = H.tornado, pivot = T.central;
  const byId = Object.fromEntries(T.rows.map((r) => [r.id, r]));
  const strong = scen(b, "strong").additional_total;
  const inputs: InputRow[] = [];
  if (TOD_INPUT_IDS.every((id) => byId[id])) inputs.push({ ids: TOD_INPUT_IDS, label: TOD_PLAIN_LABEL.district, explain: TOD_EXPLAIN.district,
    settings: [{ name: "10% of lot acres", value: byId["district_10:strong"].extra }, { name: "25% of lot acres", value: byId["district_25:strong"].extra }],
    note: `Run on the reading scaled to 15% only (${int(strong)} at 15%); not run on the main estimate.` });
  // Timing, stop-rule and current-law what-ifs: the law's extra homes over Years 1–5 at the 11-place average.
  const flat = H.groups.flatMap((g) => g.rows.filter((r) => (g.id === "law_addition" ? r.id.startsWith("ramp_") : g.id !== "law_addition") && r.add.typical !== undefined)
    .map((r) => ({ ids: [r.id], label: todLabel(r.id, r.label), explain: todExplain(r.id), settings: [{ name: "with this change", value: r.add.typical! }] })));
  inputs.push(...flat);
  // Each single number also gets its own range: the same spread as the projected range (as on ADU, owner 2026-12-16)
  const R = b.statewide.range90, LO = R.low / pivot, HI = R.high / pivot;
  const others: OtherRow[] = T.rows.filter((r) => !TOD_INPUT_IDS.includes(r.id)).sort((a, z) => (a.kind === z.kind ? z.extra - a.extra : a.kind === "current" ? -1 : 1))
    .map((r) => ({ id: r.id, label: todLabel(r.id, r.label), explain: todExplain(r.id), value: r.extra, spread: [r.extra * LO, r.extra * HI] as [number, number],
      group: r.kind === "current" ? "Other readings of the same 11 places" : "Earlier methods and other studies" }));
  return { inputs, others, pivot };
}

// short column names for the How sure what-if tables (owner 2026-11-12: the long line names made the number columns too wide)
const SENS_SHORT: Record<string, string> = { little: "rezoned lots only", typical: "main estimate", strong: "scaled to 15%" };

// ---- 4. How sure ---------------------------------------------------------------------------------
/** The study places' city names, in the bundle's order: "New York (rezonings pooled)" and "Austin 2009" become
 *  "New York" and "Austin"; Seattle's two places are named once, with both station areas. */
function studyCities(b: TodBundle): string[] {
  const names = b.why.in_out.places.map((p) => p.name.replace(/ \(rezonings pooled\)$/, "").replace(/ \d{4}$/, ""));
  const seattle = names.filter((n) => n.startsWith("Seattle ")).map((n) => n.slice("Seattle ".length));
  const out: string[] = [];
  for (const n of names) {
    const c = n.startsWith("Seattle ") ? `Seattle (${seattle.join(" and ")})` : n;
    if (!out.includes(c)) out.push(c);
  }
  return out;
}
/** The top of How sure (owner 2026-12-16, as on ADU): how the range was built, in plain words for legislators and
 *  staff, from the scenario write-up (deck/scenario_writeups_2026-12-15.md). Every number comes from the bundle. */
export function todMethodHTML(b: TodBundle): string {
  const s = b.statewide, R = s.range90, io = b.why.in_out;
  const typ = scen(b, "typical").additional_total;
  const ho = b.howsure.checks?.find((c) => c.id === "holdout");
  const fake = b.howsure.checks?.find((c) => c.id === "fake_stops");
  const fakeHit = /(\d[\d,]*) of the ([\d,]+) fake sets/.exec(fake?.text ?? "");
  const nPlaces = io.places.length;
  const cities = studyCities(b);
  const rows: [string, string][] = [
    ["Places studied", `We studied ${nPlaces} places in ${cities.length} US cities that zoned apartment districts near some of their rail stations: ${andList(cities)}. Every station in the study is a rail, light rail, streetcar or commuter rail station.`],
    ["Data", "Each city publishes its building permits, lots and zoning changes. Station locations come from the federal National Transit Map. Our scripts download every source."],
    ["Modeling", `For each place, we count new homes per 100 acres of lots a year within ¼ mile of the rezoned stations, before and after the rezoning. We compare that with similar stations on the same transit network that were not rezoned. The average gain across the ${nPlaces} places is ${dec(io.mean_effect, 1)} extra homes per 100 lot acres a year. We separately measure how fast building ramps up in the first five years.`],
    ["Testing", `We ran two tests.${ho?.inside ? ` First, we hid one place at a time and predicted it from the average of the others: ${ho.inside.count} of the ${ho.inside.total} places fell inside the range around their prediction.` : ""}${fakeHit ? ` Second, in each place we picked stations that got no rezoning at random and treated them as if rezoned, ${fakeHit[2]} times. Only ${fakeHit[1]} of the ${fakeHit[2]} fake sets were as big as the real result, so the gain is unlikely to be chance.` : ""}`],
    ["Apply to Wisconsin", `We find the lots within ¼ mile of Wisconsin's qualifying stations: The Hop streetcar in Milwaukee, Kenosha's streetcar and Kenosha's Metra station. Madison has none. We apply the ${nPlaces} places' average gain to those lots. The typical result is ${int(typ)} extra homes over Years 1–5. The range runs from ${num(R.low)} to ${num(R.high)}. It is set from how widely the fake results spread: the middle 90% of them.`],
  ];
  return `<section class="card range-card" aria-labelledby="h-tod-method" data-testid="tod-method">
    <h2 id="h-tod-method">The projected range (90%): <span data-testid="method-range">${num(R.low)} to ${num(R.high)}</span> extra homes near qualifying stations, Years 1–5</h2>
    <p data-testid="tod-method-intro">We studied ${nPlaces} US places that zoned apartment districts near some of their rail stations. We counted the homes permitted near those stations before and after each rezoning, and compared them with similar stations that were not rezoned. Then we used the average gain to predict how many extra homes Wisconsin could expect near its qualifying stations if it behaves like those places.</p>
    <div class="table-wrap"><table class="data" data-testid="tod-method-table"><caption>How we got the TOD range</caption>
      <thead><tr><th scope="col">Step</th><th scope="col">What we did</th></tr></thead>
      <tbody>${rows.map(([k, v]) => `<tr><th scope="row">${esc(k)}</th><td>${esc(v)}</td></tr>`).join("")}</tbody></table></div>
    <p><strong>How sure we are.</strong> The whole range is above zero, so the evidence points to extra homes near transit. The rest of this page shows what moves the number, other ways to estimate it, and the details of the Hold Out Prediction test and the Fake stops test.</p>
  </section>`;
}

export function howSure(b: TodBundle, _env: ShellEnv, main: HTMLElement): void {
  const H = b.howsure;
  const s = b.statewide;
  const cell = (v: number | undefined) => (v === undefined ? `<td class="num">—</td>` : `<td class="num">${int(v)}</td>`);
  const mainRow = `<tr class="muted"><th scope="row">Main estimate</th><td>The numbers on the other screens.</td><td class="num">${int(H.main_baseline)}</td>${SCEN_IDS.map((id) => cell(scen(b, id).additional_total)).join("")}</tr>`;
  const groupTable = (g: (typeof H.groups)[number]) => {
    const where_ = g.id === "where_homes_land";
    const mm = b.areas.metros;
    return `<section class="card"><h2>${esc(g.label)}</h2>
    <div class="table-wrap"><table class="data sens-table" data-testid="sens-${esc(g.id)}"><caption>${esc(g.label)}: homes permitted near stops, Years 1–5</caption>
      <colgroup><col class="sens-col-what"><col class="sens-col-means"></colgroup><thead><tr><th scope="col">What if</th><th scope="col">What it means</th><th scope="col" class="num">Current law</th>${SCEN_IDS.map((id) => `<th scope="col" class="num" title="${esc(scen(b, id).label)}">Extra: ${esc(SENS_SHORT[id] ?? lcFirst(scen(b, id).label))}</th>`).join("")}${where_ ? `<th scope="col" class="num">Milwaukee metro (central)</th><th scope="col" class="num">Madison metro (central)</th>` : ""}</tr></thead>
      <tbody>${where_ ? mainRow.replace("</tr>", `<td class="num">${int(mm[0].add.typical)}</td><td class="num">${int(mm[1].add.typical)}</td></tr>`) : mainRow}${g.rows.map((r) => `<tr><th scope="row">${esc(todLabel(r.id, r.label))}</th><td>${esc(todExplain(r.id) ?? r.text)}${r.typical_by_year ? ` Main estimate by year, Years 1–5: ${r.typical_by_year.map((v) => int(v)).join(" / ")}, instead of ${scen(b, "typical").by_year.map((v) => int(v)).join(" / ")}.` : ""}</td><td class="num">${int(r.baseline)}</td>${r.id === "typical_range"
        ? `<td class="num">—</td><td class="num">${int(r.add.typical_low)} to ${int(r.add.typical_high)}</td><td class="num">—</td>`
        : r.id === "little_range"
        ? `<td class="num">${int(r.add.little_low)} to ${int(r.add.little_high)}</td><td class="num">—</td><td class="num">—</td>`
        : r.id === "strong_range"
        ? `<td class="num">—</td><td class="num">—</td><td class="num">${int(r.add.strong_low)} to ${int(r.add.strong_high)}</td>`
        : SCEN_IDS.map((id) => cell(r.add[id])).join("")}${where_ ? `<td class="num">${r.milwaukee_metro === null ? "—" : int(r.milwaukee_metro)}</td><td class="num">${r.madison_metro === undefined ? "—" : int(r.madison_metro)}</td>` : ""}</tr>`).join("")}</tbody></table></div></section>`;
  };
  const sb = H.scale_benchmarks;
  // The two what-if charts (docs/shared/HOWSURE_TORNADO_CLASSIFICATION.md): inputs as a tornado around the 11-place
  // average, everything else in the former chart as other ways to estimate it.
  const R = s.range90;
  const w = todWhatIfs(b);
  const tornadoCard = howSureChartsHTML({ prefix: "tod", unit: "Extra homes near qualifying stations, Years 1–5", range: R,
    pivot: w.pivot, pivotName: "as used", pivotLabel: `The number the projected range is built on: ${int(w.pivot)} (the 11-place average)`,
    inputs: w.inputs, others: w.others,
    inputsNote: "Inputs about timing, stop rules and current law are listed under the bars: they leave the five-year total unchanged." });
  main.innerHTML = `
  <h1>How we got this range and how sure we are</h1>
  ${todMethodHTML(b)}
  <p class="muted">Terms used below: the <strong>main estimate</strong> is the ${int(scen(b, "typical").additional_total)} extra homes the range is built on, the average of the study places. Two other readings of the same places are shown for comparison: the rezoned lots' own gain only (${int(scen(b, "little").additional_total)}), and the average scaled to a district on 15% of the lot acres (${int(scen(b, "strong").additional_total)}). Each single number below is shown with its own range: that number × ${dec(R.low / scen(b, "typical").additional_total, 3)} to × ${dec(R.high / scen(b, "typical").additional_total, 3)}, the same spread as the projected range.</p>
  ${tornadoCard}
  ${twoTestsHTML("tod", H.checks, [{ id: "fake_stops", text: "In each study place, stops that got no reform were picked at random and treated as if rezoned. The projected range is built from the spread of those fakes.", range: { low: R.low, high: R.high, unit: R.unit } }])}
  ${H.groups.map(groupTable).join("")}
  <section class="card" data-testid="stop-types"><h2>Rail stops in the study, and in Wisconsin's law</h2>
    <p>Every reform stop in the 11 study places is a rail stop: subway, light rail, commuter rail or streetcar. So Wisconsin's qualifying stations are rail too: The Hop and Kenosha's streetcar, and Metra's Kenosha station (commuter rail counted at the rail rate). Bus rapid transit (Madison's Rapid Route A and Milwaukee's CONNECT 1) does not qualify: bus stops are held to a very high standard, and no studied place had bus rapid transit. ${esc(brtSentence(b.statewide))}</p></section>
  <section class="card"><h2>Scale check: could the metros absorb this?</h2>
    <p>Apartment homes (in buildings of 5 or more) permitted per 1,000 existing homes per year, in each scenario's busiest year, current law plus the law's addition, against the metro's own best year.</p>
    <div class="table-wrap"><table class="data" data-testid="scale-table"><caption>Apartment homes permitted per 1,000 existing homes per year, busiest year of Years 1–5</caption>
      <thead><tr><th scope="col">Metro</th><th scope="col" class="num">Current law</th>${SCEN_IDS.map((id) => `<th scope="col" class="num">${esc(scen(b, id).label)}</th>`).join("")}<th scope="col" class="num">The metro's own record</th></tr></thead>
      <tbody>${H.scale.map((m) => `<tr><th scope="row">${esc(m.name)}</th><td class="num">${dec(m.baseline_per_1000, 2)}</td>${SCEN_IDS.map((id) => `<td class="num">${dec(m.peak[id].total_per_1000, 2)} <span class="small muted">(${yearLabel(m.peak[id].year)})</span>${m.peak[id].exceeds_own_max ? " <strong>above record</strong>" : ""}</td>`).join("")}<td class="num">${dec(m.own_max, 2)} <span class="small muted">(${m.own_max_year})</span></td></tr>`).join("")}</tbody></table></div>
    <p class="small muted">The highest year any of 79 comparable US metros (500,000 to 2.5 million people, 2000–2025) has recorded is ${esc(sb.observed_max_metro)} in ${sb.observed_max_year}: ${dec(sb.observed_max, 1)} per 1,000. ${(() => { const top = SCEN_IDS.flatMap((id) => H.scale.filter((m) => m.peak[id].total_per_1000 > sb.observed_max).map((m) => `${lcFirst(scen(b, id).label)}, ${esc(m.name)}, busiest year ${dec(m.peak[id].total_per_1000, 2)} per 1,000 homes, ${Math.abs(m.peak[id].total_per_1000 / sb.observed_max - 1) < 0.02 ? "about the same as" : "above"} the highest peer year, ${dec(sb.observed_max, 2)}`)); return top.length ? `${top.join("; ")}.` : "No scenario reaches it."; })()} ${(() => { const over = SCEN_IDS.filter((id) => H.scale.some((m) => m.peak[id].exceeds_own_max)); return over.length ? `Above a metro's own record in its busiest year: ${over.map((id) => lcFirst(scen(b, id).label)).join("; ")}.` : "No scenario beats the two metros' own records."; })()} Census Building Permits Survey and housing-unit estimates.</p></section>
  <section class="card"><h2>What rests on data and what on judgment</h2>
    <ul class="plain" data-testid="trace">${H.trace.map((t) => `<li>${pill(t.status)} <strong>${esc(t.part)}.</strong> ${esc(t.text)}</li>`).join("")}</ul></section>
  <section class="card"><h2>What the model cannot tell you</h2>
    <ul class="plain">${H.cannot_tell.map((c) => `<li><strong>${esc(c.title)}.</strong> ${esc(c.text)}</li>`).join("")}</ul>
    <p class="small muted">Current law near stops is ${int(s.baseline.total)} homes over Years 1–5 in the main case; the "Current law" column above shows how each what-if changes it.</p></section>
  ${todDetails(b)}`;
}

// ---- 5. Why --------------------------------------------------------------------------------------
/** The anchor of the in/out card; the TOD Summary's "What we modeled" card links here (?section=tod-in-out). */
export const TOD_IN_OUT_ID = "tod-in-out";

/** "In and out of the model": the 11 places behind the central and upper lines, the 5 behind the lower line, and the
 *  places looked at but left out. Every value and reason comes from the bundle (build_in_out). */
function inOutHTML(b: TodBundle): string {
  const io = b.why.in_out;
  const out = [...io.out_broad, ...io.out_other];
  return `<section class="card in-out" id="${TOD_IN_OUT_ID}" tabindex="-1" aria-labelledby="h-tod-in-out" data-testid="tod-in-out">
    <h2 id="h-tod-in-out">In and out of the model</h2>
    <p class="muted">The places each line is learned from, and the places we looked at but left out.</p>
    <h3>In the range: ${io.places.length} district places (central and upper lines)</h3>
    <div class="table-wrap"><table class="data" data-testid="tod-in-places"><caption>Each place's district and its measured effect. Effect: ${esc(io.effect_units)}.</caption>
      <thead><tr><th scope="col">Place</th><th scope="col" class="num">Share of land within ¼ mile in the district</th><th scope="col" class="num">Measured effect (extra homes per 100 lot acres a year)</th></tr></thead>
      <tbody>${io.places.map((p) => `<tr><th scope="row">${esc(p.name)}</th><td class="num">${sharePct(p.share)}</td><td class="num">${signed(p.effect, 1)}</td></tr>`).join("")}</tbody>
      <tfoot><tr><th scope="row">Average of the ${io.places.length} places</th><td class="num">${sharePct(io.mean_share)}</td><td class="num" data-testid="tod-in-mean">${signed(io.mean_effect, 2)}</td></tr></tfoot></table></div>
    <p class="small muted">The central line is this plain average; the upper line scales it to a district of 15% of the land. New York and Philadelphia made many small rezonings each; each city's are pooled into one effect.</p>
    <h3>Edge check: ${io.edge.places.length} places (lower line)</h3>
    <ul class="plain in-out-list" data-testid="tod-edge-places">${io.edge.places.map((p) => `<li><strong>${esc(p.name)}</strong>: ${signed(p.effect, 1)}</li>`).join("")}</ul>
    <p class="small muted">Effect: ${esc(io.edge.units)}. Average of the ${io.edge.places.length}: ${signed(io.edge.pooled, 1)} (90% range ${signed(io.edge.low, 1)} to ${signed(io.edge.high, 1)}). Only these ${io.edge.places.length} of the 11 passed the balance check: their lots on both sides of the line were alike before the rezoning.</p>
    <h3>Left out: ${out.length} places</h3>
    <ul class="plain in-out-list" data-testid="tod-out-places">${out.map((c) => `<li><strong>${esc(c.name)}</strong>: ${esc(c.why)}.</li>`).join("")}</ul>
    <p class="links">${ext(`${b.manifest.repo_url}/blob/main/` + "docs/tod/OPTION_D_PLAN.md", "Option D plan")} · ${ext(`${b.manifest.repo_url}/blob/main/` + "docs/tod/CAUSAL_FRAMEWORK_PLAN.md", "Causal framework")} · ${ext(`${b.manifest.repo_url}/blob/main/` + "docs/tod/CASE_ANALYSIS_PLAN.md", "Case analysis plan")}</p>
  </section>`;
}

export function why(b: TodBundle, main: HTMLElement): void {
  const W = b.why;
  const fmtCI = (v: number | null, lo: number | null, hi: number | null) => (v === null ? "—" : `${signed(v)} <span class="small muted">(${lo === null ? "—" : signed(lo)} to ${hi === null ? "—" : signed(hi)})</span>`);
  main.innerHTML = `
  <h1>Why: the evidence</h1>
  <p class="lede">No US state has required transit districts long enough ago to measure. So the size of each scenario comes from US places that zoned a district for denser housing near some of their rail stations: the central from 11 places measured against similar stops without reform, the lower from just inside versus just outside district boundaries, the upper from the same 11 places scaled up to a district of 15% of the land. Where the homes go follows the land within ¼ mile of Wisconsin's rail, streetcar or commuter rail stations.</p>
  <section class="card"><h2>The evidence behind the three scenarios</h2>
    <div class="tod-studies">${W.sources.map((x) => `<div class="card"><h3>${esc(scen(b, x.scenario).label)}: ${esc(x.study)}</h3><p>${esc(x.finding)}</p><p class="small">${pill(x.status)} ${ext(x.url, x.citation)}</p><p class="small muted">Used as ${sharePct(scen(b, x.scenario).share_of_stock)} of the homes near stops over five years.</p></div>`).join("")}</div>
    <p class="small muted">Effects are extra new homes per 100 acres of lots a year, before and after. Those cities chose their district land, often land builders already wanted, so a state mandate may do less. No model beat the plain average on places it had not seen. Growth from new lines alone belongs to current law, not the law. The former lines for a broader law (Auckland, Los Angeles and others) are on How sure.</p></section>
  ${inOutHTML(b)}
  ${W.city_checks?.length ? `<section class="card" data-testid="city-checks"><h2>Checking the scenarios against our own cities</h2>
    ${W.city_checks.map((c) => `<h3>${esc(c.title)}</h3><p>${esc(c.text)}</p><p class="small">${ext(c.doc.url, c.doc.label)}</p>`).join("")}
  </section>` : ""}
  <section class="card"><h2>Comparison cases: extra homes per acre after rezoning</h2>
    <div class="table-wrap"><table class="data" data-testid="cases-table"><caption>Extra homes permitted per acre of eligible land per year, rezoned land against nearby land (likely range in brackets)</caption>
      <thead><tr><th scope="col">Case</th><th scope="col">Role</th><th scope="col" class="num">Extra homes per acre per year</th><th scope="col" class="num">Per 1.0 of added floor area ratio (extra floor space equal to the lot's area)</th><th scope="col">Parking minimums</th><th scope="col">Affordability mandate</th></tr></thead>
      <tbody>${W.cases.map((c) => `<tr><th scope="row">${esc(c.name)}</th><td>${esc(c.role_label)}${c.note ? `<br><span class="small muted">${esc(c.note)}</span>` : ""}</td><td class="num">${fmtCI(c.estimate, c.low, c.high)}</td><td class="num">${fmtCI(c.per_far, c.per_far_low, c.per_far_high)}</td><td>${esc(c.parking ?? "—")}</td><td>${esc(c.mandate ?? "—")}</td></tr>`).join("")}</tbody></table></div>
    <p class="small muted">These measure the effect right where land was rezoned, which counts building pulled from nearby blocks as new. That is why they now only decide where homes go within Wisconsin, not how many.</p></section>
  <section class="card"><h2>How the policies were classified</h2>
    <p data-testid="classification">${W.classification.length} transit-oriented reforms were rated against the benchmark: a plain height or floor-area increase, approved by right, with no affordability mandate. ${int(W.strength_counts.strong ?? 0)} were strong, ${int(W.strength_counts.medium ?? 0)} medium and ${int(W.strength_counts.weak ?? 0)} weak (most weak ones bundled an affordability mandate). Parking cuts were recorded but did not lower a rating.</p>
    ${more(`All ${W.classification.length} reforms`, `<div class="table-wrap"><table class="data" data-testid="classification-table"><caption>Transit-oriented reforms and how they were rated</caption>
      <thead><tr><th scope="col">Place</th><th scope="col">Year</th><th scope="col">Strength</th><th scope="col">Permit data</th><th scope="col">Parking minimums cut</th><th scope="col">Affordable homes required</th><th scope="col">How it is used here</th></tr></thead>
      <tbody>${W.classification.map((c) => `<tr><th scope="row">${esc(c.city)}</th><td>${esc(c.year ?? "—")}</td><td>${esc(c.strength)}</td><td>${esc(c.data)}</td><td>${esc(c.parking)}</td><td>${esc(c.mandate)}</td><td class="small">${esc(c.use)}</td></tr>`).join("")}</tbody></table></div>
      <p class="small muted">Permit data: A = permits with dates and unit counts by lot, and the rezoned boundary, both open; B = one of the two missing; C = a published study only.</p>`)}</section>
  <p class="small">${W.docs.map((d) => ext(d.url, d.label)).join(" · ")}</p>`;
}

// ---- 6. Pilot examples ---------------------------------------------------------------------------
export function pilot(b: TodBundle, env: ShellEnv, slug: string, main: HTMLElement): void {
  const found = b.pilots.find((x) => x.slug === slug);
  if (!found && slug) {
    main.innerHTML = `<h1>Pilot example not found</h1><p data-testid="pilot-not-found">There is no pilot example called "${esc(slug)}". Choose one of these:</p><ul>${b.pilots.map((x) => `<li><a href="${env.link(`/pilot/${x.slug}`)}">${esc(x.title)}</a></li>`).join("")}</ul>`;
    return;
  }
  const p: Pilot = found ?? b.pilots[0];
  const nav = `<nav aria-label="Pilot examples"><p>${b.pilots.map((x) => x.slug === p.slug ? `<strong aria-current="page">${esc(x.title)}</strong>` : `<a href="${env.link(`/pilot/${x.slug}`)}">${esc(x.title)}</a>`).join(" · ")}</p></nav>`;
  const banner = `<p class="banner banner-pilot"><strong>Pilot example, not a statewide result.</strong> Pilot pages show how the statewide model plays out in one place. Their figures are already inside the Wisconsin totals and are never added to them.</p>`;
  const stops = Object.entries(p.stops).map(([k, v]) => `${int(v)} ${esc(k)}`).join(", ");
  const rng = (o: Record<ScenId, number>) => `${lcFirst(scen(b, "little").label)} ${int(o.little)}, strong ${int(o.strong)}`;
  if (p.corridor) {
    const c = p.corridor;
    const labels = c.places.map((x) => x.name);
    main.innerHTML = `
    <h1>${esc(p.title)}</h1>
    ${nav}${banner}
    <p class="lede">${esc(p.intro)}</p>
    <div class="tiles tiles-3">
      <section class="tile tile-accent"><h2 class="tile-label">Extra homes near the corridor's stations, Years 1–5</h2>
        <p class="tile-num" data-testid="pilot-corridor-typical">${int(c.add.typical)}</p>
        <p class="tile-sub">central line (${rng(c.add)}) ${pill("calculated")}</p>
        </section>
      <section class="tile"><h2 class="tile-label">Extra homes near all qualifying stops in ${esc(placeName(p.city))}, Years 1–5</h2>
        <p class="tile-num" data-testid="pilot-city-typical">${int(p.city_add.typical)}</p>
        <p class="tile-sub">central line (${rng(p.city_add)}) ${pill("calculated")}</p></section>
      <section class="tile"><h2 class="tile-label">Homes permitted near all qualifying stops in ${esc(placeName(p.city))} under current law, Years 1–5</h2>
        <p class="tile-num" data-testid="pilot-baseline">${int(p.city_baseline)}</p>
        <p class="tile-sub">new homes in permits, without the law ${pill("calculated")}</p>
        <p class="tile-note">For scale: ${int(p.city_homes_near)} of the city's ${int(p.city_homes)} existing homes (2020 census) are near qualifying stops.</p></section>
    </div>
    <section class="card"><h2>The corridor</h2>
      <p>${esc(p.line)}: ${stops}.</p>
      <p class="small" data-testid="pilot-method">${esc(p.method ?? "")}</p>
      ${stationMap(b.map, { view: p.view, labels, homes: homePlaces(b), emphasizeRapid: true, title: `${p.title}: station areas`, desc: `Purple circles are land within ¼ mile of the corridor's qualifying stations; bus stops are pale dots (not qualifying). The tables below have the numbers.` })}
      ${mapKey()}</section>
    <section class="card"><h2>Land near the corridor's stations</h2>
      <div class="table-wrap"><table class="data" data-testid="pilot-places"><caption>Land within ¼ mile of rail, streetcar or commuter rail stations, by place, and the extra homes placed there (central line, Years 1–5)</caption>
        <thead><tr><th scope="col">Place</th><th scope="col" class="num">Acres within ¼ mile</th><th scope="col" class="num">District acres (15%)</th><th scope="col" class="num">Existing homes</th><th scope="col" class="num">Share of the place's extra homes</th><th scope="col" class="num">Extra homes</th></tr></thead>
        <tbody>${c.places.map((x) => `<tr><th scope="row">${esc(placeName(x.name))}</th><td class="num">${int(x.acres)}</td><td class="num">${int(x.district_acres)}</td><td class="num">${int(x.existing_homes)}</td><td class="num">${sharePct(x.share_of_place)}</td><td class="num">${small(x.add_typical)}</td></tr>`).join("")}
        <tr><th scope="row">Corridor</th><td class="num">${int(c.acres)}</td><td class="num">${int(c.district_acres)}</td><td class="num">${int(c.existing_homes)}</td><td class="num">—</td><td class="num">${small(c.add.typical)}</td></tr></tbody></table></div>
      <p class="small muted">Acres are lot acres. The district is 15% of them, spread at random in the model; the city would pick the actual land. ${esc(p.zoning_note ?? "")} Existing homes are counted from parcel records, so they differ slightly from the census count used elsewhere.</p></section>
    <section class="card"><h2>Extra homes near the corridor by year</h2>
      <div class="table-wrap"><table class="data" data-testid="pilot-years"><caption>Extra homes permitted near the corridor's stations by year and scenario</caption>
        <thead><tr><th scope="col">Scenario</th>${forecastYears().map((y) => `<th scope="col" class="num">${yearLabel(y)}</th>`).join("")}<th scope="col" class="num">Years 1–5</th></tr></thead>
        <tbody>${SCEN_IDS.map((id) => `<tr><th scope="row">${esc(scen(b, id).label)}</th>${c.add_years[id].map((v) => `<td class="num">${small(v)}</td>`).join("")}<td class="num">${small(c.add[id])}</td></tr>`).join("")}</tbody></table></div>
      <p class="small muted">${esc(b.statewide.timing_caveat)}</p></section>`;
    return;
  }
  main.innerHTML = `
  <h1>${esc(p.title)}</h1>
  ${nav}${banner}
  <p class="lede">${esc(p.intro)}</p>
  <div class="tiles tiles-3">
    <section class="tile"><h2 class="tile-label">Homes near qualifying stops</h2>
      <p class="tile-num" data-testid="pilot-homes-near">${int(p.city_homes_near)}</p>
      <p class="tile-sub">of ${int(p.city_homes)} homes in the city (2020) ${pill("observed")}</p></section>
    <section class="tile tile-accent"><h2 class="tile-label">Extra homes from the law, Years 1–5</h2>
      <p class="tile-num" data-testid="pilot-eau-claire-add">${int(p.city_add.typical)}</p>
      <p class="tile-sub">in every scenario ${pill("calculated")}</p></section>
    <section class="tile"><h2 class="tile-label">Homes Eau Claire is expected to permit anyway, Years 1–5</h2>
      <p class="tile-num" data-testid="pilot-baseline-all">${int(p.city_baseline_all)}</p>
      <p class="tile-sub">all homes in the city under current law ${pill("calculated")}</p></section>
  </div>
  <div class="note-box" role="note" data-testid="pilot-reason"><p><strong>Why zero.</strong> ${esc(p.reason ?? "")}</p></div>
  <section class="card"><h2>Eau Claire's bus stops</h2>
    <p>${stops}. If the law counted buses every 20 minutes, ${int(p.homes_near_high)} Eau Claire homes (${sharePct((p.homes_near_high ?? 0) / p.city_homes)}) on about ${int(p.high_case_acres)} acres would be near a qualifying stop. The statewide effect of that wider definition is on <a href="${env.link("/how-sure")}">How sure</a>.</p>
    ${stationMap(b.map, { view: p.view, labels: ["Eau Claire city"], homes: homePlaces(b), showWide: true, title: "Eau Claire: stops on 20-minute bus routes", desc: `Brown circles show land within ¼ mile of stops on Eau Claire's 20-minute routes, which count only under the wider definition. No stop qualifies in the main case.` })}
    ${mapKey(true)}
    <p class="small muted">The lesson for other mid-size Wisconsin cities: a law tied to 15-minute service reaches only places that already run it. No bus route outside the Milwaukee and Madison areas was found to run every 15 minutes (Green Bay's schedule could not be tested).</p></section>`;
}

// ---- 7. Brief --------------------------------------------------------------------------------------
// The TOD Brief (owner, 2026-12-16): one printed page in the tone of a legislative committee analysis, after the ADU
// Brief (ui/src/screens/brief.ts). Every number is read from the bundle; the background sources are numbered below.
const TOD_SB79_ANALYSES = "https://leginfo.legislature.ca.gov/faces/billAnalysisClient.xhtml?bill_id=202520260SB79";
/** The numbered sources, in the order the text first cites them. */
const TOD_SOURCES: BriefSource[] = [
  { id: "wi-6223", text: "Wisconsin Statutes, s. 62.23 (7), city zoning.", url: "https://docs.legis.wisconsin.gov/document/statutes/62.23(7)" },
  { id: "madison", text: "Madison Mayor Satya Rhodes-Conway, statement on the TOD overlay ordinance, January 18, 2023.", url: "https://www.wispolitics.com/2023/madison-mayor-rhodes-conway-statement-on-transit-oriented-development/" },
  { id: "sb79-floor", text: "California Senate Rules Committee, Senate Floor Analyses, SB 79, as amended September 5, 2025.", url: TOD_SB79_ANALYSES },
  { id: "cnt", text: "Center for Neighborhood Technology, “Affordable Housing Near Transit Will Help California Combat Climate Change,” 2014.", url: "https://cnt.org/node/223" },
  { id: "ab50", text: "Wisconsin Legislature, 2025 Assembly Bill 50.", url: "https://docs.legis.wisconsin.gov/2025/proposals/ab50" },
  { id: "hcd", text: "California Department of Housing and Community Development, SB 79.", url: "https://www.hcd.ca.gov/planning-and-research/sb79-tod" },
  { id: "ma", text: "Massachusetts General Laws, chapter 40A, section 3A (MBTA Communities).", url: "https://malegislature.gov/Laws/GeneralLaws/PartI/TitleVII/Chapter40A/Section3A" },
  { id: "co", text: "Colorado General Assembly, HB24-1313 (2024).", url: "https://leg.colorado.gov/bills/hb24-1313" },
  { id: "wa", text: "Washington State Legislature, HB 1491 (2025) (RCW 36.70A.840).", url: "https://app.leg.wa.gov/billsummary?BillNumber=1491&Year=2025&Initiative=false" },
  { id: "bc", text: "British Columbia, Local Government Transit-Oriented Areas Regulation, B.C. Reg. 263/2023.", url: "https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/263_2023" },
  { id: "urban", text: "Freemark, Lo and Su, “Mandating Density Near Transit,” Urban Institute, December 15, 2025.", url: "https://www.urban.org/research/publication/mandating-density-near-transit" },
  { id: "auckland", text: "Greenaway-McGrevy and Phillips, “The impact of upzoning on housing construction in Auckland,” Journal of Urban Economics 136 (2023).", url: "https://ideas.repec.org/a/eee/juecon/v136y2023ics0094119023000244.html" },
  { id: "kestelman", text: "Kestelman, Essays on Housing Policy, Harvard PhD dissertation (2025), chapter 1.", url: "https://dash.harvard.edu/handle/1/42719786" },
  { id: "manville", text: "Manville, Monkkonen, Gray and Phillips, “Does Discretion Delay Development?,” Journal of the American Planning Association 89(3).", url: "https://planning.org/blog/9272821/discretionary-vs-by-right-approval-which-is-faster/" },
  { id: "freemark", text: "Freemark, “Upzoning Chicago,” Urban Affairs Review (2020).", url: "https://urbanaffairsreview.squarespace.com/uar-archive/2019/03/29/upzoning-chicago-impacts-of-a-zoning-reform-on-property-values-and-housing-construction" },
];
const { cite: todCite, items: todSourceItems } = briefSources(TOD_SOURCES);

export function brief(b: TodBundle, main: HTMLElement): void {
  const s = b.statewide, d = s.district, R = s.range90, m = b.manifest;
  const t = scen(b, "typical");
  // Wisconsin's lot acres within the radius, from the central line: homes a year ÷ homes per lot acre a year
  const lotAcres = Math.round(t.per_year / (d.effect_per_100_acres / 100) / 10) * 10;
  const gets = b.areas.munis.filter((x) => x.add.typical > 0).sort((x, y) => y.add.typical - x.add.typical);
  const madison = b.areas.munis.find((x) => x.name === "Madison city");
  const hold = b.howsure.checks?.find((c) => c.id === "holdout");
  // the fake-stops (placebo) count, read from the range note: "35 of 10,000 fake sets were as big as the real result"
  const fake = R.coverage.match(/(\d[\d,]*) of (\d[\d,]*) fake sets were as big as the real result/);
  const c = todCite;
  main.innerHTML = `
  <div class="brief-tools no-print">
    <p>A one-page analysis for a hearing or a colleague. It carries the same numbers as the rest of the tool.</p>
    <button type="button" class="button" id="print">Print or save as PDF</button>
  </div>
  <article class="brief brief-legis brief-tod" aria-labelledby="brief-h" data-testid="brief">
    <header class="brief-head">
      <p class="eyebrow">Policy analysis · State of Wisconsin</p>
      <h1 id="brief-h" data-testid="brief-headline">Statewide transit-oriented development law</h1>
      <dl class="brief-meta">
        <div><dt>Subject</dt><dd>Local zoning near rail, streetcar and commuter rail stations</dd></div>
        <div><dt>Prepared by</dt><dd>Missing Middleware. An independent analysis, not an official legislative document.</dd></div>
      </dl>
    </header>

    <section class="brief-box" aria-label="The proposal and its projected effect" data-testid="brief-box">
      <div class="brief-box-policy">
        <h2>The proposal</h2>
        <p data-testid="brief-policy">${esc(d.law)}</p>
      </div>
      ${estimateCardHTML("tod", s.range90, "extra homes permitted near transit")}
    </section>

    <h2>Summary</h2>
    <p data-testid="brief-summary">This proposal would require local governments to zone land near qualifying stations for apartments by right. Specifically, it would:</p>
    <ol class="brief-list">
      <li>Require a by-right apartment district on over ${sharePct(d.share)} of the lot acres within ${esc(d.radius)} of each qualifying station. Projects in the district that meet its standards are approved without a discretionary hearing.</li>
      <li>Allow buildings in the district up to ${int(d.height_ft)} feet (${int(d.stories)} stories), with no parking minimums.</li>
      <li>Define a qualifying station as a passenger stop on a rail, light rail, streetcar or commuter rail line in the federal National Transit Map.</li>
    </ol>

    <h2>Existing law</h2>
    <p>Current law does not require local governments to allow apartments near transit stations; each city, village, town and county zones through its own ordinance. The city zoning power, s. 62.23 (7), does not mention transit stations.${c("wi-6223")} Madison adopted its own transit-oriented overlay in 2023 for more housing near high-capacity transit.${c("madison")}</p>

    <h2>Background</h2>
    <p>Transit-oriented development (TOD) zoning allows more homes near stations, often with taller buildings and fewer parking rules. Restrictive zoning makes apartments near transit illegal, and allowing them means more riders and less driving.${c("sb79-floor")} One study of household travel data found that lower-income households within ½ mile of transit drove about 25–30% fewer miles than those elsewhere, and nearly 50% fewer within ¼ mile of frequent transit.${c("cnt")}</p>

    <h2>Prior legislation</h2>
    <p>No Wisconsin bill from the 2019 to 2025 sessions was found that would require zoning near transit. The Governor's 2025 budget bill, AB 50, would have let local governments choose to rezone for workforce housing near major transit corridors; it failed on March 23, 2026.${c("ab50")}</p>

    <h2>Other states and research</h2>
    <p>California's SB 79 (2025), in effect from July 1, 2026, allows up to 75 feet within ¼ mile of heavy rail and 65 feet near light rail and bus rapid transit.${c("hcd", "sb79-floor")} Massachusetts requires each MBTA community to zone a district for multi-family housing as of right at 15 units per acre or more.${c("ma")} Colorado's HB24-1313 sets transit-area goals based on 40 homes per acre.${c("co")} Washington's HB 1491 sets a minimum average floor area ratio of 3.5 near rail stations.${c("wa")} British Columbia allows up to 20 storeys near some rail stations.${c("bc")} All these laws were enacted since 2020 and set a base density that localities can exceed.${c("urban")} Research on production is mixed:</p>
    <ul class="brief-list">
      <li>Auckland, which upzoned about three quarters of its residential land, saw strong evidence that upzoning stimulated construction.${c("auckland")}</li>
      <li>In Los Angeles, transit-oriented incentives brought a sharp increase in proposed homes, but only a modest number were new homes that would not have been built anyway: about 562 citywide over six years.${c("kestelman")} By-right projects there were permitted 60 days faster than discretionary ones.${c("manville")}</li>
      <li>In Chicago, upzoning near stations raised property values but brought “no perceptible uptick in new housing-unit permitting” within five years.${c("freemark")}</li>
      ${fake ? `<li data-testid="brief-own">Our own analysis of ${int(d.places)} U.S. places found more homes permitted within ${esc(d.radius)} of rezoned rail stations than near similar stations that were not rezoned, a gain unlikely to be chance (only ${fake[1]} of ${fake[2]} placebo tests were as large).</li>` : ""}
    </ul>

    <h2>Projected effect</h2>
    <p data-testid="brief-effect">Missing Middleware projects that this proposal would lead to about ${int(t.additional_total)} extra homes permitted near qualifying stations over Years 1–5 (projected range, 90%: ${num(R.low)} to ${num(R.high)}). That is about ${sharePct(t.share_of_state_baseline)} of the ${int(s.state_baseline_total)} homes Wisconsin is expected to permit statewide under current law over Years 1–5. ${gets.map((x) => `${esc(placeName(x.name).replace(/ \(city\)$/, ""))} would get about ${int(x.add.typical)}`).join(" and ")}.${madison ? ` Madison would get ${int(madison.add.typical)}: its rapid service is bus rapid transit, which does not qualify.` : ""} The projection applies the average effect per lot acre in those ${int(d.places)} places to Wisconsin's about ${int(lotAcres)} lot acres within ${esc(d.radius)} of qualifying stations.${hold?.inside ? ` When each study place was hidden in turn and predicted from the others, ${int(Number(hold.inside.count))} of ${int(Number(hold.inside.total))} fell inside the 90% range.` : ""} The projection counts permits, not finished homes, and it does not estimate rents or prices.</p>

    <h2>Sources</h2>
    <ol class="brief-sources small" data-testid="brief-sources">
      ${todSourceItems()}
    </ol>
    <p class="small brief-foot">Run <code>${esc(m.run_id)}</code> · ${esc(m.repo_url.replace(/^https:\/\//, ""))}</p>
  </article>`;
  main.querySelector("#print")!.addEventListener("click", () => window.print());
}
