// Static UI comparison. Fulfill every browser request in-process without a listener.
import { chromium, expect } from '@playwright/test'
import { readFileSync,writeFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import path from 'node:path'

const current=process.argv[2]
if(!/^[a-f0-9]{32}$/.test(current)) throw Error('Expected isolated package id')
const results=[]
const browser=await chromium.launch({channel:'msedge',headless:true,proxy:{server:'http://127.0.0.1:1'}})
try {
  for(const [arm,id] of [['A','a8ebd1c2b0b14e9dbf95717604d01ff3'],['B',current]]){
    const base=path.resolve('../.local/staging',id,'package')
    const {files}=JSON.parse(readFileSync(path.join(base,'release.json')))
    const assets=new Map()
    for(const [file,sha] of Object.entries(files)){
      if(!/^web\/[a-zA-Z0-9_./-]+$/.test(file)||file.includes('..')) continue
      const bytes=readFileSync(path.join(base,file))
      expect(createHash('sha256').update(bytes).digest('hex')).toBe(sha)
      assets.set('/'+file.slice(4),bytes)
    }
    const context=await browser.newContext({serviceWorkers:'block',reducedMotion:'reduce',viewport:{width:360,height:800}})
    const page=await context.newPage()
    let external=0,attempts=0
    await context.route('**/*',async route=>{
      const url=new URL(route.request().url())
      if(url.origin!=='http://127.0.0.1:18130'){external++;return route.abort()}
      const name=url.pathname==='/'?'/index.html':url.pathname
      if(assets.has(name)) return route.fulfill({body:assets.get(name),contentType:({'.js':'application/javascript','.css':'text/css','.html':'text/html','.svg':'image/svg+xml'})[path.extname(name)]||'application/octet-stream'})
      if(name.endsWith('/weather/rules')) return route.fulfill({json:{crops:['Tomato','Onion','Potato','Cabbage','Brinjal'].map(name=>({name,id:name.toLowerCase()}))}})
      if(name.endsWith('/weather/risks')){
        attempts++
        await new Promise(done=>setTimeout(done,400))
        return route.abort('connectionreset')
      }
      return route.fulfill({status:503,json:{error:{message:'Offline comparison'}}})
    })
    await page.goto('http://127.0.0.1:18130/#weather')
    const panel=page.locator('#weather')
    await panel.getByLabel('Growth stage').selectOption('flowering',{timeout:10000})
    await panel.getByRole('button',{name:'Check weather'}).click({timeout:10000})
    const retry=panel.getByRole('button',{name:'Retry weather'})
    await expect(retry).toBeEnabled()
    await expect(panel.getByLabel('Growth stage')).toHaveValue('flowering')
    await retry.focus()
    await page.keyboard.press('Enter')
    await expect.poll(()=>attempts).toBe(2)
    await expect(retry).toBeEnabled()
    expect(external).toBe(0)
    results.push({arm,id,verified_web_files:assets.size,attempts,external,stage_retained:true})
    await context.close()
  }
} finally { await browser.close() }
writeFileSync('../.local/evaluations/phase-k3/comparison.json',JSON.stringify(results,null,2))
console.log(results)

