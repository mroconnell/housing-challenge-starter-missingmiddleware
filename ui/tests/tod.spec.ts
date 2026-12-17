// Transit-oriented density screens (owned by the TOD conductor). Opened through preview mode while the reform was in
// development; "ready" since Gate 4 (AQ-053). Every expected number is read from the TOD bundle, never hard-coded.
import { expect, test, type Page } from "@playwright/test";
import { plainText } from "../src/plain";
import registry from "../src/scenarios/registry.json" with { type: "json" };
import { rewriteForecastText } from "../src/years";

const fmt = (v: number) => Math.round(v).toLocaleString("en-US");
const SCREENS = ["summary", "where", "where?level=assembly&s=strong", "where?level=county&view=madison", "how-sure", "why",
  "pilot/milwaukee-connect-1", "pilot/madison-route-a", "pilot/eau-claire", "brief"];
const NAMED_ROLES = ["button", "link", "radio", "checkbox", "slider", "textbox", "searchbox", "combobox", "spinbutton", "img", "table", "region", "radiogroup", "dialog", "navigation"];

async function bundle(page: Page) {
  const root = "scenarios/tod/runs/";
  const { run_id } = await (await page.request.get(`${root}latest.json`)).json();
  const get = async (f: string) => (await page.request.get(`${root}${run_id}/${f}.json`)).json();
  return { run_id, manifest: await get("manifest"), statewide: await get("statewide"), areas: await get("areas"), pilots: await get("pilots") };
}

test("TOD holding page is still shown without preview mode", async ({ page }) => {
  const entry = registry.reforms.find((r) => r.id === "tod")!;
  test.skip(entry.status !== "in_development", "TOD is ready");
  await page.goto("#/tod/summary?preview=0");
  await expect(page.getByTestId("in-development")).toBeVisible();
  await expect(page.getByTestId("preview-flag")).toHaveCount(0);
  await expect(page.locator("main")).not.toContainText(/\d{2,}/);
});

test("each TOD screen loads in preview with no console errors", async ({ page }) => {
  const errors: string[] = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  const entry = registry.reforms.find((r) => r.id === "tod")!;
  await page.goto(`#/tod/summary${entry.status === "ready" ? "" : "?preview=1"}`);
  if (entry.status === "ready") await expect(page.getByTestId("preview-flag")).toHaveCount(0);
  else await expect(page.getByTestId("preview-flag")).toBeVisible();
  for (const s of SCREENS) {
    await page.goto(`#/tod/${s}`);
    await expect(page.locator("main h1")).toBeVisible();
  }
  expect(errors).toEqual([]);
});

