import { test, expect } from '@playwright/test'

test.describe('Chat', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/chat')
  })

  test('chat input is visible', async ({ page }) => {
    const input = page.locator('input[placeholder*="вопрос"], textarea[placeholder*="вопрос"], input[aria-label*="chat"], input[aria-label*="чат"]').first()
    await expect(input).toBeVisible()
  })

  test('quick questions are visible', async ({ page }) => {
    // Quick question buttons should be present
    const quickButtons = page.locator('button').filter({ hasText: /пек|кокс|цена|объём|качество/i })
    const count = await quickButtons.count()
    expect(count).toBeGreaterThan(0)
  })

  test('can type and send a question', async ({ page }) => {
    const input = page.locator('input[placeholder*="вопрос"], textarea[placeholder*="вопрос"], input[aria-label*="chat"], input[aria-label*="чат"]').first()
    await input.fill('Покажи среднюю цену пека')

    const sendButton = page.locator('button[type="submit"], button[aria-label*="отправ"]').first()
    if (await sendButton.isVisible()) {
      await sendButton.click()
    } else {
      await input.press('Enter')
    }

    // Wait for response (loading state then answer)
    await page.waitForTimeout(2000)
  })
})
