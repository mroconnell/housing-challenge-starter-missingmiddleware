// How sure's two tests side by side, for every reform (owner, 2026-12-14; docs/shared/HOWSURE_TWO_TESTS_WORDING.md):
// Hold Out Prediction and the fake-places test, read from each bundle's `checks` (or the screen's fallback for a bundle
// built before them). Expected values come from the bundles.
import { expect, test, type Page } from "@playwright/test";

const fmt = (v: number) => (Math.round(v) < 0 ? `−${Math.abs(Math.round(v)).toLocaleString("en-US")}` : Math.round(v).toLocaleString("en-US"));
async function get(page: Page, path: string) { return (await page.request.get(path)).json(); }
async function run(page: Page, root: string) { const { run_id } = await get(page, `${root}latest.json`); return `${root}${run_id}/`; }
interface Check { id: string; text: string; available?: boolean; pending?: boolean; range?: { low: number; high: number }; rms_miss?: number | string; rows?: unknown[]; inside?: { count: number | string; total: number | string } }

async function common(page: Page, prefix: string, fakeTitle: string) {
  const card = page.getByTestId(`${prefix}-two-tests`);
  await expect(card.getByRole("heading", { name: "Two tests of the model" })).toBeVisible();
  // right after the two what-if charts
  expect(await card.evaluate((el, p) => el.previousElementSibling?.getAttribute("data-testid") === `${p}-whatifs`, prefix)).toBe(true);
  const ho = page.getByTestId(`${prefix}-check-holdout`), fk = page.getByTestId(`${prefix}-check-fake`);
  await expect(ho.getByRole("heading", { name: /^Hold Out Prediction/ })).toBeVisible();
  await expect(fk.getByRole("heading", { name: new RegExp(`^${fakeTitle}`) })).toBeVisible();
  // each test says in one sentence what it checks and what a pass means
  for (const p of [ho, fk]) await expect(p).toContainText(/What it checks: .* A pass means /);
  // side by side on a wide screen
  const [a, b] = [await ho.boundingBox(), await fk.boundingBox()];
  if ((page.viewportSize()?.width ?? 0) >= 900) expect(Math.abs(a!.y - b!.y)).toBeLessThan(2);
  return { ho, fk };
}

// ADU's checks (and their approved wording) come from its howsure.json as they are; this screen draws them
// (it replaces the former ADU-only card and tests/adu_howsure_checks.spec.ts).
test("ADU How sure: Hold Out Prediction, and fake places not possible", async ({ page }) => {
  const d = await run(page, "runs/");
  const hs = await get(page, `${d}howsure.json`), st = await get(page, `${d}state.json`);
  const ho = (hs.checks as Check[]).find((c) => c.id === "holdout")!, fk = (hs.checks as (Check & { title: string; reason: string })[]).find((c) => c.id === "fake_place")!;
  expect(fk.available).toBe(false);
  await page.goto("#/how-sure");
  const { ho: hp, fk: fp } = await common(page, "adu", fk.title);
  await expect(hp).toContainText(ho.text);
  await expect(fp.getByRole("heading")).toContainText("Not possible");
  await expect(page.getByTestId("adu-check-fake-text")).toHaveText(fk.reason);
  // the hold-out sets the projected range
  await expect(page.getByTestId("adu-check-holdout-range")).toContainText(`${fmt(st.range90.low)} to ${fmt(st.range90.high)}`);
  await expect(page.getByTestId("adu-check-holdout-rms")).toContainText(fmt(ho.rms_miss as number));
  await expect(page.getByTestId("adu-check-holdout-inside")).toContainText(`${ho.inside!.count} of ${ho.inside!.total} real places land inside their 90% range`);
  const rows = page.getByTestId("adu-check-holdout-table").locator("tbody tr");
  await expect(rows).toHaveCount(ho.rows!.length);
  // one sign everywhere: the miss is actual minus predicted
  const r0 = ho.rows![0] as { actual: number; predicted: number };
  await expect(rows.first().locator("td").last()).toHaveText((r0.actual - r0.predicted > 0 ? "+" : "") + fmt(r0.actual - r0.predicted));
});

test("Middle housing How sure: Hold Out Prediction and fake laws", async ({ page }) => {
  const d = await run(page, "scenarios/middle/runs/");
  const hs = await get(page, `${d}howsure.json`), st = await get(page, `${d}statewide.json`);
  const checks = (hs.checks ?? []) as (Check & { title?: string })[];
  await page.goto("#/middle/how-sure");
  await common(page, "mid", checks.find((c) => c.id === "fake_law")?.title ?? "Fake laws");
  const fake = checks.find((c) => c.id === "fake_law"), h = checks.find((c) => c.id === "holdout");
  const R = fake?.range ?? st.range90;
  await expect(page.getByTestId("mid-check-fake-range")).toContainText(`${fmt(R.low)} to ${fmt(R.high)}`);
  if (h) {
    await expect(page.getByTestId("mid-check-holdout-rms")).toContainText(fmt(h.rms_miss as number));
    await expect(page.getByTestId("mid-check-holdout-table").locator("tbody tr")).toHaveCount(h.rows!.length);
  } else await expect(page.getByTestId("mid-check-holdout")).toContainText("Not in this bundle yet.");
});

test("TOD How sure: Hold Out Prediction and fake stops", async ({ page }) => {
  const d = await run(page, "scenarios/tod/runs/");
  const hs = await get(page, `${d}howsure.json`);
  const checks = hs.checks as Check[];
  const fake = checks.find((c) => c.id === "fake_stops")!, h = checks.find((c) => c.id === "holdout")!;
  await page.goto("#/tod/how-sure");
  const { ho } = await common(page, "tod", "Fake stops");
  await expect(page.getByTestId("tod-check-fake-range")).toContainText(`${fmt(fake.range!.low)} to ${fmt(fake.range!.high)}`);
  await expect(page.getByTestId("tod-check-fake-text")).toHaveText(fake.text);
  if (h.pending) {
    // numbers still being computed: the placeholders show, clearly marked
    await expect(ho.getByRole("heading")).toContainText("Numbers pending");
    await expect(page.getByTestId("tod-check-holdout-rms")).toContainText("{{TOD_HOLDOUT_RMS_MISS}}");
    await expect(page.getByTestId("tod-check-holdout-inside")).toContainText("{{TOD_HOLDOUT_INSIDE_COUNT}} of {{TOD_HOLDOUT_N_PLACES}}");
  } else {
    await expect(page.getByTestId("tod-check-holdout-rms")).toContainText(fmt(h.rms_miss as number));
    await expect(page.getByTestId("tod-check-holdout-inside")).toContainText(`${h.inside!.count} of ${h.inside!.total} real places land inside their 90% range`);
  }
  await expect(page.getByTestId("tod-check-holdout-table").locator("tbody tr")).toHaveCount(h.rows!.length);
  // no placeholder outside the pending hold-out
  expect(await page.getByTestId("tod-check-fake").innerText()).not.toContain("{{");
});
