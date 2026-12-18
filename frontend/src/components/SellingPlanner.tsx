import CollectiveEntry from './CollectiveEntry'
import { useEffect,useRef,useState,type FormEvent } from 'react'
import { requestJson } from '../services/request'
import { kilos,money,today } from './financeForms'
import SellingPlannerResults,{ PriceSource } from './SellingPlannerResults'
import { feeLabels,newOption,optionPayload,storageFees,type Context,type OptionDraft,type PlannerFarm,
  type PlannerReference,type PlannerResult,type Quote } from './sellingPlannerTypes'
import './SellingPlanner.css'
import FarmReviewHandoff from './FarmReviewHandoff'
import type { ReviewDraft } from '../services/farmReview'

const publicPath='/api/v1/decisions/selling-planner'
const errorText=(error:unknown)=>error instanceof Error?error.message:'Planner request unavailable.'
const selectedPrice=(reference:PlannerReference,signal?:AbortSignal)=>
  requestJson<Quote>(publicPath+'/reference?'+new URLSearchParams({kind:reference.kind,reference_id:reference.id}),
    {signal,label:'Price reference'})

function Numeric({label,value,onChange,optional=false,whole=false,max,min='0'}:{
  label:string;value:string;onChange:(value:string)=>void;optional?:boolean;whole?:boolean;max?:string;min?:string
}) {
  return <label><span>{label}</span><input type="number" min={min} max={max} step={whole?'1':'any'}
    required={!optional} value={value} onChange={event=>onChange(event.target.value)}/></label>
}
type PublishedList={items:{publication_id:string;market:string;commodity:string;variety:string;grade:string;modal:string;unit:string;observed_on:string}[]}

function Destination({row,index,change,remove}:{row:OptionDraft;index:number;change:(row:OptionDraft)=>void;remove?:()=>void}) {
  const [lookup,setLookup]=useState('')
  const [failure,setFailure]=useState('')
  const [pending,setPending]=useState(false)
  const [published,setPublished]=useState<PublishedList['items']>()
  const controller=useRef<AbortController|undefined>(undefined)
  useEffect(()=>()=>controller.current?.abort(),[])
  function put(key:keyof OptionDraft,value:OptionDraft[keyof OptionDraft]) {
    change({...row,[key]:value})
  }
  async function resolve(reference:PlannerReference) {
    if(controller.current) return
    const control=new AbortController()
    controller.current=control
    setPending(true);setFailure('')
    try {
      const quote=await selectedPrice(reference,control.signal)
      if(!control.signal.aborted) change({...row,label:row.label||quote.market,quote,confirmed:false,days:'0'})
    } catch(error) {
      if(!control.signal.aborted) setFailure(errorText(error))
    } finally {
      controller.current=undefined
      if(!control.signal.aborted) setPending(false)
    }
  }
  async function findPublished() {
    if(controller.current) return
    const control=new AbortController()
    controller.current=control
    setPending(true);setFailure('')
    try {
      const data=await requestJson<PublishedList>('/api/v1/markets/latest-reported?limit=50',{signal:control.signal,label:'Published price references'})
      if(!control.signal.aborted) setPublished(data.items)
    } catch(error) {
      if(!control.signal.aborted) setFailure(errorText(error))
    } finally {
      controller.current=undefined
      if(!control.signal.aborted) setPending(false)
    }
  }
  return <fieldset className="planner-option">
    <legend>Destination {index+1}</legend>
    <div className="weather-form">
      <label><span>Option name</span><input maxLength={100} required value={row.label} onChange={event=>put('label',event.target.value)}/></label>
      {!row.quote && <>
        <label><span>Market or manual destination</span><input maxLength={100} required value={row.destination}
          onChange={event=>put('destination',event.target.value)}/></label>
        <Numeric label="Assumed selling price (₹)" value={row.value} onChange={value=>put('value',value)}/>
        <label><span>Price is per</span><select value={row.unit} onChange={event=>put('unit',event.target.value)}>
          <option value="INR_PER_QUINTAL">Quintal</option><option value="INR_PER_KG">Kilogram</option>
        </select></label>
      </>}
      <Numeric label="Days before selling" whole min="0" max={row.quote?'0':'90'} value={row.days} onChange={value=>put('days',value)}/>
      <Numeric label="Buyer pays after (days from sale)" whole max="120" value={row.payment} onChange={value=>put('payment',value)}/>
      <Numeric label="Distance (km, optional)" optional value={row.distance} onChange={value=>put('distance',value)}/>
      <Numeric label="Market total limit (kg, optional)" optional value={row.marketLimit} onChange={value=>put('marketLimit',value)}/>
      <Numeric label="Trip capacity (kg, optional)" optional value={row.tripLimit} onChange={value=>put('tripLimit',value)}/>
      {Number(row.days)>0 && <Numeric label="Expected storage loss (%)" max="100" value={row.loss} onChange={value=>put('loss',value)}/>}
    </div>
    {row.quote?<div className="planner-reference">
      <PriceSource quote={row.quote}/>
      <label><input type="checkbox" required checked={row.confirmed} onChange={event=>put('confirmed',event.target.checked)}/>
        Use this recorded price as a scenario assumption</label>
      <button type="button" onClick={()=>change({...row,quote:undefined,confirmed:false})}>Enter a manual price instead</button>
    </div>:<details>
      <summary>Choose a recorded price reference</summary>
      <p>Use archive records from the Mandi prices workspace, or look up an exact observation ID.</p>
      <label>Archived observation ID<input value={lookup} maxLength={36} onChange={event=>setLookup(event.target.value)}/></label>
      <button type="button" disabled={pending||!lookup.trim()} onClick={()=>void resolve({kind:'archive',id:lookup.trim()})}>Look up archived observation</button>
      <button type="button" disabled={pending} onClick={()=>void findPublished()}>Find published planner prices</button>
      {pending && <p role="status">Checking eligible price references…</p>}
      {failure && <p role="alert">{failure}</p>}
      {published && (published.length?<ul>{published.map(item=><li key={item.publication_id}>
        <button type="button" onClick={()=>void resolve({kind:'published',id:item.publication_id})}>
          {item.market} · {item.commodity} · {item.variety} · {item.grade} · {money(item.modal)} {item.unit} · {item.observed_on}
        </button></li>)}</ul>:<p>No eligible published price references are available.</p>)}
    </details>}
    <details><summary>Transport, fees and storage costs</summary>
      <div className="weather-form">{Object.entries(feeLabels).filter(([key])=>Number(row.days)>0||!storageFees.has(key)).map(([key,label])=>
        <Numeric key={key} label={label+(key==='commission_pct'?' (%)':' (₹)')}
          max={key==='commission_pct'?'100':undefined} value={row.costs[key]}
          onChange={value=>change({...row,costs:{...row.costs,[key]:value}})}/>)}</div>
    </details>
    {remove && <button type="button" onClick={remove}>Remove destination {index+1}</button>}
  </fieldset>
}

