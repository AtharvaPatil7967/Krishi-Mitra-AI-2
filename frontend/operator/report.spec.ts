import { test,expect } from '@playwright/test'
import { readFileSync } from 'node:fs'
import path from 'node:path'
import { pathToFileURL } from 'node:url'

const run=process.env.KM_EVALUATION_RUN
if(!run || !/^[0-9a-f-]{36}$/.test(run)) throw new Error('Set KM_EVALUATION_RUN to the UUID printed by the runner.')
const folder=path.resolve('../.local/evaluations',run)
const report=JSON.parse(readFileSync(path.join(folder,'snapshot.json'),'utf8'))
const pageUrl=pathToFileURL(path.join(folder,'dashboard.html')).href
if(report.sections.some((entry:{name:string})=>entry.name==='Independent study preparation')){
  test('study readiness separates genuine evidence from practice and engineering',async({page})=>{
    const network:string[]=[]
    page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Independent study preparation'}).click()
    const value=(name:string)=>page.getByRole('row').filter({has:page.getByRole('cell',{name,exact:true})}).getByRole('cell').last()
    await expect(value('Genuine farmers')).toHaveText('0')
    await expect(value('Independent expert reviews')).toHaveText('0')
    await expect(value('Task success and assistance')).toHaveText('Unavailable')
    await expect(value('Task cards')).toHaveText('25')
    await expect(page.getByRole('heading',{name:'Synthetic practice only'})).toBeVisible()
    expect(network).toEqual([])
  })
}
if(report.sections.some((entry:{name:string})=>entry.name==='Phase K2 AI validation')){
  test('AI research retains unavailable arms and paired evidence offline',async({page})=>{
    const network:string[]=[]
    page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Phase K2 AI validation'}).click()
    await expect(page.getByRole('row').filter({hasText:'Genuine inference'})).toContainText('Unavailable')
    await expect(page.getByRole('heading',{name:'Exact series',exact:true})).toBeVisible()
    await expect(page.getByRole('heading',{name:'external confusion'})).toBeVisible()
    await expect(page.getByRole('heading',{name:'Citation checks'})).toBeVisible()
    expect(network).toEqual([])
  })
}
if (report.generated_with && report.inherited_from && report.sections.some((entry: { name: string }) => entry.name === 'Phase D retrieval development')) {
  test('derived dashboard shows table-only coverage and separate evidence provenance', async ({ page }) => {
    await page.goto(pageUrl)
    const phase = section('Phase D retrieval development')
    const row = page.getByRole('row').filter({ hasText: phase.name })
    await expect(page.getByRole('columnheader', { name: 'Typed metrics' })).toBeVisible()
    await expect(page.getByRole('columnheader', { name: 'Table rows' })).toBeVisible()
    await expect(row.getByRole('cell')).toHaveText([
      phase.name, 'Evidence captured', String(phase.metrics.length), String(phase.tables.length),
      String(phase.tables.reduce((count, table) => count + table.rows.length, 0)),
    ])
    await expect(page.locator('footer')).toContainText('Recorded evidence environment (inherited from run ' + report.inherited_from + ')')
    await expect(page.locator('footer')).toContainText('Python ' + report.versions.Python)
    await expect(page.locator('footer')).toContainText('Snapshot generation environment · Python ' + report.generated_with.Python)
    await expect(page.locator('footer')).toContainText('Deployment candidate runtime is verified separately')
  })
}
if (report.sections.some((entry: { name: string }) => entry.name === 'Official mandi collection')) {
  test('official mandi monitoring distinguishes diagnostics from approved figures', async ({ page }) => {
    await page.goto(pageUrl)
    await page.getByRole('button', { name: 'Official mandi collection' }).click()
    await expect(page.getByRole('heading', { name: 'Collection health' })).toBeVisible()
    const row = (name: string) => page.getByRole('row').filter({ has: page.getByRole('cell', { name, exact: true }) })
    await expect(row('Diagnostic observations').getByRole('cell').last()).toHaveText(/^[1-9][0-9]*$/)
    await expect(row('Approved staged observations').getByRole('cell').last()).toHaveText('0')
    await expect(row('Source approval').getByRole('cell').last()).toHaveText('pending_review')
    await page.getByRole('button', { name: 'Next Collection health' }).click()
    await expect(row('Published observations').getByRole('cell').last()).toHaveText('0')
  })
}
if (report.sections.some((entry: { name: string; tables: { title: string }[] }) =>
  entry.name === 'Official mandi collection' && entry.tables.some(table => table.title === 'Development database'))) {
  test('fresh diagnostics show the source-unit gate, migrated archive and prospective readiness', async ({ page }) => {
    await page.goto(pageUrl)
    await page.getByRole('button', { name: 'Official mandi collection' }).click()
    const state = page.locator('article').filter({ has: page.getByRole('heading', { name: 'Source review and prospective readiness' }) })
    await expect(state).toContainText('upstream_documented_resource_pending')
    await expect(state).toContainText('blocked_no_approved_observations')
    const database = page.locator('article').filter({ has: page.getByRole('heading', { name: 'Development database' }) })
    await expect(database).toContainText('0003')
    await expect(database).toContainText(/35,?479/)
  })
}
if (report.sections.some((entry: { name: string }) => entry.name === 'Phase B screening continuation')) {
  test('vision continuation exposes calibration evidence, pilot and promotion gate', async ({ page }) => {
    await page.goto(pageUrl)
    await page.getByRole('button', { name: 'Phase B screening continuation' }).click()
    await expect(page.getByRole('heading', { name: 'Bangladesh potato pilot' })).toBeVisible()
    await expect(page.getByRole('heading', { name: 'CPU response distributions' })).toBeVisible()
    await expect(page.getByRole('columnheader', { name: 'Offline temperature ECE' })).toBeVisible()
    await expect(page.getByText('Blocked pending independent holdout')).toBeVisible()
  })
}
if (report.sections.some((entry: { name: string }) => entry.name === 'Phase D Part 1 knowledge evaluation')) {
  test('RAG evaluation labels reviewed evidence, development metrics and remaining gaps', async ({ page }) => {
    await page.goto(pageUrl)
    await page.getByRole('button', { name: 'Phase D Part 1 knowledge evaluation' }).click()
    await expect(page.getByRole('heading', { name: 'Approved crop and knowledge coverage' })).toBeVisible()
    await expect(page.getByRole('heading', { name: 'Development gaps and misses' })).toBeVisible()
    await expect(page.getByRole('columnheader', { name: 'nDCG' })).toBeVisible()
    await expect(page.getByText('Independently reviewed answer claims')).toBeVisible()
  })
}
if (report.sections.some((entry: { name: string }) => entry.name === 'Phase F farm state')) {
  test('farm operator evidence shows aggregate synthetic coverage and production limits', async ({ page }) => {
    await page.goto(pageUrl)
    await page.getByRole('button', { name: 'Phase F farm state' }).click()
    await expect(page.getByRole('heading', { name: 'Farm integrity and isolation' })).toBeVisible()
    await expect(page.getByRole('heading', { name: 'Synthetic farm workload' })).toBeVisible()
    await expect(page.getByRole('heading', { name: 'Loopback latency' })).toBeVisible()
    await expect(page.getByRole('heading', { name: 'Resource measurements and limits' })).toBeVisible()
    await expect(page.getByText('Synthetic farmer records only.', { exact: false })).toBeVisible()
    const completed = page.getByRole('row').filter({ hasText: 'Concurrent dashboard requests completed' })
    await expect(completed.getByRole('cell').last()).toHaveText('8')
    await expect(page.getByText('Public authentication and data rights')).toBeVisible()
    await expect(page.locator('main')).not.toContainText(/km_farm_session|password_hash|token_digest/)
  })
}
if (report.sections.some((entry: { name: string }) => entry.name === 'Phase F financial ledger')) {
  test('financial operator report shows synthetic coverage and measured resources offline', async ({ page }) => {
    await page.goto(pageUrl)
    await page.getByRole('button', { name: 'Phase F financial ledger' }).click()
    await expect(page.getByRole('heading', { name: 'Financial correctness and isolation' })).toBeVisible()
    await expect(page.getByRole('heading', { name: 'Financial workload timings' })).toBeVisible()
    await expect(page.getByRole('heading', { name: 'Resources and release boundaries' })).toBeVisible()
    await expect(page.getByText('Synthetic financial records only.', { exact: false })).toBeVisible()
    const result = page.getByRole('row').filter({ hasText: 'Concurrent summaries completed' })
    await expect(result.getByRole('cell').last()).toHaveText('8')
    await expect(page.getByText('Independent farmer usability')).toBeVisible()
    await expect(page.locator('main')).not.toContainText(/password_hash|km_farm_session|Synthetic record keeper/)
  })
}
if (report.sections.some((entry: { name: string }) => entry.name === 'Phase G market research')) {
  test('historical research displays archive eligibility, intervals, paired results and prospective limits', async ({ page }) => {
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Phase G market research'}).click()
    for (const title of ['Exact series eligibility','Horizon results and interval coverage','Paired models and feature variants','Historical prediction range']) {
      await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible()
    }
    await expect(page.getByRole('img',{name:/historical predictions within a shaded research interval/i})).toBeVisible()
    await expect(page.getByText('Prospective minimum',{exact:true})).toBeVisible()
    await expect(page.getByText('Promoted research challengers',{exact:true})).toBeVisible()
  })
}
if (report.sections.some((entry: { name: string }) => entry.name === 'Phase G selling optimization')) {
  test('planner evidence shows reference, timeout and ownership results offline', async ({ page }) => {
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Phase G selling optimization'}).click()
    for(const title of ['Correctness and isolation','Independent solver comparisons','CPU calculation timings',
      'Timeouts and memory','Concurrent loopback requests','Remaining limits']) {
      await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible()
    }
    await expect(page.getByRole('row').filter({hasText:'Independent MILP agreements'}).getByRole('cell').last()).toHaveText('60')
    await expect(page.getByRole('row').filter({hasText:'Feasible incumbent'}).getByRole('cell').last()).toHaveText('Verified')
    await expect(page.getByText('No writes from scenario calculation',{exact:true})).toBeVisible()
    await expect(page.locator('main')).not.toContainText(/km_farm_session|password_hash|Synthetic farmer/)
  })
}
if (report.sections.some((entry: { name: string }) => entry.name === 'Phase G crop and budget planning')) {
  test('cultivation report shows aggregate economics, abstention and read-only scope offline', async ({page})=>{
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Phase G crop and budget planning'}).click()
    for(const title of ['Crop economics and limits','Reviewed evidence and abstention','CPU and loopback timings','Preserved artifacts and boundaries']) {
      await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible()
    }
    await expect(page.getByRole('row').filter({hasText:'Violations in feasible test results'}).getByRole('cell').last()).toHaveText('0')
    await expect(page.getByRole('row').filter({hasText:'Ownership isolation'})).toContainText('two synthetic accounts')
    await expect(page.getByRole('row').filter({hasText:'Original database revision'}).getByRole('cell').last()).toHaveText('0004')
    await expect(page.locator('main')).not.toContainText(/km_farm_session|password_hash|Synthetic holding/)
  })
}
if (report.sections.some((entry: { name:string }) => entry.name === 'Phase D farm action reviews')) {
  test('farm review evidence includes matched baseline, sanitized tool traces and cancellation',async({page})=>{
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Phase D farm action reviews'}).click()
    for(const label of ['Matched baseline comparison','Sanitized development traces','Workflow limits and cancellation',
      'Loopback workload comparison','Archive and release boundaries']) {
      await expect(page.getByRole('heading',{name:label,exact:true})).toBeVisible()
    }
    await expect(page.getByRole('row').filter({hasText:'Stream cancellation'}).getByRole('cell').last()).toHaveText('validated')
    await expect(page.getByRole('row').filter({hasText:'Original database'}).getByRole('cell').last()).toHaveText('0004')
    await expect(page.locator('main')).not.toContainText(/km_farm_session|password_hash|Synthetic holding|cancellation_token/)
  })
}
if (report.sections.some((entry: { name:string }) => entry.name === 'Phase H weather and water')) {
  test('environment evidence is aggregate, offline and separates the original migration',async({page})=>{
    const outbound:string[]=[]
    page.on('request',request=>{if(/^https?:/.test(request.url()))outbound.push(request.url())})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Phase H weather and water'}).click()
    for(const label of ['Weather and calculation evidence','Environmental specialists and private records',
      'CPU and loopback timing','Isolation and release boundaries']) {
      await expect(page.getByRole('heading',{name:label,exact:true})).toBeVisible()
    }
    await expect(page.getByRole('row').filter({hasText:'Original database revision'}).getByRole('cell').last()).toHaveText('0004')
    await expect(page.getByRole('row').filter({hasText:'Isolated database revision'}).getByRole('cell').last()).toHaveText('0006')
    await expect(page.getByRole('row').filter({hasText:'Weather provider'}).getByRole('cell').last()).toHaveText('Disabled')
    await expect(page.locator('main')).not.toContainText(/km_farm_session|password_hash|identifying.jpg|Synthetic environmental farm/)
    expect(outbound).toEqual([])
  })
}
if (report.sections.some((entry: { name:string }) => entry.name === 'Phase I farmer experience')) {
  test('farmer experience audit shows actual locale and performance coverage offline',async({page})=>{
    const requests:string[]=[]
    page.on('request',request=>{if(/^https?:/.test(request.url()))requests.push(request.url())})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Phase I farmer experience'}).click()
    for(const name of ['Farmer workflows and localization','Matched Edge performance','Responsive accessibility and release boundaries']){
      await expect(page.getByRole('heading',{name,exact:true})).toBeVisible()
    }
    await expect(page.getByRole('row').filter({hasText:'Missing catalogue keys'}).getByRole('cell').last()).toHaveText('0')
    await expect(page.getByRole('row').filter({hasText:'Preserved API paths'}).getByRole('cell').last()).toHaveText('82')
    await expect(page.getByRole('row').filter({hasText:'Microphone and speech providers'})).toContainText('Manual text available')
    expect(requests).toEqual([])
  })
}
type Row=(string|number)[]
type DataTable={title:string;rows:Row[]}
type Item={name:string;scope:string;value:number;context:string}
type Section={name:string;metrics:Item[];tables:DataTable[]}
const section=(name:string):Section=>report.sections.find((s:Section)=>s.name===name)

