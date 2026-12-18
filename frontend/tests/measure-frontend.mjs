// Run against two saved Vite dist builds with the same Edge installation.
import { createServer } from 'node:http'
import { readFile, readdir } from 'node:fs/promises'
import { join, resolve } from 'node:path'
import { gzipSync } from 'node:zlib'
import { chromium } from '@playwright/test'

const directory = resolve(process.argv[2] ?? 'frontend/dist')
const compress = process.argv.includes('--gzip')
const pin = process.env.KM_K5B_SPKI
if (pin && !/^[A-Za-z0-9+/]{43}=$/.test(pin)) throw Error('Invalid local certificate pin')
const assets = new Map()
for (const name of await readdir(join(directory, 'assets'))) {
  assets.set('/assets/' + name, await readFile(join(directory, 'assets', name)))
}
const index = await readFile(join(directory, 'index.html'))
const server = createServer((req, res) => {
  const asset = assets.get(req.url)
  if (req.url === '/') res.writeHead(200, {'Content-Type': 'text/html'}).end(index)
  else if (asset) {
    const gzip = compress && /\bgzip\b/.test(req.headers['accept-encoding'] || '')
    res.writeHead(200, {'Content-Type': req.url.endsWith('.js') ? 'text/javascript' : 'text/css',
      ...(gzip ? {'Content-Encoding':'gzip','Vary':'Accept-Encoding'} : {})}).end(gzip ? gzipSync(asset,{level:6}) : asset)
  }
  else res.writeHead(404).end()
})
await new Promise((ready, fail) => server.once('error', fail).listen(0, '127.0.0.1', ready))
let browser
try {
  browser = await chromium.launch({ channel: 'msedge', args: pin ? ['--ignore-certificate-errors-spki-list='+pin] : [], proxy: { server: 'http://127.0.0.1:1', bypass:'127.0.0.1,localhost' } })
  const samples = []
  for (let i = 0; i < 5; i++) {
    const context = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block' })
    try {
      const page = await context.newPage()
      const network = await context.newCDPSession(page)
      await network.send('Network.enable')
      await network.send('Performance.enable')
      await network.send('Network.emulateNetworkConditions', {
        offline: false, latency: 150, downloadThroughput: 100_000, uploadThroughput: 25_000,
      })
      await network.send('Emulation.setCPUThrottlingRate', { rate: 4 })
      await page.addInitScript(() => {
        window.lab = { lcp: 0, shifts: [] }
        new PerformanceObserver(list => {
          window.lab.lcp = list.getEntries().at(-1).startTime
          window.lab.element = list.getEntries().at(-1).element?.tagName
        }).observe({ type: 'largest-contentful-paint', buffered: true })
        new PerformanceObserver(list => {
          window.lab.shifts.push(...list.getEntries().filter(entry => !entry.hadRecentInput).map(entry => [entry.startTime, entry.value]))
        }).observe({ type: 'layout-shift', buffered: true })
      })
      // Synthetic data used solely to time the same browser rendering paths.
      const fixture = {
        '/api/v1/farm/overview': null,
        '/health': { status: 'ok', application: 'Krishi Mitra AI', version: 'lab' },
        '/api/v1/commodities': { items: [{ id: 'tomato', name: 'Tomato' }], next_offset: null },
        '/api/v1/markets': { items: [{ id: 'pune', name: 'Pune' }], next_offset: null },
        '/api/v1/varieties': { items: [], next_offset: null },
        '/api/v1/decisions/selling/options': { options: [] },
        '/api/v1/markets/prices': {
          items: [{ observation_id: 'lab', observed_on: '2024-10-01', modal: '100', minimum: '99', maximum: '101', grade: 'Lab fixture',
            provenance: { source_id: 'lab', source_url: 'https://example.org', collected_at: '2024-10-02' } }],
          next_offset: null,
        },
      }
      const requested = []
      page.on('request', request => requested.push(new URL(request.url()).pathname))
      await page.route(url => Object.hasOwn(fixture, url.pathname), async route => {
        const pathname = new URL(route.request().url()).pathname
        await new Promise(resolveDelay => setTimeout(resolveDelay, pathname.endsWith('/prices') ? 750 : 150))
        await route.fulfill({ status:fixture[pathname]===null?401:200, json: fixture[pathname], headers: { 'Access-Control-Allow-Origin': '*' } })
      })
      const navStart = performance.now()
      const delivered = []
      page.on('response', res => {
        if (pin && new URL(res.url()).pathname.startsWith('/assets/')) delivered.push([res.status(),res.headers()['content-encoding']])
      })
      await page.goto(pin ? 'https://127.0.0.1:18443/' : 'http://127.0.0.1:' + server.address().port + '/')
      await page.getByText('Backend connected', { exact: true }).waitFor()
      const overviewMs = performance.now() - navStart
      // Bound the initial observation window before the first input.
      await page.waitForTimeout(500)
      const initialRequests = requested.length
      const startingAssets=new Set(requested.filter(pathname=>assets.has(pathname)))
      const bytes=paths=>[...new Set(paths)].reduce((total,pathname)=>total+(assets.get(pathname)?.length??0),0)
      const { lcp, shifts, element } = await page.evaluate(() => window.lab)
      let cls = 0
      let windowStart = 0, lastShift = 0, windowScore = 0
      for (const [time, value] of shifts) {
        if (time - lastShift > 1000 || time - windowStart > 5000) {
          windowStart = time
          windowScore = 0
        }
        windowScore += value
        cls = Math.max(cls, windowScore)
        lastShift = time
      }
      const routeStart = performance.now()
      const waterfall=[]
      page.on('requestfinished',req=>waterfall.push([new URL(req.url()).pathname,Math.round(performance.now()-routeStart)]))
      const primary=page.getByRole('navigation',{name:'Main navigation'}).getByRole('link',{name:'Market',exact:true})
      if(await primary.isVisible()) await primary.click()
      else await page.getByLabel('Go to').selectOption('market')
      await page.getByRole('combobox', { name: 'Commodity', exact: true }).selectOption({ label: 'Tomato' })
      await page.getByRole('combobox', { name: 'Mandi', exact: true }).selectOption({ label: 'Pune' })
      const marketReadyMs = performance.now() - routeStart
      const chartStart = performance.now()
      await page.getByRole('button', { name: 'View prices' }).click()
      await page.getByRole('img', { name: /Historical modal prices/ }).waitFor()
      const metrics=(await network.send('Performance.getMetrics')).metrics
      if (pin && (!delivered.length || delivered.some(([code,enc])=>code!==200 || enc!=='gzip'))) throw Error('Gateway delivery check failed')
      samples.push({
        waterfall, element, overviewMs: Math.round(overviewMs), lcpMs: Math.round(lcp), cls, initialRequests,
        marketReadyMs: Math.round(marketReadyMs), chartMs: Math.round(performance.now() - chartStart),
        priceRequests: requested.filter(path => path.endsWith('/prices')).length,
        totalRequests: requested.length,
        initialAssetBytes:bytes([...startingAssets]),
        marketAssetBytes:bytes(requested.filter(pathname=>!startingAssets.has(pathname))),
        rendererTaskMs:Math.round((metrics.find(metric=>metric.name==='TaskDuration')?.value??0)*1000),
        browserHeapBytes:(await network.send('Runtime.getHeapUsage')).usedSize,
      })
      if(i===0 && process.env.KM_K6_CAPTURE) await page.screenshot({path:process.env.KM_K6_CAPTURE})
      const transport = page.getByRole('button',{name:'Shared transport',exact:true})
      if(await transport.count()){
        const started=performance.now()
        await transport.click()
        await page.getByRole('heading',{name:'Compare shared delivery'}).waitFor()
        samples.at(-1).transportMs=Math.round(performance.now()-started)
      }
    } finally {
      await context.close()
    }
  }
  console.log(JSON.stringify({
    browser: browser.version(), compression:compress, gateway:pin?'nginx-https':'native',
    assets: Object.fromEntries([...assets].map(([name, buffer]) => [name.split('/').at(-1), {
      bytes: buffer.length, gzip: gzipSync(buffer, { level: 9 }).length,
    }])),
    samples,
  }, null, 2))
} finally {
  await browser?.close()
  server.close()
}
