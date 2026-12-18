import '../workspace.css'
import CollectiveEntry from './CollectiveEntry'
import { useLocale } from '../locales'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { ApiError, requestJson } from '../services/request'
import { seriesKey, type Provenance, type ReplayOption } from '../types/markets'
import SourceLink from './SourceLink'
import MarketIntelligencePanel, { PricePairChart } from './MarketIntelligencePanel'
import type { OfficialPage } from '../types/markets'
import type { PlannerReference } from './sellingPlannerTypes'

import { marketCatalogue,type Entity } from '../services/marketCatalogue'
type Price = {
  observation_id: string
  variety_id: string | null
  grade: string | null
  observed_on: string
  minimum: string
  modal: string
  maximum: string
  provenance: Provenance
}
type Prices = { items: Price[]; next_offset: number | null }
type Forecast = {
  origin_date: string
  target_date: string
  predicted_modal: string
  evaluation_metrics: { n?: number; mae?: number; rmse?: number; smape?: number }
  warnings: string[]
  sources: Provenance[]
  model_version: string
}
type Filters = { commodity: string; market: string; variety: string; grade: string; start: string; end: string }
const blank: Filters = { commodity: '', market: '', variety: '', grade: '', start: '', end: '' }
const priceFormat = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 4 })
const format = (value: string | number) => priceFormat.format(Number(value))
const base = '/api/v1/'

function prices(params: URLSearchParams, signal: AbortSignal) {
  return requestJson<Prices>(base + 'markets/prices?' + params, { signal, label: 'Price archive' })
}

function priceParams(filters: Filters) {
  const params = new URLSearchParams({
    commodity_id: filters.commodity, market_id: filters.market,
    start_date: filters.start || '0001-01-01', end_date: filters.end || '9999-12-31',
  })
  if (filters.variety) params.set('variety_id', filters.variety)
  if (filters.grade.trim()) params.set('grade', filters.grade.trim())
  return params
}

function Sources({ sources }: { sources: Provenance[] }) {
  const unique = new Map(sources.map(source => [source.source_id + source.collected_at, source]))
  return <ul className="market-sources">{[...unique.values()].map(source =>
    <li key={source.source_id + source.collected_at}><SourceLink url={source.source_url}>Mandi archive source</SourceLink> · Acquired {source.collected_at.slice(0, 10)} · Historical archive</li>
  )}</ul>
}

function HistoryChart({ rows }: { rows: Price[] }) {
  const points = rows.map(row => ({ x: Date.parse(row.observed_on), y: Number(row.modal) }))
  const first = Math.min(...points.map(point => point.x))
  const last = Math.max(...points.map(point => point.x))
  const low = Math.min(...points.map(point => point.y))
  const high = Math.max(...points.map(point => point.y))
  const day = (time: number) => new Date(time).toISOString().slice(0, 10)
  return <figure className="price-chart">
    <figcaption>Modal prices by observation date <strong>₹{format(low)}–₹{format(high)} per quintal</strong></figcaption>
    <svg viewBox="0 0 620 140" role="img" aria-label={`Historical modal prices from ${day(first)} to ${day(last)}, ${format(low)} to ${format(high)} INR per quintal. See the table for exact values.`}>
      <path d="M 18 124 H 602 M 18 72 H 602 M 18 20 H 602" fill="none" stroke="#cedbd0" />
      {points.map((point, index) => <circle key={rows[index].observation_id}
        cx={first === last ? 310 : 20 + (point.x - first) * 580 / (last - first)}
        cy={low === high ? 72 : 122 - (point.y - low) * 100 / (high - low)} r="3.5" fill="currentColor" />)}
    </svg>
    <div className="chart-dates"><span>{day(first)}</span>{last !== first && <span>{day(last)}</span>}</div>
  </figure>
}

