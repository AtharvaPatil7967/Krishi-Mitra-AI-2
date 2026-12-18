import '../workspace.css'
import { useLocale } from '../locales'
import SourceLink from './SourceLink'
import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { ApiError, requestJson } from '../services/request'
import { seriesKey, type OfficialPage, type OfficialPrice, type ReplayOption as Option } from '../types/markets'
import type { PlannerReference } from './sellingPlannerTypes'

const SellingPlanner = lazy(() => import('./SellingPlanner'))

type Scenario = {
  quantity_quintals: string; price_inr_per_quintal: string; gross_inr: string
  transport_inr: string; storage_inr: string; other_inr: string; net_inr: string
}
type Result = {
  origin_date: string; target_date: string; now: Scenario; later: Scenario
  difference_inr: string; higher_estimated_proceeds: 'now' | 'later' | 'equal'
  break_even_future_price: string | null; assumptions: string[]; warnings: string[]
  sensitivity: { price_change_percent: number; future_price: string; later_net_inr: string; difference_inr: string }[]
  observation: { observed_on: string; provenance: { source_url: string; freshness: string } } | null
  forecast: { model_version: string; evaluation_id: string; forecast_id: string; evaluation_metrics: { mae?: number } } | null
}

const integerFormat = new Intl.NumberFormat('en-IN')
function money(value: string) {
  const [whole, fractional = ''] = value.replace(/^-/, '').split('.')
  const digits = fractional.padEnd(3, '0')
  let paise = BigInt(whole) * 100n + BigInt(digits.slice(0, 2))
  if (digits[2] >= '5') paise++
  return `${value.startsWith('-') && paise !== 0n ? '−' : ''}₹${integerFormat.format(paise / 100n)}.${String(paise % 100n).padStart(2, '0')}`
}

async function api<T>(path: string, signal: AbortSignal, body?: unknown): Promise<T> {
  try {
    return await requestJson<T>('/api/v1/decisions/selling' + path, { signal, body, label: 'Selling simulator' })
  } catch (error) {
    if (!(error instanceof ApiError) || !error.fields.length) throw error
    const fieldNames: Record<string, string> = {
      quantity: 'Quantity', price_now: 'Assumed price now', price_later: 'Assumed future price',
      storage_loss_percent: 'Storage loss', storage_days: 'Storage duration', assumed_now_date: 'Assumed sale date',
    }
    throw new Error('Check ' + error.fields.map(field => fieldNames[field.split('.').at(-1) ?? ''] ?? 'the costs and scenario inputs').join(', ') + '.')
  }
}

function quantityText(value: string) {
  const [whole, fraction = ''] = value.split('.')
  const meaningful = fraction.replace(/0+$/, '')
  return meaningful ? whole + '.' + meaningful : whole
}

function ScenarioCard({ title, scenario, date }: { title: string; scenario: Scenario; date: string }) {
  return <section className="selling-card">
    <h4>{title}</h4><p>{date} · {quantityText(scenario.quantity_quintals)} quintals</p>
    <dl>
      <div><dt>Price per quintal</dt><dd>{money(scenario.price_inr_per_quintal)}</dd></div>
      <div><dt>Gross Revenue</dt><dd>{money(scenario.gross_inr)}</dd></div>
      <div><dt>Transport Costs</dt><dd>{money(scenario.transport_inr)}</dd></div>
      <div><dt>Storage Costs</dt><dd>{money(scenario.storage_inr)}</dd></div>
      <div><dt>Other Costs</dt><dd>{money(scenario.other_inr)}</dd></div>
      <div className="selling-net"><dt>Estimated Net Proceeds</dt><dd>{money(scenario.net_inr)}</dd></div>
    </dl>
  </section>
}

