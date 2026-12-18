import { useEffect,useRef,useState,type FormEvent } from 'react'
import { useLocale } from '../locales'
import { API_BASE_URL } from '../services/api'
import { money,number,today } from './financeForms'
import { conditions,envPath,methods,owned,ownedHeaders,units,type Irrigation,type Observation,type Scope } from './environmentTypes'

type Comparison={identity:string;duplicate:boolean;same_day:boolean;irrigation_dates:string[];limitation:string;
  photos:{id:string;width:number;height:number;brightness:number;edge_variance:number;warnings:string[]}[]}
type Kind='irrigation'|'observations'
type Row=Irrigation|Observation
type Totals={items:Irrigation[];total_applied_l:string;total_reported_cost_inr:string|null;count:number}
type Job=(label:string,action:(signal:AbortSignal)=>Promise<void>)=>void
const isObservation=(row:Row):row is Observation=>'condition' in row
const names=(map:Record<string,string>,value:string)=>map[value]??value
const pageSize=20

function upload(scope:Scope,payload:unknown,file:File,signal:AbortSignal,progress:(percent:number)=>void) {
  return new Promise<void>((resolve,reject)=>{
    const xhr=new XMLHttpRequest()
    xhr.open('POST',API_BASE_URL+envPath(scope,'observations/with-photo'))
    xhr.withCredentials=true;xhr.timeout=15000;xhr.setRequestHeader('X-KM-Farm','1')
    xhr.upload.addEventListener('progress',event=>{if(event.lengthComputable)progress(Math.round(100*event.loaded/event.total))})
    xhr.addEventListener('load',()=>{
      if(xhr.status>=200&&xhr.status<300){resolve();return}
      let body:{error?:{message?:string}}|null=null
      try { body=JSON.parse(xhr.responseText) } catch { /* A transport error may omit JSON. */ }
      reject(new Error(body?.error?.message??'Photo could not be saved.'))
    })
    xhr.addEventListener('error',()=>reject(new Error('The photo upload could not reach the application.')))
    xhr.addEventListener('timeout',()=>reject(new Error('The photo upload timed out.')))
    xhr.addEventListener('abort',()=>reject(new DOMException('The photo upload was cancelled.','AbortError')))
    const abort=()=>xhr.abort()
    signal.addEventListener('abort',abort,{once:true})
    xhr.addEventListener('loadend',()=>signal.removeEventListener('abort',abort))
    const data=new FormData()
    data.append('payload',JSON.stringify(payload));data.append('image',file,'observation')
    xhr.send(data)
  })
}

