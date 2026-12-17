// How sure's two what-if charts (owner, 2026-11-11 23:41; docs/shared/HOWSURE_TORNADO_CLASSIFICATION.md), for every
// reform: the model-inputs tornado is sorted by swing, its pivot is the number the 90% range is built on, and every
// what-if of the former single chart appears in exactly one of the two charts. Expected values come from the bundles.
import { expect, test, type Page } from "@playwright/test";
import { plainText } from "../src/plain";

const fmt = (v: number) => (Math.round(v) < 0 ? `−${Math.abs(Math.round(v)).toLocaleString("en-US")}` : Math.round(v).toLocaleString("en-US"));
async function get(page: Page, path: string) { return (await page.request.get(path)).json(); }
async function run(page: Page, root: string) { const { run_id } = await get(page, `${root}latest.json`); return `${root}${run_id}/`; }

interface Case { name: string; url: string; prefix: string; pivotWords: string; expected: (page: Page) => Promise<{ pivot: number; original: string[] }> }

const CASES: Case[] = [
  { name: "ADU", url: "#/how-sure", prefix: "adu", pivotWords: "(typical adoption)", expected: async (page) => {
    const d = await run(page, "runs/");
    const st = await get(page, `${d}state.json`), u = await get(page, `${d}uncertainty.json`);
    return { pivot: st.scenarios.find((s: { id: string }) => s.id === "central").additional_total,
      original: u.sensitivity_cases.filter((c: { id: string; group: string }) => c.group === "addition" && c.id !== "adopted-model--the-scenarios" && c.id !== "minus-adus-already-in-census-permit-coun").map((c: { id: string }) => c.id) };
  } },
  { name: "TOD", url: "#/tod/how-sure", prefix: "tod", pivotWords: "(the 11-place average)", expected: async (page) => {
    const d = await run(page, "scenarios/tod/runs/");
    const hs = await get(page, `${d}howsure.json`);
    return { pivot: hs.tornado.central, original: hs.tornado.rows.map((r: { id: string }) => r.id) };
  } },
  { name: "Middle housing", url: "#/middle/how-sure", prefix: "mid", pivotWords: "(the four-state result)", expected: async (page) => {
    const d = await run(page, "scenarios/middle/runs/");
    const st = await get(page, `${d}statewide.json`), hs = await get(page, `${d}howsure.json`);
    // the range is built on the four-state result: the core central, which is also the four-state side line
    expect(st.side_lines.find((s: { id: string }) => s.id === "four_state").value).toBe(st.core.central);
    return { pivot: st.core.central, original: hs.bars.map((x: { id: string }) => x.id) };
  } },
];

