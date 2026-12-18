import { mobileNavigate } from './navigation'
import { scanAccessibility } from './accessibility'
import { expect, test, type Locator, type Page } from '@playwright/test'

async function selectMarket(panel: Locator) {
  await panel.getByRole('combobox', { name: 'Commodity', exact: true }).selectOption({ label: 'Tomato' })
  await panel.getByRole('combobox', { name: 'Mandi', exact: true }).selectOption({ label: 'Pune' })
}

async function noOverflow(page: Page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
}

test('desktop navigation, deep links, browser history and lazy startup', async ({ page }) => {
  const calls: string[] = []
  page.on('request', request => { if (request.url().includes('/api/v1/')) calls.push(request.url()) })
  await page.goto('/')
  await expect(page.getByText('Backend connected', { exact: true })).toBeVisible()
  expect(calls.map(value=>new URL(value).pathname).filter(path=>path!=='/api/v1/farm/overview')).toEqual([])
  await scanAccessibility(page, 'Overview')
  await page.getByRole('link', { name: 'Skip to content' }).focus()
  await page.keyboard.press('Enter')
  await expect(page.getByRole('main')).toBeFocused()
  const nav = page.getByRole('navigation', { name: 'Main navigation' })
  await nav.getByRole('link', { name: 'Mandi prices' }).click()
  await expect(nav.getByRole('link', { name: 'Mandi prices' })).toHaveAttribute('aria-current', 'page')
  await expect(page.getByRole('heading', { level: 1, name: 'Mandi prices' })).toBeVisible()
  await page.goBack()
  await expect(page.getByRole('heading', { level: 1, name: 'Overview' })).toBeVisible()
  await page.goForward()
  await expect(page.getByRole('heading', { level: 1, name: 'Mandi prices' })).toBeVisible()
})

test('market filters and paginated chart use actual historical records', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  await mobileNavigate(page,'market')
  const panel = page.locator('#market')
  const latest = panel.getByRole('region', { name: 'Latest reported mandi prices' })
  await expect(latest).toContainText('Unavailable while the official source is under review.')
  await expect(latest.getByRole('table')).toHaveCount(0)
  await selectMarket(panel)
  await scanAccessibility(page, 'Market filters')
  await panel.getByLabel('To date').fill('2025-11-04')
  const result = page.waitForResponse(response => response.url().includes('markets/prices?') && response.url().includes('limit=100'))
  await panel.getByRole('button', { name: 'View prices' }).click()
  const response = await result
  expect(response.ok()).toBe(true)
  const data = await response.json()
  expect(data.items.length).toBeGreaterThan(0)
  await expect(panel.getByRole('cell', { name: data.items[0].observed_on, exact: true }).first()).toBeVisible()
  await expect(panel.getByRole('heading', { name: 'Latest archived observation' })).toBeVisible()
  await expect(panel.getByText('Historical archive · Live prices unavailable')).toBeVisible()
  await expect(panel.getByRole('img', { name: /Historical modal prices/ })).toBeVisible()
  await expect(panel.getByRole('link', { name: 'Mandi archive source' }).first()).toHaveAttribute('href', /^https:/)
  await panel.getByRole('img', { name: /Historical modal prices/ }).scrollIntoViewIfNeeded()
  await page.screenshot({ path: 'test-results/market-chart-mobile.png' })
  await panel.getByRole('region', { name: 'Archived price records' }).focus()
  await expect(panel.getByRole('region', { name: 'Archived price records' })).toBeFocused()
  await noOverflow(page)
  await scanAccessibility(page, 'Price chart and table')
  await page.screenshot({ path: 'test-results/market-mobile.png', fullPage: false })
  if (data.next_offset !== null) {
    await panel.getByRole('button', { name: 'Next records' }).click()
    await expect(panel.getByText(/^Records 101/)).toBeVisible()
  }

  await panel.getByLabel('From date').fill('2026-01-01')
  await panel.getByLabel('To date').fill('2026-01-02')
  await panel.getByRole('button', { name: 'View prices' }).click()
  await expect(panel.getByText('No archived observations match these filters.')).toBeVisible()
  await expect(panel.getByRole('heading', { name: 'Latest archived observation' })).toBeVisible()
})