function RecordForm({kind,row,link,busy,save}:{kind:Kind;row?:Row;link?:Observation;busy:boolean;
  save:(body:Record<string,unknown>,file:File|null,reason:string)=>void}) {
  const {t}=useLocale()
  const photo=kind==='observations'
  const priorPhoto=row&&isObservation(row)?row:undefined
  const priorWater=row&&!isObservation(row)?row:undefined
  function submit(event:FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data=new FormData(event.currentTarget)
    const get=(key:string)=>String(data.get(key)??'').trim()
    const nullable=(key:string)=>get(key)||null
    const body=photo?{observed_on:get('date'),condition:get('condition'),symptoms:nullable('symptoms'),notes:nullable('notes'),
      follow_up_on:nullable('follow_up'),plant_tag:nullable('tag'),follows_id:priorPhoto?.follows_id??link?.id??null}:
      {occurred_on:get('date'),applied:{amount:get('amount'),unit:get('unit')},method:get('method'),
        duration_minutes:get('duration')?Number(get('duration')):null,observed_rainfall_mm:nullable('rain'),
        cost_inr:nullable('cost'),notes:nullable('notes')}
    const file=data.get('image')
    save(body,file instanceof File&&file.size?file:null,get('reason'))
  }
  return <form onSubmit={submit}><fieldset disabled={busy} className="environment-grid">
    <legend>{t(row?'Correct record':link?'Add a follow-up':photo?'Record a crop observation':'Log irrigation applied')}</legend>
    <label>{t(photo?'Observation date':'Irrigation date')}<input name="date" type="date" required
      readOnly={!!row} max={today()} defaultValue={priorPhoto?.observed_on??priorWater?.occurred_on??today()}/></label>
    {photo?<><label>{t('Reported condition')}<select name="condition" defaultValue={priorPhoto?.condition??'uncertain'}>
      {Object.entries(conditions).map(([key,value])=><option key={key} value={key}>{value}</option>)}</select></label>
      <label>Plant or row identifier<input name="tag" maxLength={60} defaultValue={priorPhoto?.plant_tag??link?.plant_tag??''}/></label>
      <label>{t('Visible symptoms')}<textarea name="symptoms" maxLength={500} defaultValue={priorPhoto?.symptoms??''}/></label>
      <label>{t('Follow-up date')}<input name="follow_up" type="date" defaultValue={priorPhoto?.follow_up_on??''}/></label>
      {!row&&<label>{t('Optional private crop photo')}<input name="image" type="file" accept="image/jpeg,image/png,image/webp"/></label>}
    </>:<>
      <label>{t('Applied volume')}<input name="amount" type="number" min="0.0001" step="any" required defaultValue={priorWater?.applied.amount}/></label>
      <label>{t('Applied volume unit')}<select name="unit" defaultValue={priorWater?.applied.unit}>
        {Object.entries(units).map(([key,value])=><option key={key} value={key}>{value}</option>)}</select></label>
      <label>{t('Application method')}<select name="method" defaultValue={priorWater?.method}>
        {Object.entries(methods).map(([key,value])=><option key={key} value={key}>{value}</option>)}</select></label>
      <label>Duration (minutes)<input name="duration" type="number" min={1} max={1440} defaultValue={priorWater?.duration_minutes??''}/></label>
      <label>{t('Observed rain (mm)')}<input name="rain" type="number" min={0} step="any" defaultValue={priorWater?.observed_rainfall_mm??''}/></label>
      <label>{t('Reported cost (₹)')}<input name="cost" type="number" min={0} step=".01" defaultValue={priorWater?.cost_inr??''}/></label>
    </>}
    <label>{t('Optional notes')}<textarea name="notes" maxLength={500} defaultValue={row?.notes??''}/></label>
    {row&&<label>Correction reason<input name="reason" minLength={3} maxLength={200} required/></label>}
    <button type="submit">{t(row?'Save correction':photo?'Save observation':'Save irrigation record')}</button>
  </fieldset></form>
}