test('offline report and release gates without network traffic',async({page})=>{
  const outbound:string[]=[]
  page.on('request',r=>{if(/^https?:/.test(r.url()))outbound.push(r.url())})
  await page.goto(pageUrl)
  await expect(page.getByRole('heading',{name:'System evaluation'})).toBeVisible()
  for(const s of report.sections) {
    await page.getByRole('button',{name:s.name,exact:true}).click()
    await expect(page.getByRole('heading',{name:s.name,exact:true})).toBeVisible()
    await expect(page.locator('main')).toContainText(s.notes)
  }
  await page.getByRole('button', { name: 'Release readiness', exact: true }).click()
  await expect(page.locator('main')).toContainText('superuser')
  expect(outbound).toEqual([])
})
test('forecast traces and both bar charts follow selected series and horizon',async({page})=>{
  await page.goto(pageUrl); await page.getByRole('button',{name:'Forecasting'}).click()
  const data=section('Forecasting').tables
  const rows=(name:string)=>data.find(t=>t.title===name)!.rows
  const names=[...new Set(rows('Replay eligibility').map(r=>r[0]))]
  const name=names.at(-1)!
  await page.getByLabel('Exact series').selectOption(String(name));await page.getByLabel('Calendar horizon').selectOption('14')
  const selected=rows('Dated predictions').filter(r=>r[0]===name&&r[1]===14)
  const nums=selected.flatMap(r=>[Number(r[4]),Number(r[5])]);const max=Math.max(...nums),min=Math.min(...nums)
  for(const [key,col] of [['actual',4],['predicted',5]] as const){
    const pts=(await page.locator('[data-series="'+key+'"]').getAttribute('points'))!.split(' ')
    expect(pts.length).toBe(selected.length)
    for(const [i,p] of pts.entries()) expect(Number(p.split(',')[1])).toBeCloseTo(105-(Number(selected[i][col])-min)*100/Math.max(1,max-min),6)
  }
  const checkBars=async(title:string,values:number[])=>{
    const bars=page.locator('.chart').filter({has:page.getByRole('heading',{name:title,exact:true})}).locator('rect')
    await expect(bars).toHaveCount(values.length)
    for(const [i,v] of values.entries()) expect(Number(await bars.nth(i).getAttribute('width'))).toBeCloseTo(100*v/Math.max(...values,1),6)
  }
  const methods=rows('Method comparison').filter(r=>r[0]===name)
  await checkBars('Method comparison · held-out MAE',methods.filter(r=>r[1]===14).map(r=>Number(r[4])))
  const gates=rows('Replay eligibility').filter(r=>r[0]===name)
  await checkBars('Selected method error by horizon',gates.map(g=>Number(methods.find(r=>r[1]===g[1]&&r[2]===g[2])![4])))
})
test('classification and benchmark charts agree with snapshot records',async({page})=>{
  await page.goto(pageUrl)
  for(const [name,metric] of [['Disease screening','accuracy'],['Reliability','median latency']]){
    await page.getByRole('button',{name,exact:true}).click()
    const values=section(name).metrics.filter(m=>m.name===metric).map(m=>m.value*(metric==='accuracy'?100:1))
    const bars=page.locator('.bar rect')
    await expect(bars).toHaveCount(values.length)
    for(const [i,v] of values.entries()) expect(Number(await bars.nth(i).getAttribute('width'))).toBeCloseTo(100*v/Math.max(...values,1),6)
  }
  await page.getByRole('button',{name:'Disease screening'}).click()
  await expect(page.locator('main')).toContainText('FIELD DIAGNOSTIC PERFORMANCE IS INSUFFICIENT')
  await expect(page.getByRole('heading',{name:'external PlantDoc confusion matrix'})).toBeVisible()
  await page.setViewportSize({width:390,height:844})
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBeTruthy()
})

