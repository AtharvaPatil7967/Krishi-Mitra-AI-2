import { useEffect, useState, type FormEvent } from 'react'
import { requestJson } from '../services/request'
import type { Provenance } from '../types/markets'
import SourceLink from './SourceLink'
import './MarketIntelligencePanel.css'

type Market = { id: string; name: string }
type Series = {
  commodity_id: string; market_id: string; variety_id: string; grade: string; variety: string
  first_date: string; last_date: string; record_count: number; available_replay_days: number[]
}
type Page = { items: Series[]; next_offset: number | null }
type Outlook = {
  status: 'unavailable'; issue_date: string; target_date: string; horizon_days: number
  last_archive_date: string; archive_age_days: number; message: string
}
type MarketPrice = { modal: string; provenance: Provenance }
type Comparison = { first: MarketPrice | null; second: MarketPrice | null; second_minus_first_modal: string | null }

const prefix = '/api/v1/markets/'
const days = [1, 3, 7, 14, 28]
const money = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 })
const message = (error: unknown) => error instanceof Error ? error.message : 'This request could not be completed.'

function useArchiveSeries(crop: string, market: string) {
  const [list, setList] = useState<Series[]>()
  const [failure, setFailure] = useState('')
  const [attempt, setAttempt] = useState(0)
  useEffect(() => {
    if (!crop || !market) return
    const controller = new AbortController()
    async function load() {
      setList(undefined)
      setFailure('')
      const params = new URLSearchParams({ commodity_id: crop, market_id: market, limit: '100' })
      const items: Series[] = []
      let offset: number | null = 0
      try {
        while (offset !== null) {
          params.set('offset',String(offset))
          const page: Page = await requestJson(prefix+'archive-series?'+params, { signal: controller.signal, label: 'Exact archive series' })
          items.push(...page.items)
          offset = page.next_offset
        }
        if (!controller.signal.aborted) setList(items)
      } catch (error) { if (!controller.signal.aborted) setFailure(message(error)) }
    }
    void load()
    return () => controller.abort()
  },[crop,market,attempt])
  return {list,failure,retry:()=>setAttempt(value=>value+1)}
}

function SeriesPicker({ items, index, onSelect }: { items: Series[]; index: string; onSelect: (index: string)=>void }) {
  return <label>Exact archive series<select value={index} required onChange={event=>onSelect(event.target.value)}>
    <option value="">Choose variety and grade</option>
    {items.map((row,i)=><option key={row.variety_id+'/'+row.grade} value={i}>{row.variety} · {row.grade}</option>)}
  </select></label>
}

function PriceOutlook({ items }: { items: Series[] }) {
  const [index,setIndex]=useState('')
  const [mode,setMode]=useState<'days'|'date'>('days')
  const [horizon,setHorizon]=useState('7')
  const [target,setTarget]=useState('')
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [result,setResult]=useState<Outlook>()
  const row = index !== '' ? items[Number(index)] : undefined

  async function check(event:FormEvent) {
    event.preventDefault()
    if (!row || busy) return
    setBusy(true); setResult(undefined); setError('')
    try {
      const {commodity_id,market_id,variety_id,grade}=row
      setResult(await requestJson<Outlook>(prefix+'outlook',{body:{commodity_id,market_id,variety_id,grade,
        ...(mode==='days'?{horizon_days:Number(horizon)}:{target_date:target})},label:'Price outlook'}))
    } catch(error) {setError(message(error))}
    finally {setBusy(false)}
  }
  return <section aria-labelledby="price-outlook-heading">
    <h2 id="price-outlook-heading">Price outlook</h2>
    <p>Check availability for your selected series. Future prices require prospective evaluation.</p>
    <form onSubmit={event=>void check(event)}><fieldset className="weather-form" disabled={busy}>
      <legend className="sr-only">Price outlook inputs</legend>
      <SeriesPicker items={items} index={index} onSelect={value=>{setIndex(value);setResult(undefined);setError('')}}/>
      <label>Outlook date entry<select value={mode} onChange={event=>{setMode(event.target.value as 'days'|'date');setResult(undefined);setError('')}}>
        <option value="days">Number of calendar days</option><option value="date">Exact target date</option>
      </select></label>
      {mode==='days'?<label>Days ahead<select value={horizon} onChange={event=>{setHorizon(event.target.value);setResult(undefined)}}>
        {days.map(day=><option key={day} value={day}>{day}</option>)}
      </select></label>:<label>Outlook target date<input required type="date" value={target} onChange={event=>{setTarget(event.target.value);setResult(undefined)}}/></label>}
      <button disabled={!row}>{busy?'Checking outlook…':'Check outlook availability'}</button>
    </fieldset></form>
    {row && <p>Archive dates <time>{row.first_date}</time> to <time>{row.last_date}</time> · {row.record_count} records.
      {' '}Historical replay horizons {row.available_replay_days.length?row.available_replay_days.join(', ')+' days':'unavailable for this series'}.</p>}
    {busy && <p className="market-intel-loading" role="status">Checking the requested date…</p>}
    {error && <p role="alert">{error}</p>}
    {result && <div className="market-intel-update" role="status">
      <p><strong>Future forecast unavailable.</strong> {result.message}</p>
      <p>India issue date {result.issue_date} · Target {result.target_date} · {result.horizon_days} calendar days</p>
      <p>Last archived observation {result.last_archive_date} · {result.archive_age_days} days before issue</p>
    </div>}
    <details><summary>Outlook limitations</summary><p>Approved historical replay shows a saved prediction for an earlier date. The private model study and interval results are for research review.</p></details>
  </section>
}