test("TOD headline numbers equal the bundle", async ({ page }) => {
  const b = await bundle(page);
  const sw = b.statewide;
  const sc = (id: string) => sw.scenarios.find((x: { id: string }) => x.id === id);
  await page.goto("#/tod/summary?preview=1");
  await expect(page.getByTestId("run-id")).toHaveText(b.run_id);
  await expect(page.getByTestId("outcome")).toHaveText(b.manifest.outcome.short);
  // the former Statewide comparison: the range card, side lines and yearly table are How sure's Details
  await page.goto("#/tod/how-sure");
  // the uniform range display: one 90% range, ends labelled, side lines below
  const R = sw.range90;
  await expect(page.getByTestId("range-card").getByTestId("range-low")).toHaveText(fmt(R.low));
  await expect(page.getByTestId("range-card").getByTestId("range-high")).toHaveText(fmt(R.high));
  await expect(page.getByTestId("table-range-low")).toHaveText(fmt(R.low));
  for (const s of sw.side_lines.filter((x: { where: string }) => x.where === "chart")) await expect(page.getByTestId("side-lines")).toContainText(`${plainText(s.label)}: ${fmt(s.value)}`);
  // the two 2x2 readings use opening years coded from agency pages: How sure checks, not chart lines (audit 2026-12-15)
  const checks = sw.side_lines.filter((x: { where: string }) => x.where === "howsure");
  expect(checks.map((x: { id: string }) => x.id)).toEqual(["new_lines_2x2", "new_lines_trend"]);
  for (const s of checks) await expect(page.getByTestId("howsure-side-lines")).toContainText(`${plainText(s.label)}: ${fmt(s.value)}`);
  await expect(page.getByTestId("side-lines")).not.toContainText("2×2");
  // auditor 2026-11-02, spec: the record-year warning, checked at the range's high end
  for (const r of R.record_check_high.filter((x: { years_above_own_record: number[] }) => x.years_above_own_record.length))
    // forecast years read "Year N" (owner, 2026-12-02): 2027 is Year 1
    await expect(page.getByTestId("record-years")).toContainText(`${r.metro} ${((ys: number[]) => ys.length < 2 ? `Year ${ys[0]}` : `Years ${ys.slice(0, -1).join(", ")} and ${ys[ys.length - 1]}`)(r.years_above_own_record.map((y: number) => y - 2026))}`);
  await expect(page.getByTestId("timing-caveat")).toContainText(sw.timing_caveat);
  // AQ-054: shared unit against the statewide all-housing baseline and the ACS home count; no median line for 3 studies
  const size = page.getByTestId("compare-size");
  await expect(size).toContainText(`about ${fmt(R.low / 5)} to ${fmt(R.high / 5)}`);
  await expect(size).toContainText(fmt(sw.state_baseline_per_year));
  await expect(size).toContainText(fmt(sw.acs_homes));
  await expect(page.getByTestId("median-note")).toHaveText(sw.median_line.note);
  expect(sw.reference_line).toBeUndefined();
  await expect(page.locator("main")).not.toContainText("Median of the three studies");
  await page.goto("#/tod/where");
  await expect(page.getByTestId("where-table")).toContainText(`statewide total ${fmt(sc("typical").additional_total)}`);
  const top = b.areas.munis[0];
  await expect(page.getByTestId("where-table").locator("tbody tr").first()).toContainText(fmt(top.add.typical));
  for (const m of b.areas.metros) await expect(page.getByTestId("metro-table")).toContainText(fmt(m.add.typical));
  await expect(page.getByTestId("where-table").locator("tbody tr").first()).toContainText(`of ${fmt(top.all_baseline / 5)}`);
  // the intro names the law's 15% and the scenarios are numbered 1–3 with their totals from the bundle (owner, 2026-11-13)
  await expect(page.getByTestId("where-intro")).toContainText("over 15% of the land within ¼ mile");
  // the metro table says how many places have land where the law applies (owner, 2026-11-13)
  await expect(page.getByTestId("metro-table")).toContainText("1 place with homes within ¼ mile of a rail, streetcar or commuter rail station; 1 with lot land there, where the law applies");   // rail main line, 2026-12-14 (was 17 places; 2 with land)
  const scen = page.getByTestId("where-scenarios");
  await expect(scen.locator("h2")).toHaveText("Three ways to count the extra homes");   // not "scenarios" (owner 2026-12-17)
  await expect(scen).toContainText("This is the main estimate.");
  await expect(scen.locator("label")).toHaveText([   // the Summary chart's names (2026-12-16; were Scenario 1–3)
    `Edge test (${fmt(sc("little").additional_total)} extra homes)`,
    `Average district place (${fmt(sc("typical").additional_total)} extra homes)`,
    `Average scaled to a 15% district (${fmt(sc("strong").additional_total)} extra homes)`,
  ]);
  // switching the scenario changes the table and announces it
  await page.getByRole("radio", { name: `Average scaled to a 15% district, scaled to 15%: ${fmt(sc("strong").additional_total)} extra homes` }).check();
  await expect(page.getByTestId("where-table")).toContainText(`statewide total ${fmt(sc("strong").additional_total)}`);
  await expect(page.getByTestId("announce")).toContainText(fmt(sc("strong").additional_total));
  // sorting by name puts the alphabetically first place on top
  await page.getByRole("button", { name: /^Place/ }).click();
  await expect(page.locator('th[aria-sort="ascending"]')).toHaveCount(1);
  for (const p of b.pilots) {
    await page.goto(`#/tod/pilot/${p.slug}`);
    if (p.corridor) {
      await expect(page.getByTestId("pilot-corridor-typical")).toHaveText(fmt(p.corridor.add.typical));
      await expect(page.getByTestId("pilot-city-typical")).toHaveText(fmt(p.city_add.typical));
      await expect(page.getByTestId("pilot-baseline")).toHaveText(fmt(p.city_baseline));
      await expect(page.getByTestId("pilot-places")).toContainText(fmt(p.corridor.district_acres));
      await expect(page.getByTestId("pilot-method")).toHaveText(p.method);
    } else {
      await expect(page.getByTestId("pilot-homes-near")).toHaveText(fmt(p.city_homes_near));
      await expect(page.getByTestId("pilot-eau-claire-add")).toHaveText(fmt(p.city_add.typical));
      await expect(page.getByTestId("pilot-reason")).toContainText(p.reason);
    }
  }
  await page.goto("#/tod/where");
  await expect(page.getByTestId("where-range-note")).toContainText(`${fmt(sw.range90.low)} to ${fmt(sw.range90.high)}`);
  await page.goto("#/tod/brief");
  await expect(page.getByTestId("brief-headline")).toHaveText("Statewide transit-oriented development law");
  await expect(page.getByTestId("brief-policy")).toHaveText(sw.district.law);
  const effect = page.getByTestId("brief-effect");
  await expect(effect).toContainText(`about ${fmt(sc("typical").additional_total)} extra homes permitted`);
  await expect(effect).toContainText(`${fmt(sw.range90.low)} to ${fmt(sw.range90.high)}`);
  await expect(effect).toContainText("projected range, 90%");
  await expect(effect).toContainText(`of the ${fmt(sw.state_baseline_total)} homes`);
  for (const m of b.areas.munis.filter((x: { add: { typical: number } }) => x.add.typical > 0)) await expect(effect).toContainText(`about ${fmt(m.add.typical)}`);
  await expect(effect).toContainText("Madison would get 0");
  await expect(effect).toContainText("not finished homes");
  const fake = sw.range90.coverage.match(/(\d[\d,]*) of (\d[\d,]*) fake sets were as big as the real result/);
  expect(fake).not.toBeNull();
  await expect(page.getByTestId("brief-own")).toContainText(`only ${fake![1]} of ${fake![2]} placebo tests were as large`);
  await expect(page.getByTestId("brief")).toContainText(b.run_id);
});

