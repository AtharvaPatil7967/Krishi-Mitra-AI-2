import { useLocale } from '../locales'
import { useEffect,useId,useRef,useState,type FormEvent } from 'react'
import { money,number } from './financeForms'
import { requestJson } from '../services/request'
import { streamFarmReview,type ReviewResult } from '../services/farmReview'
import { Choice,Numeric } from './CultivationFields'
import { toolNames } from './FarmReviewResults'
import EnvironmentRecords from './EnvironmentRecords'
import SourceLink from './SourceLink'
import WaterPlanner from './WaterPlanner'
import { cropLabels,owned,ownedHeaders,stageLabels,type FarmContext,type Scope,type Weather,type Water } from './environmentTypes'
import './environment.css'

type Section='weather'|'water'|'irrigation'|'observations'|'review'
const sections:Record<Section,string>={weather:'Weather',water:'Water planner',irrigation:'Irrigation history',
  observations:'Crop observations',review:'Environmental review'}
const ist=(value:string|null)=>value?new Intl.DateTimeFormat('en-IN',{dateStyle:'medium',timeStyle:'short',timeZone:'Asia/Kolkata'}).format(new Date(value))+' IST':'Unavailable'
type Study={text:string;geography?:string;citation:{title:string;url:string;source_id?:string;
  publisher?:string;published_on?:string;section?:string;page?:number;license?:string}}
type Risk={note:string;source:string|null;conditions:{factor:string;value:string;unit:string}[];
  reviewed:{rule_id:string;title:string;explanation:string;citations:{url:string;title:string}[]}[];review_steps:string[]}
const weatherFields={temperature_c:['Temperature','°C'],humidity_percent:['Humidity','%'],
  rainfall_mm:['Precipitation','mm'],wind_kmh:['Wind','km/h']} as const
type Job=(label:string,action:(signal:AbortSignal)=>Promise<void>)=>void

function WeatherPlot({weather}:{weather:Weather}) {
  const points=weather.snapshot!.points
  const dayFormatter=new Intl.DateTimeFormat('en-CA',{dateStyle:'short',timeZone:'Asia/Kolkata'})
  const daily=new Map<string,typeof points>()
  for(const point of points){
    const day=dayFormatter.format(new Date(point.valid_at))
    const hours=daily.get(day)??[]
    hours.push(point)
    daily.set(day,hours)
  }
  return <><p>Model hours from {ist(points[0].valid_at)} to {ist(points.at(-1)!.valid_at)}.</p>
    <details><summary>Daily model outlook</summary><ul>
      {[...daily].map(([day,hours])=><li key={day}>{day} IST · {hours.length} model hours ·
        {' '}{Math.min(...hours.map(p=>p.temperature_c))} to {Math.max(...hours.map(p=>p.temperature_c))} °C ·
        {' '}{hours.reduce((sum,p)=>sum+p.rainfall_mm,0).toFixed(1)} mm across the displayed hours</li>)}
    </ul><p>Partial days include only the listed model hours. Precipitation is assigned to each hour's target timestamp.</p></details>
    <div className="environment-grid">{Object.entries(weatherFields).map(([key,[label,unit]])=>{
      const values=points.map(p=>p[key as keyof typeof weatherFields])
      const min=Math.min(...values),max=Math.max(...values)
      const coords=values.map((value,i)=>[(i*282/Math.max(1,values.length-1)+9).toFixed(2),
        (70-58*(value-min)/(max-min||1)).toFixed(2)].join(',')).join(' ')
      return <figure key={key}><figcaption>{label} · {min.toFixed(1)} to {max.toFixed(1)} {unit}</figcaption>
        <svg viewBox="0 0 300 82" aria-hidden="true"><path d="M9 71H291" className="environment-axis"/>
          <polyline points={coords} fill="none" stroke="currentColor" strokeWidth={2}/></svg>
      </figure>
    })}</div>
    <details><summary>Hourly model values</summary>
      <div className="weather-table" role="region" tabIndex={0} aria-label="Hourly environmental weather values">
        <table><caption>Hourly values in original model order</caption><thead><tr><th scope="col">Time</th>
          {Object.values(weatherFields).map(([label,unit])=><th scope="col" key={label}>{label} ({unit})</th>)}</tr></thead>
          <tbody>{points.map(row=><tr key={row.valid_at}><th scope="row">{ist(row.valid_at)}</th>
            {Object.keys(weatherFields).map(key=><td key={key}>{row[key as keyof typeof weatherFields]}</td>)}</tr>)}</tbody>
        </table>
      </div>
    </details>
    {weather.snapshot!.sources.map(source=><p key={source.source_url}>Source <SourceLink url={source.source_url}>
      Open-Meteo</SourceLink> · {source.license}</p>)}
  </>
}

