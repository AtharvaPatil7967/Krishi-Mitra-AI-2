import { useEffect,useRef,useState,type FormEvent } from 'react'
import { useLocale } from '../locales'
import { API_BASE_URL } from '../services/api'
import { requestJson } from '../services/request'
import './innovation.css'
import { today } from './financeForms'

type RecordRef={kind:string;id:string}
type Candidate={id:string;day:string;summary:string}
type EventRow=Candidate&{category:string}
type Preview={digest:string;report:{report_id:string;limitations:string;farmer_report:Record<string,string>;
  farm:string;plot:string;crop:string;chronology:Record<string,unknown>[];checklist:Record<string,string>}}
const kinds=['observation','photograph','irrigation','expense','harvest']
const headers={'X-KM-Farm':'1'}
function details(row:Record<string,unknown>) {
  return Object.entries(row).filter(([,v])=>v!=null).map(([k,v])=><div key={k}><dt>{k.replaceAll('_',' ')}</dt>
    <dd>{typeof v==='object'?JSON.stringify(v):String(v)}</dd></div>)
}
function PrivatePhoto({path}:{path:string}){
  const [url,setUrl]=useState('')
  const [failed,fail]=useState(false)
  useEffect(()=>{
    const control=new AbortController()
    let objectUrl=''
    void fetch(API_BASE_URL+path,{credentials:'include',cache:'no-store',signal:control.signal,headers})
      .then(async response=>{
        if(!response.ok||response.headers.get('content-type')!=='image/jpeg')throw new Error()
        const photo=await response.blob()
        if(control.signal.aborted)return
        objectUrl=URL.createObjectURL(photo)
        setUrl(objectUrl)
      }).catch(()=>{if(!control.signal.aborted)fail(true)})
    return ()=>{control.abort();if(objectUrl)URL.revokeObjectURL(objectUrl)}
  },[path])
  if(failed)return <p role="alert">Photo unavailable. Reopen the report to retry.</p>
  return url?<img width="220" alt="Selected private crop photograph" src={url}/>:<p role="status">Loading photograph…</p>
}

