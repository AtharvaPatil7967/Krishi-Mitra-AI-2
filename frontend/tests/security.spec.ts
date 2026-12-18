import {test,expect} from '@playwright/test'
import {randomUUID} from 'node:crypto'
import {scanAccessibility} from './accessibility'

test('account controls require confirmation and preserve the private review request',async({page,baseURL})=>{
  test.setTimeout(90000)
  const headers={Origin:baseURL!,'X-KM-Farm':'1'}
  const data={username:'control.'+randomUUID().slice(0,12),password:'synthetic account control phrase'}
  const api='http://127.0.0.1:8000/api/v1/farm/auth/'
  expect((await page.request.post(api+'register',{headers,data:{...data,display_name:'Practice'}})).status()).toBe(202)
  expect((await page.request.post(api+'login',{headers,data})).status()).toBe(200)
  await page.emulateMedia({reducedMotion:'reduce'})
  await page.setViewportSize({width:360,height:800})
  await page.goto('/#farm')
  await page.getByText('Privacy and security',{exact:true}).first().click()
  const box=page.locator('details[open]').filter({hasText:'Active sessions'})
  await expect(box.getByText(/Active sessions/)).toBeVisible()
  await scanAccessibility(page,'Account security form')
  await box.getByLabel('Account action').selectOption('request_deletion')
  await box.getByLabel('Current password').fill(data.password)
  const button=box.getByRole('button',{name:'Request deletion review'})
  await button.click()
  await expect(box.getByRole('checkbox')).toBeFocused()
  await box.getByRole('checkbox').check()
  await button.click()
  await expect(box.getByText(/Deletion review pending/)).toBeVisible({timeout:25000})
  await expect(box.getByLabel('Current password')).toHaveValue('')
  await expect(box.getByRole('checkbox')).not.toBeChecked()
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true)
})