if(report.sections.some((entry:{name:string})=>entry.name==='Phase J local innovations')){
  test('private innovations snapshot displays aggregate results offline',async({page})=>{
    const network:string[]=[]
    page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Phase J local innovations'}).click()
    await expect(page.getByRole('heading',{name:'Mobile recovery'})).toBeVisible()
    await expect(page.getByRole('row').filter({hasText:'Transport reference cases'})).toContainText('150')
    await expect(page.getByRole('row').filter({hasText:'Disposable migration'})).toContainText('0007')
    expect(network).toEqual([])
  })
}

if(report.sections.some((entry:{name:string})=>entry.name==='Phase K system readiness')){
  test('local readiness reports protected recovery and release restrictions offline',async({page})=>{
    const network:string[]=[]
    page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Phase K system readiness'}).click()
    await expect(page.getByRole('row').filter({hasText:'Production decision'})).toContainText('Blocked')
    await expect(page.getByRole('row').filter({hasText:'Lifecycle steps'})).toContainText('25')
    await expect(page.getByRole('row').filter({hasText:'Restored tables compared'})).toContainText('18')
    await expect(page.getByRole('heading',{name:'Local HTTP workloads'})).toBeVisible()
    expect(network).toEqual([])
  })
}

if(report.sections.some((entry:{name:string})=>entry.name==='Security and recovery')){
  test('security evidence is private and local with explicit release gates',async({page})=>{
    const remote:string[]=[]
    page.on('request',r=>{if(/^https?:/.test(r.url()))remote.push(r.url())})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Security and recovery'}).click()
    await expect(page.getByRole('row').filter({hasText:'Compared tables'})).toContainText('18')
    await expect(page.getByRole('row').filter({hasText:'Rejected invalid archives'})).toContainText('3')
    await expect(page.getByRole('row').filter({hasText:'Production release'})).toContainText('Blocked')
    await expect(page.getByRole('heading',{name:'Local security performance'})).toBeVisible()
    expect(remote).toEqual([])
  })
}

