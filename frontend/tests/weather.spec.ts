import { scanAccessibility } from './accessibility'
import { test, expect } from '@playwright/test'

test('recorded Pune forecast, explanations, sources and responsive charts', async ({ page }) => {
  test.skip(process.env.KM_STAGE13_WEATHER_REPLAY!=='1','The legacy round-trip needs the isolated pinned weather adapter.')
  test.setTimeout(120000)
  const errors: string[] = []; page.on('pageerror', e => errors.push(e.message))
  await page.goto('/#weather')
  const panel = page.locator('#weather')
  await expect(panel.getByLabel('Weather crop')).toHaveValue(/.+/)
  await panel.getByLabel('Growth stage').selectOption('flowering')
  const responsePromise = page.waitForResponse('**/api/v1/weather/risks', { timeout: 90000 })
  await panel.getByRole('button', { name: 'Check weather' }).click()
  const response = await responsePromise
  expect(response.status()).toBe(200)
  const body = await response.json()
  expect(body.weather.points.length).toBe(72)
  await expect(panel.getByRole('heading',{name:/Practice weather · Pune · 19 November 2026/})).toBeVisible()
  await expect(panel.getByText(/Fresh retrieval/)).toHaveCount(0)
  await expect(panel.getByRole('heading', { name: 'Tomato fruit-set heat exposure' })).toBeVisible()
  await expect(panel.getByRole('link', { name: 'NHB: Tomato - Soil & Climate' }).first()).toBeVisible()
  await expect(panel.getByText(/Model issue time unavailable/)).toBeVisible()
  await expect(panel.getByRole('img', { name: /hourly forecast/ })).toHaveCount(4)
  await panel.getByText('Hourly forecast values', { exact: true }).click()
  await expect(panel.getByRole('columnheader', { name: 'Time (IST)' })).toBeVisible()
  await scanAccessibility(page, 'Weather result with hourly table')
  for (const width of [360, 768, 1280]) {
    await page.setViewportSize({ width, height: 900 })
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
    await panel.screenshot({ path: `test-results/weather-${width}.png` })
  }
  expect(errors).toEqual([])
  await panel.getByLabel('Weather crop').selectOption({ label: 'Onion · forecast only' })
  await panel.getByRole('button', { name: 'Check weather' }).click()
  await expect(panel.getByText('No evidence-backed rules activated for this crop; weather forecast only.')).toBeVisible({ timeout: 90000 })
  await expect(panel.getByRole('heading', { name: 'Tomato fruit-set heat exposure' })).toHaveCount(0)
})

test('custom coordinates, loading, provider error and retry', async ({ page }) => {
  await page.route('**/api/v1/weather/risks', async route => {
    await new Promise(resolve => setTimeout(resolve, 350))
    const request = route.request().postDataJSON()
    expect(request.location).toEqual({ latitude: 28.6139, longitude: 77.209 })
    await route.fulfill({ status: 503, contentType: 'application/json', body: JSON.stringify({ error: { message: 'CONNECTION_FAILED' } }) })
  })
  await page.goto('/#weather'); const panel = page.locator('#weather')
  await panel.getByRole('combobox', { name: 'Location', exact: true }).selectOption('custom')
  await panel.getByLabel('Latitude').fill('28.6139'); await panel.getByLabel('Longitude').fill('77.209')
  await panel.getByRole('button', { name: 'Check weather' }).click()
  await expect(panel.getByText(/Loading weather and evaluating/)).toBeVisible()
  await expect(panel.getByRole('alert')).toContainText('CONNECTION_FAILED')
  await expect(panel.getByRole('button', { name: 'Retry weather' })).toBeEnabled()
  await panel.getByRole('button', { name: 'Retry weather' }).click()
  await expect(panel.getByRole('alert')).toContainText('CONNECTION_FAILED')
})

test('keyboard retry retains weather inputs after interrupted local request',async({page})=>{
  test.skip(process.env.KM_STAGE13_WEATHER_REPLAY!=='1','Retry requires the pinned local adapter')
  await page.setViewportSize({width:360,height:800})
  await page.emulateMedia({reducedMotion:'reduce'})
  await page.route('**/api/v1/weather/risks',async route=>{
    await new Promise(resolve=>setTimeout(resolve,400))
    await route.abort('connectionreset')
  })
  await page.goto('/#weather')
  const panel=page.locator('#weather')
  await panel.getByLabel('Growth stage').selectOption('flowering')
  const submit=panel.getByRole('button',{name:'Check weather'})
  await expect(submit).toBeEnabled()
  await submit.focus()
  await page.keyboard.press('Enter')
  await expect(panel.getByRole('alert')).toBeVisible()
  await expect(panel.getByLabel('Growth stage')).toHaveValue('flowering')
  await page.unroute('**/api/v1/weather/risks')
  const retry=panel.getByRole('button',{name:'Retry weather'})
  await retry.focus()
  await expect(retry).toBeFocused()
  await page.keyboard.press('Enter')
  if(process.env.KM_STAGE13_WEATHER_REPLAY==='1'){
    await expect(panel.getByRole('heading',{name:/Practice weather/})).toBeVisible({timeout:30000})
    await expect(panel.getByLabel('Growth stage')).toHaveValue('flowering')
  }
})

