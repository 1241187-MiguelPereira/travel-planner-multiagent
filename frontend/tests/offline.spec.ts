import { expect, test } from "@playwright/test";

test("renders the offline foundation screen", async ({ page }) => {
  await page.goto("/");

  await expect(
    page.getByRole("heading", { name: "Travel Planner" }),
  ).toBeVisible();
  await expect(page.getByText("Offline foundation")).toBeVisible();
});
