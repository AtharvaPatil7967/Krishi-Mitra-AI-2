import { expect, test } from '@playwright/test'

test('market change cancels an interrupted request and formerly selected mandi cannot replace the new result', async ({ page }) => {
  let release!: () => void
  const hold = new Promise<void>(resolve => { release = resolve })
  let markStarted!: () => void
  const started = new Promise<void>(resolve => { markStarted = resolve })
  let markReleased!: () => void
  const released = new Promise<void>(resolve => { markReleased = resolve })
  let requests = 0
  await page.route('**/markets/prices?*', async route => {
    if (++requests !== 1) return route.continue()
    markStarted()
    await hold
    // Test-only delayed response with deliberately unusable old data.
    await route.fulfill({ json: { items: [], next_offset: null } }).catch(() => {})
    markReleased()
  })
  await page.goto('/#market')
  const panel = page.locator('#market')
  await panel.getByRole('combobox', { name: 'Commodity', exact: true }).selectOption({ label: 'Tomato' })
  await panel.getByRole('combobox', { name: 'Mandi', exact: true }).selectOption({ label: 'Pune' })
  await panel.getByRole('button', { name: 'View prices' }).click()
  await started
  await expect(panel.getByRole('status').filter({ hasText: 'Checking archived observations' })).toBeVisible()
  await panel.getByRole('combobox', { name: 'Mandi', exact: true }).selectOption({ label: 'Pune (Pimpri)' })
  await panel.getByRole('button', { name: 'View prices' }).click()
  await expect(panel.locator('.market-highlight')).toContainText('Pune (Pimpri)')
  release()
  await released
  await expect(panel.locator('.market-highlight')).toContainText('Pune (Pimpri)')
  await expect(panel.getByRole('table')).toBeVisible()
  expect(requests).toBe(2)
})

test('browser offline keeps the research input and manual retry retrieves real evidence', async ({ page, context }) => {
  await page.goto('/#knowledge')
  const panel = page.locator('#knowledge')
  const field = panel.getByLabel('Agricultural question')
  await field.fill('potato tuber yield and irrigation')
  await context.setOffline(true)
  await panel.getByRole('button', { name: 'Search research' }).click()
  await expect(panel.getByRole('alert')).toContainText('Your browser is offline.')
  await context.setOffline(false)
  await expect(field).toHaveValue('potato tuber yield and irrigation')
  await panel.getByRole('button', { name: 'Retry research search' }).click()
  await expect(panel.getByRole('link', { name: /Response of different cultivars/ })).toBeVisible()
})

test('keyboard skip, forward and reverse tab, and workspace activation at 320 CSS px', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 740 })
  await page.goto('/')
  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: 'Skip to content' })).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.getByRole('main')).toBeFocused()
  await page.keyboard.press('Tab')
  const openFarm=page.getByRole('link',{name:'Open My Farm',exact:true})
  await expect(openFarm).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('link',{name:'Compare mandi prices',exact:true})).toBeFocused()
  await page.keyboard.press('Shift+Tab')
  await expect(openFarm).toBeFocused()
  const nav=page.getByRole('navigation',{name:'Main navigation'})
  const more=nav.locator('summary')
  await more.focus()
  await page.keyboard.press('Enter')
  await page.keyboard.press('Tab')
  const leaf=nav.getByRole('link',{name:'Leaf screening',exact:true})
  await expect(leaf).toBeFocused()
  await page.keyboard.press('Escape')
  await expect(more).toBeFocused()
  await expect(leaf).toBeHidden()
  await page.keyboard.press('Enter')
  await page.keyboard.press('Tab')
  await expect(leaf).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.getByRole('main')).toBeFocused()
  await expect(page.getByRole('heading', { name: 'Leaf screening', level: 1 })).toBeVisible()
  await expect(page.getByLabel('Supported crop')).toBeVisible()
  await page.keyboard.press('Tab')
  await expect(page.getByLabel('Supported crop')).toBeFocused()
  await page.screenshot({ path: test.info().outputPath('leaf-320.png') })
})