export default function MarketPanel({onPlanReference}:{onPlanReference?:(reference:PlannerReference)=>void}) {
  const [catalogue, setCatalogue] = useState<{ commodities: Entity[]; markets: Entity[]; varieties: Entity[] }>()
  const [catalogueError, setCatalogueError] = useState('')
  const [attempt, setAttempt] = useState(0)
  const [filters, setFilters] = useState(blank)
  const [history, setHistory] = useState<{ page: Prices; latest: Price | undefined; offset: number }>()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const activeSearch = useRef<AbortController | null>(null)
  useEffect(() => () => activeSearch.current?.abort(), [])

  useEffect(() => {
    const controller = new AbortController()
    setCatalogueError('')
    marketCatalogue(controller.signal).then(
      ([commodities, markets, varieties]) => setCatalogue({ commodities, markets, varieties }),
      error => { if (!controller.signal.aborted) setCatalogueError(error.message) },
    )
    return () => controller.abort()
  }, [attempt])

  function update(key: keyof Filters, value: string) {
    activeSearch.current?.abort()
    activeSearch.current = null
    setLoading(false)
    setFilters(previous => ({ ...previous, [key]: value, ...(key === 'commodity' ? { variety: '', grade: '' } : {}) }))
    setHistory(undefined)
    setError('')
  }

  async function search(offset = 0) {
    if (filters.start && filters.end && filters.start > filters.end) {
      setError('Choose an end date on or after the start date.')
      return
    }
    if (activeSearch.current) return
    const controller = new AbortController()
    activeSearch.current = controller
    const { signal } = controller
    setLoading(true)
    setError('')
    try {
      const params = priceParams(filters)
      params.set('limit', '100')
      params.set('offset', String(offset))
      const latestParams = priceParams({ ...filters, start: '', end: '' })
      latestParams.set('limit', '1')
      // Without a date filter, the API returns the latest match first on page one.
      const fetchLatest = !history && (filters.start || filters.end)
      const [page, latest] = await Promise.all([
        prices(params, signal),
        fetchLatest ? prices(latestParams, signal) : Promise.resolve(null),
      ])
      if (!signal.aborted) setHistory({ page, offset, latest: history ? history.latest : (latest ?? page).items[0] })
    } catch (error) {
      if (!signal.aborted) setError(error instanceof Error ? error.message : 'Price archive unavailable.')
    } finally {
      if (activeSearch.current === controller) {
        activeSearch.current = null
        controller.abort()
        setLoading(false)
      }
    }
  }

  const {t}=useLocale()
  const varieties = catalogue?.varieties.filter(item => item.parent_id === filters.commodity) ?? []
  const options = (items: Entity[]) => items.map(item => <option value={item.id} key={item.id}>{item.name.charAt(0).toUpperCase() + item.name.slice(1)}</option>)
  const rows = history?.page.items ?? []

  return <section id="market" className="weather-panel market-panel" aria-labelledby="history-heading">
    <div className="workspace-actions" aria-label={t('Market tasks')}>
      <button type="button" onClick={()=>document.getElementById('history-heading')?.focus()}>{t('Historical mandi prices')}</button>
      <button type="button" onClick={()=>document.getElementById('replay-heading')?.focus()}>{t('Historical forecast replay')}</button>
      <a href="#selling">{t('Compare selling options')}</a>
    </div>
    <LatestReported />
    <p className="scope-label">Historical archive · Live prices unavailable</p>
    <CollectiveEntry/>
    <h2 id="history-heading" tabIndex={-1}>{t('Price history')}</h2>
    <p>Filter by crop, mandi and observation date. Prices are shown in INR per quintal.</p>
    {!catalogue && (catalogueError ? <div role="alert" className="section-state"><p>{catalogueError}</p><button onClick={() => setAttempt(value => value + 1)}>Retry market catalogue</button></div>
      : <p role="status">Loading market catalogue…</p>)}
    {catalogue && <form onSubmit={event => { event.preventDefault(); void search() }}>
      <fieldset className="weather-form">
        <legend className="sr-only">Price archive filters</legend>
        <label>{t('Commodity')}<select required value={filters.commodity} onChange={event => update('commodity', event.target.value)}><option value="">Choose a crop</option>{options(catalogue.commodities)}</select></label>
        <label>{t('Mandi')}<select required value={filters.market} onChange={event => update('market', event.target.value)}><option value="">Choose a mandi</option>{options(catalogue.markets)}</select></label>
        <label>{t('Variety')}<select value={filters.variety} onChange={event => update('variety', event.target.value)}><option value="">All varieties</option>{options(varieties)}</select></label>
        <label>Grade code (optional)<input maxLength={120} placeholder="e.g. FAQ" value={filters.grade} onChange={event => update('grade', event.target.value)} /></label>
        <label>{t('From date')}<input type="date" value={filters.start} onChange={event => update('start', event.target.value)} /></label>
        <label>{t('To date')}<input type="date" value={filters.end} onChange={event => update('end', event.target.value)} /></label>
        <button disabled={loading}>{t(loading ? 'Loading prices…' : error ? 'Retry price search' : 'View prices')}</button>
      </fieldset>
    </form>}
    {loading && <p role="status">Checking archived observations…</p>}
    {error && <p role="alert" className="screen-error">{error}</p>}
    {!!history && <div aria-live="polite">
      {history.latest && <div className="market-highlight">
        <h3>Latest archived observation</h3>
        <p><strong>₹{format(history.latest.modal)} per quintal</strong> modal price · <time dateTime={history.latest.observed_on}>{history.latest.observed_on}</time></p>
        <p>{catalogue?.commodities.find(item => item.id === filters.commodity)?.name} · {catalogue?.markets.find(item => item.id === filters.market)?.name} · {varieties.find(item => item.id === history.latest?.variety_id)?.name ?? 'Variety unrecorded'} · Grade {history.latest.grade ?? 'unrecorded'}</p>
        <p>Latest match across the archive, regardless of the date filters.</p>
        <Sources sources={[history.latest.provenance]} />
        {onPlanReference && history.latest.variety_id && history.latest.grade && <button type="button"
          onClick={()=>onPlanReference({kind:'archive',id:history.latest!.observation_id})}>Use archived observation in selling planner</button>}
      </div>}
      {!rows.length && <p className="section-state">No archived observations match these filters.</p>}
      {!!rows.length && <>
        <HistoryChart rows={rows} />
        <div className="weather-table" role="region" aria-label="Archived price records" tabIndex={0}>
          <table><caption>Archived records · INR per quintal</caption>
            <thead><tr><th scope="col">Date</th><th scope="col">Variety</th><th scope="col">Grade</th><th scope="col">Minimum</th><th scope="col">Modal</th><th scope="col">Maximum</th>{onPlanReference && <th scope="col">Selling scenario</th>}</tr></thead>
            <tbody>{rows.map(row => <tr key={row.observation_id}><td>{row.observed_on}</td><td>{varieties.find(item => item.id === row.variety_id)?.name ?? 'Unrecorded'}</td><td>{row.grade ?? 'Unrecorded'}</td><td>{format(row.minimum)}</td><td>{format(row.modal)}</td><td>{format(row.maximum)}</td>
              {onPlanReference && <td>{row.variety_id && row.grade ? <button type="button"
                aria-label={'Use price from '+row.observed_on+' for '+row.grade+' grade'}
                onClick={()=>onPlanReference({kind:'archive',id:row.observation_id})}>Use price</button> : 'Exact series unavailable'}</td>}</tr>)}</tbody>
          </table>
        </div>
        <div className="market-pagination">
          <button type="button" disabled={loading || history.offset === 0} onClick={() => void search(history.offset - 100)}>Previous records</button>
          <span>Records {history.offset + 1}–{history.offset + rows.length}</span>
          <button type="button" disabled={loading || history.page.next_offset === null} onClick={() => { if (history.page.next_offset !== null) void search(history.page.next_offset) }}>Next records</button>
        </div>
        <Sources sources={rows.map(row => row.provenance)} />
      </>}
    </div>}
    <HistoricalReplay />
    <MarketIntelligencePanel key={filters.commodity+'/'+filters.market} crop={filters.commodity} market={filters.market} markets={catalogue?.markets ?? []}/>
  </section>
}

