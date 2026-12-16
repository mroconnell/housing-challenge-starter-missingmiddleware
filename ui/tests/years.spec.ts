// Relative forecast years (owner, 2026-12-02): the forecast reads Year 1 … Year 5, with the law taking effect on
// 1 January of Year 1; only the assumption line names the calendar year. ui/src/years.ts holds the mapping and the
// small rewrite helper for forecast-period text still baked into the ADU and middle housing bundles.
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { expect, test } from "@playwright/test";
import { assumptionLine, forecastLabel, forecastTick, rewriteBundleText, rewriteForecastText, setForecastDates, throughLabel, yearLabel } from "../src/years";

const PUBLIC = join(dirname(fileURLToPath(import.meta.url)), "..", "public");
const ASSUMPTION = "The law takes effect on January 1 of Year 1. Our data run through 2025, so in this run Year 1 = 2027.";
/** Any forecast calendar year as a whole word. */
const FORECAST_YEAR = /(?<![\d,.])20(2[7-9]|3[01])(?![\d,])/;

test.describe("the shared formatter", () => {
  test.beforeAll(() => setForecastDates({ forecast_years: [2027, 2028, 2029, 2030, 2031], last_observed_year: 2025 }));

  test("forecast years read Year 1 … Year 5; earlier years stay calendar years", () => {
    expect([2027, 2028, 2029, 2030, 2031].map(yearLabel)).toEqual(["Year 1", "Year 2", "Year 3", "Year 4", "Year 5"]);
    expect([2015, 2025, 2026].map(yearLabel)).toEqual(["2015", "2025", "2026"]);
    // 2026, the no-reform bridge year, is a projection: Year 0 (before the law); observed 2026 counts keep yearLabel
    expect([2025, 2026, 2027].map(forecastLabel)).toEqual(["2025", "Year 0 (before the law)", "Year 1"]);
    expect([2026, 2031].map(forecastTick)).toEqual(["Year 0", "Year 5"]);
    expect([2027, 2029, 2031].map(throughLabel)).toEqual(["Year 1", "Years 1–3", "Years 1–5"]);
    expect(assumptionLine()).toBe(ASSUMPTION);
  });

  test("the rewrite helper changes only exact forecast-period patterns and never a year before Year 1", () => {
    const cases: [string, string][] = [
      ["permits over 2027–2031", "permits over Years 1–5"],
      ["additional permits 2027-2031", "additional permits Years 1–5"],
      ["over 2027 to 2031", "over Years 1 to 5"],
      ["Slow start: full effect from 2027", "Slow start: full effect from Year 1"],
      ["In 2027–2029 the addition reaches", "In Years 1–3 the addition reaches"],
      ["full from 2030", "full from Year 4"],
      ["year 1 (2027): 0.79", "year 1: 0.79"],
      ["Path, years 1–5 (2027–2031 for Madison): 0.45", "Path, years 1–5: 0.45"],
      ["its full effect in 2027, 2028 and 2029", "its full effect in Years 1, 2 and 3"],
      ["the 2027 share", "the Year 1 share"],
      ["2027 at about −21%", "Year 1 at about −21%"],
      // left alone: historical years, spans that reach back before Year 1, ids, dates
      ["observed 2015–2025", "observed 2015–2025"],
      ["2023–2025 average", "2023–2025 average"],
      ["from 2026 to 2031", "from 2026 to Year 5"],
      ["no-slow-start--full-effect-from-2027", "no-slow-start--full-effect-from-2027"],
      ["before 11 November 2026", "before 11 November 2026"],
      ["2,027 permits", "2,027 permits"],
      ["10492.00 vs 2027.50", "10492.00 vs 2027.50"],
      // the rest of the forecast years, wherever they stand (owner, 2026-12-02 22:39)
      ["The law takes effect on 1 January 2027 and ramps up", "The law takes effect on 1 January of Year 1 and ramps up"],
      ["after (1 and above) the statewide law; Wisconsin's year 1 is 2027", "after (1 and above) the statewide law"],
      ["observed 2021–2025 (plotted as if a law took effect in 2027)", "observed 2021–2025 (plotted as if a law took effect in Year 1)"],
      ["Drawn through 2029; 2030, 2031 carries 2029 forward", "Drawn through Year 3; Year 4, Year 5 carries Year 3 forward"],
    ];
    for (const [a, b] of cases) expect(rewriteForecastText(a), a).toBe(b);
  });

  test("bundle strings the helper changes (logged)", () => {
    const runs: [string, string][] = [
      ["adu", "runs"], ["middle", "scenarios/middle/runs"], ["tod", "scenarios/tod/runs"],
    ];
    const lines: string[] = [];
    let n = 0;
    for (const [reform, root] of runs) {
      const { run_id } = JSON.parse(readFileSync(join(PUBLIC, root, "latest.json"), "utf8"));
      const manifest = JSON.parse(readFileSync(join(PUBLIC, root, run_id, "manifest.json"), "utf8"));
      for (const f of manifest.files as string[]) {
        if (f.startsWith("geo_")) continue;
        const data = JSON.parse(readFileSync(join(PUBLIC, root, run_id, f), "utf8"));
        rewriteBundleText(data, (path, before, after) => {
          n++;
          lines.push(`${reform} ${f}${path}\n    before: ${before}\n    after:  ${after}`);
          // no year before Year 1 is ever changed
          const old = (s: string) => (s.match(/\b(19\d\d|20[01]\d|202[0-6])\b/g) ?? []).join(",");
          expect(old(after), `${reform} ${f}${path}`).toBe(old(before));
        });
      }
    }
    console.log(`Bundle strings rewritten at render time (${n}):\n${lines.join("\n")}`);
    test.info().annotations.push({ type: "rewritten bundle strings", description: String(n) });
    // TOD's own source strings say "Years 1–5" (scripts/build_tod_bundle.py): the helper has nothing to change there
    expect(lines.filter((l) => l.startsWith("tod "))).toEqual([]);
  });
});

