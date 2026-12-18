import '../workspace.css'
import { useLocale } from '../locales'
import { useEffect, useRef, useState } from 'react'
import { requestJson } from '../services/request'
interface Info { model_version: string; external_accuracy: number; crops: { id: string; name: string }[]; classes: {label: string; crop_id: string}[]; limitations: string[] }
interface Result extends SharedScreening {
  status: 'classified' | 'abstained'
  screening_state?: 'disease_detected' | 'healthy' | 'uncertain' | 'unsupported_input' | 'insufficient_quality' | null
  confidence: number | null
  reason: string | null
  warnings: string[]
}
export type SharedScreening = { inference_id: string; model_version: string; outcome: string; crop_id: string | null; disease_id: string | null }
export default function DiseasePanel({onShare}:{onShare:(report:SharedScreening)=>void}) {
  const {t}=useLocale()
  const [info,setInfo]=useState<Info|null>(null), [crop,setCrop]=useState(''), [file,setFile]=useState<File|null>(null), [preview,setPreview]=useState(''), [result,setResult]=useState<Result|null>(null), [error,setError]=useState(''), [busy,setBusy]=useState(false), [attempt,setAttempt]=useState(0)
  useEffect(() => {
    const controller = new AbortController()
    setError('')
    requestJson<Info>('/api/v1/disease/classes', { signal: controller.signal, label: 'Disease model' })
      .then(setInfo)
      .catch(error => { if (!controller.signal.aborted) setError(error.message) })
    return () => controller.abort()
  }, [attempt])
  useEffect(()=>{if(!file){setPreview('');return}const url=URL.createObjectURL(file);setPreview(url);return()=>URL.revokeObjectURL(url)},[file])
  const active = useRef<AbortController | null>(null)
  useEffect(() => () => active.current?.abort(), [])

  async function submit(event:React.FormEvent) {
    event.preventDefault()
    if (!file || !crop || active.current) return
    const controller = new AbortController()
    active.current = controller
    const { signal } = controller
    setBusy(true);setError('');setResult(null)
    const body=new FormData();body.append('image',file);body.append('crop_id',crop)
    try {
      const screened = await requestJson<Result>('/api/v1/disease/predict', { body, signal, timeout: 20000, label: 'Leaf screening' })
      if (!signal.aborted) setResult(screened)
    } catch (error) {
      if (!signal.aborted) setError(error instanceof Error ? error.message : 'Image screening failed. Please retry.')
    } finally {
      if (!signal.aborted) { active.current = null; setBusy(false) }
    }
  }
  const resultHeading = result?.screening_state === 'healthy' ? 'Model label: healthy' :
    result?.screening_state === 'insufficient_quality' ? 'Retake the leaf photo' :
    result?.screening_state === 'unsupported_input' || result?.outcome === 'unsupported' ? 'Crop outside screening scope' :
    result?.status === 'classified' ? `Model label: ${result.disease_id?.replaceAll('_',' ')}` :
    'No reliable label returned'
  return <section id="disease" className="disease-panel" aria-labelledby="disease-heading">
    <p className="eyebrow">RESEARCH PREVIEW</p><h2 id="disease-heading">{t('Leaf image screening')}</h2>
    <p className="research-warning">AI-assisted screening, not a definitive agricultural diagnosis. {info ? `Field-image accuracy was only ${(info.external_accuracy*100).toFixed(2)}% in the external PlantDoc test.` : 'Field reliability is limited.'} Do not use this result alone for treatment or selling decisions.</p>
    {!info ? (error ? <button className="retry" onClick={()=>setAttempt(v=>v+1)}>Retry model connection</button> : <p role="status">Loading supported crops…</p>) : <>
      <p id="leaf-help">Required: choose Potato or Tomato and use a sharp, well-lit photo of one leaf. JPEG, PNG and WebP are accepted up to 5 MiB.</p>
      <form onSubmit={submit} className="disease-form">
        <label>{t('Supported crop')}<select aria-label={t('Supported crop')} value={crop} disabled={busy} onChange={e=>{setCrop(e.target.value);setResult(null)}} required><option value="">Choose a crop</option>{info.crops.map(c=><option value={c.id} key={c.id}>{c.name}</option>)}</select></label>
        <label>Leaf image (JPEG, PNG or WebP; up to 5 MiB)<input aria-label={t('Leaf image')} aria-describedby="leaf-help" type="file" accept="image/jpeg,image/png,image/webp" disabled={busy} onChange={e=>{const next=e.target.files?.[0];setResult(null);setError('');if(next&&(next.size>5*1024*1024||!['image/jpeg','image/png','image/webp'].includes(next.type))){e.target.value='';setFile(null);setError('Choose a JPEG, PNG or WebP image up to 5 MiB.');return}setFile(next||null)}} required/></label>
        {preview&&<img className="leaf-preview" src={preview} alt="Selected leaf preview"/>}
        <button className="screen-button" type="submit" disabled={!file||!crop||busy}>{t(busy?'Screening image…':'Screen leaf image')}</button>
      </form>
      <details><summary>Supported classes and limitations</summary><ul>{info.classes.filter(c=>!crop||c.crop_id===crop).map(c=><li key={c.label}>{c.label.replaceAll('___',': ').replaceAll('_',' ')}</li>)}</ul><p>Other crops and diseases are unsupported. A high score can still be wrong. Uploaded images are processed temporarily and are not retained by the application.</p><p>Model: {info.model_version}</p></details>
    </>}
    {busy&&<p role="status">Uploading and running CPU inference…</p>}
    {error&&<p role="alert" className="screen-error">{error} You can retry after checking the image and connection.</p>}
    {result&&<div className="screen-result" aria-live="polite"><h3>{resultHeading}</h3>{result.reason && <p>{result.reason}</p>}{result.status === 'classified' && result.confidence!==null&&<p>Uncalibrated model score: {(result.confidence*100).toFixed(1)}% — this is not a probability of correct diagnosis.</p>}<ul>{result.warnings.map((warning,i)=><li key={i}>{warning}</li>)}</ul><p>Model: {result.model_version}</p></div>}
    {result && result.screening_state !== 'insufficient_quality' && <button type="button" className="retry" onClick={()=>onShare({
      inference_id:result.inference_id, model_version:result.model_version, outcome:result.outcome,
      crop_id:result.crop_id, disease_id:result.disease_id,
    })}>Discuss this screening result</button>}
  </section>
}