test("TOD Brief: the one-page analysis has the proposal box, numbered sources and working citation links", async ({ page }) => {
  await page.goto("#/tod/brief");
  await expect(page.getByTestId("brief-box").getByTestId("brief-estimate")).toBeVisible();
  for (const h of ["Summary", "Existing law", "Background", "Prior legislation", "Other states and research", "Projected effect", "Sources"]) await expect(page.getByRole("heading", { name: h, exact: true })).toBeVisible();
  const items = page.getByTestId("brief-sources").locator("li");
  const n = await items.count();
  expect(n).toBeGreaterThan(5);
  const cited = new Set<string>();
  for (const a of await page.locator("sup.cite a").all()) {
    const id = (await a.getAttribute("href"))!.slice(1);
    await expect(page.locator(`[id="${id}"]`)).toHaveCount(1);
    cited.add(id);
  }
  expect(cited.size).toBe(n);   // every source is cited, and every citation has a source
});

// TOD's own "today" content (homes per acre near stops) left the tool on 2026-12-16, when Wisconsin today became
// the baseline page only (owner). The bundle's today.json is still checked by tests/test_tod_bundle.py.
test("TOD styles leave the ADU Where sort headers unchanged", async ({ page }) => {
  // the TOD stylesheet is bundled with every screen; it must not restyle ADU's sort buttons
  await page.goto("#/where");
  const btn = page.locator("th[aria-sort] button.sort").first();
  await expect(btn).toBeVisible();
  // the Where table re-renders once its data loads; read the style after it settles (poll), not mid-render
  const read = () => btn.evaluate((e) => { const s = getComputedStyle(e); return { pad: s.paddingTop, display: s.display, width: e.getBoundingClientRect().width, th: e.parentElement!.getBoundingClientRect().width }; });
  // check all three in one poll: a later re-render can detach the button between two reads, and a
  // detached button reports display "" (CI run 43454731895)
  await expect.poll(async () => {
    const s = await read();
    return { pad: s.pad, display: s.display, fillsHeader: Math.abs(s.width - s.th) < 20 };
  }).toEqual({ pad: "8px", display: "block", fillsHeader: true });
});