if(report.sections.some((entry:{name:string})=>entry.name==='Deployment readiness')){
  test('deployment separates native TLS, runtime blockers and approval',async({page})=>{
    const network:string[]=[]
    page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Deployment readiness'}).click()
    const value=(name:string)=>page.getByRole('row').filter({has:page.getByRole('cell',{name,exact:true})}).getByRole('cell').last()
    await expect(value('Public release')).toHaveText('Blocked')
    await expect(value('Container startup')).toHaveText('Unverified')
    await expect(value('Local HTTPS')).toContainText('native proxy')
    await expect(value('Rollback')).toContainText('0008')
    await expect(page.getByRole('heading',{name:'Matched browser laboratory'})).toBeVisible()
    await expect(page.getByRole('heading',{name:'Local TLS workloads'})).toBeVisible()
    expect(network).toEqual([])
  })
}

if(report.sections.some((entry:{name:string})=>entry.name==='Container verification')){
  test('container evidence keeps remote staging blocked and reports restored private state offline',async({page})=>{
    const requests:string[]=[]
    page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url())})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Container verification',exact:true}).click()
    const cell=(name:string)=>page.getByRole('row').filter({has:page.getByRole('cell',{name,exact:true})}).getByRole('cell').last()
    await expect(cell('Remote staging')).toHaveText('Blocked')
    await expect(cell('NGINX')).toContainText('1.30.9')
    await expect(cell('Restored tables')).toHaveText('18')
    await expect(cell('Synthetic lifecycle')).toContainText('25 steps')
    await expect(page.getByRole('heading',{name:'Container resources'})).toBeVisible()
    expect(requests).toEqual([])
  })
}

