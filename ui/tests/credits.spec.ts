import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";

// The Data credits page (owner 2026-12-10), from ui/public/credits.json (scripts/build_credits.py).
const C = JSON.parse(readFileSync(new URL("../public/credits.json", import.meta.url), "utf-8"));

test("credits page lists the credit lines and the three groups", async ({ page }) => {
  await page.goto("#/credits");
  await expect(page.getByTestId("credits")).toHaveText("Data credits");
  for (const l of C.credit_lines) await expect(page.getByTestId("credit-lines")).toContainText(l);
  for (const [use, id] of [["model", "credits-model"], ["development", "credits-development"], ["read", "credits-read"]]) {
    await expect(page.getByTestId(`${id}-table`).locator("tbody tr")).toHaveCount(C.counts[use]);
  }
  await expect(page.getByTestId("credits-model-table")).toContainText("City of Milwaukee");
  await expect(page.getByTestId("credits-development-table")).toContainText("Station opening years (checks only)");
  await expect(page).toHaveTitle(/Data credits/);
});

test("every footer links to the credits page", async ({ page }) => {
  for (const url of ["#/", "#/tod/summary", "#/summary", "#/wisconsin-today"]) {
    await page.goto(url);
    await expect(page.getByTestId("foot-credits").first()).toBeVisible();
  }
  await page.getByTestId("foot-credits").first().click();
  await expect(page.getByTestId("credits")).toBeVisible();
});
