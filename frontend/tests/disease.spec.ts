import { scanAccessibility } from './accessibility'
import { test, expect, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'
function heldout(){const root=path.resolve(process.cwd(),'..');const pointer=JSON.parse(fs.readFileSync(path.join(root,'models/vision/active.json'),'utf8'));const meta=JSON.parse(fs.readFileSync(path.join(root,'models/vision',pointer.run,'metadata.json'),'utf8'));return {name:'heldout.jpg',mimeType:'image/jpeg',buffer:fs.readFileSync(path.join(root,meta.test_examples[0].path))}}
async function choose(page:Page){await page.goto('/#disease');await page.getByLabel('Supported crop').selectOption({label:'Potato'});await page.getByLabel('Leaf image',{exact:true}).setInputFiles(heldout());await expect(page.getByAltText('Selected leaf preview')).toBeVisible()}

test('explicit screening handoff shares the label without uploading the image again',async({page})=>{
  await choose(page)
  await page.getByRole('button',{name:'Screen leaf image',exact:true}).click()
  await page.getByRole('button',{name:'Discuss this screening result'}).click({timeout:25000})
  const panel=page.locator('#assistant')
  const sent=page.waitForRequest(req=>req.url().endsWith('/api/v1/assistant/chat'))
  await panel.getByRole('button',{name:'Send',exact:true}).click()
  const payload=(await sent).postDataJSON()
  expect(Object.keys(payload.screening).sort()).toEqual(['crop_id','disease_id','inference_id','model_version','outcome'])
  await expect(panel.getByRole('heading',{name:'Shared screening result'})).toBeVisible()
})
test('actual trained CPU model: preview, upload and responsive result',async({page})=>{await choose(page);await scanAccessibility(page, 'Leaf upload');await page.getByRole('button',{name:'Screen leaf image',exact:true}).click();await expect(page.getByText(/Uncalibrated model score:/)).toBeVisible({timeout:25000});await scanAccessibility(page, 'Leaf result');await page.screenshot({path:'test-results/disease-desktop.png',fullPage:true});await page.setViewportSize({width:360,height:800});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);await page.screenshot({path:'test-results/disease-mobile.png',fullPage:true})})
test('test-only uncertain response and loading',async({page})=>{await page.route('**/api/v1/disease/predict',async route=>{await new Promise(resolve=>setTimeout(resolve,600));await route.fulfill({contentType:'application/json',body:JSON.stringify({status:'abstained',outcome:'uncertain',disease_id:null,confidence:.3,model_version:'test-only',reason:'Test-only uncertain image',warnings:['Consult an expert.']})})});await choose(page);await page.getByRole('button',{name:'Screen leaf image',exact:true}).click();await expect(page.getByText('Uploading and running CPU inference…')).toBeVisible();await expect(page.getByText('No reliable label returned')).toBeVisible()})
test('test-only error then real retry',async({page})=>{await page.route('**/api/v1/disease/predict',route=>route.fulfill({status:503,contentType:'application/json',body:JSON.stringify({error:{message:'Test-only unavailable'}})}));await choose(page);await page.getByRole('button',{name:'Screen leaf image',exact:true}).click();await expect(page.getByRole('alert')).toContainText('Test-only unavailable');await page.unroute('**/api/v1/disease/predict');await page.getByRole('button',{name:'Screen leaf image',exact:true}).click();await expect(page.getByText(/Uncalibrated model score:/)).toBeVisible({timeout:25000})})

test('unusable image prompts a retake without a label or share action', async ({ page }) => {
  await choose(page)
  const image = await page.evaluate(() => {
    const canvas = document.createElement('canvas')
    canvas.width = canvas.height = 64
    const context = canvas.getContext('2d')!
    context.fillStyle = '#000'
    context.fillRect(0, 0, 64, 64)
    return canvas.toDataURL('image/png').split(',')[1]
  })
  await page.getByLabel('Leaf image', { exact: true }).setInputFiles({
    name: 'synthetic-dark.png', mimeType: 'image/png', buffer: Buffer.from(image, 'base64'),
  })
  await page.getByRole('button', { name: 'Screen leaf image', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Retake the leaf photo' })).toBeVisible()
  await expect(page.getByText(/too dark to screen/)).toBeVisible()
  await expect(page.getByRole('button', { name: 'Discuss this screening result' })).toHaveCount(0)
  await scanAccessibility(page, 'Leaf photo retake')
})