for (const c of CASES) {
  test(`${c.name} How sure: the inputs tornado and the other ways, at the top`, async ({ page }) => {
    const { pivot, original } = await c.expected(page);
    expect(original.length).toBeGreaterThan(0);
    await page.goto(c.url);
    const inputs = page.getByTestId(`${c.prefix}-inputs`), other = page.getByTestId(`${c.prefix}-other`);
    await expect(inputs).toBeVisible();
    await expect(other).toBeVisible();
    // both charts come before every other card on the page, and before Details
    const card = page.getByTestId(`${c.prefix}-whatifs`);
    // (ADU, owner 2026-12-16: the method card "How we got this range" and a terms line sit between the h1 and the charts)
    expect(await card.evaluate((el) => !el.previousElementSibling || el.previousElementSibling.matches("h1, p.lede, p.muted"))).toBe(true);
    if (c.prefix === "adu") {
      await expect(page.locator("main h1")).toHaveText("How we got this range and how sure we are");
      await expect(page.locator("main h1 + [data-testid=adu-method]")).toHaveCount(1);
      await expect(page.getByTestId("method-range")).toHaveText(/^[\d,]+ to [\d,]+$/);
      await expect(page.getByTestId("ow-diff").first()).toHaveText(/our main estimate: ([+−]?[\d,]+ \([+−]?[\d.]+%\)|low end)/);
    }
    if (c.prefix === "tod") {
      // the same method card and plain what-if labels with hover boxes as ADU (owner 2026-12-16)
      await expect(page.locator("main h1")).toHaveText("How we got this range and how sure we are");
      await expect(page.locator("main h1 + [data-testid=tod-method]")).toHaveCount(1);
      await expect(page.getByTestId("method-range")).toHaveText(/^[\d,]+ to [\d,]+$/);
      await expect(page.getByTestId("tod-method-table").locator("tbody tr")).toHaveCount(5);
      expect(await inputs.getByTestId("tn-tip-label").count()).toBeGreaterThan(1);
      expect(await other.getByTestId("ow-tip-label").count()).toBe(await other.locator(".vs-row").count());
      for (const part of [page.getByTestId("tod-method"), card]) await expect(part).not.toContainText(/former (central|lower|strong)|Upper line|Lower line|AQ-0|Gate \d/);
    }
    await expect(card.getByRole("heading", { name: "What moves the projected range: model inputs" })).toBeVisible();
    await expect(card.getByRole("heading", { name: "Other ways to estimate it" })).toBeVisible();
    // the pivot: its plain label and value
    const pv = page.getByTestId(`${c.prefix}-pivot`);
    await expect(pv).toHaveText(`The number the projected range is built on: ${fmt(pivot)} ${c.pivotWords}`);
    expect(Number(await pv.getAttribute("data-value"))).toBeCloseTo(pivot, 6);
    // rows sorted by swing, largest first (the flat rows, swing 0, come last)
    const swings = (await inputs.locator("[data-swing]").evaluateAll((els) => els.map((e) => Number(e.getAttribute("data-swing")))));
    expect(swings.length).toBeGreaterThan(0);
    for (let i = 1; i < swings.length; i++) expect(swings[i]).toBeLessThanOrEqual(swings[i - 1]);
    // each drawn bar is named in words with its low and high values
    for (const r of await inputs.locator(".tn-row").all()) await expect(r).toContainText(/to/);
    // every former what-if is in exactly one chart, and no id is drawn twice
    const inIds = (await inputs.locator("[data-whatif]").evaluateAll((els) => els.map((e) => e.getAttribute("data-whatif")!))).flatMap((s) => s.split("|"));
    const otherIds = await other.locator("[data-whatif]").evaluateAll((els) => els.map((e) => e.getAttribute("data-whatif")!));
    const all = [...inIds, ...otherIds];
    expect(new Set(all).size).toBe(all.length);
    // (except the ADU two-settings-at-once case, off both charts since 2026-12-16; it stays in the sensitivity table)
    // (and the middle housing "stronger" share band, drawn since 2026-12-16 as the 5–6 unit row's own line)
    const offCharts = c.prefix === "adu" ? ["comparison-state-counts-and-coding-as-at"] : c.prefix === "mid" ? ["stronger", "m2_ratio"] : [];
    for (const id of original) expect(all.filter((x) => x === id), id).toHaveLength(offCharts.includes(id) ? 0 : 1);
    // the table fallbacks hold every row
    await inputs.getByText("Show as a table").click();
    await expect(page.getByTestId(`${c.prefix}-inputs-table`).locator("tbody tr")).toHaveCount(await inputs.locator("[data-whatif]").count());
    await other.getByText("Show as a table").click();
    await expect(page.getByTestId(`${c.prefix}-other-table`).locator("tbody tr")).toHaveCount(otherIds.length);
  });

  test(`${c.name} How sure charts fit a 375 px screen`, async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 800 });
    await page.goto(c.url);
    await expect(page.getByTestId(`${c.prefix}-inputs`)).toBeVisible();
    const over = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(over).toBeLessThanOrEqual(0);
    const box = await page.getByTestId(`${c.prefix}-whatifs`).boundingBox();
    expect(box!.x + box!.width).toBeLessThanOrEqual(375);
  });
}

// Placement reviews (2026-11-11): the ADU thread's review, middle housing's input what-ifs, parking's measured averages.
const ids = async (page: Page, testid: string, sel: string) =>
  (await page.getByTestId(testid).locator(sel).evaluateAll((els) => els.map((e) => e.getAttribute("data-whatif")!))).flatMap((s) => s.split("|"));

