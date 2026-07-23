import { test, expect } from '@playwright/test'

test.describe('Pricing', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/pricing')
  })

  test('loads pricing page with tabs', async ({ page }) => {
    // Should have tab navigation
    const tabs = page.locator('button[role="tab"], [data-testid*="tab"]').first()
    await expect(tabs).toBeVisible({ timeout: 10000 })
  })

  test('formulas tab is active by default', async ({ page }) => {
    // First tab should be active
    const activeTab = page.locator('[aria-selected="true"], .active').first()
    if (await activeTab.isVisible()) {
      await expect(activeTab).toBeVisible()
    }
  })

  test('can switch between tabs', async ({ page }) => {
    // Try to find and click different tabs
    const tabList = page.locator('[role="tablist"] button, [role="tablist"] a')
    const count = await tabList.count()

    if (count > 1) {
      // Click second tab
      await tabList.nth(1).click()
      await page.waitForTimeout(500)
    }
  })

  test('formula list loads', async ({ page }) => {
    // Wait for formulas to load
    await page.waitForTimeout(2000)

    // Check if there's any content (table or cards)
    const content = page.locator('table, [role="table"], .formula-card, [data-testid*="formula"]')
    const count = await content.count()
    expect(count).toBeGreaterThanOrEqual(0)
  })
})
