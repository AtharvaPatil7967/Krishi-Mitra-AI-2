import { useEffect,useState } from 'react'
import { formatDate,useLocale } from '../locales'
import { farmRead,useFarmExperience,type Plot } from '../services/farmExperience'
import { number } from '../services/numberFormat'

type Finance={budget:{remaining_inr:string|null};inventory:{available_kg:string};totals:{recorded_profit_inr:string}}
type Water={total_applied_l:string;count:number}
type Observation={observed_on:string;condition:string}
type Records={finance?:Finance;water?:Water;observations?:Observation[];done:boolean}
const cycleKey=(farm:string,plot:string,cycle:string)=>[farm,plot,cycle].join('/')
const condition:Record<string,string>={no_visible_concern:'No visible concern',visible_change:'Visible change',uncertain:'Uncertain'}

export default function HomeRecords(){
  const {t,locale}=useLocale()
  const {overview,selection,select,open}=useFarmExperience()
  const [result,setResult]=useState<{id:string;rows:Plot[]}>()
  const [plotIssue,setPlotIssue]=useState('')
  const [record,setRecord]=useState<{key:string;data:Records}>()
  const [attempt,setAttempt]=useState(0)
  const eligible=overview?.farms.filter(farm=>!farm.archived)??[]
  const farmId=selection?.farmId??(eligible.length===1?eligible[0].id:undefined)
  const plots=result?.id===farmId?result?.rows??[]:[]
  const active=overview?.current_cycles.filter(cycle=>plots.some(plot=>plot.id===cycle.plot_id&&!plot.archived))??[]
  const cycle=active.find(item=>item.id===selection?.cycleId)
  const key=farmId&&cycle?cycleKey(farmId,cycle.plot_id,cycle.id):undefined
  const data=record?.key===key?record?.data:undefined
  useEffect(()=>{
    if(!farmId)return
    const controller=new AbortController()
    setPlotIssue('')
    void farmRead<Plot[]>('/farms/'+farmId+'/plots',controller.signal).then(rows=>{
      if(!controller.signal.aborted)setResult({id:farmId,rows})
    }).catch(()=>{if(!controller.signal.aborted)setPlotIssue('Recorded information unavailable')})
    return ()=>controller.abort()
  },[farmId,attempt])
  useEffect(()=>{
    if(!key||!cycle)return
    const controller=new AbortController()
    const signal=controller.signal
    const run=async()=>{
      const [finance,water,observations]=await Promise.allSettled([
        farmRead<Finance>('/cycles/'+cycle.id+'/finance/summary',signal),
        farmRead<Water>('/environment/'+key+'/irrigation?limit=1',signal),
        farmRead<Observation[]>('/environment/'+key+'/observations?limit=1',signal),
      ])
      if(!signal.aborted)setRecord({key,data:{done:true,
        finance:finance.status==='fulfilled'?finance.value:undefined,
        water:water.status==='fulfilled'?water.value:undefined,
        observations:observations.status==='fulfilled'?observations.value:undefined}})
    }
    void run()
    return ()=>controller.abort()
  },[key,cycle?.id,attempt])
  const unavailable=t(data?.done?'Recorded information unavailable':'Loading your farm…')
  const amount=(n:string|null|undefined,unit:string)=>n==null?t('Unavailable'):unit==='₹'?unit+number(n,2):number(n)+' '+unit
  return <section className="home-farm" aria-labelledby="season-title">
    <h2 id="season-title">{t('Your recorded season')}</h2>
    {eligible.length===0?<p>{t('Add a farm to see your season here.')}</p>:<>
      <div className="season-select">
        <label>{t('Selected farm')}<select value={farmId??''} onChange={event=>select(event.target.value?{farmId:event.target.value}:undefined)}>
          <option value="">{t('Choose a farm')}</option>{eligible.map(farm=><option value={farm.id} key={farm.id}>{farm.name}</option>)}
        </select></label>
        {farmId&&active.length>0&&<label>{t('Selected crop cycle')}<select value={cycle?.id??''} onChange={event=>{
          const row=active.find(item=>item.id===event.target.value)
          select(row?{farmId,plotId:row.plot_id,cycleId:row.id}:{farmId})
        }}>
          <option value="">{t('Choose a crop cycle')}</option>{active.map(row=><option key={row.id} value={row.id}>
            {t(row.crop)} · {plots.find(plot=>plot.id===row.plot_id)?.name} · {formatDate(row.sowing_date,locale)}
          </option>)}
        </select></label>}
      </div>
      {farmId&&active.length===0&&result?.id===farmId&&<p>{t('No active or planned crop cycle here.')}</p>}
      {plotIssue&&<p role="status">{t(plotIssue)} <button type="button" onClick={()=>setAttempt(value=>value+1)}>{t('Retry')}</button></p>}
      <dl className="home-metrics">
        <div><dt>{t('Recorded farm area')}</dt><dd>{amount(eligible.find(item=>item.id===farmId)?.area_m2??overview?.recorded_area_m2,'m²')}</dd></div>
        <div><dt>{t('Active plots')}</dt><dd>{farmId&&result?.id===farmId?plots.filter(plot=>!plot.archived).length:farmId?t('Unavailable'):overview?.plot_count}</dd></div>
        <div><dt>{t('Current crop cycles')}</dt><dd>{farmId&&result?.id===farmId?active.length:farmId?t('Unavailable'):overview?.current_cycle_count}</dd></div>
        {cycle&&<>
          <div><dt>{t('Remaining budget')}</dt><dd>{data?.finance?amount(data.finance.budget.remaining_inr,'₹'):unavailable}</dd></div>
          <div><dt>{t('Available stock')}</dt><dd>{data?.finance?amount(data.finance.inventory.available_kg,'kg'):unavailable}</dd></div>
          <div><dt>{t('Recorded profit or loss')}</dt><dd>{data?.finance?amount(data.finance.totals.recorded_profit_inr,'₹'):unavailable}</dd></div>
          <div><dt>{t('Water applied')}</dt><dd>{data?.water?data.water.count?amount(data.water.total_applied_l,'L'):t('No records in this crop cycle.'):unavailable}</dd></div>
          <div><dt>{t('Latest crop observation')}</dt><dd>{data?.observations?data.observations.length?
            formatDate(data.observations[0].observed_on,locale)+' · '+t(condition[data.observations[0].condition]??'Uncertain'):
            t('No records in this crop cycle.'):unavailable}</dd></div>
        </>}
      </dl>
      {cycle&&data?.done&&(!data.finance||!data.water||!data.observations)&&
        <button type="button" className="home-secondary" onClick={()=>setAttempt(value=>value+1)}>{t('Retry')}</button>}
      <div className="home-action-row">{(['finance','observations','irrigation','review'] as const).map((action,index)=>
        <button type="button" key={action} className="home-secondary" onClick={()=>open(action,selection??(farmId?{farmId}:undefined))}>
          {t(['Review finances','Crop observations','Irrigation history','Open Farm Action Center'][index])}</button>)}</div>
    </>}
  </section>
}