test("ADU How sure: review placements, counts and the side lines in Other ways", async ({ page }) => {
  const d = await run(page, "runs/");
  const st = await get(page, `${d}state.json`);
  await page.goto("#/how-sure");
  await expect(page.getByTestId("adu-inputs")).toBeVisible();
  const bars = await ids(page, "adu-inputs", ".tn-row"), flat = await ids(page, "adu-inputs", ".tn-flat [data-whatif]"), other = await ids(page, "adu-other", "[data-whatif]");
  // the lower scenario is tested and leaves the total alone; it only moves the OR & RI side line
  expect(flat).toContain("lower-scenario-at-the-10th-percentile-of");
  await expect(page.getByTestId("adu-inputs").locator(".tn-flat")).toContainText("changes only the OR & RI scenario (11,152 → 9,050)");
  // the two-settings-at-once case is on neither chart (owner 2026-12-16: duplicates two inputs with their own bars)
  expect([...bars, ...flat, ...other]).not.toContain("comparison-state-counts-and-coding-as-at");
  expect(bars).toContain("count-washington-s-law-years-from-enactm");
  // the out-year what-ifs (owner 2026-12-16) share one input row, worked from the central path's own yearly numbers
  const yrs: number[] = st.scenarios.find((x: { id: string }) => x.id === "central").additional_by_year;
  const hold = yrs[0] + yrs[1] + 3 * yrs[2], rise = yrs[0] + yrs[1] + yrs[2] + yrs[3] * 2.06;
  expect(bars).toContain("outyear:y3-hold");
  expect(bars).toContain("outyear:y5-rise");
  const oy = page.getByTestId("sens-outyear");
  await expect(oy).toHaveCount(2);
  await expect(oy.nth(0)).toContainText(Math.round(hold).toLocaleString("en-US"));
  await expect(oy.nth(1)).toContainText(Math.round(rise).toLocaleString("en-US"));
  // the two-settings-at-once case is gone from the sensitivity table too
  await expect(page.getByTestId("sens-table")).not.toContainText("Undo two data choices together");
  // inputs carry a plain-words explanation on hover or focus (owner 2026-12-16)
  const tip = page.getByTestId("adu-inputs").getByTestId("tn-tip-label").first();
  await tip.focus();
  await expect(tip.locator(".tn-tip")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(tip.locator(".tn-tip")).toBeHidden();
  // no slow start stays an input
  expect([...bars, ...flat]).toContain("no-slow-start--full-effect-from-2027");
  // other ways: minus today's ADUs (with its note) and the five How-sure-only side lines, not the ones that repeat cases
  expect(other).toContain("minus-today-s-adus--wisconsin-permit-dat");
  expect(other).not.toContain("side:with_cities");
  expect(other).not.toContain("side:minus_today");
  for (const id of ["drift_main", "drift_heat_only", "drift_equal_weight", "ca_high", "bias_corrected"]) expect(other.filter((x) => x === `side:${id}`), id).toHaveLength(1);
  expect(other).not.toContain("side:whatif_791");
  expect(other).not.toContain("side:whatif_2255");
  const want: Record<string, string> = { drift_main: "14,538", drift_heat_only: "13,570", drift_equal_weight: "13,893", ca_high: "20,441", bias_corrected: "7,854 to 17,607" }; // no vacant-lot share 2026-12-15 (was 13,977 / 13,045 / 13,356 / 20,138 / 7,496 to 16,813); states-only main 2026-12-14 (was 11,578 / 10,729 / 11,009 / 21,516 / 7,225 to 14,021); De Pere and Pleasant Prairie out 2026-12-11 (was 11,592 / 10,743 / 11,022 / 21,540 / 7,218 to 14,073)
  for (const [id, v] of Object.entries(want)) {
    const r = page.getByTestId("adu-other").locator(`[data-whatif="side:${id}"]`);
    await expect(r).toContainText(plainText(st.side_lines.find((s: { id: string }) => s.id === id).label));
    await expect(r).toContainText(v);
  }
  // the corrected range is a bar from its low to its high, not a dot
  await expect(page.getByTestId("adu-other").locator('[data-whatif="side:bias_corrected"] .vs-span')).toHaveCount(1);
  await expect(page.getByTestId("adu-other").locator('[data-whatif="side:bias_corrected"] .vs-dot')).toHaveCount(0);
  // counts: 2 former rows (California's cities, minus today's ADUs) + 6 side lines in Other ways (the overlap with
  // the all-housing baseline: 42% assumed, owner 2026-12-15)
  expect(other).toHaveLength(8);
  await expect(page.getByTestId("adu-other").locator('[data-whatif="side:minus_overlap"]')).toContainText("13,318");
  // the ramp learned without California is an input row (owner 2026-12-17); no post hoc mark in the tool (owner rule 2026-12-14)
  await expect(page.getByTestId("adu-inputs").locator('[data-whatif="ramp-learned-without-california--oregon-"]')).toContainText("15,464");
  await expect(page.getByTestId("adu-inputs").locator('[data-whatif="ramp-learned-without-california--oregon-"]')).not.toContainText(/post hoc/i);
  await page.getByTestId("adu-other").getByText("Show as a table").click();
  await expect(page.getByTestId("adu-other-table")).toContainText("uses the Wisconsin permit data and coded rules removed from the main");
  await expect(page.getByTestId("adu-other-table")).toContainText("post hoc");
});

test("Middle housing How sure: the bundle's input what-ifs are bars around 1,570", async ({ page }) => {
  await page.goto("#/middle/how-sure");
  await expect(page.getByTestId("mid-inputs")).toBeVisible();
  const want: Record<string, string> = { match_nationally: "1,560 to 1,570", oregon_before: "1,454 to 1,570", census_filled: "−382 to 1,570",
    leave_one_state: "788 to 1,984", first_year_share: "1,515 to 1,658", flat_timing: "to", fade_4_5: "741 to 1,570" };
  for (const [id, v] of Object.entries(want)) await expect(page.getByTestId("mid-inputs").locator(`.tn-row[data-whatif="${id}"]`), id).toContainText(v);
  await expect(page.getByTestId("mid-inputs")).toContainText("failed the fake-years check");
  expect(await ids(page, "mid-inputs", "[data-whatif]")).toHaveLength(7);
  expect(await ids(page, "mid-other", "[data-whatif]")).toHaveLength(2);
  // the 5–6 unit row carries the former "stronger" share band as its own line
  await expect(page.getByTestId("mid-other").locator('[data-whatif="five_six"] .vs-spread')).toHaveCount(1);
});

test("Middle housing How sure: method card, plain what-if labels and hover boxes (owner 2026-12-16)", async ({ page }) => {
  await page.goto("#/middle/how-sure");
  await expect(page.locator("main h1")).toHaveText("How we got this range and how sure we are");
  await expect(page.locator("main h1 + [data-testid=mid-method]")).toHaveCount(1);
  await expect(page.getByTestId("method-range")).toHaveText("−482 to 4,515");
  const t = page.getByTestId("mid-method-table");
  for (const k of ["Places studied", "Data", "Modeling", "Testing", "Apply to Wisconsin"]) await expect(t.getByRole("rowheader", { name: k })).toBeVisible();
  await expect(t).toContainText("Oregon, California, Maine and Vermont");
  await expect(t).toContainText("1,839,569 single-family homes");
  // every input and every other way has a box that opens on focus as well as hover
  const inputs = page.getByTestId("mid-inputs"), other = page.getByTestId("mid-other");
  expect(await inputs.locator(".tn-row [data-testid=tn-tip-label]").count()).toBe(await inputs.locator(".tn-row").count());
  expect(await other.locator(".ow-row [data-testid=ow-tip-label]").count()).toBe(await other.locator(".ow-row").count());
  const first = inputs.locator("[data-testid=tn-tip-label]").first();
  await first.focus();
  await expect(first.locator(".tn-tip")).toBeVisible();
  // no project codes, old range names or forecast calendar years on the page
  const text = await page.locator("main").innerText();
  for (const bad of [/shared rule/, /predicted range/, /\bGate\b/, /AQ-\d/, /audit, 20/, /lower line/, /85 of (every )?100/, /\b20(2[7-9]|3[01]) share/]) expect(text).not.toMatch(bad);
  // the Summary's "How we count" line no longer gives the fake-law percentile (owner rule: no "85 of 100" line on middle housing screens)
  await page.goto("#/middle/summary");
  await expect(page.locator("main")).toContainText("set the range from the spread of those fakes");
  await expect(page.locator("main")).not.toContainText(/85 of (every )?100/);
});

// Parking's How sure checks were removed with parking (owner, 2026-11-12); see git tag parking-ui-before-removal-2026-11-12.