const heading=['Choose your produce','Enter markets and selling costs','Set storage and cash limits','Review the allocation']
const sensitivityFields=[
  ['lower_price_pct','Lower price (%)','10'],['higher_price_pct','Higher price (%)','10'],
  ['transport_increase_pct','Higher transport (%)','10'],['storage_increase_pct','Higher storage (%)','10'],
  ['additional_loss_points','Extra loss (percentage points)','5'],['additional_payment_days','Extra days until payment','7'],
] as const

export default function SellingPlanner({farm,reference,close}:{
  farm?:PlannerFarm;reference?:PlannerReference;close:()=>void
}) {
  const dialog=useRef<HTMLDialogElement>(null)
  const title=useRef<HTMLHeadingElement>(null)
  const active=useRef<AbortController|undefined>(undefined)
  const counter=useRef(2)
  const [setup,setSetup]=useState({produce:'',variety:'',grade:'',date:today(),quantity:'',unit:'kg',lot:'10',prior:''})
  const [options,setOptions]=useState([newOption(1)])
  const [limits,setLimits]=useState({retain:'0',capacity:'0',maxDays:'0',transport:'',cash:'',deadline:'0'})
  const [risk,setRisk]=useState<Record<string,string>>(Object.fromEntries(sensitivityFields.map(([key,_,value])=>[key,value])))
  const [context,setContext]=useState<Context>()
  const [step,setStep]=useState(0)
  const [result,setResult]=useState<PlannerResult>()
  const [reviewDraft,setReviewDraft]=useState<ReviewDraft>()
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [initialError,setInitialError]=useState('')
  const [retry,setRetry]=useState(0)
  const farmPath=farm?'/api/v1/farm/cycles/'+farm.cycleId+'/selling-planner':undefined

  useEffect(()=>{
    const node=dialog.current
    if(node && !node.open) node.showModal()
    return ()=>active.current?.abort()
  },[])
  useEffect(()=>{title.current?.focus()},[step])
  useEffect(()=>{
    if(!farmPath&&!reference) return
    const control=new AbortController()
    setInitialError('')
    if(farmPath&&farm) {
      const query=new URLSearchParams({farm_id:farm.farmId,plot_id:farm.plotId})
      void requestJson<Context>(farmPath+'?'+query,{credentials:'include',signal:control.signal,label:'Owned crop-cycle inventory'})
        .then(view=>{
          if(control.signal.aborted) return
          setContext(view)
          setSetup(value=>({...value,produce:view.crop,variety:view.variety??'',quantity:view.available_kg}))
        }).catch(cause=>{if(!control.signal.aborted)setInitialError(errorText(cause))})
    } else if(reference) {
      void selectedPrice(reference,control.signal).then(quote=>{
        if(control.signal.aborted) return
        setOptions([{...newOption(1),label:quote.market,quote}])
        setSetup(value=>({...value,produce:quote.produce.commodity,variety:quote.produce.variety??'',grade:quote.produce.grade??''}))
      }).catch(cause=>{if(!control.signal.aborted)setInitialError(errorText(cause))})
    }
    return ()=>control.abort()
  },[farmPath,farm?.farmId,farm?.plotId,reference?.id,reference?.kind,retry])

  function setting<K extends keyof typeof setup>(key:K,value:string) {
    setSetup(old=>({...old,[key]:value}))
  }
  function limit<K extends keyof typeof limits>(key:K,value:string) {
    setLimits(old=>({...old,[key]:value}))
  }
  async function advance(event:FormEvent) {
    event.preventDefault()
    if(step<2) {setStep(step+1);return}
    if(active.current) return
    const control=new AbortController()
    active.current=control
    setBusy(true);setError('');setResult(undefined)
    const base={
      produce:{commodity:setup.produce,variety:setup.variety||null,grade:setup.grade||null},
      plan_date:setup.date,lot_kg:setup.lot,destinations:options.map(optionPayload),
      limits:{minimum_retained_kg:limits.retain,storage_capacity_kg:limits.capacity,max_storage_days:Number(limits.maxDays),
        daily_transport_capacity_kg:limits.transport||null,required_cash_inr:limits.cash||null,cash_deadline_days:Number(limits.deadline)},
      sensitivity:{...risk,additional_payment_days:Number(risk.additional_payment_days)},
    }
    const body=farm?{...base,farm_id:farm.farmId,plot_id:farm.plotId,included_inventory_kg:setup.quantity||null}:
      {...base,quantity:setup.quantity,quantity_unit:setup.unit,prior_crop_cost_inr:setup.prior||null}
    try {
      const value=await requestJson<PlannerResult>(farmPath??publicPath,{body,signal:control.signal,label:'Selling plan',
        ...(farmPath?{credentials:'include',headers:{'X-KM-Farm':'1'}}:{})})
      if(!control.signal.aborted) {setResult(value);setReviewDraft({selling:farm?{...base,included_inventory_kg:setup.quantity||null}:body});setStep(3)}
    } catch(cause) {if(!control.signal.aborted) setError(errorText(cause))}
    finally {
      active.current=undefined
      if(!control.signal.aborted) setBusy(false)
    }
  }

  return <dialog ref={dialog} className="selling-planner" aria-labelledby="planner-title" onClose={close}>
    <header className="planner-header"><h2 id="planner-title">Multi-mandi selling planner</h2>
      <button type="button" onClick={()=>dialog.current?.close()}>Close selling planner</button></header>
    <CollectiveEntry/>
    <p>Explore a what-if sale using prices and costs you provide. Check the zero-valued costs and loss assumptions before comparing. Results stay unsaved.</p>
    <ol className="farm-steps" aria-label="Selling planner steps">{heading.map((label,index)=><li key={label}
      aria-current={step===index?'step':undefined}>{label}</li>)}</ol>
    <div className="planner-arrive" key={step}>
      <h3 ref={title} tabIndex={-1}>{heading[step]}</h3>
      {initialError && <p role="alert">{initialError} <button type="button" onClick={()=>setRetry(value=>value+1)}>Retry reference or inventory</button></p>}
      {farm&&!context&&!initialError && <p className="planner-loading" role="status">Loading owned produce and recorded finances…</p>}
      {context && <details><summary>Recorded farm context</summary>
        <p>{context.farm_name} · {context.plot_name} · {context.crop} · Available {kilos(context.available_kg)}.</p>
        <p>Harvested {kilos(context.harvested_kg)} · Saleable harvest {kilos(context.saleable_harvest_kg)} · Sold {kilos(context.sold_kg)}.</p>
        <p>Cultivation costs {money(context.cultivation_expenses_inr)} · Selling costs {money(context.selling_expenses_inr)}
          {' '}· Recorded sales {money(context.recorded_sales_inr)} · Received {money(context.received_payments_inr)}.</p>
        <p>Outstanding payments {money(context.outstanding_inr)} · Remaining budget {money(context.remaining_budget_inr)}
          {' '}· Allocated budget {money(context.allocated_budget_inr)} · Unrecovered costs {money(context.unrecovered_inr)}.</p>
        <p>These balances reflect the records available when you open the planner.</p>
      </details>}
      {context && !Number(context.available_kg) && <p role="status">No recorded stock is available to plan. You can review the farm context above.</p>}
      {step<3 && (!farm||(context&&Number(context.available_kg)>0)) && <form onSubmit={event=>void advance(event)}>
        <fieldset disabled={busy} className={step===1?'planner-destinations':'weather-form'}>
          <legend className="sr-only">{heading[step]}</legend>
          {step===0 && <>
            <label>Planner crop<input required maxLength={100} readOnly={!!context} value={setup.produce} onChange={event=>setting('produce',event.target.value)}/></label>
            <label>Planner variety (optional)<input maxLength={100} readOnly={!!context?.variety} value={setup.variety} onChange={event=>setting('variety',event.target.value)}/></label>
            <label>Planner grade (optional)<input maxLength={100} value={setup.grade} onChange={event=>setting('grade',event.target.value)}/></label>
            <label>Planning date<input type="date" required value={setup.date} onChange={event=>setting('date',event.target.value)}/></label>
            <Numeric label={context?'Recorded stock to include (kg)':'Available produce quantity'} min="0.000001" value={setup.quantity} onChange={value=>setting('quantity',value)}/>
            {!context && <label>Available produce unit<select value={setup.unit} onChange={event=>setting('unit',event.target.value)}>
              <option value="kg">Kilogram</option><option value="quintal">Quintal</option>
            </select></label>}
            <Numeric label="Lot size (kg)" min="0.000001" value={setup.lot} onChange={value=>setting('lot',value)}/>
            <p>The planner can split up to 40 lots. Any smaller remainder stays on hand.</p>
            {!context && <Numeric label="Prior crop costs (optional ₹)" optional value={setup.prior} onChange={value=>setting('prior',value)}/>}
          </>}
          {step===1 && <>
            {options.map((row,index)=><Destination key={row.id} row={row} index={index}
              change={next=>setOptions(value=>value.map(item=>item.id===row.id?next:item))}
              remove={options.length>1?()=>setOptions(value=>value.filter(item=>item.id!==row.id)):undefined}/>)}
            {options.length<6 && <button type="button" onClick={()=>{const id=counter.current++;setOptions(value=>[...value,newOption(id)])}}>Add another destination</button>}
          </>}
          {step===2 && <>
            <Numeric label="Minimum stock to retain (kg)" value={limits.retain} onChange={value=>limit('retain',value)}/>
            <Numeric label="Shared storage capacity (kg)" value={limits.capacity} onChange={value=>limit('capacity',value)}/>
            <Numeric label="Maximum days in storage" whole max="90" value={limits.maxDays} onChange={value=>limit('maxDays',value)}/>
            <Numeric label="Shared daily transport capacity (optional kg)" optional value={limits.transport} onChange={value=>limit('transport',value)}/>
            <Numeric label="Minimum net cash needed (optional ₹)" optional value={limits.cash} onChange={value=>limit('cash',value)}/>
            <Numeric label="Cash needed after (days from planning date)" whole max="120" value={limits.deadline} onChange={value=>limit('deadline',value)}/>
            <details open className="planner-sensitivity"><summary>Changes to test on the same allocation</summary>
              <div className="weather-form">{sensitivityFields.map(([key,label])=><Numeric key={key} label={label}
                whole={key==='additional_payment_days'} max={key==='additional_payment_days'?'60':'100'}
                value={risk[key]} onChange={value=>setRisk(old=>({...old,[key]:value}))}/>)}</div>
            </details>
          </>}
        </fieldset>
        <div className="planner-actions">
          {step>0 && <button type="button" disabled={busy} onClick={()=>setStep(value=>value-1)}>Previous planner step</button>}
          <button type="submit" disabled={busy}>{busy?'Comparing allocations…':step===2?'Compare allocations':'Next planner step'}</button>
        </div>
      </form>}
      {busy && <p role="status" className="planner-loading">Checking lots and cash deadlines…</p>}
      {error && <p role="alert">{error}</p>}
      {step===3&&result && <>
        <button type="button" onClick={()=>setStep(2)}>Edit planner assumptions</button>
        <SellingPlannerResults result={result}/>
        {reviewDraft&&<FarmReviewHandoff draft={reviewDraft} scope={farm?{
          selection:{farm_id:farm.farmId,cycle_id:farm.cycleId},plot_id:farm.plotId,title:'Selected crop cycle',
        }:undefined}/>}
      </>}
    </div>
  </dialog>
}