test("an unknown TOD pilot shows a not-found message", async ({ page }) => {
  await page.goto("#/tod/pilot/no-such-place?preview=1");
  await expect(page.getByTestId("pilot-not-found")).toBeVisible();
  await expect(page.locator("main h1")).toHaveText("Pilot example not found");
});

for (const s of SCREENS) {
  test(`TOD a11y structure: ${s}`, async ({ page }) => {
    await page.goto(`#/tod/${s.includes("?") ? `${s}&preview=1` : `${s}?preview=1`}`);
    await expect(page.locator("h1").first()).toBeVisible();
    await page.evaluate(() => document.querySelectorAll("details").forEach((d) => { d.open = true; }));
    const dom = await page.evaluate(() => {
      const hs = [...document.querySelectorAll("h1,h2,h3,h4,h5,h6")].map((h) => Number(h.tagName[1]));
      const skips: string[] = [];
      hs.forEach((l, i) => { if (i && l > hs[i - 1] + 1) skips.push(`h${hs[i - 1]} -> h${l}`); });
      const ids: Record<string, number> = {};
      document.querySelectorAll("[id]").forEach((e) => { ids[e.id] = (ids[e.id] ?? 0) + 1; });
      return {
        h1: hs.filter((l) => l === 1).length, firstHeading: hs[0], skips,
        landmarks: [document.querySelectorAll("header.site-head").length, document.querySelectorAll("main").length, document.querySelectorAll("footer.site-foot").length, document.querySelectorAll('nav[aria-label="Screens"]').length],
        tablesNoCaption: [...document.querySelectorAll("table")].filter((t) => !t.querySelector("caption")?.textContent?.trim()).length,
        thNoScope: [...document.querySelectorAll("table th")].filter((th) => !th.getAttribute("scope")).length,
        dupIds: Object.entries(ids).filter(([, n]) => n > 1).map(([k]) => k),
        positiveTabindex: [...document.querySelectorAll("[tabindex]")].filter((e) => Number(e.getAttribute("tabindex")) > 0).length,
        fieldsetNoLegend: [...document.querySelectorAll("fieldset")].filter((f) => !f.querySelector("legend")?.textContent?.trim()).length,
        svgNoName: [...document.querySelectorAll('main svg[role="img"]')].filter((e) => !e.getAttribute("aria-labelledby") && !e.getAttribute("aria-label")).length,
        lang: document.documentElement.lang,
      };
    });
    expect(dom.h1, "exactly one h1").toBe(1);
    expect(dom.firstHeading, "the first heading is the h1").toBe(1);
    expect(dom.skips, "no skipped heading levels").toEqual([]);
    expect(dom.landmarks).toEqual([1, 1, 1, 1]);
    expect(dom.tablesNoCaption, "every table has a caption").toBe(0);
    expect(dom.thNoScope, "every table header has a scope").toBe(0);
    expect(dom.dupIds, "ids are unique").toEqual([]);
    expect(dom.positiveTabindex).toBe(0);
    expect(dom.fieldsetNoLegend, "every group of radios has a legend").toBe(0);
    expect(dom.svgNoName, "charts and maps are named").toBe(0);
    expect(dom.lang).toBe("en");
    const snap = await page.locator("body").ariaSnapshot();
    const unnamed = snap.split("\n").filter((l) => new RegExp(`^\\s*- (${NAMED_ROLES.join("|")})(:|$| \\[)`).test(l));
    expect(unnamed, "every control, chart, table and region has an accessible name").toEqual([]);
  });
}

test("TOD Summary chart toggles between totals and extra homes only", async ({ page }) => {
  await page.goto("#/tod/summary");
  const toggle = page.getByTestId("toggle-show");
  await expect(toggle.getByLabel("Extra homes only")).toBeChecked();   // the default (owner, 2026-11-11 20:42)
  await toggle.getByLabel("Totals with current law").check();
  await expect(page.locator("#sum-chart svg title")).toContainText("Homes near qualifying stations each year");
  await toggle.getByLabel("Extra homes only").check();
  await expect(page.locator("#sum-chart svg title")).toContainText("Extra homes near qualifying stations");
});

