import '../workspace.css'
import EnvironmentEntry from './EnvironmentEntry'
import SourceLink from './SourceLink'
import { useEffect, useRef, useState } from 'react'
import { requestJson } from '../services/request'

type Point = { valid_at: string; temperature_c: number; humidity_percent: number; rainfall_mm: number; wind_kmh: number }
type Citation = { title: string; url: string }
type Signal = { rule_id: string; rule_version: string; title: string; state: string; level: string; trigger: string; explanation: string; limitation: string; guidance: string[]; citations: Citation[]; evaluation_start: string; evaluation_end: string }
type Result = { status: string; explanation: string; freshness: string; evaluated_at: string; signals: Signal[]; warnings: string[]; weather: { issued_at: string; model_issued_at: string | null; data_kind: string; location: { latitude: number; longitude: number }; provider_location: { latitude: number; longitude: number } | null; points: Point[]; sources: { source_url: string; collected_at: string; freshness: string }[] } }
type Crop = { id: string; name: string }
const displayTime = (value: string) => new Intl.DateTimeFormat('en-IN', { timeZone: 'Asia/Kolkata', dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value))
const validTime = (value: unknown) => typeof value === 'string' && Number.isFinite(Date.parse(value))

function validResult(body: Result): boolean {
  return !!body?.weather && validTime(body.evaluated_at) && validTime(body.weather.issued_at)
    && ['fresh', 'stale', 'unknown'].includes(body.freshness)
    && !!body.weather.location && Number.isFinite(body.weather.location.latitude) && Number.isFinite(body.weather.location.longitude)
    && Array.isArray(body.warnings) && Array.isArray(body.weather.sources)
    && body.weather.sources.every(s => validTime(s.collected_at))
    && Array.isArray(body.weather.points) && body.weather.points.every(p => validTime(p.valid_at) && [p.temperature_c, p.humidity_percent, p.rainfall_mm, p.wind_kmh].every(Number.isFinite))
    && Array.isArray(body.signals) && body.signals.every(s => validTime(s.evaluation_start) && validTime(s.evaluation_end) && Array.isArray(s.guidance) && Array.isArray(s.citations))
}

function Chart({ points, field, title, unit }: { points: Point[]; field: keyof Omit<Point, 'valid_at'>; title: string; unit: string }) {
  const values = points.map(p => p[field]); const min = Math.min(...values); const max = Math.max(...values)
  const path = values.map((v, i) => `${i ? 'L' : 'M'} ${10 + i * 280 / Math.max(1, values.length - 1)} ${75 - (v - min) * 60 / (max - min || 1)}`).join(' ')
  return <figure className="weather-chart"><figcaption>{title} <strong>{min.toFixed(1)}–{max.toFixed(1)} {unit}</strong></figcaption><svg viewBox="0 0 300 90" role="img" aria-label={`${title} hourly forecast, ${min.toFixed(1)} to ${max.toFixed(1)} ${unit}. Exact values in the hourly table.`}><path d={path} fill="none" stroke="currentColor" strokeWidth="2" /></svg></figure>
}