if(report.sections.some((entry:{name:string})=>entry.name==='Restricted staging')){
  test('patched deployment evidence requires independent authorization',async({page})=>{
    const network:string[]=[]
    page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Restricted staging',exact:true}).click()
    const cell=(name:string)=>page.getByRole('row').filter({has:page.getByRole('cell',{name,exact:true})}).getByRole('cell').last()
    await expect(cell('Cloud authorization')).toHaveText('Blocked')
    await expect(cell('Recovery')).toContainText('39 tables')
    await expect(cell('Priority review')).toContainText('unconfirmed')
    await expect(cell('Filelock')).toContainText('4.3.0')
    await expect(page.getByRole('heading',{name:'Matched HTTP requests'})).toBeVisible()
    await expect(page.getByRole('heading',{name:'Mobile rendering'})).toBeVisible()
    expect(network).toEqual([])
  })
}
if(report.sections.some((entry:{name:string})=>entry.name==='Release review')){
  test('release review compares observed medians with reduced motion offline',async({page})=>{
    const urls:string[]=[]
    page.on('request',r=>{if(/^https?:/.test(r.url()))urls.push(r.url())})
    await page.emulateMedia({reducedMotion:'reduce'})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Release review',exact:true}).click()
    await expect(page.getByRole('heading',{name:'Home · median time'})).toBeVisible()
    const market=page.getByRole('button',{name:'Market',exact:true})
    await market.focus()
    await page.keyboard.press('Enter')
    await expect(market).toHaveAttribute('aria-pressed','true')
    await expect(page.locator('.release-view .chart')).toHaveCSS('animation-name','none')
    await expect(page.getByRole('heading',{name:'Market · median time'})).toBeVisible()
    await expect(page.getByText('External release blocked',{exact:false})).toBeVisible()
    if(process.env.KM_K6_SCREENSHOT)await page.screenshot({path:process.env.KM_K6_SCREENSHOT})
    expect(urls).toEqual([])
  })
}

