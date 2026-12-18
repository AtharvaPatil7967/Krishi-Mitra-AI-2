import { mobileNavigate } from './navigation'
import { scanAccessibility } from './accessibility'
import { test, expect } from '@playwright/test'

test('mobile assistant clarifies a mandi, carries the crop follow-up and resets', async ({page})=>{
  await page.setViewportSize({width:360,height:800})
  await page.goto('/#assistant')
  const panel=page.locator('#assistant'), input=panel.getByLabel('Your question')
  async function ask(text:string){await input.fill(text);await input.press('Enter')}
  await ask('What is the tomato price?')
  await expect(panel.getByText('Which mandi would you like to check?',{exact:true})).toBeVisible()
  await ask('Pune')
  await expect(panel.getByText(/Archived observation on/)).toBeVisible()
  await expect(panel.getByRole('link',{name:'Data source'}).first()).toHaveAttribute('href',/^https:/)
  await ask('What about onion?')
  await expect(panel.getByRole('heading',{name:'Onion · Pune'}).first()).toBeVisible()
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true)
  await mobileNavigate(page,'overview')
  await expect(panel).toBeHidden()
  await mobileNavigate(page,'assistant')
  await expect(panel.getByRole('heading',{name:'Onion · Pune'}).first()).toBeVisible()
  await scanAccessibility(page, 'Assistant conversation')
  await panel.getByRole('button',{name:'New conversation'}).click()
  await expect(panel.getByRole('log')).toBeEmpty()
  await expect(input).toBeFocused()
  await scanAccessibility(page, 'Assistant reset')
})

test('assistant loading, safe retry and real research citations',async({page})=>{
  await page.goto('/#assistant')
  let release!:()=>void
  const stall=new Promise<void>(resolve=>{release=resolve})
  await page.route('**/api/v1/assistant/chat',async route=>{await stall;await route.fulfill({status:503,body:'test'})})
  const panel=page.locator('#assistant')
  await panel.getByRole('button',{name:'Tell me about potato irrigation'}).click()
  await panel.getByRole('button',{name:'Send',exact:true}).click()
  await expect(panel.getByText('Checking agricultural services…')).toBeVisible()
  release()
  await expect(panel.getByRole('alert')).toContainText('503')
  await scanAccessibility(page, 'Assistant error')
  await page.unroute('**/api/v1/assistant/chat')
  await panel.getByRole('button',{name:'Retry question'}).click()
  await expect(panel.getByText('Tool-assisted response',{exact:true})).toBeVisible()
  await expect(panel.getByRole('link',{name:/Response of different cultivars/})).toHaveAttribute('href',/2376$/)
  await panel.getByText('Citation details', { exact: true }).first().click()
  await expect(panel.getByRole('link', { name: 'Source license' }).first()).toBeVisible()
  await scanAccessibility(page, 'Expanded research citation')
})

test('turn context scopes crop research and is cleared for the next question', async ({page}) => {
  await page.setViewportSize({width:360,height:840})
  await page.goto('/#assistant')
  const panel = page.locator('#assistant')
  await panel.getByText('Crop research context', {exact:true}).click()
  await panel.getByLabel('Research crop').selectOption('potato')
  await panel.getByLabel('Research state').selectOption('Rajasthan')
  await scanAccessibility(page, 'Assistant research context')
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  await panel.getByLabel('Your question').fill('Show irrigation research on tuber yield')
  await panel.getByRole('button', {name:'Send',exact:true}).click()
  await expect(panel.getByRole('link', {name:/Response of different cultivars/})).toHaveAttribute('href', /2376$/)
  await expect(panel.getByLabel('Research crop')).toHaveValue('')
  await expect(panel.getByText('Tool-assisted response', {exact:true})).toBeVisible()
})

test('a farmer can cancel a pending assistant request', async ({page}) => {
  let finish: () => void = () => undefined
  const gate = new Promise<void>(resolve => { finish = resolve })
  await page.route('**/api/v1/assistant/chat', async route => {
    await gate
    await route.abort().catch(() => undefined)
  })
  await page.goto('/#assistant')
  const panel = page.locator('#assistant')
  await panel.getByLabel('Your question').fill('Show potato irrigation research')
  await panel.getByRole('button', {name:'Send',exact:true}).click()
  await panel.getByRole('button', {name:'Cancel request'}).click()
  finish()
  await expect(panel.getByRole('alert')).toContainText('Request cancelled.')
  await expect(panel.getByLabel('Your question')).toBeEnabled()
})
