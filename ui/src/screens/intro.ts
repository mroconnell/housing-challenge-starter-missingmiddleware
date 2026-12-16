// The Introduction: the tool's landing page (root route "#/"), above the per-reform screens. The words are the
// owner-approved copy (Claude Doc rev 180, as changed by the owner on 2026-11-12: the ranges table moved to each
// reform's Brief tab as an estimate card, see ui/src/estimate.ts; "How we got there" is five short steps; "What you'll
// see" has four new bullets). Parking reform is off the tool for now (owner, 2026-11-12): step 3 lists three reforms.
//
// Every number comes from a source, never typed here:
//   - Baseline: reference/housing_baseline_statewide_by_year.csv ("all" rows, Years 1–5): the sums of the stored
//     yearly central, low and high (shared baseline v5).
// The baseline CSV is bundled at build time; tests/test_intro_sources.py and ui/tests/intro.spec.ts check the numbers.
import baselineCsv from "../../../reference/housing_baseline_statewide_by_year.csv?raw";
import { esc, int } from "../format";
import { introCarouselHTML, mountIntroCarousel } from "./intro_carousel";
import { forecastYears } from "../years";

const YEARS = forecastYears();

/** Header and rows of a simple CSV (no quoted commas in the columns read here). */
function rows(csv: string): Record<string, string>[] {
  const [head, ...lines] = csv.trim().split(/\r?\n/);
  const cols = head.split(",");
  return lines.map((l) => { const v = l.split(","); return Object.fromEntries(cols.map((c, i) => [c, v[i]])); });
}

/** The shared all-housing baseline (v5) for Wisconsin, Years 1–5: central, low and high. */
export function baselineFromCsv(): { central: number; low: number; high: number } {
  // Each figure is the sum of the stored yearly rows (Years 1–5), as the shared baseline publishes it
  // (docs/shared/HOUSING_BASELINE.md), rounded to a tenth to drop float noise.
  const proj = rows(baselineCsv)
    .filter((r) => r.structure_type === "all" && r.kind === "projected" && YEARS.includes(Number(r.year)));
  const sum = (k: string) => Math.round(proj.reduce((a, r) => a + Number(r[k]), 0) * 10) / 10;
  return { central: sum("central"), low: sum("low"), high: sum("high") };
}

/** The baseline year by year, for the Wisconsin today chart: observed homes permitted (all sizes, with Milwaukee's
 *  apartments estimated) and the current-law projection (2026 bridge year, then Years 1–5) with its yearly range. */
export function baselineYearsFromCsv(): { observed: { year: number; value: number }[]; projected: { year: number; central: number; low: number; high: number; bridge: boolean }[] } {
  const all = rows(baselineCsv).filter((r) => r.structure_type === "all");
  return {
    observed: all.filter((r) => r.kind === "observed_adjusted_for_milwaukee").map((r) => ({ year: Number(r.year), value: Number(r.central) })),
    projected: all.filter((r) => r.kind === "projected" || r.kind === "projected_bridge_year")
      .map((r) => ({ year: Number(r.year), central: Number(r.central), low: Number(r.low), high: Number(r.high), bridge: r.kind === "projected_bridge_year" }))
      .sort((a, b) => a.year - b.year),
  };
}

/** Track record of the baseline's range (docs/shared/HOUSING_BASELINE.md, step 6): forecasts made in 2009–2020. */
export const TRACK_RECORD = { wiHits: 12, wiChecks: 12, otherShare: 0.883, otherStates: 50 };

/** The numbers the page and the Introduction share: last observed year, the recent average, and the multipliers. */
export function baselineFacts(): {
  lastYear: number; lastValue: number; avgFrom: number; avgTo: number; perYear: number;
  central: number; low: number; high: number; lowX: number; highX: number;
} {
  const b = baselineFromCsv();
  const by = baselineYearsFromCsv();
  const last = by.observed[by.observed.length - 1];
  const first = by.projected.find((r) => !r.bridge)!;
  return {
    lastYear: last.year, lastValue: last.value,
    avgFrom: last.year - 2, avgTo: last.year, perYear: first.central,
    central: b.central, low: b.low, high: b.high,
    lowX: first.low / first.central, highX: first.high / first.central,
  };
}

export interface IntroNumbers {
  baseline: { central: number; low: number; high: number };
}