// Every route of the three reforms (each pilot page too), Wisconsin today and the Introduction (owner, 2026-12-02 22:39:
// "make the year 1 through 5 changes universal throughout the tool"). Calendar years stay only for observed data,
// dated notes and data vintages.
const slugs = (root: string): string[] => {
  const { run_id } = JSON.parse(readFileSync(join(PUBLIC, root, "latest.json"), "utf8"));
  return (JSON.parse(readFileSync(join(PUBLIC, root, run_id, "pilots.json"), "utf8")) as { slug: string }[]).map((p) => p.slug);
};
const TABS = ["/summary", "/where", "/how-sure", "/why", "/brief"];
const ROUTES: string[] = [
  "#/", "#/wisconsin-today",
  ...[...TABS, ...slugs("runs").map((x) => `/pilot/${x}`)].map((p) => `#${p}`),
  ...TABS.map((p) => `#/middle${p}`),
  ...[...TABS, ...slugs("scenarios/tod/runs").map((x) => `/pilot/${x}`)].map((p) => `#/tod${p}`),
];
const MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December";
/** 2026 as the no-reform bridge year (a projection): it must read "Year 0 (before the law)". 2026 stays a calendar year
 *  in dates ("25 October 2026", "2026-10-23") and in observed partial-year counts ("2026 so far", "provisional"). */
function bridgeAsCalendar(line: string): boolean {
  const l = line.replace(/\b2026-\d\d(-\d\d)?\b/g, "").replace(new RegExp(`\\b(\\d{1,2} )?(${MONTHS}) 2026\\b`, "g"), "");
  return /(?<![\d,.])2026(?![\d,])/.test(l) && /bridge|current law|current-law|baseline|forecast|projected|before the law/i.test(l)
    && !/provisional|pace|partial|so far/i.test(l);
}

for (const r of ROUTES) {
  test(`${r}: no calendar forecast year anywhere except in the assumption line`, async ({ page }) => {
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(String(e)));
    await page.goto(r);
    await expect(page.locator("main h1").first()).toBeVisible();
    if (r !== "#/wisconsin-today" && r !== "#/") await expect(page.getByTestId("assumption-line").first()).toHaveText(ASSUMPTION);
    if (r === "#/") {   // the carousel's previews load once it scrolls into view
      await page.getByTestId("intro-carousel").scrollIntoViewIfNeeded();
      await expect(page.locator('[data-thumb="range"][data-ready]')).toBeAttached({ timeout: 15_000 });
    }
    await page.waitForTimeout(500);   // charts and maps finish drawing
    const text = await page.evaluate(() => {
      const body = document.body.cloneNode(true) as HTMLElement;
      body.querySelectorAll("script, style").forEach((e) => e.remove());
      const parts: string[] = [body.textContent ?? ""];
      // attribute text a reader can hear: accessible names, value text, titles
      body.querySelectorAll("[aria-label], [aria-valuetext], [title]").forEach((e) => {
        for (const a of ["aria-label", "aria-valuetext", "title"]) if (e.getAttribute(a)) parts.push(e.getAttribute(a)!);
      });
      return parts.join("\n");
    });
    // the assumption line is the one place that names the calendar year (intro, header strip, ADU's Data vintages dialog)
    const lines = text.split(ASSUMPTION).join("\n").split(/\n|(?<=\.)\s/).map((l) => l.trim());
    expect(lines.filter((l) => FORECAST_YEAR.test(l)).map((l) => l.slice(0, 200)), `forecast calendar years on ${r}`).toEqual([]);
    expect(lines.filter(bridgeAsCalendar).map((l) => l.slice(0, 200)), `2026 as a forecast year on ${r}`).toEqual([]);
    expect(errors).toEqual([]);
  });
}

test("the header strip carries the one assumption line; the intro has none (owner 2026-12-16)", async ({ page }) => {
  await page.goto("#/");
  await expect(page.getByTestId("assumption-line")).toHaveCount(0);
  await expect(page.locator(".intro-lede")).toContainText("over the first five years after each reform (Years 1–5).");
  await expect(page.locator(".intro-lede")).not.toContainText("2027");
  for (const pre of ["", "/middle", "/tod"]) {
    await page.goto(`#${pre}/summary`);
    const strip = page.locator(".status-strip");
    await expect(strip).toContainText("Forecast Years 1–5");
    await expect(strip.getByTestId("assumption-line")).toHaveText(ASSUMPTION);
    await expect(strip).not.toContainText("Law in effect");
  }
});