const freshnessLabels = {
  reported_today: 'Reported today', previously_reported: 'Previously reported', delayed: 'Delayed',
}
const officialTime = new Intl.DateTimeFormat('en-IN', {
  dateStyle: 'medium', timeStyle: 'short', timeZone: 'Asia/Kolkata',
})

function LatestReported() {
  const [query, setQuery] = useState({ offset: 0 })
  const [data, setData] = useState<OfficialPage>()
  const [message, setMessage] = useState('')
  useEffect(() => {
    const request = new AbortController()
    const { signal } = request
    setData(undefined)
    setMessage('')
    requestJson<OfficialPage>(base + 'markets/latest-reported?offset=' + query.offset, {
      signal, label: 'Latest reported mandi prices',
    }).then(result => {
      if (signal.aborted) return
      if (Array.isArray(result.items) && result.items.length) setData(result)
      else setMessage('No published official observations are available.')
    }).catch(error => {
      if (signal.aborted) return
      setMessage(error instanceof ApiError && error.status === 503
        ? 'Unavailable while the official source is under review. Provisional research prices require separate access approval.'
        : 'Official prices could not load. Check your connection and retry.')
    })
    return () => request.abort()
  }, [query])

  const choosePage = (offset: number) => {
    setData(undefined)
    setMessage('')
    setQuery({ offset })
  }
  return <section className="section-state" aria-labelledby="latest-mandi-heading">
    <h2 id="latest-mandi-heading">Latest reported mandi prices</h2>
    <p>The modal price is the most commonly reported price for that market, variety and grade. These are reported wholesale prices. Confirm actual selling rates and conditions with the market committee.</p>
    <p role="status">{message || (data ? 'Official published observations · resource units confirmed' : 'Checking for approved latest prices…')}</p>
    {message && <button type="button" onClick={() => choosePage(0)}>Retry latest prices</button>}
    {data && <>
      <div className="weather-table" role="region" aria-label="Official published price table" tabIndex={0}>
        <table>
          <caption>Latest published observation per exact official series</caption>
          <thead><tr><th scope="col">Crop and market</th><th scope="col">Variety and grade</th>
            <th scope="col">Minimum / modal / maximum</th><th scope="col">Observation and receipt</th>
            <th scope="col">Reporting status</th></tr></thead>
          <tbody>{data.items.map(item => <tr key={item.publication_id}>
            <th scope="row">{item.commodity} · {item.market.trim()}<br />{item.district}, {item.state}</th>
            <td>{item.variety} · {item.grade}</td>
            <td>{format(item.minimum)} / {format(item.modal)} / {format(item.maximum)} {item.unit === 'INR_PER_KG' ? 'INR/kg' : 'INR/quintal'}</td>
            <td><time dateTime={item.observed_on}>{item.observed_on}</time><br />
              Retrieved {officialTime.format(new Date(item.retrieved_at))} IST</td>
            <td>{freshnessLabels[item.freshness]} · {item.observation_age_days} day(s) old<br />
              {item.cadence === 'unverified' ? 'Mandi reporting schedule unverified' : 'Reviewed age threshold applied'}</td>
          </tr>)}</tbody>
        </table>
      </div>
      {[...new Map(data.items.map(row => [row.source_url, row])).values()].map(row =>
        <p key={row.source_url}>{row.attribution}. <SourceLink url={row.source_url}>Government price source</SourceLink> · <SourceLink url={row.license_url}>Government Open Data License–India</SourceLink></p>)}
      {(query.offset > 0 || data.next_offset !== null) && <div className="market-pagination">
        <button type="button" disabled={query.offset === 0} onClick={() => choosePage(Math.max(0, query.offset - 50))}>Previous official prices</button>
        <button type="button" disabled={data.next_offset === null} onClick={() => {
          if (data.next_offset !== null) choosePage(data.next_offset)
        }}>Next official prices</button>
      </div>}
    </>}
  </section>
}

