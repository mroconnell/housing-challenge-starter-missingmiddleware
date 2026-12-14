// ADU How sure: the two tests side by side (owner, 2026-12-14). The hold-out prediction shows its text, the range
// and one row per hidden state from howsure.json; the fake place test says it is not possible, with the reason.
import { expect, test } from "@playwright/test";

const fmt = (v: number) => Math.abs(Math.round(v)).toLocaleString("en-US");

test("ADU How sure shows the Hold Out Prediction and the fake place test side by side", async ({ page }) => {
  const { run_id } = await (await page.request.get("runs/latest.json")).json();
  const hs = await (await page.request.get(`runs/${run_id}/howsure.json`)).json();
  const st = await (await page.request.get(`runs/${run_id}/state.json`)).json();
  const ho = hs.checks.find((c: { id: string }) => c.id === "holdout");
  const fk = hs.checks.find((c: { id: string }) => c.id === "fake_place");
  expect(ho.rows.length).toBe(6);
  expect(fk.available).toBe(false);
  // states-only main (owner, 2026-12-14): 5 of 6 inside; Oregon is outside
  expect(ho.inside).toEqual({ count: 5, total: 6 });
  expect(ho.inside.count).toBe(ho.rows.filter((r: { inside: boolean }) => r.inside).length);
  expect(ho.rows.find((r: { state: string }) => /Oregon/.test(r.state)).inside).toBe(false);
  for (const r of ho.rows) expect(r.inside).toBe(r.low <= r.actual && r.actual <= r.high);

  await page.goto("#/how-sure");
  const card = page.getByTestId("adu-checks");
  await expect(card).toBeVisible();
  const h = card.getByTestId("check-holdout"), f = card.getByTestId("check-fake_place");
  await expect(h).toContainText("Hold Out Prediction");
  await expect(h).toContainText(ho.text);
  await expect(h).toContainText(`${fmt(st.range90.low)} to ${fmt(st.range90.high)}`);
  await expect(h.getByTestId("holdout-table").locator("tbody tr")).toHaveCount(6);
  await expect(f).toContainText("Fake place test");
  await expect(f).toContainText("Not possible for ADUs.");
  await expect(f).toContainText(fk.reason);
});