export function PricePairChart({ first,second,firstLabel,secondLabel }: { first:string; second:string; firstLabel:string; secondLabel:string }) {
  const maximum=Math.max(Number(first),Number(second),1)
  return <figure className="price-chart market-intel-update">
    <figcaption>{firstLabel} {money.format(Number(first))} · {secondLabel} {money.format(Number(second))} per quintal</figcaption>
    <svg viewBox="0 0 420 85" role="img" aria-label={firstLabel+' solid bar and '+secondLabel+' outlined bar. Values are in the caption.'}>
      <rect x="5" y="8" height="22" width={400*Number(first)/maximum} fill="#336348"/>
      <rect x="5" y="47" height="22" width={400*Number(second)/maximum} fill="none" stroke="#80502a" strokeWidth="2"/>
    </svg>
  </figure>
}

function MarketComparison({ items,market,markets }: { items: Series[]; market:string; markets:Market[] }) {
  const [index,setIndex]=useState('')
  const [second,setSecond]=useState('')
  const [day,setDay]=useState('')
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [result,setResult]=useState<Comparison>()
  const row=index!==''?items[Number(index)]:undefined
  const firstName=markets.find(item=>item.id===market)?.name??'Selected market'
  const secondName=markets.find(item=>item.id===second)?.name??'Second market'

  async function compare(event:FormEvent) {
    event.preventDefault()
    if (!row || busy) return
    setResult(undefined);setError('');setBusy(true)
    try {
      const query=new URLSearchParams({commodity_id:row.commodity_id,variety_id:row.variety_id,grade:row.grade,
        first_market_id:market,second_market_id:second,observation_date:day})
      setResult(await requestJson<Comparison>(prefix+'archive-comparison?'+query,{label:'Archived market comparison'}))
    } catch(error) {setError(message(error))}
    finally {setBusy(false)}
  }

  return <section aria-labelledby="archive-comparison-heading">
    <h2 id="archive-comparison-heading">Market comparison</h2>
    <p>Compare archived modal prices for the same date, crop, variety and grade. First market {firstName}.</p>
    <form onSubmit={event=>void compare(event)}><fieldset className="weather-form" disabled={busy}>
      <legend className="sr-only">Archived market comparison inputs</legend>
      <SeriesPicker items={items} index={index} onSelect={value=>{setIndex(value);setResult(undefined)}}/>
      <label>Second market<select required value={second} onChange={event=>{setSecond(event.target.value);setResult(undefined)}}>
        <option value="">Choose another market</option>
        {markets.filter(item=>item.id!==market).map(item=><option value={item.id} key={item.id}>{item.name}</option>)}
      </select></label>
      <label>Comparison observation date<input type="date" value={day} required onChange={event=>{setDay(event.target.value);setResult(undefined)}}/></label>
      <button disabled={!row}>Compare archived prices</button>
    </fieldset></form>
    {busy && <p className="market-intel-loading" role="status">Looking up both exact observations…</p>}
    {error && <p role="alert">{error}</p>}
    {result && <div className="market-intel-update" aria-live="polite">
      <p>Archived comparison for {day} · {row?.variety} · Grade {row?.grade}</p>
      {result.first && result.second && <PricePairChart first={result.first.modal} second={result.second.modal} firstLabel={firstName} secondLabel={secondName}/>}
      <ul>{([[firstName,result.first],[secondName,result.second]] as const).map(([name,value])=><li key={name}>
        <strong>{name}</strong> {value?<>
          {money.format(Number(value.modal))} per quintal · <SourceLink url={value.provenance.source_url}>Archive source</SourceLink>
          {' '}· Acquired {value.provenance.collected_at.slice(0,10)}
        </>:'No matching observation'}
      </li>)}</ul>
      {result.second_minus_first_modal!==null && <p>Second market minus first {money.format(Number(result.second_minus_first_modal))} per quintal</p>}
    </div>}
  </section>
}

export default function MarketIntelligencePanel({crop,market,markets}:{crop:string;market:string;markets:Market[]}) {
  const {list,failure,retry}=useArchiveSeries(crop,market)
  return <div className="market-intelligence">
    {!crop||!market?<p>Select a crop and mandi above to check the price outlook or compare their archive with another market.</p>
      : failure?<div role="alert"><p>{failure}</p><button onClick={retry}>Retry exact archive series</button></div>
      : !list?<p role="status" className="market-intel-loading">Loading exact archive series…</p>
      : list.length ? <><PriceOutlook items={list}/><MarketComparison items={list} market={market} markets={markets}/></>
      : <p>No archived series with recorded variety and grade match the selected market.</p>}
    <section aria-labelledby="market-profitability-heading">
      <h2 id="market-profitability-heading">Profitability scenarios</h2>
      <p>Use your own price assumptions. Open a crop cycle to check how remaining stock and costs affect break-even.</p>
      <ul><li><a href="#farm">Open My Farm finances</a></li><li><a href="#selling">Compare manual selling scenarios</a></li></ul>
    </section>
  </div>
}
