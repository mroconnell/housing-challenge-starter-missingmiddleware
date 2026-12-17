// The shared "Wisconsin today" page (route "#/wisconsin-today"), at the shell level like the Introduction. Since
// 2026-12-16 (owner: "Make Wisconsin today link to a baseline scenario without reform. Simple is best.") it shows only
// the shared all-housing baseline: how many homes Wisconsin would permit over Years 1–5 under current law, how the
// number is built, and what its projected range (90%) means. Every figure is read from
// reference/housing_baseline_statewide_by_year.csv (bundled at build time, as on the Introduction).
//
// The page used to carry one section per reform; those sections, and "?section=<reform>" scrolling, are gone. Old
// "#/<reform>/today" addresses still open this page (ui/src/main.ts).
import { legendHTML, xyChart } from "../charts";
import { int, pill } from "../format";
import { baselineFacts, baselineYearsFromCsv, TRACK_RECORD } from "./intro";
import { forecastLabel, forecastTick, yearLabel } from "../years";

interface Parts {
  middle: { low: number[]; central: number[]; high: number[] };
  tod: { total: number; low: number; high: number };
  adu: { baseline: number } | null;
}

/** Read one bundle file through its latest.json pointer. */
async function bundleFile<T>(root: string, file: string): Promise<T> {
  const get = async (u: string) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };
  const { run_id } = await get(`${root}latest.json`);
  return get(`${root}${run_id}/${file}`) as Promise<T>;
}

/** The three parts, read from each reform's own bundle (never typed here). */
async function loadParts(): Promise<Parts> {
  type Mid = { baseline_2_4_by_year: { low: number[]; central: number[]; high: number[] } };
  type Tod = { baseline: { total: number; low_total: number; high_total: number } };
  type Unc = { sensitivity_cases: { id: string; baseline: number }[] };
  const [m, t, u] = await Promise.all([
    bundleFile<Mid>("scenarios/middle/runs/", "statewide.json"),
    bundleFile<Tod>("scenarios/tod/runs/", "statewide.json"),
    bundleFile<Unc>("runs/", "uncertainty.json"),
  ]);
  const side = u.sensitivity_cases.find((c) => c.id.startsWith("minus-today-s-adus"));
  return { middle: m.baseline_2_4_by_year, tod: { total: t.baseline.total, low: t.baseline.low_total, high: t.baseline.high_total }, adu: side ? { baseline: side.baseline } : null };
}

const sumOf = (xs: number[]) => xs.reduce((a, b) => a + b, 0);

/** The table of baseline parts (owner, 2026-12-16): 2–4 unit homes and homes near qualifying stations are parts of the
 *  modeled baseline; today's ADU permits are a side case shown only to illustrate (the main numbers use no Wisconsin
 *  ADU permit data, owner 2026-12-14). */
function partsHTML(p: Parts): string {
  const M = p.middle;
  const row = (what: string, perYear: string, total: string, range: string, status: string, id: string) =>
    `<tr data-testid="wt-part-${id}"><th scope="row">${what}</th><td class="num">${perYear}</td><td class="num">${total}</td><td class="num">${range}</td><td>${status}</td></tr>`;
  return `<div class="table-wrap"><table class="data" data-testid="wt-parts-table"><caption>Homes of each kind permitted in Wisconsin under current law, Years 1–5</caption>
    <thead><tr><th scope="col">Kind of home</th><th scope="col" class="num">About per year</th><th scope="col" class="num">Years 1–5</th><th scope="col" class="num">Projected range (90%)</th><th scope="col">In the baseline?</th></tr></thead>
    <tbody>
    ${p.adu ? row("ADU permits (ADU reform), for context only", int(p.adu.baseline / 5), int(p.adu.baseline), "Not measured", "<strong>No. Not modeled.</strong>", "adu") : ""}
    ${row("Homes in 2–4 unit buildings (middle housing reform)", int(sumOf(M.central) / 5), int(sumOf(M.central)), `${int(sumOf(M.low))} to ${int(sumOf(M.high))}`, "Yes. A fixed share of the baseline, from Census permit counts.", "middle")}
    ${row("New homes within ¼ mile of qualifying rail, streetcar and commuter rail stations (TOD reform)", int(p.tod.total / 5), int(p.tod.total), `${int(p.tod.low)} to ${int(p.tod.high)}`, "Yes. Each place's share of the baseline, by its share of homes near those stations.", "tod")}
    </tbody></table></div>
    ${p.adu ? `<p class="small" data-testid="wt-adu-note"><strong>About the ADU row.</strong> The CBPS does not identify ADUs separately, and Wisconsin keeps no statewide record of ADU permits at this time. CBPS sometimes captures fewer than half of ADUs permitted; the ones it does capture are likely included in the 'all homes' baseline above. However, internal conversion ADUs may be coded as renovations and be missed in CBPS figures. The model therefore includes no estimate of ADU permits under current law.</p>
    <p class="small" data-testid="wt-adu-context">During development, we compiled an exploratory estimate from local permit records in 11 places (Madison, Milwaukee, Green Bay, Sun Prairie, Fitchburg, Verona, Waunakee, Howard, Kaukauna, Neenah and Watertown) and the ADU rules of 37 places. We report it here for context only. It is not part of the baseline, the projected range, or any other result in this tool.</p>` : ""}
    <p class="small muted">Sources: each reform's own data files (middle housing and TOD statewide figures). Rows are rounded.</p>`;
}