test("TOD How sure: the district-share tornado and the other ways against the 90% range", async ({ page }) => {
  const b = await bundle(page);
  const hs = await (await page.request.get(`scenarios/tod/runs/${b.run_id}/howsure.json`)).json();
  const R = b.statewide.range90;
  const rows = hs.tornado.rows as { id: string; kind: string; extra: number; label: string }[];
  const current = rows.filter((r) => r.kind === "current");
  const earlier = rows.filter((r) => r.kind === "earlier");
  // AQ-075: the two 2x2 readings join the current what-ifs; the option D upper is now the upper line itself
  // 2026-12-14 rail main line: + the labelled B row (bus rapid transit at the rail rate)
  expect(current.length).toBe(14);
  // owner 2026-12-14 ("TOD can drop them"): the three earlier rows that used the team-coded zoning tables are gone
  expect(earlier.length).toBe(4);
  for (const id of ["former_central_average_reform:typical", "former_little_station_area:little", "drift_central:typical"]) expect(rows.some((r) => r.id === id)).toBe(false);
  await page.goto("#/tod/how-sure?preview=1");
  // the study stops are all rail; Wisconsin's are mostly bus rapid transit (owner, 2026-11-13)
  await expect(page.getByTestId("stop-types")).toContainText("Bus rapid transit (Madison's Rapid Route A and Milwaukee's CONNECT 1) does not qualify");   // rail main line, 2026-12-14
  await expect(page.getByTestId("stop-types")).toContainText("effect measured at rail stations, applied to bus rapid transit");
  await expect(page.getByTestId("range-card").getByTestId("range-low")).toHaveText(fmt(R.low));
  await expect(page.getByTestId("range-card").getByTestId("range-high")).toHaveText(fmt(R.high));
  await expect(page.getByTestId("range-card").getByTestId("range-coverage")).toContainText("not widened");
  // How sure's two charts: the district share is the one input that moves the total; every other row of the
  // bundle's tornado is an other way, each its own total against the band (outside ones marked)
  const inputs = page.getByTestId("tod-inputs"), other = page.getByTestId("tod-other");
  await expect(inputs.locator(".tn-row")).toHaveCount(1);
  await expect(inputs.locator(".tn-row")).toContainText(`${fmt(rows.find((r) => r.id === "district_10:strong")!.extra)} to ${fmt(rows.find((r) => r.id === "district_25:strong")!.extra)}`);
  const others = rows.filter((r) => !r.id.startsWith("district_"));
  await expect(other.locator(".vs-row")).toHaveCount(others.length);
  for (const r of others) await expect(other.locator(`[data-whatif="${r.id}"]`)).toContainText(fmt(r.extra).replace("-", "−"));
  const outside = others.filter((r) => r.extra < R.low || r.extra > R.high).length;
  await expect(other.locator(".vs-dot.out")).toHaveCount(outside);
  await expect(page.locator("main")).not.toContainText("compared with the central");
  await expect(page.getByTestId("tod-inputs-flat")).toBeVisible();
  await expect(page.locator("main")).toContainText("Homes that would have been built elsewhere in the city anyway");
  // dropped with the team-coded zoning tables (owner 2026-12-14): the per-acre paragraph, the Madison share check,
  // the old-law placement what-if, and the Madison test card on Why
  await expect(page.getByTestId("per-acre")).toHaveCount(0);
  await expect(page.getByTestId("madison-share")).toHaveCount(0);
  await expect(page.locator("main")).not.toContainText("Homes placed as under the broader law");
  await page.goto("#/tod/why?preview=1");
  await expect(page.getByTestId("tod-in-out")).toBeVisible();
  await expect(page.getByTestId("madison-test")).toHaveCount(0);
  await expect(page.getByTestId("madison-years")).toHaveCount(0);
});

