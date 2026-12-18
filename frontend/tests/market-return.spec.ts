import {expect, test} from '@playwright/test'

test('Market retains selections and avoids another public catalogue load on return', async ({page})=>{
  let count=0
  await page.route(/\/api\/v1\/(commodities|markets|varieties)\?/,async route=>{
    const name=new URL(route.request().url()).pathname.split('/').at(-1)
    if(name==='commodities')count++
    await route.fulfill({json:{items:[{id:'example',name:'Sample'}],next_offset:null}})
  })
  await page.goto('/')
  const nav=page.getByRole('navigation',{name:'Main navigation'})
  const market=nav.getByRole('link',{name:/Mandi prices|Market/})
  await market.click()
  const commodity=page.getByRole('combobox',{name:'Commodity',exact:true})
  await commodity.selectOption('example')
  const initial=count
  expect(initial).toBeGreaterThan(0)
  await nav.getByRole('link',{name:'Overview'}).click()
  await expect(commodity).toBeHidden()
  await market.click()
  await expect(commodity).toHaveValue('example')
  await page.waitForLoadState('networkidle')
  expect(count).toEqual(initial)
})

