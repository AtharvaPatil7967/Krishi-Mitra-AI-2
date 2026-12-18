import { scanAccessibility } from './accessibility'
import { test, expect, type Locator } from '@playwright/test'

async function enterCosts(panel: Locator) {
  await panel.getByRole('spinbutton', { name: 'Quantity', exact: true }).fill('100')
  await panel.getByLabel('Sell Now transport (INR total)').fill('4000')
  await panel.getByLabel('Sell Later transport (INR total)').fill('5000')
  await panel.getByLabel('Storage Costs (INR total)').fill('10000')
  await panel.getByLabel('Storage loss (%)').fill('5')
  await panel.getByLabel('Sell Now other costs (INR total)').fill('0')
  await panel.getByLabel('Sell Later other costs (INR total)').fill('0')
}

async function manualFixture(panel: Locator) {
  // Hypothetical fixture. This form sends only explicit assumptions.
  await panel.getByLabel('Produce', { exact: true }).fill('Test tomatoes')
  await panel.getByLabel('Mandi or market').fill('Test market')
  await panel.getByLabel('Assumed sale date').fill('2025-01-01')
  await panel.getByLabel('Assumed price now (INR/quintal)').fill('2000')
  await panel.getByLabel('Assumed future price (INR/quintal)').fill('2200')
  await panel.getByLabel('Storage duration (days)').fill('7')
  await enterCosts(panel)
}

test('manual fixture uses backend arithmetic and fits mobile', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 840 })
  await page.goto('/#selling')
  const panel = page.locator('#selling')
  await manualFixture(panel)
  await scanAccessibility(page, 'Selling form')
  await panel.getByRole('button', { name: 'Compare proceeds' }).click()
  await expect(panel.getByRole('heading', { name: 'Hypothetical Scenario' })).toBeVisible()
  await expect(panel.getByText('₹1,96,000.00', { exact: true })).toBeVisible()
  await expect(panel.getByText('₹1,94,000.00', { exact: true }).first()).toBeVisible()
  await expect(panel.getByText('₹2,221.05 per quintal')).toBeVisible()
  await expect(panel.getByRole('table').getByRole('row')).toHaveCount(6)
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  await scanAccessibility(page, 'Selling result')
  await panel.screenshot({ path: 'test-results/selling-360.png' })
})

test('historical replay reads a real observation and model output', async ({ page }) => {
  await page.goto('/#selling')
  const panel = page.locator('#selling')
  await panel.getByRole('combobox', { name: 'Comparison mode' }).selectOption('historical')
  const series = panel.getByRole('combobox', { name: 'Commodity, mandi and variety' })
  await series.selectOption({ label: 'tomato · Pune (Pimpri) · local · FAQ' })
  await panel.getByRole('combobox', { name: 'Replay horizon (days)' }).selectOption('1')
  await panel.getByRole('combobox', { name: 'Historical origin date' }).selectOption('2024-10-06')
  await enterCosts(panel)
  const completion = page.waitForResponse(response => response.url().endsWith('/decisions/selling') && response.request().method() === 'POST')
  await panel.getByRole('button', { name: 'Compare proceeds' }).click()
  const response = await completion
  expect(response.status(), await response.text()).toBe(200)
  await expect(panel.getByRole('heading', { name: 'Historical Replay' })).toBeVisible()
  await expect(panel.getByRole('link', { name: 'Archived mandi source' })).toBeVisible()
  await expect(panel.getByText(/Freshness stale/)).toBeVisible()
  await expect(panel.getByText(/2024-10-07 · 95 quintals/)).toBeVisible()
})

test('loading and service failure permit retry', async ({ page }) => {
  let release!: () => void
  const pending = new Promise<void>(resolve => { release = resolve })
  await page.route('**/api/v1/decisions/selling', async route => {
    await pending
    await route.fulfill({ status: 503, json: { error: { message: 'Service unavailable in test.' } } })
  })
  await page.goto('/#selling')
  const panel = page.locator('#selling')
  await manualFixture(panel)
  await panel.getByRole('button', { name: 'Compare proceeds' }).click()
  await expect(panel.getByRole('status')).toContainText('Calculating estimated proceeds')
  release()
  await expect(panel.getByRole('alert')).toContainText('Service unavailable in test')
  await page.unroute('**/api/v1/decisions/selling')
  await panel.getByRole('button', { name: 'Retry comparison' }).click()
  await expect(panel.getByRole('heading', { name: 'Hypothetical Scenario' })).toBeVisible()
})


test('only an explicitly selected confirmed per-quintal price fills the current assumption', async ({ page }) => {
  const row = {
    publication_id: 'synthetic-per-quintal', commodity: 'Tomato', market: 'Synthetic yard',
    district: 'Pune', state: 'Maharashtra', variety: 'Local', grade: 'FAQ',
    minimum: '100.0000', modal: '123.1250', maximum: '150.0000', unit: 'INR_PER_QUINTAL',
    source_url: 'https://example.org/test', observed_on: '2026-01-01', observation_age_days: 2,
  }
  await page.route('**/api/v1/markets/latest-reported?offset=0', route => route.fulfill({
    json: { items: [row, { ...row, publication_id: 'synthetic-per-kg', unit: 'INR_PER_KG' }], next_offset: null },
  }))
  await page.goto('/#selling')
  const panel = page.locator('#selling')
  const price = panel.getByLabel('Assumed price now (INR/quintal)')
  await panel.getByRole('button', { name: 'Find published price references' }).click()
  const select = panel.getByLabel('Resource-confirmed price reference')
  await expect(select.locator('option')).toHaveCount(2)
  await select.selectOption(row.publication_id)
  await expect(price).toHaveValue('')
  await panel.getByRole('button', { name: 'Use as my current price assumption' }).click()
  await expect(price).toHaveValue(row.modal)
  await expect(panel.getByLabel('Assumed future price (INR/quintal)')).toHaveValue('')
  await expect(panel.getByLabel('Assumed sale date')).toHaveValue('')
  await expect(panel.getByText(/as your current price assumption/)).toBeVisible()
  await scanAccessibility(page, 'Published selling price reference')
  await price.fill('125')
  await expect(panel.getByText(/as your current price assumption/)).toHaveCount(0)
})
