import { useEffect,useRef,useState } from 'react'
import { requestJson } from '../services/request'
import type { OfficialPage } from '../types/markets'
import { money } from './financeForms'
import type { CandidateDraft } from './cultivationTypes'
import { PriceSource } from './SellingPlannerResults'
import type { Quote } from './sellingPlannerTypes'

type Entry={id:string;name:string;parent_id:string|null}
type Page<T>={items:T[]}
type Observation={observation_id:string;observed_on:string;variety_id:string|null;grade:string|null;modal:string}

export default function CultivationPrice({row,change}:{row:CandidateDraft;change:(values:Partial<CandidateDraft>)=>void}) {
  const [mode,setMode]=useState<'archive'|'published'>()
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [catalog,setCatalog]=useState<{crop:string;markets:Entry[];varieties:Entry[]}>()
  const [market,setMarket]=useState('')
  const [variety,setVariety]=useState('')
  const [grade,setGrade]=useState('')
  const [observed,setObserved]=useState('')
  const [archive,setArchive]=useState<Observation[]>()
  const [published,setPublished]=useState<OfficialPage['items']>()
  const active=useRef<AbortController|undefined>(undefined)
  useEffect(()=>()=>active.current?.abort(),[])
  async function run(action:(signal:AbortSignal)=>Promise<void>) {
    if(active.current) return
    const ctl=new AbortController()
    active.current=ctl
    setBusy(true);setError('')
    try { await action(ctl.signal) }
    catch(error) {if(!ctl.signal.aborted) setError(error instanceof Error?error.message:'Price reference unavailable.')}
    finally {active.current=undefined;if(!ctl.signal.aborted)setBusy(false)}
  }
  async function start(kind:'archive'|'published') {
    setMode(kind)
    if(kind==='archive') {
      await run(async signal=>{
        const [crops,markets,varieties]=await Promise.all(['commodities','markets','varieties'].map(resource=>
          requestJson<Page<Entry>>('/api/v1/'+resource+'?limit=100',{signal,label:'Mandi catalogue'})))
        const crop=crops.items.find(item=>item.name.toLowerCase()===row.crop)
        if(!crop) throw new Error('No archive catalogue entry for this crop.')
        if(!signal.aborted) setCatalog({crop:crop.id,markets:markets.items,varieties:varieties.items.filter(item=>item.parent_id===crop.id)})
      })
    } else {
      await run(async signal=>{
        const data=await requestJson<OfficialPage>('/api/v1/markets/latest-reported?limit=50',{signal,label:'Published mandi prices'})
        if(!signal.aborted) setPublished(data.items.filter(item=>item.commodity.toLowerCase()===row.crop))
      })
    }
  }
  async function browse() {
    if(!catalog) return
    await run(async signal=>{
      const query=new URLSearchParams({market_id:market,commodity_id:catalog.crop,limit:'25',start_date:observed||'1900-01-01',end_date:observed||'2100-12-31'})
      if(variety)query.set('variety_id',variety)
      if(grade.trim())query.set('grade',grade.trim())
      const data=await requestJson<Page<Observation>>('/api/v1/markets/prices?'+query,{signal,label:'Archive observations'})
      if(!signal.aborted) setArchive(data.items.filter(item=>item.variety_id&&item.grade))
    })
  }
  async function choose(kind:'archive'|'published',id:string) {
    await run(async signal=>{
      const query=new URLSearchParams({kind,reference_id:id})
      const quote=await requestJson<Quote>('/api/v1/decisions/selling-planner/reference?'+query,{signal,label:'Price reference'})
      if(quote.produce.commodity.toLowerCase()!==row.crop) throw new Error('Choose a price for the selected crop.')
      if(!signal.aborted) change({quote,variety:quote.produce.variety??'',grade:quote.produce.grade??'',confirmed:false})
    })
  }
  return <div className="cultivation-reference">
    {row.quote?<><PriceSource quote={row.quote}/>
      <label><input type="checkbox" checked={row.confirmed} required onChange={event=>change({confirmed:event.target.checked})}/>
        Confirm this recorded price as a what-if assumption</label>
      <button type="button" onClick={()=>change({quote:undefined,confirmed:false})}>Use a manual estimate instead</button>
    </>:<details><summary>Choose an observed mandi price</summary>
      <button type="button" disabled={busy} onClick={()=>void start('archive')}>Find archived prices</button>
      <button type="button" disabled={busy} onClick={()=>void start('published')}>Find published official prices</button>
      {mode==='archive'&&catalog&&<>
        <label>Archive mandi<select value={market} disabled={busy} onChange={event=>{setMarket(event.target.value);setArchive(undefined)}}>
          <option value="">Select a mandi</option>
          {catalog.markets.map(item=><option key={item.id} value={item.id}>{item.name}</option>)}
        </select></label>
        <div className="cultivation-fields">
          <label>Archive variety (optional)<select value={variety} disabled={busy} onChange={event=>{setVariety(event.target.value);setArchive(undefined)}}>
            <option value="">All varieties</option>
            {catalog.varieties.map(item=><option key={item.id} value={item.id}>{item.name}</option>)}
          </select></label>
          <label>Archive grade (optional)<input maxLength={100} value={grade} disabled={busy}
            onChange={event=>{setGrade(event.target.value);setArchive(undefined)}}/></label>
          <label>Archive observation date (optional)<input type="date" value={observed} disabled={busy}
            onChange={event=>{setObserved(event.target.value);setArchive(undefined)}}/></label>
        </div>
        <button type="button" disabled={busy||!market} onClick={()=>void browse()}>Load exact archived prices</button>
        {archive&&(archive.length?<ul>{archive.map(item=><li key={item.observation_id}>
          <button type="button" disabled={busy} onClick={()=>void choose('archive',item.observation_id)}>
            {item.observed_on} · {catalog.varieties.find(variety=>variety.id===item.variety_id)?.name??'Recorded variety'}
            {' · '}{item.grade} · {money(item.modal)} per quintal
          </button></li>)}</ul>:<p>No eligible exact observations in the returned archive page.</p>)}
      </>}
      {mode==='published'&&published&&(published.length?<ul>{published.map(item=><li key={item.publication_id}>
        <button type="button" disabled={busy} onClick={()=>void choose('published',item.publication_id)}>
          {item.market} · {item.variety} · {item.grade} · {item.observed_on}
        </button></li>)}</ul>:<p>No eligible published official observations for this crop in the current list.</p>)}
      {busy&&<p role="status">Loading reviewed price references…</p>}{error&&<p role="alert">{error}</p>}
    </details>}
  </div>
}