export default function WeatherPanel() {
  const [crops, setCrops] = useState<Crop[]>([]); const [crop, setCrop] = useState('')
  const [location, setLocation] = useState('pune'); const [lat, setLat] = useState('18.51957'); const [lon, setLon] = useState('73.85535')
  const [stage, setStage] = useState('unknown'); const [days, setDays] = useState('3')
  const [result, setResult] = useState<Result | null>(null); const [busy, setBusy] = useState(false); const [error, setError] = useState(''); const [metadataError, setMetadataError] = useState(false)
  const controller = useRef<AbortController | null>(null)
  const [clock, setClock] = useState(Date.now())
  useEffect(() => { const timer = window.setInterval(() => setClock(Date.now()), 30000); return () => window.clearInterval(timer) }, [])
  async function loadCrops() {
    setMetadataError(false)
    const abort = new AbortController(); const timer = window.setTimeout(() => abort.abort(), 10000)
    try {
      const body = await requestJson<{ crops: Crop[] }>('/api/v1/weather/rules', { signal: abort.signal, label: 'Crop catalogue' })
      if (!Array.isArray(body.crops) || body.crops.length !== 5) throw new Error('Invalid catalogue')
      setCrops(body.crops); setCrop(body.crops[0].id)
    } catch { setMetadataError(true) } finally { window.clearTimeout(timer) }
  }
  useEffect(() => { void loadCrops(); return () => controller.current?.abort() }, [])
  async function submit(event: React.FormEvent) {
    event.preventDefault()
    if (controller.current) return
    const abort = new AbortController(); controller.current = abort
    setBusy(true); setError(''); setResult(null)
    try {
      const body = await requestJson<Result>('/api/v1/weather/risks', {
        signal: abort.signal, timeout: 80000, label: 'Weather request',
        body: { crop_id: crop, growth_stage: stage, days: Number(days), location_name: location === 'pune' ? 'Pune' : 'User-provided coordinates', location: { latitude: Number(lat), longitude: Number(lon) } },
      })
      if (!validResult(body)) throw new Error('Unexpected weather response')
      if (controller.current === abort) { setResult(body as Result); setClock(Date.now()) }
    } catch (cause) { if (!abort.signal.aborted) setError(cause instanceof Error ? cause.message : 'Weather unavailable. Please try again.') }
    finally { if (!abort.signal.aborted) { controller.current = null; setBusy(false) } }
  }
  const aged = result ? result.freshness !== 'fresh' || !result.weather.sources.length || result.weather.sources.some(s => clock - Date.parse(s.collected_at) >= 900000 || clock < Date.parse(s.collected_at)) : false
  const future = result?.weather.points.filter(p => Date.parse(p.valid_at) >= Date.parse(result.evaluated_at)) || []
  const latest = result?.weather.points.filter(p => Date.parse(p.valid_at) <= Date.parse(result.evaluated_at)).at(-1)
  const replay=result?.warnings.some(w=>w.startsWith('Offline verification replay fixture'))
  return <section id="weather" className="weather-panel" aria-labelledby="weather-title">
    <p className="eyebrow">WEATHER AWARENESS</p><h2 id="weather-title">Weather and crop-risk indicators</h2>
    <div className="workspace-actions">
      <EnvironmentEntry/>
      <EnvironmentEntry label="Plan water" start="water"/>
    </div>
    <p>See hourly conditions predicted by the weather model. Only tomato has reviewed heat and cold rules. The indicators show temperature exposure and cannot tell you how much crop you might lose.</p>
    {metadataError && <p role="alert">Crop catalogue unavailable. <button type="button" onClick={() => void loadCrops()}>Retry crop catalogue</button></p>}
    <form onSubmit={submit}><fieldset disabled={busy} className="weather-form"><legend className="sr-only">Weather location and crop</legend>
      <label>Location<select value={location} onChange={e => { setLocation(e.target.value); setResult(null); if (e.target.value === 'pune') { setLat('18.51957'); setLon('73.85535') } }}><option value="pune">Pune, Maharashtra</option><option value="custom">Enter coordinates</option></select></label>
      <label>Latitude<input required type="number" step="any" min="-90" max="90" value={lat} readOnly={location === 'pune'} onChange={e => { setLat(e.target.value); setResult(null) }} /></label>
      <label>Longitude<input required type="number" step="any" min="-180" max="180" value={lon} readOnly={location === 'pune'} onChange={e => { setLon(e.target.value); setResult(null) }} /></label>
      <label>Weather crop<select required value={crop} onChange={e => { setCrop(e.target.value); setResult(null) }}><option value="" disabled>Choose crop</option>{crops.map(c => <option value={c.id} key={c.id}>{c.name}{c.name === 'Tomato' ? ' · 2 reviewed rules' : ' · forecast only'}</option>)}</select></label>
      <label>Growth stage<select value={stage} onChange={e => { setStage(e.target.value); setResult(null) }}><option value="unknown">Unknown</option><option value="seedling">Seedling</option><option value="vegetative">Vegetative</option><option value="flowering">Flowering</option><option value="fruiting">Fruiting</option></select></label>
      <label>Forecast period<select value={days} onChange={e => { setDays(e.target.value); setResult(null) }}>{[1, 3, 7].map(d => <option value={d} key={d}>{d} provider calendar day{d > 1 ? 's' : ''}</option>)}</select></label>
      <button type="submit" disabled={busy || !crop}>{busy ? 'Fetching weather…' : error ? 'Retry weather' : 'Check weather'}</button>
    </fieldset></form>
    <p className="weather-caption">Pune coordinates: Open-Meteo geocoding. Custom coordinates are supplied by you. Times below use Asia/Kolkata (IST); the requested horizon follows the provider’s UTC calendar.</p>
    {busy && <p role="status">Loading weather and evaluating reviewed rules…</p>}
    {error && <p role="alert">Weather unavailable: {error}</p>}
    {result && <div aria-live="polite">
      <div className="weather-summary">{replay ? <><h3>Practice weather · Pune · 19 November 2026</h3><p>Offline replay with shifted chart times. These example values are from Pune regardless of the location entered. Live conditions are unavailable. Model issue time unavailable.</p></> : <><h3>☀ Forecast for {result.weather.location.latitude}, {result.weather.location.longitude}</h3><p>Retrieved {displayTime(result.weather.issued_at)} IST · {aged ? 'Stale or unknown freshness — refresh before use' : 'Fresh retrieval'} · Model issue time unavailable.</p><p>Provider grid: {result.weather.provider_location ? `${result.weather.provider_location.latitude}, ${result.weather.provider_location.longitude}` : 'Unavailable'} · {result.weather.data_kind}</p>
        {latest ? <p>Latest available hourly model value ({displayTime(latest.valid_at)} IST): {latest.temperature_c} °C · {latest.humidity_percent}% humidity · {latest.rainfall_mm} mm preceding-hour precipitation · {latest.wind_kmh} km/h wind. This is not a station observation.</p> : <p>Current weather observation unavailable. Future model forecasts are shown below.</p>}</>}
      </div>
      <h3>{replay ? 'Hourly practice values' : 'Short-term hourly forecast'}</h3><p className="weather-caption">Charts share the chronological hourly axis. Precipitation includes rain and snow water equivalent for the preceding hour; chart values are not cumulative. Exact timestamps and units are in the table.</p>
      {future.length > 0 ? <><div className="weather-charts"><Chart points={future} field="temperature_c" title="Temperature" unit="°C" /><Chart points={future} field="humidity_percent" title="Humidity" unit="%" /><Chart points={future} field="rainfall_mm" title="Precipitation" unit="mm" /><Chart points={future} field="wind_kmh" title="Wind at 10 m" unit="km/h" /></div><p className="weather-caption">{displayTime(future[0].valid_at)} – {displayTime(future.at(-1)!.valid_at)} IST</p><details><summary>Hourly forecast values</summary><div className="weather-table" role="region" aria-label="Hourly forecast table" tabIndex={0}><table><thead><tr><th>Time (IST)</th><th>°C</th><th>Humidity %</th><th>Precipitation mm</th><th>Wind km/h</th></tr></thead><tbody>{future.map(p => <tr key={p.valid_at}><td>{displayTime(p.valid_at)}</td><td>{p.temperature_c}</td><td>{p.humidity_percent}</td><td>{p.rainfall_mm}</td><td>{p.wind_kmh}</td></tr>)}</tbody></table></div></details></> : <p>No future forecast values available.</p>}
      <h3>Explainable crop indicators</h3><p>{result.explanation}</p>
      {aged && <p role="status">Current alerts unavailable. Weather is stale or freshness is unknown; fetch again.</p>}
      <div className="weather-risks">{result.signals.map(signal => <div className="weather-risk" key={signal.rule_id}><h4>{signal.title}</h4><strong>{aged || signal.state === 'insufficient_data' ? 'Insufficient data' : signal.state === 'triggered' ? 'Moderate exposure' : 'Low · threshold not crossed'}</strong><p>{aged ? 'Refresh weather before using this indicator.' : signal.explanation}</p><p>{signal.trigger}</p><p>{displayTime(signal.evaluation_start)} – {displayTime(signal.evaluation_end)} IST</p>{!aged && signal.state === 'triggered' && signal.guidance.map(text => <p key={text}>{text}</p>)}<p className="weather-caption">{signal.limitation} Rule {signal.rule_id} v{signal.rule_version}.</p>{signal.citations.map(c => <p key={c.url}><SourceLink url={c.url}>{c.title}</SourceLink></p>)}</div>)}</div>
      <p>Low means no threshold crossing in complete data; moderate means an exposure threshold was crossed. Neither label guarantees crop safety or damage. Missing growth stage prevents evaluation of the tomato heat rule.</p>
      {result.warnings.map(warning => <p className="weather-caption" key={warning}>{warning}</p>)}<p className="weather-caption">Weather: <a href="https://open-meteo.com/">Open-Meteo</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Free API for non-commercial use. Agricultural source publication dates unavailable; reviewed 18 November 2026.</p>
    </div>}
  </section>
}