export default function EvidenceWorkspace({base,readOnly}:{base:string;readOnly:boolean}) {
  const {t}=useLocale()
  const [events,setEvents]=useState<EventRow[]>([]),[kind,setKind]=useState(kinds[0]),[offset,setOffset]=useState(0)
  const [choices,setChoices]=useState<Candidate[]>([]),[selected,select]=useState<RecordRef[]>([])
  const [preview,setPreview]=useState<Preview>(),[reviewed,confirm]=useState(false)
  const [error,fail]=useState(''),[busy,working]=useState(false),[message,say]=useState('')
  const [reload,refresh]=useState(0)
  const active=useRef<AbortController|null>(null)
  useEffect(()=>()=>active.current?.abort(),[])
  useEffect(()=>{
    const c=new AbortController()
    setChoices([]);fail('')
    const options={signal:c.signal,credentials:'include' as const,headers}
    Promise.all([requestJson<EventRow[]>(base,options),requestJson<Candidate[]>(base+'/candidates?kind='+kind+'&offset='+offset,options)])
      .then(([rows,items])=>{if(!c.signal.aborted){setEvents(rows);setChoices(items)}})
      .catch(e=>{if(!c.signal.aborted)fail(e.message)})
    return ()=>c.abort()
  },[base,kind,offset,reload])
  async function task(fn:(signal:AbortSignal)=>Promise<void>) {
    active.current?.abort()
    const c=new AbortController();active.current=c;working(true);fail('');say('')
    try{await fn(c.signal)}catch(e){if(!c.signal.aborted)fail(e instanceof Error?e.message:'Request failed.')}
    finally{if(!c.signal.aborted)working(false)}
  }
  async function view(id:string,signal:AbortSignal) {
    confirm(false);setPreview(undefined)
    setPreview(await requestJson<Preview>(base+'/'+id+'/preview',{signal,credentials:'include',headers}))
  }
  function create(event:FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form=new FormData(event.currentTarget)
    const body={request_id:crypto.randomUUID(),start:form.get('start'),end:form.get('end'),category:form.get('category'),
      description:form.get('description'),affected_m2:form.get('area')||null,selected,pune_weather_replay:form.has('weather')}
    void task(async signal=>{
      const saved=await requestJson<{id:string}>(base,{method:'POST',signal,credentials:'include',headers,body})
      refresh(n=>n+1);await view(saved.id,signal);say('Damage record saved.')
    })
  }
  function download() {
    if(!preview||!reviewed)return
    void task(async signal=>{
      const r=await fetch(API_BASE_URL+base+'/'+preview.report.report_id+'/export',{method:'POST',credentials:'include',cache:'no-store',signal,
        headers:{...headers,'Content-Type':'application/json'},body:JSON.stringify({reviewed:true,digest:preview.digest})})
      if(!r.ok){confirm(false);throw new Error('Export unavailable. Open the report again and review the latest evidence.')}
      const url=URL.createObjectURL(await r.blob()),link=document.createElement('a')
      link.href=url;link.download='crop-evidence-'+preview.report.report_id+'.html';link.click()
      window.setTimeout(()=>URL.revokeObjectURL(url),1000);say('Private printable report downloaded.')
    })
  }
  return <section className="innovation" aria-label={t('Damage evidence')}><h4>{t('Damage evidence')}</h4>
    <p>Organize farmer-reported damage and select supporting records for a private printable report.</p>
    {error&&<p role="alert">{error} <button onClick={()=>refresh(n=>n+1)}>Retry</button></p>}
    {readOnly?<p>Choose a saved event for a read-only checklist. {events.length} available.</p>:<form onSubmit={create}><fieldset disabled={busy}><legend>Create damage record</legend>
      <label>From <input name="start" type="date" required defaultValue={today()} max={today()}/></label>
      <label>Through <input name="end" type="date" required defaultValue={today()} max={today()}/></label>
      <label>Reported category <select name="category">{['excess_rainfall','dry_conditions','flooding','wind_damage','visible_symptoms','other']
        .map(c=><option key={c} value={c}>{c.replaceAll('_',' ')}</option>)}</select></label>
      <label>What did you observe? <textarea name="description" maxLength={1000} required/></label>
      <label>Affected area in m² (optional) <input name="area" type="number" min="0.0001" step="0.0001"/></label>
      <label>Evidence type <select value={kind} onChange={e=>{setKind(e.target.value);setOffset(0)}}>{kinds.map(k=><option key={k}>{k}</option>)}</select></label>
      {choices.map(r=><label key={r.id}><input type="checkbox" checked={selected.some(x=>x.id===r.id&&x.kind===kind)}
        onChange={e=>select(e.target.checked?[...selected,{id:r.id,kind}]:selected.filter(x=>x.id!==r.id||x.kind!==kind))}/>
        {kind} · {r.day} · {r.summary} · {r.id.slice(0,8)}</label>)}
      <p>{selected.length} records selected</p>
      {offset>0&&<button type="button" onClick={()=>setOffset(offset-50)}>Previous records</button>}
      {choices.length===50&&<button type="button" onClick={()=>setOffset(offset+50)}>Next records</button>}
      <label><input type="checkbox" name="weather"/>Include dated Pune weather replay if the event dates overlap</label>
      <button>Save damage record</button></fieldset></form>}
    {events.map(e=><p key={e.id}>{e.day} · {e.category.replaceAll('_',' ')} <button disabled={busy} onClick={()=>void task(s=>view(e.id,s))}>{t('Review evidence')}</button></p>)}
    {preview&&<section><h5>{preview.report.farm} · {preview.report.plot} · {preview.report.crop}</h5><p>{preview.report.limitations}</p>
      <dl>{details(preview.report.farmer_report)}</dl>
      {preview.report.chronology.map(r=><details key={String(r.kind)+r.id}><summary>{String(r.day)} · {String(r.kind)}</summary>
        <dl>{details(r)}</dl>{r.kind==='photograph'&&<PrivatePhoto path={base.replace('/evidence/','/environment/')+'/observations/'+r.id+'/photo'}/>}</details>)}
      <dl>{details(preview.report.checklist)}</dl>{!readOnly&&<><label><input type="checkbox" checked={reviewed}
        onChange={e=>confirm(e.target.checked)}/>I reviewed this evidence and the missing information.</label>
      <button disabled={!reviewed||busy} onClick={download}>{t('Download reviewed report')}</button></>}</section>}
    <p role="status">{busy?'Working…':message}</p></section>
}

