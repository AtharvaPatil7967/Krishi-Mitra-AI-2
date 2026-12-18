import { test, expect } from '@playwright/test'

test('real backend connection and farmer tools across dashboard layouts', async ({ page }) => {
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  const response = page.waitForResponse('http://127.0.0.1:8000/health')
  await page.goto('/')
  expect((await response).status()).toBe(200)
  await expect(page.getByText('Backend connected', { exact: true })).toBeVisible()
  await expect(page.getByText('Version 0.1.0 · Health check passed')).toBeVisible()
  await page.setViewportSize({width:1440,height:900})
  const tools = page.getByRole('navigation', { name:'Main navigation' })
  await expect(page.getByRole('region',{name:'Common tasks'}).getByRole('listitem')).toHaveCount(6)
  for (const name of ['My Farm', 'Leaf screening', 'Mandi prices', 'Selling simulator',
    'Weather and crop risk', 'Agricultural assistant', 'Research and schemes']) {
    await expect(tools.getByRole('link', { name, exact:true })).toBeVisible()
  }
  for (const width of [360, 390, 768, 1280, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
    await expect(page.getByRole('heading', { name: 'Plan your next farm decision' })).toBeVisible()
    if (width === 768) await page.screenshot({ path: 'test-results/dashboard-tablet.png', fullPage: true })
  }
  await page.screenshot({ path: 'test-results/dashboard-desktop.png', fullPage: true })
  await page.setViewportSize({ width: 360, height: 800 })
  await page.screenshot({ path: 'test-results/dashboard-mobile.png', fullPage: true })
  expect(errors).toEqual([])
})

test('network failure is visible and retry reconnects to the real backend', async ({ page }) => {
  await page.route('**/health', route => route.abort('connectionrefused'))
  await page.goto('/')
  await expect(page.getByText('Backend unavailable', { exact: true })).toBeVisible()
  await expect(page.getByText(/Cannot reach the backend/)).toBeVisible()
  await page.unroute('**/health')
  await page.getByRole('button', { name: 'Check again' }).click()
  await expect(page.getByText('Backend connected', { exact: true })).toBeVisible()
})

test('HTTP failure is visible', async ({ page }) => {
  await page.route('**/health', route => route.fulfill({ status: 503, body: 'Unavailable' }))
  await page.goto('/')
  await expect(page.getByText(/Backend returned HTTP 503/)).toBeVisible()
})

test('invalid response is not reported as connected', async ({ page }) => {
  await page.route('**/health', route => route.fulfill({ contentType: 'application/json', body: '{"status":"ok"}' }))
  await page.goto('/')
  await expect(page.getByText('Backend returned an unexpected health response.')).toBeVisible()
})

test('non-JSON response is handled', async ({ page }) => {
  await page.route('**/health', route => route.fulfill({ contentType: 'text/html', body: '<html>Wrong service</html>' }))
  await page.goto('/')
  await expect(page.getByText('Backend returned an invalid health response.')).toBeVisible()
})