function WeatherContent({scope,busy,run,weather,readWeather}:{scope?:Scope;busy:boolean;run:Job;
  weather?:Weather;readWeather:(replay:boolean)=>void}) {
  const {t}=useLocale()
  const [crop,setCrop]=useState(scope?.crop??'tomato')
  const [stage,setStage]=useState(scope?.stage??'unknown')
  const [observed,setObserved]=useState('')
  const [values,setValues]=useState<Record<string,string>>({})
  const [risk,setRisk]=useState<Risk>()
  const [saved,setSaved]=useState(''),[savedWeather,setSavedWeather]=useState<Weather>()
  function evaluate(event?:FormEvent) {
    event?.preventDefault()
    setRisk(undefined)
    const body={crop,stage,reported:{observed_at:observed+':00+05:30',
      ...Object.fromEntries(Object.entries(values).filter(([,value])=>value!==''))}}
    run('Reviewing crop conditions',async signal=>setRisk(await requestJson<Risk>('/api/v1/environment/risk',{
      body,signal,label:'Crop condition review',
    })))
  }
  return <>
    <h3>Weather source and dates</h3>
    <p>Check a dated model response or enter weather you recorded at the plot. The Pune replay illustrates the source and units.</p>
    <div className="environment-actions">
      <button type="button" disabled={busy} onClick={()=>{setRisk(undefined);setSavedWeather(undefined);readWeather(false)}}>{t('Check weather availability')}</button>
      <button type="button" disabled={busy} onClick={()=>{setRisk(undefined);readWeather(true)}}>{t('Load dated Pune replay')}</button>
    </div>
    <form className="environment-grid" onSubmit={event=>{
      event.preventDefault();setRisk(undefined)
      run('Loading saved weather',async signal=>{ await requestJson<Weather>(
        '/api/v1/environment/weather?snapshot_id='+encodeURIComponent(saved.trim()),{signal,label:'Saved weather'}).then(showSaved)
      })
    }}>
      <label>Saved weather snapshot ID<input value={saved} onChange={event=>setSaved(event.target.value)} required maxLength={36}/></label>
      <button disabled={busy} type="submit">Load saved snapshot</button>
    </form>
    {(savedWeather??weather)&&(()=>{
      const shown=(savedWeather??weather)!
      return <div className="environment-card"><h4>{t(shown.data_type==='offline_replay'?'Historical weather replay':'Weather evidence')}</h4>
        <p>{shown.note}</p>
        {shown.snapshot&&<><p>{shown.location_reference} · {shown.provider} · Retrieved {ist(shown.retrieved_at)}</p>
          <p>Model issued {ist(shown.model_issued_at)}. Reference ET₀ {shown.reference_et_mm===null?'unavailable':shown.reference_et_mm+' mm'}.</p>
          <WeatherPlot weather={shown}/>
          <button type="button" disabled={busy} onClick={()=>reviewSnapshot(shown.snapshot!.snapshot_id)}>Review snapshot conditions</button></>}
      </div>
    })()}
    <h3>Report field conditions</h3>
    <form onSubmit={evaluate}><fieldset disabled={busy} className="environment-grid"><legend>Farmer-reported weather</legend>
      <Choice label="Crop for condition review" value={crop} options={cropLabels} change={setCrop} disabled={!!scope}/>
      <Choice label="Crop stage for condition review" value={stage} options={stageLabels} change={setStage} disabled={!!scope}/>
      <label>Observation date and time (IST)<input type="datetime-local" value={observed} required onChange={event=>setObserved(event.target.value)}/></label>
      {Object.entries(weatherFields).map(([key,[label,unit]])=><Numeric key={key} label={label+' ('+unit+')'} value={values[key]??''}
        min={key==='temperature_c'?'-60':'0'} change={value=>setValues(previous=>({...previous,[key]:value}))}/>)}
      <button type="submit">Review reported conditions</button>
    </fieldset></form>
    {risk&&<div className="environment-card" aria-live="polite"><h4>Condition review</h4><p>{risk.note}</p>
      {risk.source&&<p>Evidence {risk.source.replaceAll('_',' ')}.</p>}
      {risk.conditions.length>0&&<ul>{risk.conditions.map(row=><li key={row.factor}>{row.factor} {row.value} {row.unit}</li>)}</ul>}
      {risk.reviewed.map(row=><div key={row.rule_id}><strong>{row.title}</strong><p>{row.explanation}</p>
        {row.citations.map(cite=><p key={cite.url}><SourceLink url={cite.url}>{cite.title}</SourceLink></p>)}</div>)}
      <ul>{risk.review_steps.map(step=><li key={step}>{step}</li>)}</ul>
    </div>}
  </>
  function reviewSnapshot(snapshot_id:string) {
    setRisk(undefined)
    run('Reviewing crop conditions',async signal=>setRisk(await requestJson<Risk>('/api/v1/environment/risk',
      {body:{crop,stage,snapshot_id},signal,label:'Crop condition review'})))
  }
  function showSaved(value:Weather){setSavedWeather(value)}
}
export default function EnvironmentWorkspace({scope,start,close}:{scope?:Scope;start:Section;close:()=>void}) {
  const {t}=useLocale()
  const [tab,setTab]=useState<Section>(start),[status,setStatus]=useState(''),[error,setError]=useState('')
  const [busy,setBusy]=useState(false),[replay,setReplay]=useState(false)
  const [weather,setWeather]=useState<Weather>(),[context,setContext]=useState<FarmContext>()
  const [water,setWater]=useState<unknown>(),[report,setReport]=useState<ReviewResult>(),[reviewSteps,setReviewSteps]=useState<string[]>([])
  const [message,setMessage]=useState(''),[token,setToken]=useState(''),[reviewCrop,setReviewCrop]=useState('')
  const head=useId(), dialog=useRef<HTMLDialogElement>(null),active=useRef<AbortController>(null)
  useEffect(()=>{dialog.current?.showModal();return ()=>active.current?.abort()},[])
  useEffect(()=>{
    if(!scope)return
    const abort=new AbortController()
    void owned<FarmContext>(scope,'context',abort.signal).then(setContext).catch(()=>undefined)
    return ()=>abort.abort()
  },[scope])
  function run(label:string,action:(signal:AbortSignal)=>Promise<void>) {
    if(active.current)return
    const controller=new AbortController()
    active.current=controller;setError('');setStatus(label+'…');setBusy(true)
    void action(controller.signal).then(()=>setStatus('')).catch(reason=>{
      if(!controller.signal.aborted)setError(reason instanceof Error?reason.message:'The request could not be completed.')
      setStatus('')
    }).finally(()=>{if(active.current===controller){active.current=null;setBusy(false)}})
  }
  function readWeather(useReplay:boolean) {
    run('Loading weather source',async signal=>{
      setWeather(await requestJson<Weather>('/api/v1/environment/weather'+(useReplay?'?replay=true':''),{signal,label:'Weather source'}))
      setReplay(useReplay)
    })
  }
  function review(event:FormEvent) {
    event.preventDefault();setReviewSteps([]);setReport(undefined);setToken('')
    const selection=scope?{farm_id:scope.farm_id,plot_id:scope.plot_id,cycle_id:scope.cycle_id}:undefined
    const draft=water as undefined|{budget_source?:string;selection?:unknown;crop:string}
    const {budget_source,selection:_selection,...plan}=draft??{}
    run('Preparing environmental review',async signal=>{
      await streamFarmReview({message,replay,...(reviewCrop?{crop:reviewCrop}:{}),focus:scope?['farm','weather','health']:['weather'],
        ...(draft?{water_plan:plan}:{}),...(scope?{selection,budget_source:budget_source??'manual'}:{})},
        scope?{selection:selection!}:undefined,signal,event=>{
          if(event.event==='started')setToken(event.cancellation_token)
          if(event.event==='tool_finished')setReviewSteps(rows=>[...rows,toolNames[event.tool]+' · '+event.status?.replaceAll('_',' ')])
          if(event.event==='finished'){setReport(event.result);setToken('')}
        },true)
    })
  }
  function cancel() {
    if(token){
      void requestJson('/api/v1/decisions/farm-manager/cancel',{body:{token},label:'Cancel review',
        ...(scope?{credentials:'include',headers:ownedHeaders}:{})}).catch(()=>active.current?.abort())
    }else active.current?.abort()
  }
  function dismiss() { dialog.current?.close();close() }
  const show=(section:Section)=>!scope&&['observations','irrigation'].includes(section)?false:true
  return <dialog className="environment-dialog" ref={dialog} aria-labelledby={head} onCancel={event=>{event.preventDefault();dismiss()}}>
    <header><div><h2 id={head}>{t('Weather and water workspace')}</h2>
      {scope?<p>{scope.title}{context?' · '+context.plot_name+' · '+number(context.cultivated_area_m2)+' m²':''}.</p>:
        <p>Manual workspace. A selected farm crop cycle opens private irrigation and observation records.</p>}</div>
      <button type="button" onClick={dismiss} autoFocus>{t('Close workspace')}</button>
    </header>
    <nav className="environment-actions" aria-label="Environmental workspace sections">
      {(Object.keys(sections) as Section[]).filter(show).map(section=><button type="button" key={section} disabled={busy}
        aria-pressed={tab===section} onClick={()=>{setTab(section);setError('')}}>{t(sections[section])}</button>)}
    </nav>
    {status&&<p role="status">{status} <button type="button" onClick={cancel}>{t('Cancel request')}</button></p>}
    {error&&<p role="alert">{error}</p>}
    <div className="environment-section" hidden={tab!=='weather'}><WeatherContent scope={scope} busy={busy} run={run} weather={weather} readWeather={readWeather}/></div>
    <div className="environment-section" hidden={tab!=='water'}><WaterPlanner scope={scope} run={run} busy={busy}
      allowHandoff={draft=>{setWater(draft);setTab('review')}}/></div>
    {scope&&(tab==='irrigation'||tab==='observations')&&<EnvironmentRecords key={tab} kind={tab} scope={scope} run={run} busy={busy}/>}
    {tab==='review'&&<section className="environment-section">
      <h3>Environmental Action Center</h3>
      <p>Review the selected evidence before taking a field action. The preview does not write records or control irrigation.</p>
      <form onSubmit={review}><fieldset className="environment-grid" disabled={busy}><legend>Review inputs</legend>
        {!scope&&<Choice label="Crop for environmental review" value={reviewCrop} options={cropLabels} placeholder="Choose a crop" change={setReviewCrop}/>}
        <label>Review question<textarea value={message} maxLength={1000} onChange={event=>setMessage(event.target.value)}/></label>
        <label className="environment-inline"><input type="checkbox" checked={replay} onChange={event=>setReplay(event.target.checked)}/>
          Include dated Pune replay</label>
        {Boolean(water)&&<button type="button" onClick={()=>setWater(undefined)}>Remove attached water estimate</button>}
        <button type="submit">{t('Preview environmental review')}</button>
      </fieldset></form>
      {reviewSteps.length>0&&<ul aria-label="Specialist progress" aria-live="polite">{reviewSteps.map(step=><li key={step}>{step}</li>)}</ul>}
      {report&&<div className="environment-card" aria-live="polite"><h4>Environmental review result</h4><p>{report.explanation}</p>
        {report.activities.map(activity=><article key={activity.source_tool}><h5>{activity.title}</h5><p>{activity.reason}</p>
          {activity.prerequisites.length>0&&<ul>{activity.prerequisites.map(item=><li key={item}>{item}</li>)}</ul>}
          {activity.source_tool==='irrigation'&&((report.tools.find(item=>item.tool==='irrigation')?.result as Water|undefined)?.scenarios??[])
            .map((item,index)=><p key={index}>{item.label} · Gross water {item.gross_required_l===null?'unavailable':number(item.gross_required_l)+' litres'}
              {' · '}Cost {money(item.estimated_cost_inr)}{' · '}Water shortfall {item.shortfall_l===null?'unavailable':number(item.shortfall_l)+' litres'}.</p>)}
          {activity.source_tool==='health'&&(()=>{
            const health=report.tools.find(item=>item.tool==='health')?.result as undefined|{recorded:{recorded_stage:string};
              condition_reports:{id:string;observed_on:string;condition:string;follow_up_on?:string}[]}
            return health&&<><p>Farmer-reported stage {health.recorded.recorded_stage}.</p>
              {health.condition_reports.length>0&&<ul>{health.condition_reports.map(item=><li key={item.id}>
                {item.observed_on} · {item.condition.replaceAll('_',' ')}{item.follow_up_on&&' · Follow up '+item.follow_up_on}
              </li>)}</ul>}</>
          })()}
          <p>{activity.review_timing}</p></article>)}
        {report.tools.filter(item=>item.tool==='knowledge'&&item.status==='ok').flatMap(item=>
          ((item.result as {passages?:Study[]})?.passages??[]).map((passage,index)=><details key={index}>
            <summary>{passage.citation.title}</summary><p>{passage.text}</p>
            <p>{[passage.geography,passage.citation.publisher,passage.citation.published_on,passage.citation.section,
              passage.citation.page&&'Page '+passage.citation.page,passage.citation.source_id].filter(Boolean).join(' · ')}</p>
            <p><SourceLink url={passage.citation.url}>Reviewed source</SourceLink>
              {passage.citation.license&&<> · <SourceLink url={passage.citation.license}>Source license</SourceLink></>}</p>
          </details>))}
      </div>}
    </section>}
  </dialog>
}
