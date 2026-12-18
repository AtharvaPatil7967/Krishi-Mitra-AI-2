import {test,expect} from '@playwright/test'
import {scanAccessibility} from './accessibility'

test('shared transport reconciles costs on mobile',async({page})=>{
  await page.setViewportSize({width:390,height:844})
  await page.goto('/#market')
  await page.getByRole('button',{name:'Shared transport'}).click()
  const section=page.locator('.innovation')
  const fields:Record<string,string>={capacity:'4',vehicles:'1',trips:'1',fixed:'10.01',per_kg:'0.5',loading:'1',unloading:'2'}
  for(let i=0;i<2;i++){
    for(const [key,value] of Object.entries({label:'Group '+i,crop:'Potato',destination:'Pune',quantity:i?'3':'1',individual:i?'99':'1',pickup:'0',handling:'0'}))
      fields[key+i]=value
  }
  for(const [key,value] of Object.entries(fields))await section.locator('[name="'+key+'"]').fill(value)
  await section.getByRole('button',{name:'Compare transport costs'}).click()
  await expect(section.getByText('optimal',{exact:true})).toBeVisible()
  await expect(section.getByText(/Higher cost/)).toHaveCount(2)
  await scanAccessibility(page,'Shared transport')
  await section.screenshot({path:test.info().outputPath('synthetic-transport.png')})
})

