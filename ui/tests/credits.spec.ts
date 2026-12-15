import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";

// The Data credits page (owner 2026-12-10), from ui/public/credits.json (scripts/build_credits.py).
const C = JSON.parse(readFileSync(new URL("../public/credits.json", import.meta.url), "utf-8"));

test("credits page lists the credit lines and the five groups", async ({ page }) => {
  await page.goto("#/credits");
  await expect(page.getByTestId("credits")).toHaveText("Data credits");
  for (const l of C.credit_lines) await expect(page.getByTestId("credit-lines")).toContainText(l);
  for (const [use, id] of [["model", "credits-model"], ["sensitivity", "credits-sensitivity"], ["development", "credits-development"],
    ["dropped", "credits-dropped"], ["read", "credits-read"]]) {
    await expect(page.getByTestId(`${id}-table`).locator("tbody tr")).toHaveCount(C.counts[use]);
  }
  await expect(page.getByTestId("credits-model-table")).toContainText("City of Milwaukee");
  // statuses refreshed from the bundle code paths (2026-12-15): bus schedules feed only the BRT case, De Pere is dropped
  await expect(page.getByTestId("credits-sensitivity-table")).toContainText("Madison bus schedules: BRT case at the rail rate only");
  await expect(page.getByTestId("credits-dropped-table")).toContainText("De Pere permits");
  await expect(page.getByTestId("credits-development-table")).toContainText("Bus rapid transit agencies and segments");
  await expect(page.locator("main")).toContainText(`${C.counts.sensitivity} in side cases and checks only`);
  await expect(page).toHaveTitle(/Data credits/);
});

test("every footer links to the credits page", async ({ page }) => {
  for (const url of ["#/", "#/tod/summary", "#/summary", "#/wisconsin-today"]) {
    await page.goto(url);
    await expect(page.getByTestId("foot-credits").first()).toBeVisible();
  }
  // click from a settled reform page ("#/wisconsin-today" is greyed and redirects, which can race the click)
  await page.goto("#/tod/summary");
  await expect(page.locator("main h1").first()).toBeVisible();
  await page.getByTestId("foot-credits").first().click();
  await expect(page.getByTestId("credits")).toBeVisible();
});