/** Render the page. */
export function renderWisconsinToday(main: HTMLElement): void {
  const f = baselineFacts();
  const by = baselineYearsFromCsv();
  const proj = by.projected.filter((r) => !r.bridge);
  const lastObs = by.observed[by.observed.length - 1];
  const T = TRACK_RECORD;
  main.innerHTML = `
  <article class="wi-today" data-testid="wisconsin-today">
  <h1>Wisconsin today</h1>
  <p class="lede">How many homes Wisconsin would permit over Years 1–5 if no housing law changes. This is the baseline. Every reform in this tool is measured against it.</p>

  <section class="card range-card" aria-labelledby="wt-base-h" data-testid="wt-baseline">
    <h2 id="wt-base-h">Homes permitted under current law, Years 1–5</h2>
    <p class="range-ends"><span class="range-end"><span class="range-end-label">About</span><span class="range-end-num" data-testid="wt-baseline-total">${int(f.central)}</span></span></p>
    <p class="range-unit">homes of all kinds permitted in Wisconsin over Years 1–5 under current law (projected range, 90%: <span data-testid="wt-baseline-range">${int(f.low)} to ${int(f.high)}</span>) ${pill("calculated")}</p>
    <div class="chart-box" id="wt-base-chart"></div>
    ${legendHTML([{ name: "Observed homes permitted (Census)", color: "#4b5450", width: 2 }, { name: "Current law (projected range shaded)", color: "#17644f", dash: "7 5" }])}
  </section>

  <section class="card" aria-labelledby="wt-how-h" data-testid="wt-how">
    <h2 id="wt-how-h">How we get this number</h2>
    <ol>
      <li><strong>Count homes permitted.</strong> The Census Building Permits Survey counts every home in a building permit. Wisconsin permitted <span data-testid="wt-last">${int(f.lastValue)}</span> homes in ${f.lastYear}.</li>
      <li><strong>Take the recent pace.</strong> Wisconsin averaged <span data-testid="wt-per-year">${int(f.perYear)}</span> homes a year in ${f.avgFrom}–${f.avgTo}.</li>
      <li><strong>Hold that pace for five years.</strong> ${int(f.perYear)} homes a year × 5 years = ${int(f.central)} homes over Years 1–5.</li>
    </ol>
    <p class="small">We tested 9 simple forecast rules on the past permits of all 50 states and DC. Trend lines did worst, because past trends did not continue. The flat 3-year average did about as well as the best rule and is the simplest, so we use it.</p>
  </section>

  <section class="card" aria-labelledby="wt-90-h" data-testid="wt-90">
    <h2 id="wt-90-h">What the projected range (90%) means</h2>
    <p>No one knows exactly how many homes Wisconsin will permit. The range shows how far off a forecast like this one has been in the past.</p>
    <ol>
      <li><strong>We replayed the same rule in the past.</strong> For each of the other ${T.otherStates} states, and for each start year from 1992 to 2020, we made the same 3-year-average forecast. Then we compared it with the homes that state actually permitted over the next five years.</li>
      <li><strong>We set the ends to catch 9 cases in 10.</strong> The low end is ${f.lowX.toFixed(3)} times the forecast and the high end is ${f.highX.toFixed(3)} times the forecast. A range this wide held the real five-year total in about 90% of past cases. For Wisconsin that gives ${int(f.low)} to ${int(f.high)} homes.</li>
    </ol>
    <p><strong>Track record.</strong> For forecasts made in 2009–2020, the range held Wisconsin's real five-year total in ${T.wiHits} of ${T.wiChecks} checks. It held ${Math.round(T.otherShare * 100)}% of checks in the other ${T.otherStates} states.</p>
    <p><strong>What it does not cover.</strong> A crash like 2008. Every method we tested missed the forecasts made in 2005–2008.</p>
  </section>

  <section class="card" aria-labelledby="wt-data-h">
    <h2 id="wt-data-h">The numbers year by year</h2>
    <div class="table-wrap"><table class="data" data-testid="wt-baseline-table"><caption>Homes permitted in Wisconsin, all sizes: observed, then current law with its projected range</caption>
      <thead><tr><th scope="col">Year</th><th scope="col">Kind</th><th scope="col" class="num">Homes permitted</th><th scope="col" class="num">Low end</th><th scope="col" class="num">High end</th></tr></thead>
      <tbody>${by.observed.map((r) => `<tr><th scope="row">${r.year}</th><td>Observed</td><td class="num">${int(r.value)}</td><td class="num">—</td><td class="num">—</td></tr>`).join("")}
      ${by.projected.map((r) => `<tr><th scope="row">${forecastLabel(r.year)}</th><td>${r.bridge ? "Current law (bridge year, no reform)" : "Current law"}</td><td class="num">${int(r.central)}</td><td class="num">${int(r.low)}</td><td class="num">${int(r.high)}</td></tr>`).join("")}
      <tr><th scope="row">Years 1–5</th><td>Current law</td><td class="num">${int(f.central)}</td><td class="num">${int(f.low)}</td><td class="num">${int(f.high)}</td></tr></tbody></table></div>
    <p class="small muted">Source: Census Building Permits Survey, Wisconsin state file, as published. Stored in reference/housing_baseline_statewide_by_year.csv. The five-year figures are the sums of the yearly rows. A dash means no range: observed years are counts. Method and tests: docs/shared/HOUSING_BASELINE.md.</p>
  </section>

  <section class="card" aria-labelledby="wt-parts-h" data-testid="wt-parts">
    <h2 id="wt-parts-h">The parts of the baseline that each reform changes</h2>
    <p>The ${int(f.central)} homes above are home permits of every kind measured in the Census Building Permits Survey (CBPS). For each reform scenario, we narrow our focus to one subset of permits. This table estimates how many homes of that kind Wisconsin would permit over Years 1–5 under current law.</p>
    <div id="wt-parts-body"><p class="muted small">Loading…</p></div>
  </section>

  <section class="card" aria-labelledby="wt-next-h">
    <h2 id="wt-next-h">What each reform adds</h2>
    <p>Each reform estimates extra homes on top of this baseline.</p>
    <ul class="intro-reform-links" aria-label="What each reform adds to the baseline">
      <li><a href="#/summary">ADU reform</a></li>
      <li><a href="#/middle/summary">Middle housing reform</a></li>
      <li><a href="#/tod/summary">TOD reform</a></li>
    </ul>
  </section>
  </article>`;

  xyChart(main.querySelector<HTMLElement>("#wt-base-chart")!, {
    title: `Homes permitted in Wisconsin each year, ${by.observed[0].year} to ${yearLabel(proj[proj.length - 1].year)}: observed, then current law`,
    desc: `Observed ${by.observed[0].year}–${lastObs.year}: from ${int(Math.min(...by.observed.map((r) => r.value)))} to ${int(Math.max(...by.observed.map((r) => r.value)))} homes a year (${int(lastObs.value)} in ${lastObs.year}). Current law: about ${int(proj[0].central)} a year (projected range ${int(proj[0].low)} to ${int(proj[0].high)}), ${int(f.central)} over Years 1–5. The table below has every value.`,
    yLabel: "Homes permitted per year", xTicks: [...by.observed.map((r) => r.year), ...by.projected.map((r) => r.year)],
    xFormat: (x: number) => (window.innerWidth < 600 && (x - by.observed[0].year) % 4 !== 0 ? "" : forecastTick(x)),
    series: [
      { name: "Observed", values: by.observed.map((r) => ({ x: r.year, y: r.value })), color: "#4b5450", width: 2, marker: "circle" },
      { name: "Current law", values: [{ x: lastObs.year, y: lastObs.value }, ...by.projected.map((r) => ({ x: r.year, y: r.central }))], color: "#17644f", dash: "7 5" },
    ],
    band: { name: "Current-law range", lo: by.projected.map((r) => ({ x: r.year, y: r.low })), hi: by.projected.map((r) => ({ x: r.year, y: r.high })), color: "#17644f" },
    vline: { x: lastObs.year + 1.5, label: "Years 1–5" },
  });
  const body = main.querySelector<HTMLElement>("#wt-parts-body")!;
  loadParts().then((p) => { if (body.isConnected) body.innerHTML = partsHTML(p); })
    .catch(() => { if (body.isConnected) body.innerHTML = `<p class="small">These figures could not be loaded.</p>`; });
}