/** The Introduction's numbers: only the baseline now (the reform ranges are on each Brief tab). */
export function loadIntro(): Promise<IntroNumbers> {
  return Promise.resolve({ baseline: baselineFromCsv() });
}

/** Links: the shared Wisconsin today page, and each reform's Summary tab (ADU screens have no prefix). */
export const INTRO_LINKS = {
  today: "#/wisconsin-today",
  adu: "#/summary",
  middle: "#/middle/summary",
  tod: "#/tod/summary",
};

export function renderIntro(main: HTMLElement, n: IntroNumbers): void {
  const L = INTRO_LINKS;
  const b = n.baseline;
  const f = baselineFacts();
  main.innerHTML = `
  <article class="intro" data-testid="intro">
  <h1 id="intro-h">What would housing reforms mean for new home permits in Wisconsin?</h1>
  <p class="lede intro-lede"><i>Missing Middleware</i> estimates how different housing reforms would change the number of homes Wisconsin permits. We study real places that already adopted each reform and compare them to places that didn’t. We use what we learn to build a model and apply it to Wisconsin. The result is a range of extra home permits over the first five years after each reform (Years 1–5).</p>

  <section class="card" aria-labelledby="intro-see-h">
    <h2 id="intro-see-h">What you'll see</h2>
    <ul class="intro-see">
      <li>How many permits we expect from each reform, with a low and high end.</li>
      <li>Comparison scenarios plotted across the timeline, in addition to our projected range.</li>
      <li>A map showing where the extra homes might go across Wisconsin.</li>
      <li>Sensitivity charts that show the biggest factors in our projected range, and charts that show how other ways of estimating compare.</li>
    </ul>
    ${introCarouselHTML()}
  </section>

  <section class="card" aria-labelledby="intro-how-h">
    <h2 id="intro-how-h">How we got there</h2>
    <ol class="intro-steps">
      <li data-testid="intro-step-1"><strong>Pick a state.</strong> <span class="intro-state" data-testid="intro-state">Wisconsin</span></li>
      <li data-testid="intro-step-2"><strong>Set a baseline in Wisconsin.</strong> Wisconsin permitted ${int(f.lastValue)} homes in ${f.lastYear}, and an average of ${int(f.perYear)} a year in ${f.avgFrom}–${f.avgTo}. If no housing law changes, we expect that pace to hold: about <span data-testid="intro-baseline">${int(b.central)}</span> homes over Years 1–5. The projected range (90%) is <span data-testid="intro-baseline-range">${int(b.low)} to ${int(b.high)}</span> homes.
        <p class="intro-90" data-testid="intro-90"><strong>What 90% means:</strong> we replayed this same forecast on past permits in the other ${TRACK_RECORD.otherStates} states, for every start year from 1992 to 2020. A range this wide held the real five-year total about 9 times in 10. For Wisconsin, it held all ${TRACK_RECORD.wiChecks} forecasts made in 2009–2020. It missed the forecasts made in 2005–2008, just before the 2008 crash, as every method we tested did.</p>
        <a href="${L.today}" data-testid="intro-link-today">Wisconsin today: the baseline, with no reform →</a></li>
      <li data-testid="intro-step-3"><strong>Define the proposed policies.</strong>
        <ul class="intro-reform-links" aria-label="The modelled law for each reform">
          <li><a href="${L.adu}" data-testid="intro-link-adu">ADU reform<span class="sr-only">: the modelled law and what it adds</span></a></li>
          <li><a href="${L.middle}" data-testid="intro-link-middle">Middle housing reform<span class="sr-only">: what the modelled law adds</span></a></li>
          <li><a href="${L.tod}" data-testid="intro-link-tod">TOD reform<span class="sr-only">: the modelled law and the homes near transit today</span></a></li>
        </ul></li>
      <li data-testid="intro-step-4"><strong>Look at cities and states outside Wisconsin to measure the effect of each proposed policy.</strong> Compare places where the reforms passed, and places that did not reform.</li>
      <li data-testid="intro-step-5"><strong>Carry the effect to Wisconsin.</strong> We apply each measured effect to Wisconsin, producing a range of new permits we expect to see from each policy.</li>
    </ol>
  </section>
  </article>`;
  mountIntroCarousel(main);
}

/** Shown while the bundles load. */
export function introLoading(main: HTMLElement): void {
  main.innerHTML = `<h1>What would housing reforms mean for new home permits in Wisconsin?</h1><p class="muted" data-testid="intro-loading">${esc("Loading…")}</p>`;
}