export default function SellingPanel({plannerReference,clearPlannerReference}:{plannerReference?:PlannerReference;clearPlannerReference?:()=>void}) {
  const {t}=useLocale()
  const [plannerOpen,setPlannerOpen] = useState(false)
  const [mode, setMode] = useState<'manual' | 'historical'>('manual')
  const [catalog, setCatalog] = useState<Option[]>([])
  const [series, setSeries] = useState('')
  const [horizon, setHorizon] = useState('')
  const [catalogError, setCatalogError] = useState('')
  const [catalogBusy, setCatalogBusy] = useState(false)
  const [result, setResult] = useState<Result | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const request = useRef<AbortController | null>(null)
  const listing = useRef<AbortController | null>(null)
  const references = useRef<AbortController | null>(null)
  const form = useRef<HTMLFormElement>(null)
  const [officialPage, setOfficialPage] = useState<OfficialPage>()
  const [referenceOffset, setReferenceOffset] = useState(0)
  const [referenceID, setReferenceID] = useState('')
  const [referenceStatus, setReferenceStatus] = useState('')
  const [referenceBusy, setReferenceBusy] = useState(false)
  const [applied, setApplied] = useState<OfficialPrice>()
  const reference = officialPage?.items.find(item => item.publication_id === referenceID)
  useEffect(() => () => {
    request.current?.abort()
    listing.current?.abort()
    references.current?.abort()
  }, [])


  const uniqueSeries = [...new Map(catalog.map(option => [seriesKey(option), option])).values()]
  const horizons = catalog.filter(option => seriesKey(option) === series)
  const selected = horizons.find(option => String(option.horizon_days) === horizon)

  async function loadReferences(offset = 0) {
    references.current?.abort()
    const controller = new AbortController()
    references.current = controller
    setReferenceBusy(true)
    setReferenceStatus('')
    setReferenceID('')
    setOfficialPage(undefined)
    try {
      const page = await requestJson<OfficialPage>(
        '/api/v1/markets/latest-reported?offset=' + offset,
        { signal: controller.signal, label: 'Published mandi prices' },
      )
      if (controller.signal.aborted) return
      const items = page.items.filter(item => item.unit === 'INR_PER_QUINTAL')
      setOfficialPage({ ...page, items })
      setReferenceOffset(offset)
      if (!items.length) setReferenceStatus('No published per-quintal references on this page.')
    } catch (cause) {
      if (controller.signal.aborted) return
      setReferenceStatus(cause instanceof ApiError && cause.status === 503
        ? 'Published price references are unavailable. Enter your own current price.'
        : cause instanceof Error ? cause.message : 'Price references could not load.')
    } finally {
      if (references.current === controller && !controller.signal.aborted) setReferenceBusy(false)
    }
  }

  function applyReference() {
    const fields = form.current?.elements
    if (!fields || !reference || reference.unit !== 'INR_PER_QUINTAL') return
    const price = fields.namedItem('price_now')
    const commodity = fields.namedItem('commodity')
    const market = fields.namedItem('market')
    if (!(price instanceof HTMLInputElement && commodity instanceof HTMLInputElement && market instanceof HTMLInputElement)) return
    price.value = reference.modal
    commodity.value = reference.commodity
    market.value = reference.market
    setApplied(reference)
    setResult(null)
    setError('')
  }

  async function loadCatalog() {
    listing.current?.abort()
    const controller = new AbortController()
    listing.current = controller
    setCatalogBusy(true)
    setCatalogError('')
    const timer = window.setTimeout(() => controller.abort(), 15000)
    try {
      const { options } = await api<{ options: Option[] }>('/options', controller.signal)
      setCatalog(options)
      setSeries('')
      setHorizon('')
      if (!options.length) setCatalogError('No historical replay combinations are available.')
    } catch (cause) {
      if (listing.current === controller) setCatalogError(controller.signal.aborted
        ? 'Replay options timed out.' : cause instanceof Error ? cause.message : 'Replay options unavailable.')
    } finally {
      window.clearTimeout(timer)
      if (listing.current === controller) setCatalogBusy(false)
    }
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (request.current) return
    const fields = new FormData(event.currentTarget)
    const cost = (scenario: string) => ({
      transport_inr: fields.get(`transport_${scenario}`),
      other_inr: fields.get(`other_${scenario}`),
    })
    const common = {
      mode, quantity: fields.get('quantity'), quantity_unit: fields.get('quantity_unit'),
      storage_days: Number(mode === 'manual' ? fields.get('storage_days') : horizon),
      price_unit: 'INR_PER_QUINTAL', storage_inr: fields.get('storage_inr'),
      storage_loss_percent: fields.get('storage_loss_percent'), now_costs: cost('now'), later_costs: cost('later'),
    }
    if (mode === 'historical' && !selected) return
    const body = mode === 'manual' ? {
      ...common, commodity: fields.get('commodity'), market: fields.get('market'),
      assumed_now_date: fields.get('assumed_now_date'),
      price_now: fields.get('price_now'), price_later: fields.get('price_later'),
    } : {
      ...common, commodity_id: selected?.commodity_id, market_id: selected?.market_id,
      variety_id: selected?.variety_id, grade: selected?.grade, origin_date: fields.get('origin_date'),
    }
    const controller = new AbortController()
    request.current = controller
    const timer = window.setTimeout(() => controller.abort(), 20000)
    setBusy(true)
    setResult(null)
    setError('')
    try {
      const comparison = await api<Result>('', controller.signal, body)
      if (!controller.signal.aborted) setResult(comparison)
    } catch (cause) {
      setError(controller.signal.aborted ? 'Comparison timed out. Try again.'
        : cause instanceof Error ? cause.message : 'Comparison unavailable.')
    } finally {
      window.clearTimeout(timer)
      if (request.current === controller) { request.current = null; setBusy(false) }
    }
  }

  const numberInput = (name: string, label: string, min = '0', step = '0.0001', max?: string) =>
    <label>{label}<input name={name} type="number" required min={min} step={step} max={max} /></label>

  return <section id="selling" className="weather-panel selling-panel" aria-labelledby="selling-title">
    <h2 id="selling-title">{t('Smart Selling Simulator')}</h2>
    <p>Compare what you might take home after transport, storage and loss. Enter all amounts, using 0 for any cost you don’t expect to pay. A quintal is 100 kilograms. In Manual What-If, you can enter both prices or choose a published reference for the assumed current price.</p>
    <button type="button" onClick={()=>setPlannerOpen(true)}>Open multi-mandi selling planner</button>
    {(plannerOpen||plannerReference) && <Suspense fallback={<p role="status">Loading selling planner…</p>}>
      <SellingPlanner reference={plannerReference} close={()=>{setPlannerOpen(false);clearPlannerReference?.()}}/>
    </Suspense>}
    <form ref={form} onSubmit={submit} onChange={event => {
      setResult(null)
      setError('')
      const field = event.target
      if (field instanceof HTMLInputElement && ['commodity', 'market', 'price_now'].includes(field.name)) {
        setApplied(undefined)
      }
    }}>
      <fieldset disabled={busy} className="weather-form">
        <legend className="sr-only">Selling assumptions</legend>
        <label>Comparison mode<select value={mode} onChange={event => {
          const next = event.target.value as typeof mode
          setMode(next)
          setApplied(undefined)
          if (next === 'historical' && !catalog.length && !catalogBusy) void loadCatalog()
        }}>
          <option value="manual">Manual What-If</option>
          <option value="historical">Historical Replay</option>
        </select></label>
        {mode === 'manual' ? <>
          <label>Produce<input name="commodity" required maxLength={100} /></label>
          <label>Mandi or market<input name="market" required maxLength={100} /></label>
          <label>Assumed sale date<input name="assumed_now_date" type="date" required /></label>
          {numberInput('price_now', 'Assumed price now (INR/quintal)')}
          <div className="selling-reference">
            <button type="button" disabled={referenceBusy} onClick={() => void loadReferences()}>
              {referenceBusy ? 'Loading published references…' : 'Find published price references'}
            </button>
            {referenceStatus && <p role="status">{referenceStatus}</p>}
            {officialPage?.items.length ? <>
              <label>Resource-confirmed price reference<select value={referenceID}
                onChange={event => setReferenceID(event.target.value)}>
                <option value="">Choose a published observation</option>
                {officialPage.items.map(item => <option key={item.publication_id} value={item.publication_id}>
                  {item.commodity} · {item.market} · {item.district}, {item.state} · {item.variety}, {item.grade} · {item.observed_on}
                </option>)}
              </select></label>
              {reference && <>
                <p>{money(reference.modal)} per quintal on {reference.observed_on} · {reference.observation_age_days} day(s) old.
                  {' '}<SourceLink url={reference.source_url}>Government price source</SourceLink></p>
                <button type="button" onClick={applyReference}>Use as my current price assumption</button>
              </>}
            </> : null}
            {officialPage && referenceOffset > 0 && <button type="button" onClick={() => void loadReferences(referenceOffset - 50)}>Previous references</button>}
            {officialPage?.next_offset != null && <button type="button"
              onClick={() => void loadReferences(officialPage.next_offset ?? 0)}>Next references</button>}
            {applied && <p role="status">Using the modal price for {applied.commodity} at {applied.market},
              {' '}{applied.variety}, {applied.grade}, observed {applied.observed_on}, as your current price assumption.</p>}
          </div>
          {numberInput('price_later', 'Assumed future price (INR/quintal)')}
          {numberInput('storage_days', 'Storage duration (days)', '1', '1', '365')}
        </> : <>
          <label>Commodity, mandi and variety<select required value={series} onChange={event => {
            setSeries(event.target.value); setHorizon('')
          }} disabled={catalogBusy || !catalog.length}>
            <option value="">Select a series</option>
            {uniqueSeries.map(option => <option key={seriesKey(option)} value={seriesKey(option)}>
              {option.commodity} · {option.market} · {option.variety} · {option.grade}
            </option>)}
          </select></label>
          <label>Replay horizon (days)<select required value={horizon} disabled={!series}
            onChange={event => setHorizon(event.target.value)}>
            <option value="">Select a horizon</option>
            {horizons.map(option => <option key={option.horizon_days}>{option.horizon_days}</option>)}
          </select></label>
          <label>Historical origin date<select name="origin_date" key={series + horizon} required disabled={!selected}>
            <option value="">Select an origin</option>
            {selected?.origins.map(day => <option key={day}>{day}</option>)}
          </select></label>
        </>}
        {numberInput('quantity', 'Quantity', '0.0001')}
        <label>Quantity unit<select name="quantity_unit"><option value="quintal">Quintals</option><option value="kg">Kilograms</option></select></label>
        {numberInput('transport_now', 'Sell Now transport (INR total)')}
        {numberInput('transport_later', 'Sell Later transport (INR total)')}
        {numberInput('storage_inr', 'Storage Costs (INR total)')}
        {numberInput('storage_loss_percent', 'Storage loss (%)', '0', '0.0001', '100')}
        {numberInput('other_now', 'Sell Now other costs (INR total)')}
        {numberInput('other_later', 'Sell Later other costs (INR total)')}
        <button type="submit" disabled={busy || (mode === 'historical' && !selected)}>
          {busy ? 'Comparing…' : error ? 'Retry comparison' : 'Compare proceeds'}
        </button>
      </fieldset>
    </form>
    <p className="weather-caption">Enter 0 for any cost you expect to be zero. Use the same produce and market for both scenarios.</p>
    {mode === 'historical' && catalogBusy && <p role="status">Loading replay options…</p>}
    {mode === 'historical' && catalogError && <p role="alert">{catalogError} <button onClick={() => void loadCatalog()}>Retry replay options</button></p>}
    {busy && <p role="status">Calculating estimated proceeds…</p>}
    {error && <p role="alert">{error}</p>}
    {result && <div className="selling-result" aria-live="polite">
      <h3>{result.forecast ? 'Historical Replay' : 'Hypothetical Scenario'}</h3>
      <p>{result.forecast ? 'Prices come from an archived mandi observation and a held-out forecast.' : 'Both prices and the starting date are your assumptions.'}</p>
      <div className="selling-cards">
        <ScenarioCard title="Sell Now" scenario={result.now} date={result.origin_date} />
        <ScenarioCard title="Sell Later" scenario={result.later} date={result.target_date} />
      </div>
      <div className="selling-card selling-summary">
        <p><strong>Difference (later minus now)</strong> {money(result.difference_inr)}</p>
        <p>{result.higher_estimated_proceeds === 'equal' ? 'Both scenarios have equal estimated proceeds.'
          : `Sell ${result.higher_estimated_proceeds === 'now' ? 'Now' : 'Later'} has higher estimated proceeds under these assumptions.`}</p>
        <p><strong>Break-Even Price</strong> {result.break_even_future_price === null
          ? 'Unavailable with zero remaining quantity' : `${money(result.break_even_future_price)} per quintal`}</p>
      </div>
      {result.observation && result.forecast && <p>
        <SourceLink url={result.observation.provenance.source_url}>Archived mandi source</SourceLink> · Observation {result.observation.observed_on}
        {' · '}Freshness {result.observation.provenance.freshness} · Model {result.forecast.model_version}
        {result.forecast.evaluation_metrics.mae != null && ` · Held-out MAE ₹${result.forecast.evaluation_metrics.mae.toFixed(2)}/quintal`}
      </p>}
      <h4>Future price sensitivity</h4>
      <div className="weather-table" tabIndex={0} role="region" aria-label="Future price sensitivity">
        <table><thead><tr><th scope="col">Price change</th><th scope="col">Price per quintal</th>
          <th scope="col">Sell Later net</th><th scope="col">Difference</th></tr></thead>
          <tbody>{result.sensitivity.map(point => <tr key={point.price_change_percent}>
            <th scope="row">{point.price_change_percent > 0 ? '+' : ''}{point.price_change_percent}%</th>
            <td>{money(point.future_price)}</td><td>{money(point.later_net_inr)}</td><td>{money(point.difference_inr)}</td>
          </tr>)}</tbody>
        </table>
      </div>
      <ul className="selling-notes">{[...result.assumptions, ...result.warnings].map(note => <li key={note}>{note}</li>)}</ul>
    </div>}
  </section>
}

