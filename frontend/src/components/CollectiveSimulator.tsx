import { useEffect,useState,useRef,type FormEvent } from 'react'
import { requestJson } from '../services/request'
import { useFarmExperience } from '../services/farmExperience'
import { today,money } from '../services/numberFormat'
import './innovation.css'

type Result={status:string;reason:string;day:string;source:string;total_kg:string;individual:string;shared:string;savings:string;percent_saved:string|null;
  higher_fixed_cost_total:string;loads:{vehicle:number;trip:number;kg:string;cargo:Record<string,string>}[];
  allocations:Record<string,{label:string;cost:string;saving:string}[]>}
const fees={fixed:'Fixed charge per trip',per_kg:'Variable charge per kg',loading:'Loading per trip',unloading:'Unloading per trip'}
const participantFees={individual:'Individual transport total',pickup:'Shared pickup',handling:'Personal handling'}
function charges(labels:Record<string,string>,suffix=''){
  return Object.entries(labels).map(([key,label])=><label key={key}>{label} (₹)
    <input name={key+suffix} type="number" min="0" step={key==='per_kg'?'0.0001':'0.01'} required/></label>)
}
export default function CollectiveSimulator(){
  const {selection}=useFarmExperience()
  const [count,setCount]=useState(2),[stock,useStock]=useState(false)
  const [result,show]=useState<Result>(),[busy,setBusy]=useState(false),[error,fail]=useState('')
  const active=useRef<AbortController|null>(null)
  useEffect(()=>()=>active.current?.abort(),[])
  const [capacity,setCapacity]=useState(0)
  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    const data=new FormData(event.currentTarget)
    const participants=Array.from({length:count},(_,i)=>{
      const row=Object.fromEntries(['label','crop','quantity','unit','destination','earliest','latest',...Object.keys(participantFees)]
        .map(k=>[k,data.get(k+i)]))
      return {...row,percent:data.get('percent'+i)||null,...(stock&&i===0?{quantity:'1',unit:'kg'}:{})}
    })
    const body={participants,compatible:data.has('compatible'),vehicles:Number(data.get('vehicles')),
      trips_per_vehicle:Number(data.get('trips')),capacity_kg:data.get('capacity'),...Object.fromEntries(Object.keys(fees).map(k=>[k,data.get(k)]))}
    const path=stock&&selection?'/api/v1/farm/collective-selling/'+[selection.farmId,selection.plotId,selection.cycleId].join('/'):'/api/v1/decisions/collective-selling'
    const controller=new AbortController();active.current=controller
    setBusy(true);show(undefined);fail('');setCapacity(Number(data.get('capacity')))
    try{show(await requestJson<Result>(path,{body,signal:controller.signal,...(stock?{credentials:'include',headers:{'X-KM-Farm':'1'}}:{})}))}
    catch(e){fail(e instanceof Error?e.message:'Simulation unavailable.')}
    finally{setBusy(false)}
  }
  return <section className="innovation"><h3>Compare shared delivery</h3>
    <p>Unsaved simulation for divisible loads. Enter your assumptions, including zero for any cost that does not apply.</p>
    <form onSubmit={submit} onChange={()=>show(undefined)}><fieldset disabled={busy}><legend>Hypothetical participants</legend>
      {selection?.cycleId&&selection.plotId&&<label><input type="checkbox" checked={stock} onChange={e=>useStock(e.target.checked)}/>
        Use my selected cycle’s available stock for participant 1</label>}
      {Array.from({length:count},(_,i)=><fieldset key={i}><legend>Participant {i+1}</legend><div className="innovation-fields">
        {['label','crop','destination'].map(k=><label key={k}>{k}<input name={k+i} required maxLength={100}/></label>)}
        {i===0&&stock?<p>Recorded inventory · enter the matching crop</p>:<>
          <label>Quantity<input name={'quantity'+i} type="number" min="0.000001" step="any" required/></label>
          <label>Unit<select name={'unit'+i}><option>kg</option><option>quintal</option></select></label></>}
        {['earliest','latest'].map(k=><label key={k}>{k} day<input name={k+i} type="date" required defaultValue={today()}/></label>)}
        {charges(participantFees,String(i))}
        <label>Custom % (optional)<input name={'percent'+i} type="number" min="0" max="100" step="0.0001"/></label></div></fieldset>)}
      <button type="button" disabled={count===20} onClick={()=>{setCount(count+1);show(undefined)}}>Add participant</button>
      <button type="button" disabled={count===2} onClick={()=>{setCount(count-1);show(undefined)}}>Remove last</button>
      <label><input name="compatible" type="checkbox"/>I assume these crops can travel together</label>
      <h4>Identical vehicles</h4><div className="innovation-fields">
        <label>Capacity per trip (kg)<input name="capacity" type="number" step="any" min="0.000001" required/></label>
        <label>Vehicles<input name="vehicles" type="number" min="1" max="20" required/></label>
        <label>Trips per vehicle<input name="trips" type="number" min="1" max="10" required/></label>
        {charges(fees)}</div><button>Compare transport costs</button></fieldset></form>
    {busy&&<p role="status">Calculating…</p>}{error&&<p role="alert">{error}</p>}
    {result&&<article aria-live="polite"><h4>{result.status.replaceAll('_',' ')}</h4><p>{result.reason}</p>
      {result.loads.length>0&&<><p>{result.day} · {result.total_kg} kg · {result.loads.length} trips · {result.source.replaceAll('_',' ')}</p>
        {result.loads.map(row=><p key={row.vehicle+'-'+row.trip}>Vehicle {row.vehicle}, trip {row.trip} · {row.kg} kg
          <meter aria-label="Vehicle load" value={Number(row.kg)} max={capacity}/> {Object.entries(row.cargo).map(([k,v])=>k+' '+v+' kg').join(' · ')}</p>)}
        {(['individual','shared'] as const).map(k=><p key={k}>{k} · {money(result[k])}
          <meter aria-label={k+' cost'} value={Number(result[k])} max={Math.max(1,+result.individual,+result.shared)}/></p>)}
        <p>Estimated saving {money(result.savings)} {result.percent_saved!==null&&'('+result.percent_saved+'%)'}</p>
        <p>With a 10% higher fixed charge, shared cost becomes {money(result.higher_fixed_cost_total)}.</p>
        {Object.entries(result.allocations).map(([method,rows])=><section key={method}><h4>{method}</h4>
          {rows.map(row=><p key={row.label}>{row.label} · {money(row.cost)} · {+row.saving<0?'Higher cost':'Saving'} {money(row.saving.replace('-',''))}</p>)}</section>)}</>}
    </article>}</section>
}