if(report.sections.some((s:{name:string})=>s.name==='Resources')){
  test('resource management remains responsive and private with motion disabled',async({page})=>{
    const network:string[]=[]
    page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url())})
    await page.emulateMedia({reducedMotion:'reduce'})
    await page.goto(pageUrl)
    await page.getByRole('button',{name:'Resources',exact:true}).click()
    await expect(page.getByRole('heading',{name:'Free space by drive'})).toBeVisible()
    await expect(page.locator('.resource-highlights article')).toHaveCount(4)
    await expect(page.locator('main')).not.toContainText(/Users[\\/]|KM_DATA_GOV_API_KEY|postgresql\+/)
    if(process.env.KM_L0_CAPTURE) await page.screenshot({path:process.env.KM_L0_CAPTURE})
    await page.setViewportSize({width:390,height:844})
    const used=page.getByRole('button',{name:'Used space'})
    await used.focus()
    await page.keyboard.press('Enter')
    await expect(used).toHaveAttribute('aria-pressed','true')
    await expect(page.getByRole('heading',{name:'Used space by drive'})).toBeVisible()
    await expect(page.locator('.resources .chart')).toHaveCSS('animation-name','none')
    expect(await page.locator('.resources').evaluate(el=>el.scrollWidth<=el.clientWidth)).toBe(true)
    expect(network).toEqual([])
  })
}
