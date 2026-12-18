import '../workspace.css'
import { lazy, Suspense, useEffect, useRef, useState, type FormEvent } from 'react'
import { useLocale } from '../locales'
import { useFarmExperience,type Overview,type Account,type Farm,type Plot,type Cycle,type FarmAction } from '../services/farmExperience'
import { ApiError, requestJson } from '../services/request'
import './FarmPanel.css'
import AccountSecurity from './AccountSecurity'
import EvidenceEntry from './EvidenceEntry'
import EnvironmentEntry from './EnvironmentEntry'
import FarmReviewHandoff from './FarmReviewHandoff'

const CultivationPlanner = lazy(() => import('./CultivationPlanner'))
const FinancePanel = lazy(() => import('./FinancePanel'))
const FarmFinanceTotals = lazy(() => import('./FinancePanel').then(module => ({default:module.FarmFinanceTotals})))

type Fields = Record<string, string | number | null>
type Field = { name: string; label: string; required?: boolean; max?: number; type?: string; options?: string[]; initial?: string }

const languages = { en: 'English', hi: 'Hindi', mr: 'Marathi' }
const profileFields: Field[] = [
  {name:'display_name', label:'Display name', required:true, max:80},
  {name:'language', label:'Preferred language', options:Object.keys(languages), initial:'en'},
  {name:'state', label:'State', max:80}, {name:'district', label:'District', max:80},
]
const areaFields: Field[] = [
  {name:'area', label:'Area', type:'number', required:true},
  {name:'area_unit', label:'Area unit', options:['ha','acre','m2'], initial:'ha'},
]
const farmFields: Field[] = [{name:'name',label:'Farm name',required:true,max:100}, ...areaFields,
  ...profileFields.slice(2), {name:'locality',label:'Village or locality',max:80}]
const plotFields: Field[] = [{name:'name',label:'Plot name',required:true,max:100}, ...areaFields,
  {name:'soil',label:'Soil notes',max:120},{name:'irrigation',label:'Irrigation method',max:80},{name:'notes',label:'Plot notes',max:500}]
const cycleFields: Field[] = [
  {name:'crop',label:'Crop',options:['tomato','potato','onion','cabbage','brinjal'],required:true},
  {name:'variety',label:'Variety',max:80},{name:'sowing_date',label:'Sowing date',type:'date',required:true},
  {name:'expected_harvest_date',label:'Expected harvest date',type:'date'},
  {name:'stage',label:'Farmer-reported stage',options:['unknown','sown','seedling','vegetative','flowering','fruiting','harvest'],initial:'unknown'},
  {name:'cultivated_area_m2',label:'Cultivated area (m²)',type:'number'},{name:'notes',label:'Cycle notes',max:500},
]
const loginFields: Field[] = [{name:'username',label:'Username',required:true,max:40},
  {name:'password',label:'Password',type:'password',required:true,max:128}]
const display: Record<string,string> = { ...languages, ha:'Hectares (ha)',acre:'Acres',m2:'Square metres (m²)' }

function api<T>(path: string, signal: AbortSignal, body?: Fields, method?: 'POST'|'PUT') {
  return requestJson<T>('/api/v1/farm' + path, {signal, method, body, credentials:'include',
    headers: body ? {'X-KM-Farm':'1'} : undefined, label:'My Farm'})
}

function RecordForm({fields, record, busy, label, submit, registration}:{
  fields: Field[]; record?: Record<string, string | number | boolean | null>; busy: boolean; label:string; submit:(data:Fields)=>void; registration?:boolean
}) {
  const {t,locale}=useLocale()
  function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (busy) return
    const values = new FormData(event.currentTarget)
    const data: Fields = {}
    for (const field of fields) {
      const value = String(values.get(field.name) ?? '')
      data[field.name] = field.type === 'password' ? value : value.trim() || null
    }
    if (record && typeof record.revision === 'number') data.revision = record.revision
    submit(data)
  }
  return <form className="farm-form" onSubmit={save}><fieldset disabled={busy}>
    {fields.map(field => <label key={field.name}>{t(field.label)}
      {field.options
        ? <select name={field.name} required={field.required} defaultValue={String(record?.[field.name] ?? (field.name==='language'?locale.slice(0,2):field.initial) ?? '')}>
          {!field.initial && <option value="">{t('Choose')}</option>}
          {field.options.map(option => <option key={option} value={option}>{t(display[option] ?? option)}</option>)}
        </select>
        : <input name={field.name} type={field.type ?? 'text'} required={field.required}
            min={field.type === 'number' ? '0.000001' : undefined} step={field.type === 'number' ? '0.000001' : undefined}
            minLength={field.name==='username' ? 3 : field.type==='password' ? 12 : undefined}
            pattern={field.name==='username' ? '[A-Za-z0-9][A-Za-z0-9._-]{2,39}' : undefined}
            autoComplete={field.type==='password' ? registration?'new-password':'current-password' : field.name==='username'?'username':'off'}
            maxLength={field.max} defaultValue={String(record?.[field.name] ?? '')} />}
    </label>)}
    <button type="submit">{t(label)}</button>
  </fieldset></form>
}