export default function EnvironmentRecords({kind,scope,run,busy}:{kind:Kind;scope:Scope;run:Job;busy:boolean}) {
  const {t}=useLocale()
  const [rows,setRows]=useState<Row[]>(),[totals,setTotals]=useState<Totals>(),[offset,setOffset]=useState(0)
  const [from,setFrom]=useState(''),[to,setTo]=useState('')
  const [plant,setPlant]=useState('')
  const [comparison,setComparison]=useState<Comparison>()
  const [filters,setFilters]=useState({from:'',to:''})
  const [edit,setEdit]=useState<Row>(),[link,setLink]=useState<Observation>(),[archive,setArchive]=useState<Row>()
  const [reason,setReason]=useState(''),[form,setForm]=useState(0),[progress,setProgress]=useState<number>()
  const [change,setChange]=useState(''),[chosen,setChosen]=useState<Observation[]>([])
  const [images,setImages]=useState<{url:string;row:Observation}[]>([])
  const urls=useRef<string[]>([])
  const last=useRef<{serialized:string;id:string;file:File|null}>(null)
  useEffect(()=>()=>{urls.current.forEach(url=>URL.revokeObjectURL(url))},[])
  const observation=kind==='observations'
  async function load(signal:AbortSignal,page:number,fromOn=filters.from,toOn=filters.to) {
    const query=new URLSearchParams({limit:String(pageSize),offset:String(page)})
    if(fromOn)query.set('from_on',fromOn)
    if(toOn)query.set('to_on',toOn)
    const series=observation&&plant.trim()
    if(series)query.set('plant',plant.trim())
    const records=await owned<Totals|Observation[]>(scope,(series?'series':kind)+'?'+query,signal)
    setRows(Array.isArray(records)?records:records.items)
    if(!Array.isArray(records))setTotals(records)
    setOffset(page);setFilters({from:fromOn,to:toOn})
  }
  function save(body:Record<string,unknown>,file:File|null,why:string) {
    if(file&&file.size>5*1024*1024){setChange('Choose a photo up to 5 MiB.');return}
    run('Saving private record',async signal=>{
      setChange('')
      if(edit)await owned(scope,kind+'/'+edit.id,signal,{updated:{...body,request_id:crypto.randomUUID()},
        expected_revision:edit.revision,reason:why},'PUT')
      else {
        const serialized=JSON.stringify(body)
        if (last.current?.serialized!==serialized||last.current.file?.name!==file?.name||last.current.file?.size!==file?.size||
            last.current.file?.lastModified!==file?.lastModified)last.current={serialized,id:crypto.randomUUID(),file}
        const payload={...body,request_id:last.current.id}
        if(file){
          setProgress(0)
          try{await upload(scope,payload,file,signal,setProgress)}
          finally{setProgress(undefined)}
        }else await owned(scope,kind,signal,payload)
      }
      last.current=null;setEdit(undefined);setLink(undefined);setForm(form+1)
      setChange(edit?'Record corrected.':observation?'Observation saved.':'Irrigation record saved.')
      await load(signal,0)
    })
  }
  function archiveRecord(event:FormEvent) {
    event.preventDefault()
    if(!archive)return
    run('Archiving private record',async signal=>{
      await owned(scope,kind+'/'+archive.id,signal,{archive:true,reason,expected_revision:archive.revision},'PUT')
      setChosen(items=>items.filter(row=>row.id!==archive.id));clearImages();setArchive(undefined);setReason('')
      setChange('Record archived.')
      await load(signal,0)
    })
  }
  function clearImages() {
    urls.current.forEach(url=>URL.revokeObjectURL(url));urls.current=[];setImages([])
  }
  function compare(rows:Observation[]) {
    clearImages()
    run('Loading private photos',async signal=>{
      const summary=await owned<Comparison>(scope,'compare',signal,{ids:rows.map(row=>row.id)})
      const blobs=await Promise.all(summary.photos.map(async photo=>{
        const row=rows.find(item=>item.id===photo.id)!
        const reply=await fetch(API_BASE_URL+envPath(scope,'observations/'+row.id+'/photo'),
          {credentials:'include',headers:ownedHeaders,cache:'no-store',signal})
        if(!reply.ok||reply.headers.get('content-type')!=='image/jpeg')throw new Error('Photo unavailable. Refresh the private timeline.')
        return {row,blob:await reply.blob()}
      }))
      if(signal.aborted)return
      setComparison(summary)
      const values=blobs.map(({row,blob})=>({row,url:URL.createObjectURL(blob)}))
      urls.current=values.map(item=>item.url);setImages(values)
    })
  }
  return <section className="environment-section">
    <h3>{t(observation?'Private crop observations':'Private irrigation history')}</h3>
    <p>{observation?'Record visible changes and follow-ups. Compare your dated photos visually. Photos and observations do not establish disease or its progression.':
      'Keep applied volume, method, rain and cost for this cycle. A reported cost here does not change the expense ledger.'}</p>
    {observation&&<details open><summary>{t('Follow one plant')}</summary>
      <p>Use the same unique identifier each time, for example plant:A12. For a row, use a plain row name.
      Keep the leaf visible, use even light and a similar angle, and check focus. Record the date, leaf identifier,
      visible changes and any treatment in your notes.</p></details>}
    <RecordForm key={String(form)+(edit?.id??link?.id??'')} kind={kind} busy={busy} row={edit} link={link} save={save}/>
    {(edit||link)&&<button type="button" onClick={()=>{setEdit(undefined);setLink(undefined)}}>Return to new record</button>}
    {progress!==undefined&&<label>Photo upload <progress max={100} value={progress}/>{progress}%</label>}
    {change&&<p role="status">{change}</p>}
    <form onSubmit={event=>{event.preventDefault();run('Loading private history',signal=>load(signal,0,from,to))}}>
      <fieldset className="environment-grid" disabled={busy}><legend>Filter by record date</legend>
        <label>{t('From date')}<input type="date" value={from} onChange={event=>setFrom(event.target.value)}/></label>
        <label>{t('To date')}<input type="date" value={to} onChange={event=>setTo(event.target.value)}/></label>
        {observation&&<label>{t('Follow one plant')}<input placeholder="A12" maxLength={54} value={plant}
          onChange={e=>setPlant(e.target.value)}/><small>Enter the identifier after plant:</small></label>}
        <button type="submit">{t('Load private history')}</button>
      </fieldset>
    </form>
    {totals&&<p>{totals.count} records in this period · {number(totals.total_applied_l)} litres applied · {money(totals.total_reported_cost_inr)} in reported costs.</p>}
    {rows?.length===0&&<p>{t('No records match the selected dates.')}</p>}
    <div className="environment-grid environment-timeline">
      {rows?.map(row=><article key={row.id} className="environment-card">
        {isObservation(row)?
          <><h4>{row.observed_on} · {names(conditions,row.condition)}</h4>
            {row.plant_tag&&<p>Plant or row {row.plant_tag}</p>}
            {row.symptoms&&<p>{row.symptoms}</p>}
            {row.follows_id&&<p>Follow-up observation</p>}
            {row.follow_up_on&&<p>Check again on <time dateTime={row.follow_up_on}>{row.follow_up_on}</time>.</p>}
            {!row.has_photo&&<p>No photo attached.</p>}
            {row.has_photo&&<div className="environment-actions">
              <button type="button" disabled={busy} onClick={()=>compare([row])}>{t('View private photo')}</button>
              <button type="button" disabled={busy||(!chosen.some(x=>x.id===row.id)&&chosen.length===2)}
                aria-pressed={chosen.some(x=>x.id===row.id)} onClick={()=>{
                  clearImages()
                  setChosen(items=>items.some(item=>item.id===row.id)?items.filter(item=>item.id!==row.id):[...items,row])
                }}>{t('Select photo to compare')}</button>
            </div>}
            <button type="button" disabled={busy} onClick={()=>{setEdit(undefined);setLink(row)}}>Add follow-up</button></>:
          <><h4>{row.occurred_on} · {number(row.litres)} litres</h4><p>{names(methods,row.method)} · {money(row.cost_inr)}</p>
            {row.duration_minutes!==null&&<p>{row.duration_minutes} minutes</p>}
            {row.observed_rainfall_mm!==null&&<p>{row.observed_rainfall_mm} mm observed rain</p>}</>}
        {row.notes&&<details><summary>Farmer notes</summary><p>{row.notes}</p></details>}
        <div className="environment-actions"><button type="button" disabled={busy} onClick={()=>{setLink(undefined);setEdit(row)}}>Correct record</button>
          <button type="button" disabled={busy} onClick={()=>{setReason('');setArchive(row)}}>Archive record</button></div>
      </article>)}
    </div>
    {archive&&<form className="environment-card" onSubmit={archiveRecord}><h4>Confirm archive</h4>
      <p>This record will leave the active history. Its original date is retained privately.</p>
      <label>Archive reason<input value={reason} onChange={event=>setReason(event.target.value)} required minLength={3} maxLength={200}/></label>
      <button type="submit" disabled={busy}>Confirm archive</button>{' '}
      <button type="button" onClick={()=>setArchive(undefined)}>Keep record</button>
    </form>}
    {rows&&<div className="environment-actions">
      {offset>0&&<button type="button" disabled={busy} onClick={()=>run('Loading private history',signal=>load(signal,offset-pageSize))}>Previous records</button>}
      {rows.length===pageSize&&<button type="button" disabled={busy} onClick={()=>run('Loading private history',signal=>load(signal,offset+pageSize))}>More records</button>}
      {observation&&<button type="button" disabled={busy||chosen.length!==2} onClick={()=>compare(chosen)}>{t('Compare selected photos')}</button>}
    </div>}
    {images.length>0&&<div className="environment-card"><h4>{images.length===2?'Dated photo comparison':'Private crop photo'}</h4>
      {comparison&&<><p>{comparison.identity} · {comparison.limitation}</p>
        {comparison.duplicate&&<p>Duplicate photograph. Record a fresh image for follow-up.</p>}
        {comparison.same_day&&<p>Both observations share a date.</p>}
        <p>Irrigation dates in this interval · {comparison.irrigation_dates.join(', ')||'None recorded'}</p>
        {comparison.photos.map((p,i)=><p key={p.id}>Photo {i+1} · {p.width} × {p.height} · brightness {p.brightness}/255 · {p.warnings.join(' ')}</p>)}</>}
      <div className="environment-grid">{images.map(({url,row})=><figure key={row.id}>
        <img className="environment-photo" src={url} alt={'Farmer photo recorded on '+row.observed_on}/>
        <figcaption>{row.observed_on}{row.plant_tag?' · '+row.plant_tag:''}</figcaption>
      </figure>)}</div>
      <button type="button" onClick={clearImages}>Hide private photos</button>
    </div>}
  </section>
}
