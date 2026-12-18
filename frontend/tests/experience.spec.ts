import { expect,test } from '@playwright/test'
import english from '../src/locales/en-IN'
import hindi from '../src/locales/hi-IN'
import marathi from '../src/locales/mr-IN'
import { scanAccessibility } from './accessibility'

test('locale catalogues cover the canonical keys and preserve template parameters',()=>{
  const tokens=(value:string)=>value.match(/\{\w+\}/g)?.sort()??[]
  for(const messages of [hindi,marathi]){
    expect(Object.keys(messages).sort()).toEqual(Object.keys(english).sort())
    for(const key of Object.keys(english) as (keyof typeof english)[]){
      expect(messages[key].length).toBeGreaterThan(0)
      expect(tokens(messages[key])).toEqual(tokens(english[key]))
    }
  }
})

test('responsive home uses local language preferences and visible recovery without caching private data',async({page,context})=>{
  const outbound:string[]=[]
  page.on('request',request=>{const url=new URL(request.url());if(['http:','https:'].includes(url.protocol)&&url.hostname!=='127.0.0.1')outbound.push(url.origin)})
  await page.goto('/')
  await expect(page.getByRole('heading',{name:'Plan your next farm decision'})).toBeVisible()
  await page.setViewportSize({width:1440,height:1000})
  await page.screenshot({path:test.info().outputPath('farmer-home-desktop.png'),fullPage:true})
  const language=page.getByRole('combobox',{name:'Language'})
  await language.selectOption('hi-IN')
  await expect(page.locator('html')).toHaveAttribute('lang','hi-IN')
  await expect(page.getByRole('heading',{name:hindi.Overview,level:1})).toBeVisible()
  for(const width of [320,360,390,768,1024,1440]){
    await page.setViewportSize({width,height:820})
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true)
  }
  await page.setViewportSize({width:390,height:850})
  await scanAccessibility(page,'Hindi home and mobile navigation')
  await page.screenshot({path:test.info().outputPath('farmer-home-hindi-mobile.png'),fullPage:true})
  await page.getByRole('combobox',{name:hindi.Language}).selectOption('mr-IN')
  await expect(page.getByRole('heading',{name:marathi.Overview,level:1})).toBeVisible()
  await page.reload()
  await expect(page.locator('html')).toHaveAttribute('lang','mr-IN')
  await scanAccessibility(page,'Marathi home and mobile navigation')
  await context.setOffline(true)
  await expect(page.getByRole('status').filter({hasText:marathi['You are offline. Keep this page open to preserve unsaved inputs.']})).toBeVisible()
  await context.setOffline(false)
  await expect(page.getByRole('status').filter({hasText:marathi['Back online. Retry any unfinished request when you are ready.']})).toBeVisible()
  expect(await page.evaluate(()=>Object.keys(localStorage))).toEqual(['km.locale.v1'])
  expect(outbound).toEqual([])
})

test('unavailable local voice requests no microphone access and keeps manual text editable',async({page})=>{
  await page.addInitScript(()=>{
    Object.defineProperty(navigator.mediaDevices,'getUserMedia',{value:()=>{
      throw new Error('Unexpected microphone access')
    }})
    Object.defineProperty(window,'SpeechRecognition',{get:()=>{throw new Error('Unexpected speech recognition')}})
    Object.defineProperty(window,'webkitSpeechRecognition',{get:()=>{throw new Error('Unexpected browser speech recognition')}})
  })
  const failures:string[]=[]
  page.on('pageerror',error=>failures.push(error.message))
  await page.goto('/#assistant')
  await page.getByText('Voice input',{exact:true}).click()
  await page.getByRole('button',{name:'Check voice availability'}).click()
  await expect(page.getByRole('status').filter({hasText:'No verified local transcription engine'})).toBeVisible()
  const input=page.getByLabel('Your question')
  await input.fill('Tomato price in Pune')
  await input.fill('Potato price in Pune')
  await expect(input).toHaveValue('Potato price in Pune')
  expect(failures).toEqual([])
})