test('stale synthetic test fixture suppresses current alerts', async ({ page }) => {
  // Synthetic values exist only in this automated browser fixture.
  const now = new Date().toISOString(); const old = new Date(Date.now() - 3600000).toISOString()
  await page.route('**/api/v1/weather/risks', route => route.fulfill({ contentType: 'application/json', body: JSON.stringify({ status: 'insufficient_data', explanation: 'Synthetic test fixture: stale weather.', freshness: 'stale', evaluated_at: now, warnings: [], signals: [{ rule_id: 'test-only', rule_version: 'test', title: 'Test exposure', state: 'triggered', level: 'moderate', trigger: 'Test only', explanation: 'Should be suppressed', limitation: 'Fixture only', guidance: ['Do not display'], citations: [], evaluation_start: now, evaluation_end: now }], weather: { issued_at: old, model_issued_at: null, data_kind: 'forecast', location: { latitude: 18, longitude: 73 }, provider_location: null, points: [], sources: [{ source_url: 'https://example.org/test', collected_at: old, freshness: 'stale' }] } }) }))
  await page.goto('/#weather'); const panel = page.locator('#weather')
  await panel.getByRole('button', { name: 'Check weather' }).click()
  await expect(panel.getByText('Insufficient data', { exact: true })).toBeVisible()
  await expect(panel.getByText(/Current alerts unavailable/)).toBeVisible()
  await expect(panel.getByText('Moderate exposure', { exact: true })).toHaveCount(0)
  await expect(panel.getByText('Do not display', { exact: true })).toHaveCount(0)
})

test('rule catalogue failure and recovery', async ({ page }) => {
  await page.route('**/api/v1/weather/rules', route => route.abort())
  await page.goto('/#weather'); const panel = page.locator('#weather')
  await expect(panel.getByRole('alert')).toContainText('Crop catalogue unavailable')
  await page.unroute('**/api/v1/weather/rules')
  await panel.getByRole('button', { name: 'Retry crop catalogue' }).click()
  await expect(panel.getByRole('button', { name: 'Check weather' })).toBeEnabled()
})

test('synthetic triggered indicator expires while the page stays open', async ({ page }) => {
  const now = new Date().toISOString()
  await page.clock.install()
  // This synthetic fixture is only an automated UI check, never production data.
  await page.route('**/api/v1/weather/risks', route => route.fulfill({ contentType: 'application/json', body: JSON.stringify({ status: 'evaluated', explanation: 'Synthetic exposure fixture', freshness: 'fresh', evaluated_at: now, warnings: [], signals: [{ rule_id: 'test-only', rule_version: 'test', title: 'Test heat exposure', state: 'triggered', level: 'moderate', trigger: 'Test threshold', explanation: 'Synthetic crossing measurement', limitation: 'Test only', guidance: ['Synthetic precaution'], citations: [{ title: 'Test evidence link', url: 'https://example.org/test' }], evaluation_start: now, evaluation_end: now }], weather: { issued_at: now, model_issued_at: null, data_kind: 'forecast', location: { latitude: 18, longitude: 73 }, provider_location: null, points: [], sources: [{ source_url: 'https://example.org/test', collected_at: now, freshness: 'fresh' }] } }) }))
  await page.goto('/#weather'); const panel = page.locator('#weather')
  await panel.getByRole('button', { name: 'Check weather' }).click()
  await expect(panel.getByText('Moderate exposure', { exact: true })).toBeVisible()
  await expect(panel.getByText('Synthetic crossing measurement')).toBeVisible()
  await expect(panel.getByRole('link', { name: 'Test evidence link' })).toBeVisible()
  await page.clock.fastForward(16 * 60000)
  await expect(panel.getByText('Insufficient data', { exact: true })).toBeVisible()
  await expect(panel.getByText('Synthetic precaution', { exact: true })).toHaveCount(0)
})

test('malformed weather response fails visibly', async ({ page }) => {
  await page.route('**/api/v1/weather/risks', route => route.fulfill({ contentType: 'application/json', body: '{"weather":{"points":[]},"signals":[]}' }))
  await page.goto('/#weather'); const panel = page.locator('#weather')
  await panel.getByRole('button', { name: 'Check weather' }).click()
  await expect(panel.getByRole('alert')).toContainText('Unexpected weather response')
})

test('weather request deadline exposes a retry', async ({ page }) => {
  await page.route('**/api/v1/weather/risks', () => { /* Test-only stalled provider request. */ })
  await page.goto('/#weather'); const panel = page.locator('#weather')
  await expect(panel.getByRole('button', { name: 'Check weather' })).toBeEnabled()
  await page.clock.install()
  await panel.getByRole('button', { name: 'Check weather' }).click()
  await expect(panel.getByText(/Loading weather and evaluating/)).toBeVisible()
  await page.clock.fastForward(81000)
  await expect(panel.getByRole('alert')).toContainText('Weather request timed out')
  await expect(panel.getByRole('button', { name: 'Retry weather' })).toBeEnabled()
})