function HistoricalReplay() {
  const [options, setOptions] = useState<ReplayOption[]>()
  const [catalogueError, setCatalogueError] = useState('')
  const [series, setSeries] = useState('')
  const [horizon, setHorizon] = useState('')
  const [origin, setOrigin] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState<{ forecast: Forecast; actual: Price | undefined; observationError: string }>()
  const activeReplay = useRef<AbortController | null>(null)
  useEffect(() => () => activeReplay.current?.abort(), [])
  const combinations = options?.filter(option => seriesKey(option) === series) ?? []
  const selected = combinations.find(option => String(option.horizon_days) === horizon)

  async function load() {
    setCatalogueError('')
    try {
      const data = await requestJson<{ options: ReplayOption[] }>(base + 'decisions/selling/options', { label: 'Replay catalogue' })
      setOptions(data.options)
    } catch (error) {
      setCatalogueError(error instanceof Error ? error.message : 'Replay catalogue unavailable.')
    }
  }

  useEffect(() => { void load() }, [])

  async function replay(event: FormEvent) {
    event.preventDefault()
    if (activeReplay.current || !selected?.origins.includes(origin)) return
    const controller = new AbortController()
    activeReplay.current = controller
    const { signal } = controller
    setBusy(true)
    setError('')
    setResult(undefined)
    const { commodity_id, market_id, variety_id, grade, horizon_days } = selected
    try {
      const forecast = await requestJson<Forecast>(base + 'markets/forecast', {
        body: { commodity_id, market_id, variety_id, grade, horizon_days, origin_date: origin, mode: 'historical' },
        signal, label: 'Historical replay',
      })
      const params = priceParams({ commodity: commodity_id, market: market_id, variety: variety_id ?? '', grade: '', start: forecast.target_date, end: forecast.target_date })
      if (grade !== null) params.set('grade', grade)
      params.set('limit', '1000')
      const target = await prices(params, signal).then(page => ({ actual: page.items.find(row => row.grade === grade && row.variety_id === variety_id), observationError: '' }),
        () => ({ actual: undefined, observationError: 'The archive could not be reached for the target date.' }))
      if (!signal.aborted) setResult({ forecast, ...target })
    } catch (error) {
      if (!signal.aborted) setError(error instanceof Error ? error.message : 'Historical replay unavailable.')
    } finally {
      if (!signal.aborted) {
        activeReplay.current = null
        setBusy(false)
      }
    }
  }

  return <section className="market-replay" aria-labelledby="replay-heading">
    <h2 id="replay-heading" tabIndex={-1}>Historical forecast replay</h2>
    <p>See how a saved model predicted prices for an earlier date. Choose a crop and mandi series, how many days ahead to look, and the date to start from. The model has no verified price range (prediction interval). Live forecasts are unavailable.</p>
    {catalogueError ? <div className="section-state" role="alert"><p>{catalogueError}</p><button onClick={() => void load()}>Retry replay catalogue</button></div>
      : !options ? <p role="status">Loading approved replay combinations…</p>
      : !options.length ? <p className="section-state">No approved replay combinations are available.</p>
      : <form onSubmit={replay}><fieldset className="weather-form" disabled={busy}>
        <legend className="sr-only">Approved replay inputs</legend>
        <label>Replay series<select required value={series} onChange={event => { setSeries(event.target.value); setHorizon(''); setOrigin(''); setResult(undefined); setError('') }}>
          <option value="">Choose crop, mandi, variety and grade</option>
          {[...new Map(options.map(option => [seriesKey(option), option])).entries()].map(([key, option]) =>
            <option value={key} key={key}>{option.commodity} · {option.market} · {option.variety} · {option.grade ?? 'Unrecorded grade'}</option>)}
        </select></label>
        <label>Forecast horizon<select required value={horizon} disabled={!series} onChange={event => { setHorizon(event.target.value); setOrigin(''); setResult(undefined); setError('') }}>
          <option value="">Choose days</option>{combinations.map(option => <option key={option.horizon_days} value={option.horizon_days}>{option.horizon_days} {option.horizon_days === 1 ? "day" : "days"}</option>)}
        </select></label>
        <label>Replay origin date<select required value={origin} disabled={!selected} onChange={event => { setOrigin(event.target.value); setResult(undefined); setError('') }}>
          <option value="">Choose archive date</option>{selected?.origins.map(date => <option key={date}>{date}</option>)}
        </select></label>
        <button disabled={!origin}>{busy ? 'Running historical replay…' : error ? 'Retry historical replay' : 'Run historical replay'}</button>
      </fieldset></form>}
    {selected && <p className="weather-caption">Series {selected.commodity} · {selected.market} · {selected.variety} · {selected.grade ?? "Unrecorded grade"}</p>}
    {busy && <p role="status">Checking the historical prediction and target observation…</p>}
    {error && <p role="alert" className="screen-error">{error}</p>}
    {result && <div className="market-highlight" aria-live="polite">
      <h3>Historical replay result</h3>
      <p>Origin {result.forecast.origin_date} · Target {result.forecast.target_date} · INR per quintal</p>
      <dl className="replay-metrics">
        <div><dt>Predicted modal price</dt><dd>₹{format(result.forecast.predicted_modal)}</dd></div>
        <div><dt>Recorded target modal price</dt><dd>{result.actual ? '₹' + format(result.actual.modal) : 'Unavailable'}</dd></div>
        {result.forecast.evaluation_metrics.mae != null && <div><dt>Test mean absolute error</dt><dd>₹{format(result.forecast.evaluation_metrics.mae)}</dd></div>}
        {result.forecast.evaluation_metrics.rmse != null && <div><dt>Test root mean squared error</dt><dd>₹{format(result.forecast.evaluation_metrics.rmse)}</dd></div>}
        {result.forecast.evaluation_metrics.n != null && <div><dt>Held-out test observations</dt><dd>{result.forecast.evaluation_metrics.n}</dd></div>}
      </dl>
      {result.actual && <PricePairChart first={result.actual.modal} second={result.forecast.predicted_modal}
        firstLabel="Recorded" secondLabel="Historical prediction"/>}
      {!result.actual && <p>{result.observationError || 'No actual observation matches this exact series and target date.'}</p>}
      <p className="weather-caption">Model {result.forecast.model_version}</p>
      {result.forecast.warnings.map(warning => <p key={warning}>{warning}</p>)}
      <Sources sources={[...result.forecast.sources, ...(result.actual ? [result.actual.provenance] : [])]} />
    </div>}
  </section>
}