function quantity(value: string) {
  return value.includes('.') ? value.replace(/0+$/, '').replace(/\.$/, '') : value
}

function CycleLine({cycle}:{cycle:Cycle}) {
  const {t}=useLocale()
  return <div className="farm-timeline" key={cycle.stage+cycle.status}><strong>{t(cycle.crop)} · {t(cycle.status)}</strong>
    <span>Sown <time dateTime={cycle.sowing_date}>{cycle.sowing_date}</time></span>
    <span>Reported stage {t(cycle.stage)}</span>
    {cycle.age_days !== null && <span>{cycle.age_days} days from sowing</span>}
  </div>
}

const steps = ['Profile', 'Farm', 'Plot', 'Crop cycle', 'Review']
export default function FarmPanel() {
  const experience=useFarmExperience()
  const {t}=useLocale()
  const [pending,setPending]=useState<FarmAction>()
  const [special,setSpecial]=useState<{cycleId:string;action:FarmAction}>()
  const [financeTask,setFinanceTask]=useState<'expenses'|'stock'>()
  const [pickedCycle,setPickedCycle]=useState<string>()

  const [cultivation,setCultivation]=useState<'manual'|'plot'>()
  const [overview,setOverview] = useState<Overview|undefined>(experience.overview)
  const [loading,setLoading] = useState(true), [busy,setBusy] = useState(false)
  const [mode,setMode] = useState<'login'|'register'>('login')
  const [problem,setProblem] = useState(''), [notice,setNotice] = useState('')
  const [step,setStep] = useState<number>()
  const [farm,setFarm] = useState<Farm>(), [plot,setPlot] = useState<Plot>()
  const [plots,setPlots] = useState<Plot[]>([]), [cycles,setCycles] = useState<Cycle[]>([])
  const [cyclePage,setCyclePage] = useState(0)
  const [financialCycle,setFinancialCycle] = useState<Cycle>()
  const [farmFinance,setFarmFinance] = useState(false)
  const financeTrigger = useRef<HTMLButtonElement | undefined>(undefined)
  const active = useRef<AbortController | undefined>(undefined), stepTitle = useRef<HTMLHeadingElement>(null)
  const error = useRef<HTMLParagraphElement>(null)
  useEffect(()=>{if(experience.overview)setOverview(experience.overview)},[experience.overview])
  useEffect(() => { if (problem) error.current?.focus() },[problem])
  useEffect(() => { if (step !== undefined) stepTitle.current?.focus() },[step])
  useEffect(() => {
    const control = new AbortController()
    active.current = control
    void api<Overview>('/overview',control.signal).then(result=>{setOverview(result);experience.accept(result)}).catch(cause => {
      if (!control.signal.aborted && !(cause instanceof ApiError && cause.status===401)) setProblem(cause.message)
    }).finally(() => { if (!control.signal.aborted) { active.current=undefined; setLoading(false) } })
    return () => active.current?.abort()
  },[])

  function clear(broadcast=false) {
    experience.expire(broadcast)
    setPending(undefined);setSpecial(undefined);setFinanceTask(undefined);setPickedCycle(undefined)
    setCultivation(undefined)
    setOverview(undefined); setFarm(undefined); setPlot(undefined); setPlots([]); setCycles([]); setCyclePage(0); setStep(undefined)
    setFinancialCycle(undefined); setFarmFinance(false)
  }
  async function run(action:(signal:AbortSignal)=>Promise<unknown>, success?:string) {
    if (active.current) return
    const control = new AbortController()
    active.current = control
    setBusy(true); setProblem(''); setNotice('')
    try {
      await action(control.signal)
      if (!control.signal.aborted && success) setNotice(success)
    } catch (cause) {
      if (!control.signal.aborted) {
        if (cause instanceof ApiError && cause.status===401 && overview) clear()
        setProblem(cause instanceof Error ? cause.message : 'Unable to save. Try again.')
      }
    } finally {
      if (active.current===control) {active.current=undefined;setBusy(false)}
    }
  }
  async function load(signal: AbortSignal, applyLanguage=false) {
    const result = await api<Overview>('/overview',signal)
    setOverview(result);experience.accept(result,applyLanguage)
    return result
  }
  async function selectFarm(item:Farm, signal:AbortSignal) {
    const result = await api<Plot[]>('/farms/'+item.id+'/plots',signal)
    setFinancialCycle(undefined); setFarmFinance(false)
    setFarm(item); setPlots(result); setPlot(undefined); setCycles([]); setCyclePage(0)
    setPickedCycle(undefined);setSpecial(undefined)
    if(!signal.aborted)experience.select({farmId:item.id})
    return result
  }
  async function selectPlot(item:Plot, signal:AbortSignal, page=0) {
    const result = await api<Cycle[]>('/plots/'+item.id+'/cycles?limit=25&offset='+page*25,signal)
    setFinancialCycle(undefined)
    setPlot(item); setCycles(result); setCyclePage(page)
    setPickedCycle(undefined);setSpecial(undefined)
    if(!signal.aborted)experience.select({farmId:item.farm_id,plotId:item.id})
    return result
  }

  function saveProfile(data:Fields) { void run(async signal => {
    await api<Account>('/account',signal,data,'PUT'); await load(signal,true)
    if (step===0) setStep(1)
  },'Profile saved.') }
  function saveFarm(data:Fields, record?:Farm) { void run(async signal => {
    const item = await api<Farm>('/farms'+(record?'/'+record.id:''),signal,data,record?'PUT':'POST')
    await load(signal); await selectFarm(item,signal)
    if (record?.id===farm?.id && plot) await selectPlot(plot,signal)
    if (step===1) setStep(2)
  },'Farm saved.') }
  function savePlot(data:Fields, record?:Plot) { if (farm) void run(async signal => {
    const item = await api<Plot>(record?'/plots/'+record.id:'/farms/'+farm.id+'/plots',signal,data,record?'PUT':'POST')
    await load(signal); await selectFarm(farm,signal); await selectPlot(item,signal)
    if (step===2) setStep(3)
  },'Plot saved.') }
  function saveCycle(data:Fields, record?:Cycle) { if (plot) void run(async signal => {
    await api<Cycle>(record?'/cycles/'+record.id:'/plots/'+plot.id+'/cycles',signal,data,record?'PUT':'POST')
    await load(signal); await selectPlot(plot,signal)
    if (step===3) setStep(4)
  },'Crop cycle saved.') }

  function useCycle(row:Cycle,ownerFarm:Farm,action?:FarmAction) {
    experience.select({farmId:ownerFarm.id,plotId:row.plot_id,cycleId:row.id})
    setPickedCycle(row.id);setPending(undefined)
    if(action==='finance'||action==='expenses'||action==='stock'){
      setFarmFinance(false);setFinanceTask(action==='finance'?undefined:action);setFinancialCycle(row)
    }else if(action){
      setSpecial({cycleId:row.id,action})
    }
  }
  useEffect(()=>{
    const intent=experience.intent
    if(!intent||loading||busy)return
    if(intent.action==='plan'){
      setCultivation('manual');experience.consume(intent.nonce)
      return
    }
    if(!overview)return
    experience.consume(intent.nonce)
    setStep(undefined)
    const activeFarms=overview.farms.filter(item=>!item.archived)
    const requested=intent.selection
    const picked=activeFarms.find(item=>item.id===requested?.farmId)??(activeFarms.length===1?activeFarms[0]:undefined)
    setPending(intent.action)
    if(!picked)return
    void run(async signal=>{
      const fields=await selectFarm(picked,signal)
      const field=fields.find(item=>item.id===requested?.plotId&&!item.archived)
      if(!field)return
      const rows=await selectPlot(field,signal)
      const row=rows.find(item=>item.id===requested?.cycleId)
      if(row)useCycle(row,picked,intent.action)
    })
  },[experience.intent?.nonce,loading,busy,overview?.profile.id])

  const createCycleFields = [...cycleFields,{name:'status',label:'Cycle status',options:['planned','active'],initial:'planned'}]
  return <section id="farm" className="weather-panel farm-panel" aria-labelledby="farm-heading">
    <h2 id="farm-heading">{t('Farm records')}</h2>
    <button type="button" onClick={()=>setCultivation('manual')}>Open manual crop and budget planner</button>
    {cultivation==='manual'&&<Suspense fallback={<p role="status">Loading crop and budget planner…</p>}>
      <CultivationPlanner close={()=>setCultivation(undefined)}/>
    </Suspense>}
    {loading && <div className="farm-loading"><p role="status">{t('Loading My Farm…')}</p>
      <div className="farm-skeleton" aria-hidden="true"><span/><span/></div>
    </div>}
    {busy && <p role="status">{t('Working on your request…')}</p>}
    {problem && <p tabIndex={-1} ref={error} role="alert">{t(problem)}</p>}
    {notice && <p role="status" className="farm-confirmation">{t(notice)}</p>}
    {!loading && !overview && <>
      <h3>{t(mode==='login'?'Sign in to My Farm':'Create a farmer account')}</h3>
      <RecordForm key={mode} fields={mode==='login'?loginFields:[...loginFields,...profileFields.slice(0,2)]}
        busy={busy} registration={mode==='register'} label={mode==='login'?'Sign in':'Register'} submit={data=>void run(async signal=>{
          if (mode==='register') {
            const result=await api<{message:string}>('/auth/register',signal,data)
            setMode('login');setNotice(result.message)
          } else {
            await api<Account>('/auth/login',signal,data)
            const result=await load(signal)
            if (!result.farms.length) setStep(0)
          }
        })}/>
      <button type="button" disabled={busy} onClick={()=>{setProblem('');setNotice('');setMode(mode==='login'?'register':'login')}}>
        {t(mode==='login'?'Create an account':'Back to sign in')}
      </button>
      {problem && <button type="button" disabled={busy} onClick={()=>void run(async signal=>{await load(signal)})}>{t('Retry loading My Farm')}</button>}
    </>}
    {overview && <>
      <div className="farm-toolbar"><p>Signed in as <strong>{overview.profile.display_name}</strong></p>
        <button type="button" disabled={busy} onClick={()=>void run(async signal=>{await api('/auth/logout',signal,{});clear(true)},'Signed out.')}>{t('Sign out')}</button>
      </div>
      <AccountSecurity key={overview.profile.id} expire={()=>clear(true)}/>
      {step!==undefined ? <div className="farm-step" key={step}>
        <h3 ref={stepTitle} tabIndex={-1}>{t(steps[step])}</h3>
        <ol className="farm-steps" aria-label={t('Farm setup')}>{steps.map((name,index)=><li key={name} aria-current={index===step?'step':undefined}>{t(name)}</li>)}</ol>
        <p>{t('Step {current} of {total}. Each submitted record saves immediately.',{current:step+1,total:steps.length})}</p>
        {step===0 && <RecordForm fields={profileFields} record={overview.profile} busy={busy} label="Save profile" submit={saveProfile}/>}
        {step===1 && <RecordForm fields={farmFields} record={farm} busy={busy} label="Save farm" submit={data=>saveFarm(data,farm)}/>}
        {step===2 && farm && <RecordForm fields={plotFields} record={plot} busy={busy} label="Save plot" submit={data=>savePlot(data,plot)}/>}
        {step===3 && plot && !cycles.some(row=>row.status==='active'||row.status==='planned') && <RecordForm fields={createCycleFields} busy={busy} label="Save crop cycle" submit={data=>saveCycle(data)}/>}
        {step===3 && <button type="button" disabled={busy} onClick={()=>setStep(4)}>{cycles.some(row=>row.status==='active'||row.status==='planned')?'Review saved crop cycle':t('Skip crop cycle')}</button>}
        {step===4 && <><p>Saved farm {farm?.name}. Saved plot {plot?.name}.</p>{cycles.slice(0,1).map(cycle=><CycleLine key={cycle.id} cycle={cycle}/>)}
          <button type="button" onClick={()=>setStep(undefined)}>{t('Confirm and open dashboard')}</button></>}
        {step>0 && <button type="button" disabled={busy} onClick={()=>setStep(step-1)}>{t('Back')}</button>}
        <button type="button" disabled={busy} onClick={()=>setStep(undefined)}>{t('Open dashboard')}</button>
      </div> : <>
        <div className="farm-summary"><div><strong>{overview.farms.filter(row=>!row.archived).length}</strong><span>{t('Active farms')}</span></div>
          <div><strong>{quantity(overview.recorded_area_m2)} m²</strong><span>{t('Recorded farm area')}</span></div>
          <div><strong>{overview.plot_count}</strong><span>{t('Active plots')}</span></div>
          <div><strong>{overview.current_cycle_count}</strong><span>{t('Current crop cycles')}</span></div></div>
        <details><summary>{t('Edit farmer profile')}</summary><RecordForm key={overview.profile.revision} fields={profileFields}
          record={overview.profile} busy={busy} label="Save profile" submit={saveProfile}/></details>
        <h3>{t('Your farms')}</h3>
        {pending&&<p role="status" className="section-state">{t('Choose a crop cycle')}</p>}
        {!overview.farms.length && <p>Add a farm to start recording plots and crops.</p>}
        <details><summary>{t('Add farm')}</summary><RecordForm fields={farmFields} busy={busy} label="Save farm" submit={data=>saveFarm(data)}/></details>
        <ul className="farm-records">{overview.farms.map(row=><li key={row.id}><button type="button" disabled={busy}
          aria-pressed={farm?.id===row.id} onClick={()=>void run(signal=>selectFarm(row,signal))}>{row.name}{row.archived?' (archived)':''}</button></li>)}</ul>
        {farm && <div className="farm-selection"><h3>{farm.name}</h3><p>{quantity(farm.area)} {farm.area_unit} · {quantity(farm.area_m2)} m²</p>
          <FarmReviewHandoff key={farm.id} scope={{selection:{farm_id:farm.id},title:farm.name}} draft={{}} label="Review this farm"/>
          <button type="button" aria-expanded={farmFinance} onClick={()=>{setFinancialCycle(undefined);setFarmFinance(!farmFinance)}}>
            {farmFinance?'Hide farm financial totals':'Show farm financial totals'}</button>
          {farmFinance && <Suspense fallback={<p role="status">Loading farm totals…</p>}><FarmFinanceTotals key={farm.id} farmId={farm.id}/></Suspense>}
          {!farm.archived && <>
            <details><summary>Edit farm</summary><RecordForm key={farm.id+farm.revision} fields={farmFields} record={farm}
              busy={busy} label="Save farm changes" submit={data=>saveFarm(data,farm)}/></details>
            <details><summary>{t('Add plot')}</summary><RecordForm fields={plotFields} busy={busy} label="Save plot" submit={data=>savePlot(data)}/></details>
            <button type="button" disabled={busy} onClick={()=>void run(async signal=>{
              const item=await api<Farm>('/farms/'+farm.id+'/archive',signal,{revision:farm.revision})
              await load(signal);await selectFarm(item,signal)
            },'Farm archived.')}>Archive farm</button></>}
          <h4>Plots</h4>{!plots.length && <p>No plots recorded.</p>}
          <ul className="farm-records">{plots.map(row=><li key={row.id}><button type="button" disabled={busy}
            aria-pressed={plot?.id===row.id} onClick={()=>void run(signal=>selectPlot(row,signal))}>{row.name}{row.archived?' (archived)':''}</button></li>)}</ul>
          {plot && <div><h4>{plot.name}</h4><p>{quantity(plot.area)} {plot.area_unit} · {quantity(plot.area_m2)} m²</p>
            <button type="button" onClick={()=>setCultivation('plot')}>Plan crops for this plot</button>
            {cultivation==='plot'&&<Suspense fallback={<p role="status">Loading crop and budget planner…</p>}>
              <CultivationPlanner key={plot.id} scope={{farmId:farm.id,plotId:plot.id,state:farm.state,cycles}}
                close={()=>setCultivation(undefined)}/>
            </Suspense>}
            {!plot.archived && <>
              <details><summary>Edit plot</summary><RecordForm key={plot.id+plot.revision} fields={plotFields} record={plot} busy={busy}
                label="Save plot changes" submit={data=>savePlot(data,plot)}/></details>
              <details><summary>{t('Add crop cycle')}</summary><RecordForm fields={createCycleFields} busy={busy}
                label="Save crop cycle" submit={data=>saveCycle(data)}/></details>
              <button type="button" disabled={busy} onClick={()=>void run(async signal=>{
                const item=await api<Plot>('/plots/'+plot.id+'/archive',signal,{revision:plot.revision})
                await load(signal);await selectFarm(farm,signal);await selectPlot(item,signal)
              },'Plot archived.')}>Archive plot</button></>}
            <h4>Crop cycles</h4>{!cycles.length && <p>No crop cycles on this page.</p>}
            {cycles.map(row=><article className="farm-cycle-card" key={row.id}><CycleLine cycle={row}/>
              <button type="button" aria-pressed={pickedCycle===row.id} onClick={()=>useCycle(row,farm,pending)}>
                {t('Select this crop cycle')}</button>
              <EvidenceEntry farm={farm.id} plot={plot.id} cycle={row.id}/>
              <EnvironmentEntry label={'Open weather and water for '+row.crop}
                autoOpen={special?.cycleId===row.id&&['weather','water','observations','irrigation'].includes(special.action)}
                start={special?.cycleId===row.id&&special.action==='observations'?'observations':special?.cycleId===row.id&&special.action==='irrigation'?'irrigation':special?.cycleId===row.id&&special.action==='water'?'water':'weather'}
                scope={{farm_id:farm.id,plot_id:plot.id,cycle_id:row.id,crop:row.crop,stage:row.stage,title:farm.name+' · '+row.crop}}/>
              <FarmReviewHandoff autoOpen={special?.cycleId===row.id&&special.action==='review'} scope={{selection:{farm_id:farm.id,cycle_id:row.id},plot_id:plot.id,title:farm.name+' · '+row.crop,crop:row.crop,stage:row.stage}}
                draft={{}} label={'Open farm action review for '+row.crop}/>
              <button type="button" aria-expanded={financialCycle?.id===row.id} disabled={busy} onClick={event=>{
                financeTrigger.current=event.currentTarget
                setFarmFinance(false);setFinanceTask(undefined);useCycle(row,farm)
                setFinancialCycle(financialCycle?.id===row.id?undefined:row)
              }}>Open finances for {row.crop}</button>
              {financialCycle?.id===row.id && <Suspense fallback={<p role="status">Loading farm finances…</p>}>
                <FinancePanel key={row.id} focusTask={financeTask} cycleId={row.id} crop={row.crop} archived={row.status==='archived'}
                  parent={{farmId:farm.id,plotId:plot.id,cycleId:row.id}}
                  cultivationScope={{farmId:farm.id,plotId:plot.id,state:farm.state,cycles,initialCycle:row}} expired={()=>clear()} close={()=>{setFinancialCycle(undefined);financeTrigger.current?.focus()}}/>
              </Suspense>}
              {!plot.archived && row.status!=='archived' && <details><summary>Edit {row.crop} cycle</summary>
                <RecordForm key={row.revision} record={row} busy={busy} fields={[...cycleFields,
                  {name:'status',label:'Cycle status',options:row.status==='planned'?['planned','active']:row.status==='active'?['active','completed']:['completed'],initial:row.status}]}
                  label="Save cycle changes" submit={data=>saveCycle(data,row)}/></details>}
              {row.status!=='archived' && <button type="button" disabled={busy} onClick={()=>void run(async signal=>{
                await api('/cycles/'+row.id+'/archive',signal,{revision:row.revision})
                await load(signal);await selectPlot(plot,signal,cyclePage)
              },'Crop cycle archived.')}>Archive {row.crop} cycle</button>}
            </article>)}
            {cyclePage>0 && <button type="button" disabled={busy} onClick={()=>void run(signal=>selectPlot(plot,signal,cyclePage-1))}>Previous cycles</button>}
            {cycles.length===25 && <button type="button" disabled={busy} onClick={()=>void run(signal=>selectPlot(plot,signal,cyclePage+1))}>More cycles</button>}
          </div>}
        </div>}
        <h3>{t('Current crop cycles')}</h3>
        {!overview.current_cycles.length && <p>No planned or active crop cycles.</p>}
        {overview.current_cycles.map(row=><CycleLine key={row.id} cycle={row}/>)}
        <h3>Completed crop cycles ({overview.completed_cycle_count})</h3>
        {!overview.recent_completed_cycles.length && <p>No completed crop cycles.</p>}
        {overview.recent_completed_cycles.map(row=><CycleLine key={row.id} cycle={row}/>)}
        {overview.completed_cycle_count>12 && <p>Showing the 12 most recent. Select a plot to see its history.</p>}
      </>}
    </>}
  </section>
}
