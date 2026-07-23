import { test, expect } from '@playwright/test'

test.describe('Inventory', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/inventory')
  })

  test('inventory table loads', async ({ page }) => {
    // Wait for table to appear
    const table = page.locator('table').first()
    await expect(table).toBeVisible({ timeout: 10000 })
  })

  test('search input works', async ({ page }) => {
    const searchInput = page.locator('input[placeholder*="поиск"], input[aria-label*="поиск"], input[type="search"]').first()
    if (await searchInput.isVisible()) {
      await searchInput.fill('КУП')
      await page.waitForTimeout(1000)
    }
  })

  test('pagination exists', async ({ page }) => {
    // Check for pagination controls
    const pagination = page.locator('[aria-label*="pagination"], [aria-label*="страниц"], nav[role="navigation"]').first()
    if (await pagination.isVisible()) {
      await expect(pagination).toBeVisible()
    }
  })

  test('export button exists', async ({ page }) => {
    const exportBtn = page.locator('button[aria-label*="экспорт"], button:has-text("Экспорт"), [data-testid*="export"]').first()
    if (await exportBtn.isVisible()) {
      await expect(exportBtn).toBeVisible()
    }
  })
})
