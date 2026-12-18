import { createRequire } from 'node:module'
const require = createRequire(new URL('../frontend/package.json', import.meta.url))
const {chromium,expect}=require('@playwright/test')
const pin=process.argv[2]
const browser=await chromium.launch({args:pin?['--ignore-certificate-errors-spki-list='+pin]:[],channel:'msedge',headless:true,proxy:{server:'http://127.0.0.1:1',bypass:'127.0.0.1,localhost'}})
try {
  const page=await browser.newPage()
  // Record only fixed public endpoint names, never query strings or private paths.
  page.on('response',response=>{
    if(response.status()>=500){
      const path=new URL(response.url()).pathname
      const safe=/^\/api\/v1\/(markets|commodities|varieties|environment|weather)(\/[a-z-]+)?$/.test(path)
      console.log('Unavailable browser dependency',response.status(),safe?path:'unclassified')
    }
  })
  const insecure=[]
  page.on('request',r=>{if(pin && r.url().startsWith('http:')) insecure.push('mixed')})
  await page.goto(pin?'https://127.0.0.1:18443/':'http://127.0.0.1:18130/')
  await expect(page.getByText('Backend connected',{exact:true})).toBeVisible()
  await page.getByRole('navigation',{name:'Main navigation'}).getByRole('link',{name:'Mandi prices'}).click()
  const panel=page.locator('#market')
  await panel.getByRole('combobox',{name:'Commodity',exact:true}).selectOption({label:'Tomato'})
  await panel.getByRole('combobox',{name:'Mandi',exact:true}).selectOption({label:'Pune'})
  await panel.getByLabel('To date').fill('2025-11-04')
  await panel.getByRole('button',{name:'View prices'}).click()
  await expect(panel.getByRole('table')).toBeVisible()
  expect(insecure).toEqual([])
} finally {await browser.close()}