test('approved replay compares a real prediction with the exact target record', async ({ page }) => {
  await page.goto('/#market')
  const panel = page.locator('#market')
  const series = panel.getByLabel('Replay series')
  await expect(panel.getByLabel('Forecast horizon')).toBeDisabled()
  const option = series.locator('option').filter({ hasText: /Tomato · Pune \(Pimpri\) · Local · FAQ/i })
  await expect(option).toHaveCount(1)
  await series.selectOption(await option.getAttribute('value') ?? '')
  await panel.getByLabel('Forecast horizon').selectOption('1')
  await panel.getByLabel('Replay origin date').selectOption('2024-10-06')
  const forecast = page.waitForResponse(response => response.url().endsWith('/markets/forecast'))
  const archive = page.waitForResponse(response => response.url().includes('start_date=2024-10-07') && response.url().includes('end_date=2024-10-07'))
  await panel.getByRole('button', { name: 'Run historical replay' }).click()
  const prediction = await (await forecast).json()
  const observations = (await (await archive).json()).items
  const actual = observations.find((row: { grade: string; variety_id: string }) => row.grade === prediction.request.grade && row.variety_id === prediction.request.variety_id)
  expect(actual).toBeTruthy()
  await expect(panel.getByRole('heading', { name: 'Historical replay result' })).toBeVisible()
  await expect(panel.getByText('Origin 2024-10-06 · Target 2024-10-07 · INR per quintal')).toBeVisible()
  const amount = (value: string) => '₹' + new Intl.NumberFormat('en-IN', { maximumFractionDigits: 4 }).format(Number(value))
  await expect(panel.getByText('Predicted modal price').locator('..')).toContainText(amount(prediction.predicted_modal))
  await expect(panel.getByText('Recorded target modal price').locator('..')).toContainText(amount(actual.modal))
  await expect(panel.getByText('Test mean absolute error')).toBeVisible()
  await expect(panel.getByText('No calibrated prediction interval.')).toBeVisible()
  await panel.getByRole('heading', { name: 'Historical replay result' }).scrollIntoViewIfNeeded()
  await page.screenshot({ path: 'test-results/replay-desktop.png' })
  await scanAccessibility(page, 'Historical replay result')
  await panel.locator('.market-highlight').screenshot({ path: 'test-results/replay-result.png' })
})

test('price archive error is visible and retry reads the actual dataset', async ({ page }) => {
  await page.route('**/markets/prices?*', route => route.fulfill({ status: 503, body: 'Unavailable' }))
  await page.goto('/#market')
  const panel = page.locator('#market')
  await selectMarket(panel)
  await panel.getByRole('button', { name: 'View prices' }).click()
  await expect(panel.getByRole('alert')).toContainText('HTTP 503')
  await expect(panel.getByRole('table')).toHaveCount(0)
  await page.unroute('**/markets/prices?*')
  await panel.getByRole('button', { name: 'Retry price search' }).click()
  await expect(panel.getByRole('table')).toBeVisible()
})

test('each workspace fits supported widths and keeps accessible controls', async ({ page }) => {
  await page.goto('/')
  const views = [
    ['disease', 'Leaf image screening'], ['market', 'Price history'],
    ['selling', 'Smart Selling Simulator'], ['weather', 'Weather and crop-risk indicators'],
    ['assistant', 'Conversation'], ['knowledge', 'Agricultural knowledge and government schemes'],
  ] as const
  for (const [id, heading] of views) {
    await page.setViewportSize({ width: 768, height: 860 })
    await mobileNavigate(page,id)
    await expect(page.locator('#' + id).getByRole('heading', { name: heading, exact: true })).toBeVisible()
    for (const width of [320, 360, 390, 430, 768, 1024, 1280, 1440]) {
      await page.setViewportSize({ width, height: 860 })
      await noOverflow(page)
    }
    await page.setViewportSize({ width: 320, height: 680 })
    await page.screenshot({ path: test.info().outputPath(id + '-320.png') })
    await page.evaluate(() => { document.documentElement.style.fontSize = '200%' })
    await noOverflow(page)
    await page.setViewportSize({ width: 680, height: 320 })
    await noOverflow(page)
    await page.evaluate(() => { document.documentElement.style.fontSize = '' })
  }
  await page.setViewportSize({ width: 768, height: 860 })
  await mobileNavigate(page,'assistant')
  await expect(page.getByLabel('Your question')).toBeVisible()
  await page.screenshot({ path: 'test-results/chat-tablet.png' })
  const touch = await page.getByRole('navigation',{name:'Main navigation'}).getByRole('link',{name:'Ask AI',exact:true}).boundingBox()
  expect(touch?.height).toBeGreaterThanOrEqual(44)
})