for (const [name, url, root] of [["ADU", "#/how-sure", "runs/"], ["TOD", "#/tod/how-sure", "scenarios/tod/runs/"]] as const) {
  test(`${name} range card shows the 90% ends and the Summary chart draws no centre line`, async ({ page }) => {
    const { run_id } = await (await page.request.get(`${root}latest.json`)).json();
    const st = await (await page.request.get(`${root}${run_id}/${name === "ADU" ? "state" : "statewide"}.json`)).json();
    const R = st.range90;
    await page.goto(url);
    const card = page.getByTestId("range-card");
    await expect(card.getByTestId("range-low")).toHaveText(fmt(R.low));
    await expect(card.getByTestId("range-high")).toHaveText(fmt(R.high));
    await expect(card).toContainText("Low end");
    await expect(card).toContainText("High end");
    // bundle text is shown with its forecast period as "Years 1–5" (ui/src/years.ts)
    await expect(card.getByTestId("range-unit")).toContainText(rewriteForecastText(R.unit));
    await expect(card.getByTestId("range-method")).toContainText(rewriteForecastText(R.method));
    await expect(card.getByTestId("range-coverage")).toContainText(plainText(rewriteForecastText(R.coverage)));
    await expect(card.getByTestId("range-shares")).toContainText(`${(R.low / 118148 * 100).toFixed(1)}% of the 118,148`);
    await expect(card.getByTestId("range-shares")).toContainText(`${(R.high / 118148 * 100).toFixed(1)}% of the 118,148`);
    if (R.caveat) {
      // the Wisconsin-side caveat sits with the side lines, not in the range card (owner, 2026-11-10)
      await expect(card.getByTestId("range-caveat")).toHaveCount(0);
      await expect(page.getByTestId("range-caveat")).toContainText(R.caveat);
    }
    // the ADU Summary leaves "typical" (owner, 2026-11-11) and the 7-state median (owner, 2026-12-17) off its chart
    const chartLines = st.side_lines.filter((s: { where: string; id: string }) => s.where === "chart" && !(name === "ADU" && (s.id === "typical" || s.id === "median8")));
    await expect(page.getByTestId("side-lines").locator("li")).toHaveCount(chartLines.length);
    await page.goto(url.replace("how-sure", "summary"));
    for (const mode of ["Totals with current law", "Extra homes only"]) {
      await page.getByRole("radio", { name: mode, exact: true }).check();
      const svg = page.locator("#sum-chart svg");
      await expect(svg.locator('path[data-band="range90"]')).toHaveCount(1);
      await expect(svg.locator('path[data-series^="side-"]')).toHaveCount(chartLines.filter((s: { value?: number }) => s.value !== undefined).length);
      // no centre line: only current law and the side lines are drawn as lines
      const ids = await svg.locator("path[data-series]").evaluateAll((ps) => ps.map((p) => p.getAttribute("data-series")));
      expect(ids.filter((i) => i !== "current-law" && !i!.startsWith("side-"))).toEqual([]);
      await expect(svg.locator("path:not([data-series]):not([data-band]):not(.sum-hit-side)[fill='none']")).toHaveCount(0);
      await expect(svg.locator("path.sum-hit-side").first()).toHaveAttribute("stroke", "transparent");
      await expect(svg.locator('path[data-band="current-law"]')).toHaveCount(mode === "Totals with current law" ? 1 : 0);
    }
  });
}

test("TOD Where map tints only the places the model gives extra homes, and draws no bus rapid transit as qualifying", async ({ page }) => {
  const b = await bundle(page);
  const areas = await (await page.request.get(`scenarios/tod/runs/${b.run_id}/areas.json`)).json();
  const withHomes = (areas.munis as { name: string; add: { typical: number } }[]).filter((m) => m.add.typical > 0).map((m) => m.name);
  expect(withHomes).not.toContain("Madison city");   // Madison has no qualifying station (rail main line, 2026-12-14)
  await page.goto("#/tod/where?view=madison&preview=1");
  // no Madison-area place is tinted: the bundle's older tod flag (rail and rapid stops) is not used for the tint
  await expect(page.locator("figure.tod-map path[fill='#e3ece8']")).toHaveCount(0);
  await expect(page.locator("ul.legend").first()).toContainText("Bus rapid transit or 15-minute bus stop (not qualifying)");
});

