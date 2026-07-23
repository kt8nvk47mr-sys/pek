import { test, expect } from '@playwright/test'

test.describe('Dashboard', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/')
  })

  test('loads and displays KPI cards', async ({ page }) => {
    await expect(page.locator('text=KPI')).toBeVisible({ timeout: 10000 })
  })

  test('navigation works', async ({ page }) => {
    await page.click('text=Chat')
    await expect(page).toHaveURL('/chat')

    await page.click('text=Inventory')
    await expect(page).toHaveURL('/inventory')

    await page.click('text=Pricing')
    await expect(page).toHaveURL('/pricing')

    await page.click('text=Dashboard')
    await expect(page).toHaveURL('/')
  })

  test('dark mode toggle works', async ({ page }) => {
    const html = page.locator('html')
    const initialClass = await html.getAttribute('class')

    // Find and click theme toggle
    const themeButton = page.locator('button[aria-label*="theme"], button[aria-label*="dark"], button[aria-label*="режим"]').first()
    if (await themeButton.isVisible()) {
      await themeButton.click()
      const newClass = await html.getAttribute('class')
      expect(newClass).not.toBe(initialClass)
    }
  })
})
