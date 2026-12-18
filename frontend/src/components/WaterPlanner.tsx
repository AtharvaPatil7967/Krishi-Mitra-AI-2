import { useLocale } from '../locales'
import { useState,type FormEvent } from 'react'
import { requestJson } from '../services/request'
import { Metric,money,number } from './financeForms'
import { Choice,Numeric } from './CultivationFields'
import { areaUnits,cropLabels,methods,ownedHeaders,stageLabels,units,type Scope,type Water } from './environmentTypes'

type Draft={id:number;title:string;et:string;kc:string;rain:string;effective:string;prior:string;efficiency:string;
  available:string;unit:string;days:string;cost:string;electric:string;fuel:string;labour:string;other:string;
  initial:string;capacity:string;dailyRain:string;dailyApplied:string}
const draft=(id:number):Draft=>({id,title:'Scenario '+id,et:'',kc:'',rain:'',effective:'',prior:'',efficiency:'',
  available:'',unit:'litre',days:'1',cost:'',electric:'',fuel:'',labour:'',other:'',initial:'',capacity:'',dailyRain:'',dailyApplied:''})
const optional=(x:string)=>x||null
const volume=(x:string,u:string)=>x?{amount:x,unit:u}:null
const quantity=(x:string|null,unit:string)=>x===null?'Unavailable':number(x)+' '+unit
const statusText:Record<string,string>={fits:'Fits entered limit',exceeds:'Exceeds entered limit',insufficient_information:'More information needed'}
const costFields={cost:'Water cost per m³',electric:'Electricity',fuel:'Fuel',labour:'Labour',other:'Other costs'}
type Job=(label:string,action:(signal:AbortSignal)=>Promise<void>)=>void
export default function WaterPlanner({scope,run,busy,allowHandoff}:{scope?:Scope;run:Job;busy:boolean;
  allowHandoff:(inputs:unknown)=>void}) {
  const {t}=useLocale()
  const [crop,setCrop]=useState(scope?.crop??'tomato')
  const [stage,setStage]=useState(scope?.stage??'unknown')
  const [area,setArea]=useState('')
  const [areaUnit,setAreaUnit]=useState('ha')
  const [method,setMethod]=useState('')
  const [budget,setBudget]=useState('')
  const [budgetSource,setBudgetSource]=useState('manual')
  const [drafts,setDrafts]=useState([draft(1)])
  const [next,setNext]=useState(2)
  const [handoff,setHandoff]=useState<unknown>()
  const [result,setResult]=useState<Water>()
  function edit(id:number,key:keyof Draft,value:string) {
    setDrafts(rows=>rows.map(row=>row.id===id?{...row,[key]:value}:row))
  }
  function submit(event:FormEvent) {
    event.preventDefault()
    setResult(undefined);setHandoff(undefined)
    const payload={crop,stage,area:area?{amount:area,unit:areaUnit}:null,method:optional(method),
      budget_inr:budgetSource==='manual'?optional(budget):null,
      scenarios:drafts.map(row=>{
        const bucket=row.initial&&row.capacity
        const costComplete=Object.keys(costFields).every(key=>row[key as keyof Draft]!=='')
        return {
          label:row.title,days:Number(row.days),reference_et_mm_per_day:optional(row.et),coefficient:optional(row.kc),
          rainfall_mm:optional(row.rain),effective_rain_mm:bucket?null:optional(row.effective),
          net_irrigation_already_applied:bucket?null:volume(row.prior,'litre'),
          efficiency_percent:optional(row.efficiency),available_water:volume(row.available,row.unit),
          costs:costComplete?{per_m3_inr:row.cost,electricity_inr:row.electric,fuel_inr:row.fuel,labour_inr:row.labour,other_inr:row.other}:null,
          bucket:bucket?{initial_water_mm:row.initial,capacity_mm:row.capacity,
            daily_credits:Array.from({length:Number(row.days)},()=>({effective_rain_mm:optional(row.dailyRain),net_irrigation_mm:optional(row.dailyApplied)}))}:null,
        }
      })}
    run('Calculating water requirements',async signal=>{
      const body=scope?{...payload,selection:{farm_id:scope.farm_id,plot_id:scope.plot_id,cycle_id:scope.cycle_id},budget_source:budgetSource}:payload
      const endpoint=scope?'/api/v1/farm/environment/irrigation/plan':'/api/v1/environment/irrigation/plan'
      const data=await requestJson<Water>(endpoint,{body,signal,label:'Water estimate',
        ...(scope?{credentials:'include',headers:ownedHeaders}:{})})
      setResult(data)
      setHandoff(body)
    })
  }
  return <>
    <h3>{t('Water planner')}</h3><p>Research estimates use your assumptions. ET₀ is the daily reference water loss. Leave unknown values blank.</p>
    <form onSubmit={submit}><fieldset disabled={busy} className="env-unframed"><legend className="sr-only">Water scenario inputs</legend>
      <div className="env-fields">
        <Choice label="Water plan crop" value={crop} options={cropLabels} change={setCrop} disabled={!!scope}/>
        <Choice label="Reported crop stage" value={stage} options={stageLabels} change={setStage} disabled={!!scope}/>
        <Numeric label={scope?'Lower area to model (optional)':'Area to model'} value={area} change={setArea} min="0.000001"/>
        <Choice label="Land unit" value={areaUnit} options={areaUnits} change={setAreaUnit}/>
        <Choice label="Irrigation method (optional)" value={method} options={methods} placeholder="Choose a method" change={setMethod}/>
        {scope&&<Choice label="Budget source" value={budgetSource} change={setBudgetSource}
          options={{manual:'Enter an assumed water budget',recorded_remaining:'Use recorded remaining budget'}}/>}
        {budgetSource==='manual'&&<Numeric label="Available water budget (₹)" value={budget} change={setBudget}/>}
      </div>
      {drafts.map(row=>{
        const field=(key:keyof Draft,label:string,max?:string,min?:string)=>(
          <Numeric label={label} value={String(row[key])} change={value=>edit(row.id,key,value)} max={max} min={min}/>)
        return <fieldset className="env-card" key={row.id}><legend>Water scenario {row.id}</legend>
          <div className="env-fields">
            <label>Scenario name<input maxLength={80} required value={row.title} onChange={event=>edit(row.id,'title',event.target.value)}/></label>
            <label>Planning days<input type="number" min={1} max={31} step={1} required value={row.days} onChange={event=>edit(row.id,'days',event.target.value)}/></label>
            {field('et','Reference ET₀ (mm/day)')}{field('kc','Entered crop coefficient','3','0.0001')}{field('rain','Total rainfall (mm)')}
            {!row.initial&&!row.capacity&&<>{field('effective','Effective rainfall over the period (mm)')}
              {field('prior','Net irrigation already applied in the period (litres)')}</>}
            {field('efficiency','Irrigation efficiency (%)','100','0.0001')}
            {field('available','Available water volume')}
            <Choice label="Available water unit" value={row.unit} change={value=>edit(row.id,'unit',value)} options={units}/>
          </div>
          <details><summary>Optional root-zone water balance</summary>
            <p>Use the same daily credits in this comparison. Enter 0 explicitly for none. Soil water and capacity require measured or reviewed inputs.</p>
            <div className="env-fields">{field('initial','Initial root-zone water (mm)')}
              {field('capacity','Root-zone storage limit (mm)','1000','0.0001')}
              {field('dailyRain','Daily effective rain (mm)')}{field('dailyApplied','Daily net applied irrigation (mm)')}</div>
          </details>
          <details><summary>Itemize irrigation costs</summary>
            <p>Enter all five amounts. Enter 0 for a cost that will not apply.</p>
            <div className="env-fields">{Object.entries(costFields).map(([key,label])=><div key={key}>{field(key as keyof Draft,label+' (₹)')}</div>)}</div>
          </details>
          {drafts.length>1&&<button type="button" onClick={()=>setDrafts(old=>old.filter(item=>item.id!==row.id))}>Remove scenario {row.id}</button>}
        </fieldset>
      })}
      {drafts.length<4&&<button type="button" onClick={()=>{setDrafts(old=>[...old,draft(next)]);setNext(next+1)}}>Add another scenario</button>}
      <button type="submit">{t('Calculate water estimates')}</button>
    </fieldset></form>
    {result&&<section aria-label="Water estimates" className="env-enter">
      <h3>Unsaved water estimates</h3><p>Modeled area {quantity(result.area_m2,'m²')}. Verify the inputs before a field decision.</p>
      {result.scenarios.map((row,index)=><article key={index} className="env-card">
        <h4>{row.label}</h4><p>Water {statusText[row.water_status]}. Budget {statusText[row.budget_status]}.</p>
        {row.available_l!==null&&row.gross_required_l!==null&&Number(row.gross_required_l)>0&&
          <progress aria-label={row.label+' available water share'} max={Number(row.gross_required_l)}
            value={Math.min(Number(row.gross_required_l),Number(row.available_l))}/>}
        <dl className="replay-metrics">
          <Metric name="Crop water use depth" value={quantity(row.etc_mm,'mm')}/>
          <Metric name="Crop water use" value={quantity(row.crop_water_l,'litres')}/>
          <Metric name="Net remaining water" value={quantity(row.net_required_l,'litres')}/>
          <Metric name="Gross irrigation estimate" value={quantity(row.gross_required_l,'litres')}/>
          <Metric name="Available water" value={quantity(row.available_l,'litres')}/>
          <Metric name="Water shortfall" value={quantity(row.shortfall_l,'litres')}/>
          <Metric name="Estimated cost" value={money(row.estimated_cost_inr)}/>
          <Metric name="Budget shortfall" value={money(row.budget_shortfall_inr)}/>
        </dl>
        {row.balance&&<p>Modeled water remaining {quantity(row.balance.final_water_mm,'mm')}. Combined overflow {quantity(row.balance.overflow_mm,'mm')}.</p>}
        {!!row.missing.length&&<p>Missing information includes {row.missing.join(', ')}.</p>}
      </article>)}
      <button type="button" disabled={busy} onClick={()=>allowHandoff(handoff)}>{t('Review this water estimate')}</button>
      <details><summary>Read calculation limits</summary><ul>{result.limitations.map(note=><li key={note}>{note}</li>)}</ul></details>
    </section>}
  </>
}
